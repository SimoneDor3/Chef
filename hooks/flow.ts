import type { Flow, Step } from '../types'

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
  step: null,
  from: null,
  returns: 0,
  turn: 'chef',
  why: '',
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
  }
}

/** Takes in docs/chef.md. An unchanged Now section changes nothing. */
export const readPage = (flow: Flow, text: string): Flow => {
  const page = /^## Now[ \t]*\r?\n([\s\S]*?)(?=^## |(?![\s\S]))/m.exec(text)?.[1]?.trim() ?? ''
  if (page === '' || page === flow.page) return flow
  const field = (name: string) =>
    new RegExp(`^- ${name}:[ \\t]*(.*?)[ \\t]*$`, 'm').exec(page)?.[1] ?? ''
  const feature = field('Feature').slice(0, 80)
  const step = STEPS.find(one => one.id === field('Step').toLowerCase())?.id
  const isSame = flow.feature === '' || flow.feature === feature
  const moved = step ? moveTo(isSame ? flow : { ...EMPTY }, step) : flow

  return {
    ...moved,
    isOn: true,
    feature,
    isSmall: field('Size').toLowerCase() === 'small',
    turn: field('Turn').toLowerCase() === 'owner' ? 'owner' : 'chef',
    why: field('Why').slice(0, 240),
    page,
  }
}
