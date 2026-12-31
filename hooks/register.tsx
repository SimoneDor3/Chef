import { atom, read, update } from 'claude-code'
import type { EngineInterface, Register } from 'claude-code'

import type { Flow, TicketState, View, Worker } from '../types'
import { clock, crewOf, oneLine, tokens, withReport } from './crew'
import { EMPTY, STEPS, commandOf, firstOf, indexOf, isSkipped, moveTo, nextOf, readPage, skillOfFile, stepOfSkill, wavesOf } from './flow'
import { drawMap, sizeOf } from './map'

const flow = atom({ plugin: 'chef', key: 'flow' } as const, EMPTY, { shape: 'flow-3' })

const CLOSED: View = { isOpen: false, isRefusing: false, isAll: false, agent: '' }
const view = atom({ plugin: 'chef', key: 'view' } as const, CLOSED, { shape: 'view-5' })

const NOBODY: Worker[] = []
const crew = atom({ plugin: 'chef', key: 'crew' } as const, NOBODY, { shape: 'crew-1' })

/** A turn of the conversation is running. */
const busy = atom({ plugin: 'chef', key: 'busy' } as const, false, { shape: 'busy-1' })

/** The flow as the board shows it: a question on the page is an old one while Chef is already at work. */
const shown = async ($: EngineInterface): Promise<Flow> => {
  const now = await read($, flow)
  if (now.turn !== 'owner' || !(await read($, busy))) return now

  return { ...now, turn: 'chef', why: 'Chef is working', question: '', options: [] }
}

/** The app gives all the rows above the prompt some sixteen lines together: a longer list would only scroll. */
const FEW_AGENTS = 3
const FEW_TICKETS = 8
/** In fewer columns the map's words would be too small, and the row keeps only what comes next. */
const NARROW = 70

const MARKS: Record<TicketState, string> = { new: '○', todo: '○', doing: '◉', done: '●' }

/** The board stays as the owner left it, in the next sessions too. */
const setOpen = async ($: EngineInterface, isOpen: boolean) => {
  await update($, view, one => ({ ...one, isOpen }))
  await $.store.set('isOpen', isOpen)
}

/**
 * Every change of the flow goes through here: a new step starts with nobody at work from the last one.
 * What changes nothing draws nothing.
 */
const change = async ($: EngineInterface, to: (now: Flow) => Flow) => {
  const before = await read($, flow)
  if (JSON.stringify(to(before)) === JSON.stringify(before)) return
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
    await $.command.register({ name: 'chef-board', description: "Open or close the details on Chef's board" })
    await update($, busy, () => false)
    const isOpen = (await $.store.get('isOpen').catch(() => false)) === true
    await update($, view, one => ({ ...one, isOpen }))
    await syncPage($)
    watch?.cancel()
    // The desktop app starts sessions as a program does, so this cannot ask whether a person is at the prompt.
    watch = $.clock.every(2000, async () => {
      // Agents often write the page with a shell command, which no Edit or Write tells about.
      await syncPage($).catch(() => undefined)
      await syncCrew($).catch(() => undefined)
    })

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
    if ((await read($, flow)).step === null) return { text: 'Nothing to show yet: tell Chef what you want to build.' }
    const isOpen = !(await read($, view)).isOpen
    await setOpen($, isOpen)

    return { text: isOpen ? "Chef's board is open above the prompt." : "Chef's board is closed." }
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

  on('turn.start', async ($, e, next) => {
    if (e.agentId === undefined) {
      await update($, busy, () => true)
      await update($, view, one => ({ ...one, isRefusing: false }))
    }

    return next(e)
  })

  on('turn.complete', async ($, e, next) => {
    await syncPage($)
    if (e.agentId === undefined) await update($, busy, () => false)

    return next(e)
  })

  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    const now = await shown($)
    if (e.props.hasSurvey || !now.isOn || now.step === null) return next(e)
    const { isOpen, isRefusing, isAll, agent: opened } = await read($, view)
    const { Box, Button, Text } = $.ui.resolve(e)
    const step = now.step
    const at = indexOf(step)
    const workers = await read($, crew)
    const atWork = workers.filter(one => one.state === 'working').length
    const isOwner = now.turn === 'owner'
    const who = isOwner
      ? 'Your turn'
      : atWork > 0
        ? `${atWork} ${atWork === 1 ? 'agent' : 'agents'}`
        : e.props.isWorking
          ? 'Working'
          : ''
    const fact = (name: string, what: string) => (
      <Box key={name} flexShrink={0}>
        <Text>
          <Text dimColor>{name}</Text> {what}
        </Text>
      </Box>
    )
    // Open, the map says what is now and next: a short question takes their place, a long one gets its own lines.
    const isShort = [now.question, ...now.options].join('').length <= 50
    const isNarrow = e.props.bodyColumns < NARROW
    const isAsking = !isNarrow && isOpen && isOwner && now.question !== '' && isShort && !isRefusing
    const isBelow = isOwner && !isAsking
    const row = () => (
      <Box gap={2} alignItems="center">
        <Box flexShrink={0} gap={2}>
          <Text weight="semibold">
            <Text color={isOwner ? 'warning' : 'suggestion'}>●</Text> {STEPS[at]?.name}
          </Text>
          {who !== '' && (isOwner ? <Text color="warning">{who}</Text> : <Text dimColor>{who}</Text>)}
        </Box>
        {!isAsking && !isNarrow && fact('Now', `/${commandOf(now, step)}`)}
        {!isAsking && fact('Next', nextOf(now).what)}
        {!isAsking && !isNarrow && now.after !== '' && (
          <Box flexShrink={1}>
            <Text wrap="truncate-end">
              <Text dimColor>Up next</Text> {now.after}
            </Text>
          </Box>
        )}
        {isAsking && choices()}
        <Box flexGrow={1} />
        <Box flexShrink={0}>
          <Button key="details" plain label={isOpen ? 'Compact' : 'Details'} onPress={() => setOpen($, !isOpen)} />
        </Box>
      </Box>
    )
    const words = STEPS.map(({ id, name }, i) => {
      const mark = isSkipped(now, id) ? '-' : i < at ? '●' : i === at ? '◉' : '○'

      return `${mark} ${name}`
    }).join('  ')
    // A terminal cannot draw the map, and on a phone its words would be too small.
    const map = () => {
      if (e.surface === 'terminal' || e.surface === 'mobile' || isNarrow) return <Text>{words}</Text>
      const { Svg } = $.ui.resolve(e)
      const { bodyColumns } = e.props
      // Not `isInteractive`: that is a frame of its own, and the wheel would stop over it.
      return (
        <Svg source={drawMap(now, atWork, bodyColumns)} alt={words} height={sizeOf(bodyColumns).height} />
      )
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
          await update($, view, one => ({ ...CLOSED, isOpen: one.isOpen }))
          await update($, flow, (one): Flow =>
            one.page === now.page ? { ...one, turn: 'chef', why: '', question: '' } : one,
          )
        }}
      />
    )
    const refuse = (label: string, isOpen: boolean) => (
      <Button key={isOpen ? 'not-yet' : 'cancel'} label={label} onPress={() => update($, view, one => ({ ...one, isRefusing: isOpen }))} />
    )
    const choices = () => (
      <Box gap="sm" flexWrap="wrap" alignItems="center" flexShrink={1}>
        <Text weight="semibold">{isRefusing ? 'What is wrong?' : now.question}</Text>
        {now.question !== '' &&
          (isRefusing
            ? [answer('Not yet, something is missing'), answer('Not yet, I changed my mind'), refuse('Cancel', false)]
            : [...now.options.map((one, i) => answer(one, i === 0)), refuse('Not yet', true)])}
      </Box>
    )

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
            label={`${{ working: '◉', done: '●', stopped: '✗' }[one.state]} ${oneLine(one.task || one.type, Math.max(16, e.props.bodyColumns - 36))}`}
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
            {isNarrow && <Text>{one.task}</Text>}
            {(one.report || one.doing) !== '' && <Text>{one.report || one.doing}</Text>}
            <Text dimColor>
              {one.type}, {origin(one)}
            </Text>
          </Box>
        )}
      </Box>
    )

    const all = wavesOf(now.tickets)
    const some = firstOf(all, FEW_TICKETS)
    const seen = isAll ? all : some
    const rest = now.tickets.length - some.flat().length
    const waves = () =>
      seen.map((wave, i) => (
        <Box key={`wave-${i}`} gap={2} paddingRight={2} width={isNarrow || seen.length === 1 ? '100%' : '50%'}>
          <Box flexShrink={0}>
            <Text dimColor>Wave {i + 1}</Text>
          </Box>
          <Box flexDirection="column" flexShrink={1}>
            {wave.map(({ id, title, state }) => (
              <Box key={`line-${id}`} gap={1}>
                <Box flexShrink={0}>
                  <Text color={state === 'new' ? 'warning' : undefined}>{MARKS[state]}</Text>
                </Box>
                <Box flexShrink={1}>
                  <Text wrap="wrap" dimColor={state === 'done'}>
                    {title}
                  </Text>
                </Box>
              </Box>
            ))}
          </Box>
        </Box>
      ))
    // Those at work first; the one the owner opened stands alone.
    const listed = [...workers]
      .sort((a, b) => Number(b.state === 'working') - Number(a.state === 'working'))
      .filter((one, _, all) => one.id === opened || !all.some(other => other.id === opened))
      .slice(0, FEW_AGENTS)
    const isPlanning = step === 'tickets' && !now.isSmall

    const hasBelow = isBelow && (now.question !== '' || now.why !== '')
    const below = () => (
      <Box flexDirection="column" gap="xs">
        {now.why !== '' && !isRefusing && <Text dimColor>{now.why}</Text>}
        {now.question !== '' && choices()}
      </Box>
    )
    if (!isOpen) {
      return hasBelow ? (
        <Box flexDirection="column" gap="xs">
          {row()}
          {below()}
        </Box>
      ) : (
        row()
      )
    }

    return (
      <Box flexDirection="column" gap="sm">
        {row()}
        {hasBelow && below()}
        {map()}
        {workers.length > 0 && (
          <Box flexDirection="column" gap="xs">
            {listed.map(worker)}
            {workers.length > listed.length && <Text dimColor>and {workers.length - listed.length} more</Text>}
          </Box>
        )}
        {isPlanning && (
          // Titles are Text, since the app never breaks a Button's label. Two waves side by side; a long title goes on under itself.
          <Box flexWrap="wrap" rowGap="xs">
            {waves()}
          </Box>
        )}
        {isPlanning && rest > 0 && (
          <Button
            key="all"
            plain
            dimColor
            label={isAll ? 'Show fewer' : `Show ${rest} more`}
            onPress={() => update($, view, one => ({ ...one, isAll: !isAll }))}
          />
        )}
      </Box>
    )
  })
}
