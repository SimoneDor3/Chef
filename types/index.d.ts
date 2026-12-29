export type Step = 'interview' | 'spec' | 'tickets' | 'build' | 'review' | 'ship'

export type TicketState = 'new' | 'todo' | 'doing' | 'done'

export type Ticket = {
  id: string
  title: string
  state: TicketState
  /** The ids of the tickets that must be done first. */
  after: string[]
}

/** What the owner opened on the board; nothing Chef needs to know. */
export type View = {
  /** The owner pressed "Not yet" and is picking the reason. */
  isRefusing: boolean
  /** The ticket whose blockers show. */
  ticket: string
}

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
  /** The decision that waits for the owner, and the answers to it. */
  question: string
  options: string[]
  tickets: Ticket[]
  /** The page's Now section as last read, to act only on a real change. */
  page: string
}

declare module 'claude-code' {
  interface PluginState {
    chef: { flow: Shaped<Flow>; view: Shaped<View> }
  }
}
