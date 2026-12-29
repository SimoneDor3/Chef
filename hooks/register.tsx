import { atom, read, update } from 'claude-code'
import type { EngineInterface, Register } from 'claude-code'

import type { Flow, TicketState, View } from '../types'
import { EMPTY, STEPS, indexOf, isSkipped, moveTo, readPage, skillOfFile, stepOfSkill, wavesOf } from './flow'
import { drawLine } from './line'

const PANE = 'chef-board'
const flow = atom({ plugin: 'chef', key: 'flow' } as const, EMPTY, { shape: 'flow-2' })

const CLOSED: View = { isRefusing: false, ticket: '' }
const view = atom({ plugin: 'chef', key: 'view' } as const, CLOSED, { shape: 'view-1' })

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

const syncPage = async ($: EngineInterface) => {
  const text = await $.fs.read(`${await $.session.root()}/docs/chef.md`).catch(() => '')
  if (typeof text === 'string' && text !== '') await update($, flow, now => readPage(now, text))
}

const sawSkill = async ($: EngineInterface, skill: string) => {
  if (skill === 'chef' || skill === 'chef:chef') {
    await update($, flow, now => ({ ...now, isOn: true }))
    await open($)
  }
  const step = stepOfSkill(skill)
  if (step) await update($, flow, now => (now.isOn ? moveTo(now, step) : now))
}

/** The only thing here that costs tokens: a press starts a turn. */
const ask = ($: EngineInterface, text: string) =>
  $.prompt.submit({ text, asUser: true, consent: `Pressed a button on Chef's board: ${text}` })

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.command.register({ name: 'chef-board', description: "Show Chef's board: the step you are at" })
    await syncPage($)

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

  on('ui.render', { component: 'Pane', requestId: PANE }, async ($, e) => {
    const now = await read($, flow)
    const { isRefusing, ticket: picked } = await read($, view)
    const { Box, Button, Text } = $.ui.resolve(e)
    if (now.step === null) {
      return <Text dimColor>Tell Chef what you want to build. The steps show here once it starts.</Text>
    }
    const at = indexOf(now.step)
    const words = STEPS.map(({ id, name }, i) => {
      const mark = isSkipped(now, id) ? '-' : i < at ? '●' : i === at ? '◉' : '○'

      return `${mark} ${name}`
    }).join('  ')
    const line = () => {
      if (e.surface === 'terminal') return <Text>{words}</Text>
      const { Svg } = $.ui.resolve(e)

      return <Svg source={drawLine(now)} alt={words} isInteractive />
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
        <Text color="warning" weight="semibold">Your turn</Text>
        {now.question !== '' && <Text weight="semibold">{isRefusing ? 'What is wrong?' : now.question}</Text>}
        {now.why !== '' && !isRefusing && <Text>{now.why}</Text>}
        {now.question !== '' && (
          <Box gap="sm" flexWrap="wrap">
            {isRefusing
              ? [answer('Not yet, something is missing'), answer('Not yet, I changed my mind'), refuse('Cancel', false)]
              : [...now.options.map((one, i) => answer(one, i === 0)), refuse('Not yet', true)]}
          </Box>
        )}
      </Box>
    )

    const hasTickets = !now.isSmall && ['tickets', 'build', 'review'].includes(now.step)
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

    return (
      <Box flexDirection="column" gap="sm">
        <Box justifyContent="space-between" gap="sm">
          <Text weight="semibold">{now.feature || 'New work'}</Text>
          {now.returns > 0 && <Text dimColor>Round {now.returns + 1}</Text>}
        </Box>
        {line()}
        {now.turn === 'owner' ? decision() : now.why !== '' && <Text>{now.why}</Text>}
        {hasTickets && waves()}
        {hasTickets && waits && (
          <Text dimColor>
            {waits.title}: {waits.after.length > 0 ? `after ${waits.after.map(titleOf).join(', ')}` : 'waits for nothing'}
          </Text>
        )}
      </Box>
    )
  })
}
