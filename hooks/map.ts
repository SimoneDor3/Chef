import type { Flow, Step } from '../types'
import { STEPS, commandOf, indexOf, isSkipped } from './flow'

const AT: Record<Step, readonly [number, number]> = {
  interview: [62, 118],
  spec: [226, 34],
  tickets: [338, 34],
  build: [442, 118],
  review: [548, 118],
  ship: [640, 118],
}

/** The lines between the steps. They stop short of each one, so nothing has to be painted over them. */
const LINES: readonly { d: string; from: Step; size?: 'large' | 'small' }[] = [
  { d: 'M80 118H112C150 118 150 34 190 34H208', from: 'interview', size: 'large' },
  { d: 'M244 34H320', from: 'spec', size: 'large' },
  { d: 'M356 34H366C404 34 396 104 426 109', from: 'tickets', size: 'large' },
  { d: 'M80 118H424', from: 'interview', size: 'small' },
  { d: 'M460 118H530', from: 'build' },
  { d: 'M566 118H622', from: 'review' },
]

// The most the map grows to, in pixels. A narrower panel shrinks it to fit.
const WIDE = 1035

// Middle tones: the drawing cannot tell a light panel from a dark one, and these read on both.
const GREY = '#80858d'
const WORKING = '#4f7cf0'
const OWNER = '#bd7d12'

const STYLE =
  `.n{font:500 13px system-ui,sans-serif}.c{font:11.5px ui-monospace,Consolas,monospace}` +
  `@keyframes turn{to{transform:rotate(360deg)}}@keyframes beat{50%{opacity:.4}}` +
  `@keyframes draw{from{stroke-dashoffset:1}}@keyframes run{to{stroke-dashoffset:-9}}` +
  `.turn{animation:turn 5s linear infinite}.beat{animation:beat 1.8s ease-in-out infinite}` +
  `.draw{stroke-dasharray:1;animation:draw .7s ease-out}.run{stroke-dasharray:4 5;animation:run 1.1s linear infinite}` +
  `@media(prefers-reduced-motion:reduce){*{animation:none!important}}`

/**
 * Matt's flow as a map, with the way large and small work take. Every word on it
 * is Chef's own; no text from the page.
 */
export const drawMap = (flow: Flow, agents: number): string => {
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
      `<text class="n" x="${x}" y="${y + 35}" fill="${isNow ? accent : GREY}"${isNow || isDone ? ' style="font-weight:600"' : ''}>${name}</text>` +
      `<text class="c" x="${x}" y="${y + 51}" fill="${GREY}">/${commandOf(flow, id)}</text></g>`
    )
  }).join('')

  const back =
    flow.step === 'build' && flow.from === 'review'
      ? `<path d="M548 100C548 68 442 68 442 98" fill="none" stroke="${accent}" stroke-width="1.5" class="run"/>` +
        `<text class="n" x="495" y="64" fill="${accent}">Round ${flow.returns + 1}</text>`
      : ''
  const way = (name: string, y: number, isOn: boolean) =>
    `<text class="n" x="282" y="${y}" fill="${GREY}"${isOn ? '' : ' opacity=".6"'}>${name}</text>`

  return (
    `<svg xmlns="http://www.w3.org/2000/svg" width="${WIDE}" height="${Math.round((WIDE * 178) / 690)}" viewBox="0 0 690 178" text-anchor="middle"><style>${STYLE}</style>` +
    `${lines}${back}${way('Large', 20, isOpen || !flow.isSmall)}${way('Small', 140, isOpen || flow.isSmall)}${steps}</svg>`
  )
}
