import type { AgentInfo } from 'claude-code'

import type { Worker } from '../types'

const isLive = (status: AgentInfo['status']) => status === 'pending' || status === 'running' || status === 'waiting'

/** `claude-opus-5-6` reads "Opus 5.6"; anything else stays as it is. */
export const modelName = (id = ''): string => {
  const found = /^claude-([a-z]+)-(\d+)(?:-(\d{1,2}))?(?:-|\[|$)/.exec(id)
  if (!found) return id.slice(0, 24)
  const [, family = '', major, minor] = found

  return `${family[0]?.toUpperCase()}${family.slice(1)} ${minor ? `${major}.${minor}` : major}`
}

export const clock = (seconds: number): string =>
  `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, '0')}`

export const tokens = (count: number): string => {
  if (count < 1000) return `${count}`

  return count < 999_500 ? `${Math.round(count / 1000)}k` : `${(count / 1_000_000).toFixed(1)}M`
}

export const oneLine = (text: string, most: number) => {
  const line = text.replace(/\s+/g, ' ').trim()

  return line.length > most ? `${line.slice(0, most - 1)}…` : line
}

/**
 * Who is at work, from what the engine lists: agents that ended before the board
 * saw them at work are left out, and one the list no longer holds has ended.
 */
export const crewOf = (before: readonly Worker[], listed: readonly AgentInfo[], now: number): Worker[] => {
  const known = new Map(before.map(one => [one.id, one]))
  const seen = listed.flatMap((one): Worker[] => {
    const old = known.get(one.id)
    const isWorking = isLive(one.status)
    if (!old && !isWorking) return []
    if (old && !isWorking && old.state !== 'working') return [old]

    return [
      {
        id: one.id,
        task: oneLine(one.description, 80),
        doing: oneLine(one.label, 200),
        type: one.type,
        parent: one.parentId ?? '',
        model: modelName(one.model),
        seconds: Math.max(0, Math.round((now - one.startTime) / 1000)),
        tokens: one.tokenCount,
        state: isWorking ? 'working' : one.status === 'failed' || one.status === 'killed' ? 'stopped' : 'done',
        report: old?.report ?? '',
      },
    ]
  })
  const here = new Set(seen.map(one => one.id))
  const gone = before
    .filter(one => !here.has(one.id))
    .map((one): Worker => (one.state === 'working' ? { ...one, state: 'done' } : one))

  return [...gone, ...seen].slice(-12)
}

export const withReport = (crew: readonly Worker[], id: string, text: string): Worker[] =>
  crew.map(one => (one.id === id ? { ...one, report: oneLine(text, 400) } : one))
