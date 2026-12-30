import type { AgentInfo } from 'claude-code'
import { expect, mock, test } from 'claude-code/testing'

import { crewOf, modelName, withReport } from '../hooks/crew'
import { EMPTY, moveTo, nextOf, readPage, readTickets, skillOfFile, stepOfSkill, wavesOf } from '../hooks/flow'
import { drawMap } from '../hooks/map'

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
  expect(drawMap(read, 2).includes('script')).toBe(false)
})

test('the size decides what comes next, and the map shows only the way taken', () => {
  const big = readPage(EMPTY, page('interview'))
  expect(nextOf(big).what).toBe('/to-spec')
  expect(nextOf(EMPTY).why).toBe('Or /implement, if the work is small')
  const small = readPage(EMPTY, page('interview').replace('big', 'small'))
  expect(nextOf(small).what).toBe('/implement')
  expect(drawMap(small, 0).includes('/implement-spec')).toBe(false)
  expect(drawMap(big, 0).includes('/implement-spec')).toBe(true)
  const review = moveTo(moveTo(big, 'build'), 'review')
  expect(drawMap(review, 2).includes('Round')).toBe(false)
  expect(drawMap(moveTo(review, 'build'), 1).includes('Round 2')).toBe(true)
  // The next feature has no size until the page gives one.
  const fresh = moveTo({ ...big, step: 'ship' }, 'interview')
  expect(nextOf(fresh).why).toBe('Or /implement, if the work is small')
  expect(drawMap(fresh, 0).split('class="run"').length - 1).toBe(2)
  expect(drawMap(big, 0).split('class="run"').length - 1).toBe(1)
  expect(readPage(EMPTY, page('build', '- After: Save a search\n')).after).toBe('Save a search')
})

const agent = (id: string, more: Partial<AgentInfo> = {}): AgentInfo => ({
  id,
  description: `Build ticket ${id}`,
  type: 'general-purpose',
  status: 'running',
  kind: 'local_agent',
  taskStatus: 'running',
  label: 'Writing tests',
  startTime: 1000,
  cwd: '/shop',
  model: 'claude-opus-5-6',
  tokenCount: 61_200,
  tokenSamples: [],
  hasRow: true,
  ...more,
})

test('agents show while they work, and keep their report when they end', () => {
  expect(crewOf([], [agent('1', { status: 'completed' })], 2000)).toEqual([])
  const working = crewOf([], [agent('1'), agent('2')], 66_000)
  expect(working[0]?.seconds).toBe(65)
  expect(working[0]?.model).toBe('Opus 5.6')
  const told = withReport(working, '1', 'All\n  done')
  const later = crewOf(told, [agent('1', { status: 'completed' })], 90_000)
  expect(later.map(one => `${one.id} ${one.state} ${one.report}`)).toEqual(['2 done ', '1 done All done'])
  // Once it has ended its clock stands still.
  expect(crewOf(later, [agent('1', { status: 'completed' })], 900_000).find(one => one.id === '1')?.seconds).toBe(89)
  expect(modelName('claude-sonnet-5')).toBe('Sonnet 5')
  expect(modelName('gpt-x')).toBe('gpt-x')
})

const TICKETS = `
## Tickets
- 1 [done] Genre index
- 2 [doing] Search API (after 1)
- 3 [todo] Results page (after 1)
- #4 [new] Filters (by genre) (after 2, 3)
- not a ticket
`

test('tickets are read from the page and put in waves', () => {
  const tickets = readTickets(page('build', TICKETS))
  expect(tickets.length).toBe(4)
  expect(tickets[3]?.title).toBe('Filters (by genre)')
  expect(tickets[3]?.after).toEqual(['2', '3'])
  expect(wavesOf(tickets).map(wave => wave.map(one => one.id))).toEqual([['1'], ['2', '3'], ['#4']])
  // Two that wait for each other still show, and a blocker nobody knows holds nothing.
  const [first, second] = tickets
  if (!first || !second) throw new Error('no tickets')
  expect(wavesOf([{ ...first, after: ['2'] }, second]).length).toBe(1)
  expect(wavesOf([{ ...first, after: ['99'] }]).length).toBe(1)
})

test('tickets move even when Now does not, and a new step drops the old question', () => {
  const ask = '- Ask: Are these tickets right?\n- Options: Yes, build | Not yet, wait | Split the first\n'
  const read = readPage(EMPTY, page('tickets', ask + TICKETS))
  expect(read.question).toBe('Are these tickets right?')
  expect(read.options).toEqual(['Yes, build', 'Split the first'])
  const later = readPage(read, page('tickets', ask + TICKETS.replace('[doing]', '[done]')))
  expect(later.tickets[1]?.state).toBe('done')
  const building = moveTo(read, 'build')
  expect(building.question).toBe('')
  expect(building.turn).toBe('chef')
  expect(readPage(EMPTY, page('spec', '- Ask: Is this right?\n')).options).toEqual(['Yes, go on'])
})

test('the board draws on every surface, and its buttons answer Chef', async ($, on) => {
  mock.clock(on)
  on('agent.list', () => ({ value: [] }))
  on('session.surfaces', () => ({ value: ['desktop'] }))
  const asked: string[] = []
  let text = page('tickets', '- Ask: Are these tickets right?\n- Options: Yes, build\n' + TICKETS)
  on('command.register', () => ({ value: { command: 'chef-board' } }))
  on('ui.open', () => ({ value: { isPlaced: true } }))
  on('session.root', () => ({ value: '/shop' }))
  on('fs.read', () => ({ value: text }))
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('prompt.submit', (_, e) => {
    asked.push(e.text)

    return { text: e.text }
  })

  for (const surface of ['terminal', 'desktop', 'vscode', 'mobile'] as const) {
    // A changed Why makes this a new question each time round.
    text = text.replace(/- Why: .*/, `- Why: on ${surface}`)
    await $.session.start({ cwd: '/shop', surface: 'desktop', isInteractive: true })
    const ui = await $.ui.mount({ ...PANE, surface })
    expect((await ui.find({ type: 'Text', text: /^Search$/ }))?.text).toBe('Search')
    await ui.press({ key: 'ticket-#4' })
    expect((await ui.find({ type: 'Text', text: /after Search API/ }))?.text).toBe(
      'Filters (by genre): after Search API, Results page',
    )
    await ui.press({ key: 'not-yet' })
    await ui.press({ key: 'cancel' })
    await ui.press({ key: 'answer-Yes, build' })
    expect(await ui.find({ type: 'Text', text: /Are these tickets right/ })).toBe(undefined)
    await ui.unmount()
  }
  expect(asked).toEqual(Array(4).fill('Chef: Yes, build'))
})

test('a refusal says why', async ($, on) => {
  mock.clock(on)
  on('agent.list', () => ({ value: [] }))
  on('session.surfaces', () => ({ value: ['desktop'] }))
  const asked: string[] = []
  on('command.register', () => ({ value: { command: 'chef-board' } }))
  on('session.root', () => ({ value: '/shop' }))
  on('fs.read', () => ({ value: page('spec', '- Ask: Is this what you want?\n') }))
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('prompt.submit', (_, e) => {
    asked.push(e.text)

    return { text: e.text }
  })
  await $.session.start({ cwd: '/shop', surface: 'desktop', isInteractive: true })
  const ui = await $.ui.mount({ ...PANE, surface: 'desktop' })
  await ui.press({ key: 'not-yet' })
  await ui.press({ key: 'answer-Not yet, something is missing' })
  expect(asked).toEqual(['Chef: Not yet, something is missing'])
  await ui.unmount()
})

test('the row above the prompt says the step, who works and what comes next, and opens the board', async ($, on) => {
  const clock = mock.clock(on)
  let opened = 0
  let text = page('build', '- Ask: Go on?\n')
  let agents: AgentInfo[] = []
  on('command.register', () => ({ value: { command: 'chef-board' } }))
  on('ui.open', () => {
    opened += 1

    return { value: { isPlaced: true } }
  })
  on('session.root', () => ({ value: '/shop' }))
  on('fs.read', () => ({ value: text }))
  on('agent.list', () => ({ value: agents }))
  on('session.surfaces', () => ({ value: ['desktop'] }))
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  const band = {
    plugin: 'chef',
    component: 'AbovePrompt',
    surface: 'desktop',
    props: { hasSurvey: false, isCollapsed: false, isWorking: true, bodyColumns: 80, maxRows: 10, scroll: { offset: 0, bodyRows: 10 }, view: {} },
  } as const
  await $.session.start({ cwd: '/shop', surface: null, isInteractive: false })
  const asks = await $.ui.mount(band)
  expect((await asks.find({ type: 'Text', text: /Your turn/ }))?.text).toBe('Your turn')
  await asks.unmount()

  text = page('build').replace('owner', 'chef')
  agents = [agent('1'), agent('2')]
  await $.session.start({ cwd: '/shop', surface: null, isInteractive: false })
  await clock.advance(2000)
  const row = await $.ui.mount(band)
  expect((await row.find({ type: 'Text', text: /agents/ }))?.text).toBe('2 agents')
  expect((await row.find({ type: 'Text', text: /^Next/ }))?.text).toBe('Next /code-review')
  expect(opened).toBe(0)
  await row.press({ key: 'board' })
  expect(opened).toBe(1)
  await row.unmount()

  const board = await $.ui.mount({ ...PANE, surface: 'desktop' })
  await board.press({ key: 'agent-1' })
  expect((await board.find({ type: 'Text', text: /during/ }))?.text).toBe('general-purpose, during /implement-spec')
  await board.unmount()
})

test('calling Chef by its command turns the board on, and the next skill moves it', async ($, on) => {
  on('skill.prompt', (_, e) => ({ text: e.text }))
  const band = {
    plugin: 'chef',
    component: 'AbovePrompt',
    surface: 'desktop',
    props: { hasSurvey: false, isCollapsed: false, isWorking: true, bodyColumns: 80, maxRows: 10, scroll: { offset: 0, bodyRows: 10 }, view: {} },
  } as const
  await $.skill.prompt({ skill: 'chef:lets-cook', text: '', frontmatter: {} })
  await $.skill.prompt({ skill: 'mattpocock-skills:to-spec', text: '', frontmatter: {} })
  const row = await $.ui.mount(band)
  expect((await row.find({ type: 'Text', text: /^Next/ }))?.text).toBe('Next /to-tickets')
  await row.unmount()
})
