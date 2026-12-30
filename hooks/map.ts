import type { Flow, Step } from '../types'
import { STEPS, indexOf, isSkipped } from './flow'

// Two lanes, each name beside its step: the app gives all the rows above the prompt some sixteen lines together.
const AT: Record<Step, readonly [number, number]> = {
  interview: [18, 60],
  spec: [204, 18],
  tickets: [296, 18],
  build: [412, 60],
  review: [494, 60],
  ship: [588, 60],
}

/** The lines between the steps. They stop short of each step and name, so nothing has to be painted over them. */
const LINES: readonly { d: string; from: Step; size?: 'large' | 'small' }[] = [
  { d: 'M100 60C126 60 112 18 138 18', from: 'interview', size: 'large' },
  { d: 'M180 18H188', from: 'interview', size: 'large' },
  { d: 'M254 18H280', from: 'spec', size: 'large' },
  { d: 'M364 18C394 18 368 56 394 58', from: 'tickets', size: 'large' },
  { d: 'M100 60H222', from: 'interview', size: 'small' },
  { d: 'M266 60H394', from: 'interview', size: 'small' },
  { d: 'M464 60H476', from: 'build' },
  { d: 'M556 60H570', from: 'review' },
]

const BOX = [640, 80] as const
/** The most the map grows to, in pixels: taller, and the rows above the prompt would scroll. */
const MOST = 640
/** A little less than a column of the desktop app takes, so that the map never asks for more than there is. */
const COLUMN = 8

/**
 * How large the map is in a row of so many columns. The desktop app gives a moving
 * drawing 150 pixels of height unless it is told, and fits the drawing to that.
 */
export const sizeOf = (columns: number): { width: number; height: number } => {
  const width = Math.min(MOST, columns * COLUMN)

  return { width, height: Math.round((width * BOX[1]) / BOX[0]) }
}

// Middle tones: the drawing cannot tell a light panel from a dark one, and these read on both.
const GREY = '#80858d'
const WORKING = '#4f7cf0'
const OWNER = '#bd7d12'

const STYLE =
  `.n{font:500 13px system-ui,sans-serif}` +
  `@keyframes turn{to{transform:rotate(360deg)}}@keyframes beat{50%{opacity:.4}}` +
  `@keyframes draw{from{stroke-dashoffset:1}}@keyframes run{to{stroke-dashoffset:-9}}` +
  `.turn{animation:turn 5s linear infinite}.beat{animation:beat 1.8s ease-in-out infinite}` +
  `.draw{stroke-dasharray:1;animation:draw .7s ease-out}.run{stroke-dasharray:4 5;animation:run 1.1s linear infinite}` +
  `@media(prefers-reduced-motion:reduce){*{animation:none!important}}`

/**
 * Matt's flow as a map, with the way large and small work take. Every word on it
 * is Chef's own; no text from the page.
 */
export const drawMap = (flow: Flow, agents: number, columns: number): string => {
  const now = Math.max(0, indexOf(flow.step))
  const isOwner = flow.turn === 'owner'
  const accent = isOwner ? OWNER : WORKING
  const size = flow.isSmall ? 'small' : 'large'
  // Until the size is known, the interview can lead either way.
  const isOpen = now === 0 && !flow.isSized

  const lines = LINES.map(({ d, from, size: way }) => {
    const i = indexOf(from)
    const isOff = way !== undefined && way !== size && !isOpen
    const line = (look: string) => `<path d="${d}" fill="none" stroke-width="1.5" ${look}/>`
    if (isOff) return line(`stroke="${GREY}" opacity=".25"`)
    if (i === now) return line(`stroke="${accent}" class="run"`)
    if (i > now) return line(`stroke="${GREY}" opacity=".45"`)

    return line(`stroke="${GREY}"${from === flow.from ? ' pathLength="1" class="draw"' : ''}`)
  }).join('')

  const steps = STEPS.map(({ id, name }, i) => {
    const [x, y] = AT[id]
    const isNow = i === now
    const isDone = i < now && !isSkipped(flow, id)
    const dots = Array.from(
      { length: Math.min(6, Math.max(1, agents)) },
      (_, n, all = Math.min(6, Math.max(1, agents))) =>
        `<circle cx="${x}" cy="${y - 14}" r="3.2" fill="${accent}" transform="rotate(${Math.round((n * 360) / all)} ${x} ${y})"/>`,
    ).join('')
    const mark = isNow
      ? `<circle cx="${x}" cy="${y}" r="14" fill="none" stroke="${accent}" stroke-width="1.5" opacity=".4"/>` +
        `<circle cx="${x}" cy="${y}" r="5.5" fill="${accent}"${isOwner ? '' : ' class="beat"'}/>` +
        (isOwner ? '' : `<g class="turn" style="transform-origin:${x}px ${y}px">${dots}</g>`)
      : isDone
        ? `<circle cx="${x}" cy="${y}" r="9" fill="${GREY}"/><path d="M${x - 4} ${y}l2.8 3l5 -6" fill="none" stroke="#fff" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>`
        : `<circle cx="${x}" cy="${y}" r="8.5" fill="none" stroke="${GREY}" stroke-width="1.5" opacity=".7"/>`

    return (
      `<g${isSkipped(flow, id) ? ' opacity=".4"' : ''}>${mark}` +
      `<text class="n" x="${x + 18}" y="${y + 4.5}" fill="${isNow ? accent : GREY}"${isNow || isDone ? ' style="font-weight:600"' : ''}>${name}</text></g>`
    )
  }).join('')

  const back =
    flow.step === 'build' && flow.from === 'review'
      ? `<path d="M494 42C494 27 412 27 412 42" fill="none" stroke="${accent}" stroke-width="1.5" class="run"/>` +
        `<text class="n" x="430" y="24" fill="${accent}">Round ${flow.returns + 1}</text>`
      : ''
  const way = (name: string, x: number, y: number, isOn: boolean) =>
    `<text class="n" x="${x}" y="${y}" fill="${GREY}"${isOn ? '' : ' opacity=".6"'}>${name}</text>`

  const { width, height } = sizeOf(columns)

  return (
    `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" viewBox="0 0 ${BOX.join(' ')}"><style>${STYLE}</style>` +
    `${lines}${back}${way('Large', 142, 22.5, isOpen || !flow.isSmall)}${way('Small', 226, 64.5, isOpen || flow.isSmall)}${steps}</svg>`
  )
}
