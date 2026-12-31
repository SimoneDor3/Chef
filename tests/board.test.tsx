import type { AgentInfo } from 'claude-code'
import { expect, mock, test } from 'claude-code/testing'

import { crewOf, modelName, withReport } from '../hooks/crew'
import { EMPTY, moveTo, nextOf, readPage, readTickets, skillOfFile, stepOfSkill, wavesOf } from '../hooks/flow'
import { drawMap } from '../hooks/map'

const BAND = {
  plugin: 'chef',
  component: 'AbovePrompt',
  props: { hasSurvey: false, isCollapsed: false, isWorking: true, bodyColumns: 80, maxRows: 40, scroll: { offset: 0, bodyRows: 40 }, view: {} },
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

test('a new feature on the page takes the board from Ship back to the start', () => {
  const shipped = readPage(EMPTY, page('ship', '- Ask: Build Filters next?\n') + TICKETS)
  const next = readPage(shipped, page('interview').replace('Search', 'Filters').replace('Turn: owner', 'Turn: chef'))
  expect([next.feature, next.step, next.turn, next.question, next.returns]).toEqual(['Filters', 'interview', 'chef', '', 0])
  expect(next.tickets).toEqual([])
})

test('no words from the page reach the drawing', () => {
  const read = readPage(EMPTY, page('build').replace('Search', '<script>x</script>'))
  expect(drawMap(read, 2, 80).includes('script')).toBe(false)
})

test('the size decides what comes next, and the map shows only the way taken', () => {
  const big = readPage(EMPTY, page('interview'))
  expect(nextOf(big).what).toBe('/to-spec')
  expect(nextOf(EMPTY).why).toBe('Or /implement, if the work is small')
  const small = readPage(EMPTY, page('interview').replace('big', 'small'))
  expect(nextOf(small).what).toBe('/implement')
  expect(drawMap(small, 0, 80) === drawMap(big, 0, 80)).toBe(false)
  const review = moveTo(moveTo(big, 'build'), 'review')
  expect(drawMap(review, 2, 80).includes('Round')).toBe(false)
  expect(drawMap(moveTo(review, 'build'), 1, 80).includes('Round 2')).toBe(true)
  // The next feature has no size until the page gives one.
  const fresh = moveTo({ ...big, step: 'ship' }, 'interview')
  expect(nextOf(fresh).why).toBe('Or /implement, if the work is small')
  // Each way out of the interview is two lines, one on either side of its name.
  expect(drawMap(fresh, 0, 80).split('class="run"').length - 1).toBe(4)
  expect(drawMap(big, 0, 80).split('class="run"').length - 1).toBe(2)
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
  on('store.get', () => ({ value: true }))
  on('store.set', () => ({ value: undefined }))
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
    const ui = await $.ui.mount({ ...BAND, surface })
    expect((await ui.find({ type: 'Text', text: /^Are these tickets right/ }))?.text).toBe('Are these tickets right?')
    // A Button's label never breaks in the app, so a title has to be a Text.
    expect((await ui.find({ type: 'Text', text: /^Filters/ }))?.text).toBe('Filters (by genre)')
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
  on('store.get', () => ({ value: true }))
  on('store.set', () => ({ value: undefined }))
  on('session.root', () => ({ value: '/shop' }))
  on('fs.read', () => ({ value: page('spec', '- Ask: Is this what you want?\n') }))
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('prompt.submit', (_, e) => {
    asked.push(e.text)

    return { text: e.text }
  })
  await $.session.start({ cwd: '/shop', surface: 'desktop', isInteractive: true })
  const ui = await $.ui.mount({ ...BAND, surface: 'desktop' })
  await ui.press({ key: 'not-yet' })
  await ui.press({ key: 'answer-Not yet, something is missing' })
  expect(asked).toEqual(['Chef: Not yet, something is missing'])
  await ui.unmount()
})

test('the row above the prompt says the step, who works and what comes next, and Details opens the rest', async ($, on) => {
  const clock = mock.clock(on)
  let text = page('build', '- Ask: Go on?\n')
  let agents: AgentInfo[] = []
  on('command.register', () => ({ value: { command: 'chef-board' } }))
  on('store.get', () => ({ value: true }))
  on('store.set', () => ({ value: undefined }))
  on('session.root', () => ({ value: '/shop' }))
  on('fs.read', () => ({ value: text }))
  on('agent.list', () => ({ value: agents }))
  on('session.surfaces', () => ({ value: ['desktop'] }))
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  const band = { ...BAND, surface: 'desktop' } as const
  await $.session.start({ cwd: '/shop', surface: null, isInteractive: false })
  const asks = await $.ui.mount(band)
  expect((await asks.find({ type: 'Text', text: /Your turn/ }))?.text).toBe('Your turn')
  // Closed, it still asks: nobody has to open anything to answer.
  await asks.press({ key: 'details' })
  expect((await asks.find({ type: 'Text', text: /^Go on/ }))?.text).toBe('Go on?')
  await asks.press({ key: 'details' })
  await asks.unmount()

  text = page('build').replace('owner', 'chef')
  agents = [agent('1'), agent('2')]
  await $.session.start({ cwd: '/shop', surface: null, isInteractive: false })
  await clock.advance(2000)
  const row = await $.ui.mount(band)
  expect((await row.find({ type: 'Text', text: /agents/ }))?.text).toBe('2 agents')
  expect((await row.find({ type: 'Svg' })) === undefined).toBe(false)
  await row.press({ key: 'details' })
  expect((await row.find({ type: 'Text', text: /^Next \// }))?.text).toBe('Next /code-review')
  expect(await row.find({ type: 'Svg' })).toBe(undefined)
  await row.press({ key: 'details' })
  await row.unmount()

  const board = await $.ui.mount({ ...BAND, surface: 'desktop' })
  await board.press({ key: 'agent-1' })
  expect((await board.find({ type: 'Text', text: /during/ }))?.text).toBe('general-purpose, during /implement-spec')
  await board.unmount()
})

test('the board follows the page in the middle of a turn, however it was written', async ($, on) => {
  const clock = mock.clock(on)
  let text = page('interview').replace('owner', 'chef')
  on('command.register', () => ({ value: { command: 'chef-board' } }))
  on('store.get', () => ({ value: true }))
  on('store.set', () => ({ value: undefined }))
  on('session.root', () => ({ value: '/shop' }))
  on('fs.read', () => ({ value: text }))
  on('agent.list', () => ({ value: [] }))
  on('session.surfaces', () => ({ value: ['desktop'] }))
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('turn.start', (_, e) => ({ turnId: e.turnId }))
  const now = async () => {
    const ui = await $.ui.mount({ ...BAND, surface: 'desktop' })
    const found = await ui.find({ type: 'Text', text: /^Now \// })
    await ui.unmount()

    return found?.text
  }
  await $.session.start({ cwd: '/shop', surface: 'desktop', isInteractive: true })
  await $.turn.start({ text: 'go on', turnId: 'a' })
  expect(await now()).toBe('Now /grill-with-docs')
  // A shell command wrote it: no Edit, no Write, and the turn goes on.
  text = page('build').replace('owner', 'chef')
  await clock.advance(2000)
  expect(await now()).toBe('Now /implement-spec')
})

test('calling Chef by its command turns the board on, and the next skill moves it', async ($, on) => {
  on('skill.prompt', (_, e) => ({ text: e.text }))
  const band = { ...BAND, surface: 'desktop' } as const
  await $.skill.prompt({ skill: 'chef:lets-cook', text: '', frontmatter: {} })
  await $.skill.prompt({ skill: 'mattpocock-skills:to-spec', text: '', frontmatter: {} })
  const row = await $.ui.mount(band)
  expect((await row.find({ type: 'Text', text: /^Next \// }))?.text).toBe('Next /to-tickets')
  await row.unmount()
})

test('the map fills the widget, and its smallest words stay readable', async ($, on) => {
  mock.clock(on)
  on('agent.list', () => ({ value: [] }))
  on('session.surfaces', () => ({ value: ['desktop'] }))
  on('command.register', () => ({ value: { command: 'chef-board' } }))
  on('store.get', () => ({ value: true }))
  on('store.set', () => ({ value: undefined }))
  on('session.root', () => ({ value: '/shop' }))
  on('fs.read', () => ({ value: page('build') }))
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  await $.session.start({ cwd: '/shop', surface: 'desktop', isInteractive: true })

  for (const columns of [70, 80, 95, 200]) {
    const ui = await $.ui.mount({ ...BAND, props: { ...BAND.props, bodyColumns: columns }, surface: 'desktop' })
    const { source, height } = (await ui.find({ type: 'Svg' }))?.props as { source: string; height?: number }
    await ui.unmount()
    // Without a height the app shrinks the map to 150 pixels, however wide the widget is.
    if (height === undefined) throw new Error('the map has no height')
    const [, across, down] = /viewBox="0 0 (\d+) (\d+)"/.exec(source) ?? []
    const words = [...source.matchAll(/([\d.]+)px system/g)].map(one => Number(one[1]))
    expect(words.length).toBe(1)
    const scale = height / Number(down)
    expect(height <= 80).toBe(true)
    expect(Math.min(...words) * scale >= 11).toBe(true)
    // Eight pixels a column: across, the map takes the whole widget, and never more than there is.
    expect(Number(across) * scale <= columns * 8 + 3).toBe(true)
    if (columns <= 80) expect(Number(across) * scale > columns * 8 - 3).toBe(true)
  }
})

test('an old question hides while Chef works, and comes back if nothing answered it', async ($, on) => {
  mock.clock(on)
  let text = page('review', '- Ask: Start the next slice?\n- Options: Yes, build\n')
  on('agent.list', () => ({ value: [] }))
  on('session.surfaces', () => ({ value: ['desktop'] }))
  on('command.register', () => ({ value: { command: 'chef-board' } }))
  on('store.get', () => ({ value: true }))
  on('store.set', () => ({ value: undefined }))
  on('session.root', () => ({ value: '/shop' }))
  on('fs.read', () => ({ value: text }))
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('turn.start', (_, e) => ({ turnId: e.turnId }))
  on('turn.complete', (_, e) => ({ text: e.answer }))
  const question = async () => {
    const ui = await $.ui.mount({ ...BAND, surface: 'desktop' })
    const found = await ui.find({ type: 'Text', text: /Start the next slice/ })
    await ui.unmount()

    return found !== undefined
  }
  const end = { answer: '', durationMs: 1, isAborted: false, reason: 'answer' } as const
  await $.session.start({ cwd: '/shop', surface: 'desktop', isInteractive: true })
  expect(await question()).toBe(true)

  await $.turn.start({ text: '/chef:lets-cook continue', turnId: 'a' })
  expect(await question()).toBe(false)
  // An agent that ends does not end the turn.
  await $.turn.complete({ ...end, turnId: 'b', agentId: 'one' })
  expect(await question()).toBe(false)
  await $.turn.complete({ ...end, turnId: 'a', isAborted: true, reason: 'aborted' })
  expect(await question()).toBe(true)

  // Half way through a "Not yet" the owner writes instead: the next question starts clean.
  const ui = await $.ui.mount({ ...BAND, surface: 'desktop' })
  await ui.press({ key: 'not-yet' })
  await ui.unmount()
  expect(await question()).toBe(false)
  await $.turn.start({ text: 'why?', turnId: 'd' })
  await $.turn.complete({ ...end, turnId: 'd' })
  expect(await question()).toBe(true)

  await $.turn.start({ text: 'go on', turnId: 'c' })
  text = page('build').replace('owner', 'chef')
  await $.turn.complete({ ...end, turnId: 'c' })
  expect(await question()).toBe(false)
})

test('long words and long lists stay within the few lines the app gives', async ($, on) => {
  const clock = mock.clock(on)
  const why = 'Tell me who uses it'
  const many = Array.from({ length: 14 }, (_, i) => `- ${i + 1} [new] A ticket with a title far too long for one line ${i + 1}\n`).join('')
  let text = page('interview').replace('agree on the slices', why)
  let agents: AgentInfo[] = []
  on('agent.list', () => ({ value: agents }))
  on('session.surfaces', () => ({ value: ['desktop'] }))
  on('command.register', () => ({ value: { command: 'chef-board' } }))
  // A store that cannot be read must not keep the board from showing.
  on('store.get', () => {
    throw new Error('no store')
  })
  on('store.set', () => ({ value: undefined }))
  on('session.root', () => ({ value: '/shop' }))
  on('fs.read', () => ({ value: text }))
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  const start = () => $.session.start({ cwd: '/shop', surface: 'desktop', isInteractive: true })

  // An answer that needs words has no buttons, but still says what it needs, open or closed.
  await start()
  const ui = await $.ui.mount({ ...BAND, surface: 'desktop' })
  expect((await ui.find({ type: 'Text', text: /^Tell me/ }))?.text).toBe(why)
  await ui.press({ key: 'details' })
  expect((await ui.find({ type: 'Text', text: /^Tell me/ }))?.text).toBe(why)
  await ui.unmount()

  text = page('tickets', `\n## Tickets\n${many}`)
  agents = '12345'.split('').map(id => agent(id))
  await start()
  await clock.advance(2000)
  const full = await $.ui.mount({ ...BAND, surface: 'desktop' })
  await full.press({ key: 'details' })
  const count = async (key: RegExp) => (await full.findAll({ type: 'Button' })).filter(one => key.test(one.key ?? '')).length
  // No title is cut: what does not fit waits behind a button.
  const tickets = async () => (await full.findAll({ type: 'Text', text: /^A ticket/ })).map(one => one.text)
  const titles = await tickets()
  expect(titles.length).toBe(8)
  expect(titles[0]).toBe('A ticket with a title far too long for one line 1')
  await full.press({ key: 'all' })
  expect((await tickets()).length).toBe(14)
  await full.press({ key: 'all' })
  expect((await tickets()).length).toBe(8)
  expect(await count(/^agent-/)).toBe(3)
  expect((await full.findAll({ type: 'Text', text: /^and \d+ more$/ })).map(one => one.text)).toEqual(['and 2 more'])
  await full.redraw({ ...BAND.props, bodyColumns: 50 })
  expect(await full.find({ type: 'Svg' })).toBe(undefined)
  expect((await full.find({ type: 'Text', text: /● Interview/ })) === undefined).toBe(false)
  await full.press({ key: 'agent-2' })
  expect(await count(/^agent-/)).toBe(1)
  await full.unmount()
})

test('there is no row before the work starts, nor under a survey', async ($, on) => {
  on('command.register', () => ({ value: { command: 'chef-board' } }))
  on('ui.render', () => ({ type: 'Text', props: {}, children: ['beneath'] }))
  const ui = await $.ui.mount({ ...BAND, surface: 'desktop' })
  expect(await ui.find({ type: 'Button', key: 'details' })).toBe(undefined)
  await ui.unmount()
  await $.skill.prompt({ skill: 'chef:lets-cook', text: '', frontmatter: {} }).catch(() => undefined)
  await $.skill.prompt({ skill: 'to-spec', text: '', frontmatter: {} }).catch(() => undefined)
  const survey = await $.ui.mount({ ...BAND, props: { ...BAND.props, hasSurvey: true }, surface: 'desktop' })
  expect(await survey.find({ type: 'Button', key: 'details' })).toBe(undefined)
  await survey.unmount()
})
