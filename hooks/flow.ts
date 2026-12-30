import type { Flow, Step, Ticket, TicketState } from '../types'

export const STEPS: readonly { id: Step; name: string }[] = [
  { id: 'interview', name: 'Interview' },
  { id: 'spec', name: 'Spec' },
  { id: 'tickets', name: 'Tickets' },
  { id: 'build', name: 'Build' },
  { id: 'review', name: 'Review' },
  { id: 'ship', name: 'Ship' },
]

export const EMPTY: Flow = {
  isOn: false,
  feature: '',
  isSmall: false,
  isSized: false,
  step: null,
  from: null,
  returns: 0,
  turn: 'chef',
  why: '',
  after: '',
  question: '',
  options: [],
  tickets: [],
  page: '',
}

const STEP_OF_SKILL = new Map<string, Step>([
  ['grill-with-docs', 'interview'],
  ['grill-me', 'interview'],
  ['wayfinder', 'interview'],
  ['to-spec', 'spec'],
  ['to-tickets', 'tickets'],
  ['implement', 'build'],
  ['implement-spec', 'build'],
  ['diagnosing-bugs', 'build'],
  ['code-review', 'review'],
  ['pr', 'ship'],
])

const COMMANDS: Record<Step, string> = {
  interview: 'grill-with-docs',
  spec: 'to-spec',
  tickets: 'to-tickets',
  build: 'implement-spec',
  review: 'code-review',
  ship: 'pr',
}

/** The skill that runs a step. */
export const commandOf = (flow: Flow, step: Step): string =>
  step === 'build' && flow.isSmall ? 'implement' : COMMANDS[step]

/** What comes after the current step, and why. */
export const nextOf = (flow: Flow): { what: string; why: string } => {
  const run = (step: Step, why: string) => ({ what: `/${commandOf(flow, step)}`, why })
  switch (flow.step) {
    case 'spec':
      return run('tickets', 'Splits the spec into tickets')
    case 'tickets':
      return run('build', 'Starts an agent for each ticket that is ready')
    case 'build':
      return run('review', flow.isSmall ? 'Runs at the end of the build' : 'Starts when every ticket is done')
    case 'review':
      return run('ship', 'Goes back to Build if something is wrong')
    case 'ship':
      return { what: 'Merge and deploy', why: 'As set in docs/delivery.md' }
    default:
      // Until the page says the size, nobody knows which way it goes.
      if (!flow.isSized) return run('spec', 'Or /implement, if the work is small')

      return flow.isSmall ? run('build', 'Small: no spec or tickets') : run('spec', 'Large: the spec comes first')
  }
}

/** The step a skill belongs to; `plugin:skill` and `skill` are the same. */
export const stepOfSkill = (skill: string): Step | undefined =>
  STEP_OF_SKILL.get(skill.split(':').pop() ?? '')

/** The skill whose file this is, when Chef reads one of Matt's to follow it. */
export const skillOfFile = (path: string): string | undefined =>
  /mattpocock-skills.*\/([^/]+)\/SKILL\.md$/.exec(path.replaceAll('\\', '/'))?.[1]

export const indexOf = (step: Step | null): number =>
  STEPS.findIndex(one => one.id === step)

export const isSkipped = (flow: Flow, step: Step): boolean =>
  flow.isSmall && (step === 'spec' || step === 'tickets')

export const moveTo = (flow: Flow, step: Step): Flow => {
  if (step === flow.step) return flow
  // An interview after shipping is the next feature, not a step back.
  if (flow.step === 'ship' && step === 'interview') {
    return { ...EMPTY, isOn: flow.isOn, page: flow.page, step }
  }
  const isBack = indexOf(step) < indexOf(flow.step)

  return {
    ...flow,
    step,
    from: flow.step,
    returns: flow.returns + (isBack ? 1 : 0),
    // Going to the spec or the tickets means the feature is not small.
    isSmall: flow.isSmall && step !== 'spec' && step !== 'tickets',
    isSized: flow.isSized || step === 'spec' || step === 'tickets',
    // What was asked at the last step is settled; the page brings the next question.
    turn: 'chef',
    why: '',
    question: '',
    options: [],
  }
}

const section = (text: string, name: string): string =>
  new RegExp(`^## ${name}[ \\t]*\\r?\\n([\\s\\S]*?)(?=^## |(?![\\s\\S]))`, 'm').exec(text)?.[1]?.trim() ?? ''

/** One ticket a line: `- 3 [doing] Filters (after 1, 2)`. Other lines are left out. */
export const readTickets = (text: string): Ticket[] =>
  section(text, 'Tickets')
    .split(/\r?\n/)
    .flatMap(line => {
      const found = /^- (\S+) \[(new|todo|doing|done)\] (.+?)(?: \(after ([^()]*)\))?[ \t]*$/.exec(line)
      if (!found) return []
      const [, id = '', state, title = '', after = ''] = found

      return [
        {
          id,
          title: title.slice(0, 200),
          state: state as TicketState,
          after: after.split(',').map(one => one.trim()).filter(one => one !== ''),
        },
      ]
    })
    .slice(0, 60)

/** Tickets that can run together, wave by wave: each one comes after all of its blockers. */
export const wavesOf = (tickets: readonly Ticket[]): Ticket[][] => {
  const waves: Ticket[][] = []
  let left = [...tickets]
  while (left.length > 0) {
    const ready = left.filter(one => !left.some(other => other !== one && one.after.includes(other.id)))
    // Tickets that wait for each other would never be ready: show them together.
    const wave = ready.length > 0 ? ready : left
    waves.push(wave)
    left = left.filter(one => !wave.includes(one))
  }

  return waves
}

/** The first so many tickets, still in their waves. */
export const firstOf = (waves: readonly Ticket[][], most: number): Ticket[][] => {
  let left = most

  return waves.flatMap(wave => {
    const some = wave.slice(0, left)
    left -= some.length

    return some.length > 0 ? [some] : []
  })
}

/** Takes in docs/chef.md. An unchanged Now section moves nothing. */
export const readPage = (before: Flow, text: string): Flow => {
  const flow = { ...before, tickets: readTickets(text) }
  const page = section(text, 'Now')
  if (page === '' || page === flow.page) return flow
  const field = (name: string) =>
    new RegExp(`^- ${name}:[ \\t]*(.*?)[ \\t]*$`, 'm').exec(page)?.[1] ?? ''
  const feature = field('Feature').slice(0, 80)
  const step = STEPS.find(one => one.id === field('Step').toLowerCase())?.id
  const isSame = flow.feature === '' || flow.feature === feature
  const moved = step ? moveTo(isSame ? flow : { ...EMPTY, tickets: flow.tickets }, step) : flow

  const size = field('Size').toLowerCase()
  const question = field('Ask').slice(0, 160)
  const options = field('Options')
    .split('|')
    .map(one => one.trim().slice(0, 60))
    // The board has its own "Not yet".
    .filter((one, i, all) => one !== '' && !/^not yet/i.test(one) && all.indexOf(one) === i)
    .slice(0, 4)

  return {
    ...moved,
    isOn: true,
    feature,
    isSmall: size === 'small',
    isSized: size === 'small' || size === 'big' || moved.isSized,
    turn: field('Turn').toLowerCase() === 'owner' ? 'owner' : 'chef',
    why: field('Why').slice(0, 240),
    after: field('After').slice(0, 160),
    question,
    options: question !== '' && options.length === 0 ? ['Yes, go on'] : options,
    page,
  }
}
