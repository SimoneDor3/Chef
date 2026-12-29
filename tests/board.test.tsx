import { expect, test } from 'claude-code/testing'

import { EMPTY, moveTo, readPage, skillOfFile, stepOfSkill } from '../hooks/flow'
import { drawLine } from '../hooks/line'

const PANE = {
  plugin: 'chef',
  component: 'Pane',
  requestId: 'chef-board',
  props: {
    title: 'Chef',
    isFocused: false,
    bodyColumns: 40,
    placement: 'dock',
    scroll: { offset: 0, bodyRows: 20 },
    view: {},
  },
} as const

const page = (step: string, more = '') =>
  `# Shop\n\n## Now\n- Feature: Search\n- Size: big\n- Step: ${step}\n- Turn: owner\n- Why: agree on the slices\n${more}\n## Later\n- Step: ship\n`

test('skills map to steps, with or without the plugin name', () => {
  expect(stepOfSkill('mattpocock-skills:to-spec')).toBe('spec')
  expect(stepOfSkill('code-review')).toBe('review')
  expect(stepOfSkill('teach')).toBe(undefined)
  expect(skillOfFile('C:\\x\\mattpocock-skills\\1.3.2\\skills\\engineering\\to-tickets\\SKILL.md')).toBe('to-tickets')
  expect(skillOfFile('/repo/skills/to-tickets/SKILL.md')).toBe(undefined)
})

test('going back counts, and an interview after shipping is new work', () => {
  const review = moveTo({ ...EMPTY, isOn: true, feature: 'Search', step: 'build' }, 'review')
  const back = moveTo(review, 'tickets')
  expect(back.returns).toBe(1)
  expect(back.from).toBe('review')
  const next = moveTo({ ...back, step: 'ship' }, 'interview')
  expect(next.returns).toBe(0)
  expect(next.feature).toBe('')
})

test('the page fills the board, and an old page never undoes a newer step', () => {
  const read = readPage(EMPTY, page('tickets'))
  expect(read.step).toBe('tickets')
  expect(read.feature).toBe('Search')
  expect(read.turn).toBe('owner')
  const building = moveTo(read, 'build')
  expect(readPage(building, page('tickets')).step).toBe('build')
  expect(readPage(building, page('review')).step).toBe('review')
  expect(readPage(EMPTY, page('tickets').replaceAll('\n', '\r\n')).why).toBe('agree on the slices')
})

test('no words from the page reach the drawing', () => {
  const read = readPage(EMPTY, page('build').replace('Search', '<script>x</script>'))
  expect(drawLine(read).includes('script')).toBe(false)
})

test('the board draws on every surface, and a press asks Chef to go back', async ($, on) => {
  const asked: string[] = []
  on('command.register', () => ({ value: { command: 'chef-board' } }))
  on('ui.open', () => ({ value: { isPlaced: true } }))
  on('session.root', () => ({ value: '/shop' }))
  on('fs.read', () => ({ value: page('tickets') }))
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('prompt.submit', (_, e) => {
    asked.push(e.text)

    return { text: e.text }
  })
  await $.session.start({ cwd: '/shop', surface: 'desktop', isInteractive: true })

  for (const surface of ['terminal', 'desktop', 'vscode', 'mobile'] as const) {
    const ui = await $.ui.mount({ ...PANE, surface })
    expect((await ui.find({ type: 'Text', text: /Search/ }))?.text).toBe('Search')
    await ui.press({ key: 'back-spec' })
    await ui.unmount()
  }
  expect(asked.length).toBe(4)
  expect(asked[0]).toBe('Chef, go back to Spec.')
})
