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
  /** The details show, not only the row. */
  isOpen: boolean
  /** The owner pressed "Not yet" and is picking the reason. */
  isRefusing: boolean
  /** Every ticket shows, however many lines they take. */
  isAll: boolean
  /** The agent whose task and report show. */
  agent: string
}

/** An agent the board saw at work during the current step. */
export type Worker = {
  id: string
  task: string
  /** Its latest progress, in its own words. */
  doing: string
  type: string
  /** The agent that started it; empty when this session did. */
  parent: string
  model: string
  seconds: number
  tokens: number
  state: 'working' | 'done' | 'stopped'
  report: string
}

export type Flow = {
  /** Chef is at work in this session, or the repository has its page. */
  isOn: boolean
  feature: string
  isSmall: boolean
  /** The size is known; until then either way is open. */
  isSized: boolean
  step: Step | null
  /** The step before this one, so the board can draw the move. */
  from: Step | null
  /** How many times the work went back. */
  returns: number
  turn: 'chef' | 'owner'
  why: string
  /** The next move for the product, once this feature is out. */
  after: string
  /** The decision that waits for the owner, and the answers to it. */
  question: string
  options: string[]
  tickets: Ticket[]
  /** The page's Now section as last read, to act only on a real change. */
  page: string
}

declare module 'claude-code' {
  interface PluginState {
    chef: { flow: Shaped<Flow>; view: Shaped<View>; crew: Shaped<Worker[]>; busy: Shaped<boolean> }
  }
}
