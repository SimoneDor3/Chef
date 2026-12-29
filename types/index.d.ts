export type Step = 'interview' | 'spec' | 'tickets' | 'build' | 'review' | 'ship'

export type Flow = {
  /** Chef is at work in this session, or the repository has its page. */
  isOn: boolean
  feature: string
  isSmall: boolean
  step: Step | null
  /** The step before this one, so the board can draw the move. */
  from: Step | null
  /** How many times the work went back. */
  returns: number
  turn: 'chef' | 'owner'
  why: string
  /** The page's Now section as last read, to act only on a real change. */
  page: string
}

declare module 'claude-code' {
  interface PluginState {
    chef: { flow: Shaped<Flow> }
  }
}
