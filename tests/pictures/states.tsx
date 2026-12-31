// Prints the board in each state, for draw.ts. The pictures job copies this file to
// tests/states.test.tsx, so that a normal test run stays short.
import type { AgentInfo } from 'claude-code'
import { mock, test } from 'claude-code/testing'

const TICKETS = `
## Tickets
- 1 [done] Genre index
- 2 [doing] Search API (after 1)
- 3 [todo] Results page (after 1)
- 4 [new] Filters by genre, year and language (after 2, 3)
`

const page = (step: string, turn: string, more = '') =>
  `## Now\n- Feature: Search\n- Size: big\n- Step: ${step}\n- Turn: ${turn}\n${more}\n${TICKETS}`

const agent = (id: string, description: string): AgentInfo => ({
  id,
  description,
  type: 'general-purpose',
  status: 'running',
  kind: 'local_agent',
  taskStatus: 'running',
  label: 'Writing tests',
  startTime: 0,
  cwd: '/shop',
  model: 'claude-opus-5-6',
  tokenCount: 61_200,
  tokenSamples: [],
  hasRow: true,
})
const AGENTS = [agent('1', 'Build the search API'), agent('2', 'Build the results page')]

type State = { name: string; text: string; agents?: AgentInfo[]; isOpen?: boolean; columns?: number }

const STATES: readonly State[] = [
  { name: 'Interview, waits for words', text: page('interview', 'owner', '- Why: Tell me who uses it') },
  { name: 'Spec, Chef works', text: page('spec', 'chef', '- After: Save a search') },
  { name: 'Tickets, a question', text: page('tickets', 'owner', '- Ask: Are these tickets right?\n- Options: Yes, build | Split the first') },
  { name: 'Build, two agents', text: page('build', 'chef'), agents: AGENTS },
  { name: 'Build, closed', text: page('build', 'chef'), agents: AGENTS, isOpen: false },
  { name: 'Review, narrow window', text: page('review', 'owner', '- Ask: Start the next slice?\n- Options: Yes, build'), columns: 50 },
  { name: 'Ship, a question', text: page('ship', 'owner', '- Ask: Build Filters next?\n- Options: Yes, go on') },
]

for (const { name, text, agents = [], isOpen = true, columns = 80 } of STATES) {
  test(`picture: ${name}`, async ($, on) => {
    const clock = mock.clock(on)
    on('agent.list', () => ({ value: agents }))
    on('session.surfaces', () => ({ value: ['desktop'] }))
    on('command.register', () => ({ value: { command: 'chef-board' } }))
    on('store.get', () => ({ value: isOpen }))
    on('store.set', () => ({ value: undefined }))
    on('session.root', () => ({ value: '/shop' }))
    on('fs.read', () => ({ value: text }))
    on('session.start', (_, e) => ({ cwd: e.cwd }))
    await $.session.start({ cwd: '/shop', surface: 'desktop', isInteractive: true })
    await clock.advance(66_000)
    const ui = await $.ui.mount({
      plugin: 'chef',
      component: 'AbovePrompt',
      surface: 'desktop',
      props: { hasSurvey: false, isCollapsed: false, isWorking: true, bodyColumns: columns, maxRows: 40, scroll: { offset: 0, bodyRows: 40 }, view: {} },
    })
    console.log(`PICTURE ${JSON.stringify({ name, columns, tree: await ui.drawn() })}`)
    await ui.unmount()
  })
}
