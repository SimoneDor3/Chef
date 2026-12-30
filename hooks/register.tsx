import { atom, read, update } from 'claude-code'
import type { EngineInterface, Register } from 'claude-code'

import type { Flow, TicketState, View, Worker } from '../types'
import { clock, crewOf, tokens, withReport } from './crew'
import { EMPTY, STEPS, commandOf, indexOf, isSkipped, moveTo, nextOf, readPage, skillOfFile, stepOfSkill, wavesOf } from './flow'
import { drawMap } from './map'

const PANE = 'chef-board'
const flow = atom({ plugin: 'chef', key: 'flow' } as const, EMPTY, { shape: 'flow-3' })

const CLOSED: View = { isRefusing: false, ticket: '', agent: '' }
const view = atom({ plugin: 'chef', key: 'view' } as const, CLOSED, { shape: 'view-2' })

const NOBODY: Worker[] = []
const crew = atom({ plugin: 'chef', key: 'crew' } as const, NOBODY, { shape: 'crew-1' })

const LOOKS: Record<TicketState, { mark: string; word: string }> = {
  new: { mark: '+', word: 'to approve' },
  todo: { mark: '○', word: 'waiting' },
  doing: { mark: '◉', word: 'in progress' },
  done: { mark: '●', word: 'done' },
}

/** Whether the board is showing; a session with no screen (claude -p) has nowhere to put it. */
const open = ($: EngineInterface) =>
  $.ui.open({ id: PANE, title: 'Chef' }).then(
    () => true,
    () => false,
  )

/** Every change of the flow goes through here: a new step starts with nobody at work from the last one. */
const change = async ($: EngineInterface, to: (now: Flow) => Flow) => {
  const before = await read($, flow)
  await update($, flow, to)
  const after = await read($, flow)
  if (after.step !== before.step) await update($, crew, all => all.filter(one => one.state === 'working'))
}

const syncPage = async ($: EngineInterface) => {
  const text = await $.fs.read(`${await $.session.root()}/docs/chef.md`).catch(() => '')
  if (typeof text === 'string' && text !== '') await change($, now => readPage(now, text))
}

/** Asks the engine who is at work. Costs no tokens, and draws again only when something moved. */
const syncCrew = async ($: EngineInterface) => {
  if (!(await read($, flow)).isOn || (await $.session.surfaces()).length === 0) return
  const before = await read($, crew)
  const listed = await $.agent.list()
  if (listed.length === 0 && !before.some(one => one.state === 'working')) return
  const now = await $.clock.now()
  const after = crewOf(before, listed, now)
  if (JSON.stringify(after) !== JSON.stringify(before)) await update($, crew, all => crewOf(all, listed, now))
}

const sawSkill = async ($: EngineInterface, skill: string) => {
  if (skill === 'lets-cook' || skill === 'chef:lets-cook') await change($, now => ({ ...now, isOn: true }))
  const step = stepOfSkill(skill)
  if (step) await change($, now => (now.isOn ? moveTo(now, step) : now))
}

/** The only thing here that costs tokens: a press starts a turn. */
const ask = ($: EngineInterface, text: string) =>
  $.prompt.submit({ text, asUser: true, consent: `Pressed a button on Chef's board: ${text}` })

export const register: Register = on => {
  let watch: { cancel: () => void } | undefined

  on('session.start', async ($, e, next) => {
    await $.command.register({ name: 'chef-board', description: "Show Chef's board: the step you are at" })
    await syncPage($)
    watch?.cancel()
    // The desktop app starts sessions as a program does, so this cannot ask whether a person is at the prompt.
    watch = $.clock.every(2000, () => syncCrew($).catch(() => undefined))

    return next(e)
  })

  on('agent.report', async ($, e, next) => {
    // One that ended before the next look would be missed.
    await syncCrew($).catch(() => undefined)
    await update($, crew, all => withReport(all, e.agentId, e.text))

    return next(e)
  })

  on('command.run', { command: 'chef-board' }, async $ => {
    await syncPage($)
    const isOpen = await open($)

    return { text: isOpen ? "Chef's board is open." : "There is no screen here to show Chef's board on." }
  })

  on('skill.prompt', async ($, e, next) => {
    await sawSkill($, e.skill)

    return next(e)
  })

  on('tool.call', { tool: 'Read' }, async ($, e, next) => {
    const skill = skillOfFile(e.file_path)
    if (skill) await sawSkill($, skill)

    return next(e)
  })

  on('tool.call', { tool: ['Edit', 'Write'] }, async ($, e, next) => {
    const ran = await next(e)
    if (/[\\/]docs[\\/]chef\.md$/.test(e.file_path)) await syncPage($)

    return ran
  })

  on('turn.complete', async ($, e, next) => {
    await syncPage($)

    return next(e)
  })

  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    const now = await read($, flow)
    if (e.props.hasSurvey || !now.isOn || now.step === null) return next(e)
    const { Box, Button, Text } = $.ui.resolve(e)
    const atWork = (await read($, crew)).filter(one => one.state === 'working').length
    const isOwner = now.turn === 'owner'
    const who = isOwner
      ? 'Your turn'
      : atWork > 0
        ? `${atWork} ${atWork === 1 ? 'agent' : 'agents'}`
        : e.props.isWorking
          ? 'Working'
          : ''

    return (
      <Box gap={2} alignItems="center">
        <Text weight="semibold">
          <Text color={isOwner ? 'warning' : 'suggestion'}>●</Text> {STEPS[indexOf(now.step)]?.name}
        </Text>
        {who !== '' && (isOwner ? <Text color="warning">{who}</Text> : <Text dimColor>{who}</Text>)}
        <Text dimColor>Next {nextOf(now).what}</Text>
        <Box flexGrow={1} />
        <Button key="board" plain label="Board" onPress={() => open($)} />
      </Box>
    )
  })

  on('ui.render', { component: 'Pane', requestId: PANE }, async ($, e) => {
    const now = await read($, flow)
    const { isRefusing, ticket: picked, agent: opened } = await read($, view)
    const { Box, Button, Text } = $.ui.resolve(e)
    if (now.step === null) {
      return <Text dimColor>Tell Chef what you want to build. The steps show here once it starts.</Text>
    }
    const step = now.step
    const at = indexOf(step)
    const workers = await read($, crew)
    const words = STEPS.map(({ id, name }, i) => {
      const mark = isSkipped(now, id) ? '-' : i < at ? '●' : i === at ? '◉' : '○'

      return `${mark} ${name}`
    }).join('  ')
    // The map needs width: a terminal cannot draw it, and on a phone its words would be too small.
    const map = () => {
      if (e.surface === 'terminal' || e.surface === 'mobile') return <Text>{words}</Text>
      const { Svg } = $.ui.resolve(e)

      return <Svg source={drawMap(now, workers.filter(one => one.state === 'working').length)} alt={words} isInteractive />
    }

    // The button says exactly what is sent: these words come from the page.
    const answer = (label: string, isMain = false) => (
      <Button
        key={`answer-${label}`}
        variant={isMain ? 'primary' : 'secondary'}
        label={label}
        onPress={async () => {
          const sent = await ask($, `Chef: ${label}`)
          if ('drop' in sent) return
          await update($, view, () => CLOSED)
          await update($, flow, (one): Flow =>
            one.page === now.page ? { ...one, turn: 'chef', why: '', question: '' } : one,
          )
        }}
      />
    )
    const refuse = (label: string, isOpen: boolean) => (
      <Button key={isOpen ? 'not-yet' : 'cancel'} label={label} onPress={() => update($, view, one => ({ ...one, isRefusing: isOpen }))} />
    )
    const decision = () => (
      <Box flexDirection="column" gap="sm" borderStyle="round" borderColor="warning" padding="sm">
        <Text weight="semibold">{isRefusing ? 'What is wrong?' : now.question || 'Your turn'}</Text>
        {now.why !== '' && !isRefusing && <Text dimColor>{now.why}</Text>}
        {now.question !== '' && (
          <Box gap="sm" flexWrap="wrap">
            {isRefusing
              ? [answer('Not yet, something is missing'), answer('Not yet, I changed my mind'), refuse('Cancel', false)]
              : [...now.options.map((one, i) => answer(one, i === 0)), refuse('Not yet', true)]}
          </Box>
        )}
      </Box>
    )

    const fact = (name: string, what: string, why: string) => (
      <Box key={name} gap={1}>
        <Box width={9} flexShrink={0}>
          <Text dimColor>{name}</Text>
        </Box>
        <Box columnGap={1} flexWrap="wrap" flexShrink={1}>
          <Text mono={what.startsWith('/')}>{what}</Text>
          {why !== '' && <Text dimColor>{why}</Text>}
        </Box>
      </Box>
    )
    const next = nextOf(now)

    const origin = (one: Worker) => {
      const parent = workers.find(other => other.id === one.parent)

      return parent ? `started by ${parent.task}` : `during /${commandOf(now, step)}`
    }
    const worker = (one: Worker) => (
      <Box key={`worker-${one.id}`} flexDirection="column">
        <Box gap={2} alignItems="center">
          <Button
            key={`agent-${one.id}`}
            plain
            dimColor={one.state !== 'working'}
            label={`${{ working: '◉', done: '●', stopped: '✗' }[one.state]} ${one.task || one.type}`}
            onPress={() => update($, view, was => ({ ...was, agent: was.agent === one.id ? '' : one.id }))}
          />
          <Box flexGrow={1} />
          <Text dimColor>{one.model}</Text>
          <Text dimColor tabular>
            {clock(one.seconds)}
          </Text>
          <Text dimColor tabular>
            {tokens(one.tokens)}
          </Text>
        </Box>
        {opened === one.id && (
          <Box flexDirection="column" paddingLeft={2}>
            {(one.report || one.doing) !== '' && <Text>{one.report || one.doing}</Text>}
            <Text dimColor>
              {one.type}, {origin(one)}
            </Text>
          </Box>
        )}
      </Box>
    )

    const waits = now.tickets.find(one => one.id === picked)
    const titleOf = (id: string) => now.tickets.find(one => one.id === id)?.title ?? id
    const waves = () =>
      wavesOf(now.tickets).map((wave, i) => (
        <Box key={`wave-${i}`} flexDirection="column">
          <Text dimColor>Wave {i + 1}</Text>
          {wave.map(({ id, title, state }) => (
            <Button
              key={`ticket-${id}`}
              plain
              dimColor={state === 'done'}
              label={`${LOOKS[state].mark} ${title} · ${LOOKS[state].word}`}
              onPress={() => update($, view, one => ({ ...one, ticket: one.ticket === id ? '' : id }))}
            />
          ))}
        </Box>
      ))
    const isPlanning = step === 'tickets' && !now.isSmall
    const done = now.tickets.filter(one => one.state === 'done').length
    const facts = [
      !now.isSized ? '' : now.isSmall ? 'Small' : 'Large',
      now.tickets.length > 0 && !now.isSmall ? `${done} of ${now.tickets.length} tickets done` : '',
      now.returns > 0 ? `Round ${now.returns + 1}` : '',
    ].filter(one => one !== '')

    return (
      <Box flexDirection="column" gap="md">
        <Box justifyContent="space-between" gap="sm">
          <Text size="heading" weight="semibold">{now.feature || 'New work'}</Text>
          {facts.length > 0 && <Text dimColor>{facts.join(' · ')}</Text>}
        </Box>
        {map()}
        {now.turn === 'owner' && decision()}
        <Box flexDirection="column" gap="xs">
          {fact('Now', `/${commandOf(now, step)}`, now.turn === 'owner' ? '' : now.why)}
          {fact('Next', next.what, next.why)}
          {now.after !== '' && fact('Up next', now.after, '')}
        </Box>
        {workers.length > 0 && (
          <Box flexDirection="column" gap="xs">
            {workers.map(worker)}
          </Box>
        )}
        {isPlanning && waves()}
        {isPlanning && waits && (
          <Text dimColor>
            {waits.title}: {waits.after.length > 0 ? `after ${waits.after.map(titleOf).join(', ')}` : 'waits for nothing'}
          </Text>
        )}
      </Box>
    )
  })
}
