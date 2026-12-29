import { atom, read, update } from 'claude-code'
import type { EngineInterface, Register } from 'claude-code'

import type { Step } from '../types'
import { EMPTY, STEPS, indexOf, isSkipped, moveTo, readPage, skillOfFile, stepOfSkill } from './flow'
import { drawLine } from './line'

const PANE = 'chef-board'
const flow = atom({ plugin: 'chef', key: 'flow' } as const, EMPTY, { shape: 'flow-1' })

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
    const { Box, Button, Text } = $.ui.resolve(e)
    if (now.step === null) {
      return <Text dimColor>Tell Chef what you want to build. The steps show here once it starts.</Text>
    }
    const at = indexOf(now.step)
    const earlier = STEPS.filter((one, i) => i < at && !isSkipped(now, one.id))
    const backTo = (step: Step, name: string) => (
      <Button key={`back-${step}`} label={name} onPress={() => ask($, `Chef, go back to ${name}.`)} />
    )
    const words = STEPS.map(({ id, name }, i) => {
      const mark = isSkipped(now, id) ? '-' : i < at ? '●' : i === at ? '◉' : '○'

      return `${mark} ${name}`
    }).join('  ')
    const line = () => {
      if (e.surface === 'terminal') return <Text>{words}</Text>
      const { Svg } = $.ui.resolve(e)

      return <Svg source={drawLine(now)} alt={words} isInteractive />
    }

    return (
      <Box flexDirection="column" gap="sm">
        <Text weight="semibold">{now.feature || 'New work'}</Text>
        {line()}
        {now.why !== '' && <Text>{now.why}</Text>}
        {now.returns > 0 && <Text dimColor>Went back {now.returns === 1 ? 'once' : `${now.returns} times`}</Text>}
        {now.turn === 'owner' && (
          <Box gap="sm">
            <Text weight="semibold">Your turn</Text>
            <Button key="go" variant="primary" label="Looks good, go on" onPress={() => ask($, 'Chef, looks good. Go on.')} />
          </Box>
        )}
        {earlier.length > 0 && (
          <Box gap="sm" flexWrap="wrap">
            <Text dimColor>Go back to</Text>
            {earlier.map(({ id, name }) => backTo(id, name))}
          </Box>
        )}
      </Box>
    )
  })
}
