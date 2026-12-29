import type { Flow } from '../types'
import { STEPS, indexOf, isSkipped } from './flow'

const X = (index: number) => 30 + index * 60
const Y = 48

/**
 * The line, as SVG: a marker slides on to the next step, or hops back over the
 * ones it returns past. Every value drawn is Chef's own; no text from the page.
 */
export const drawLine = (flow: Flow): string => {
  const now = Math.max(0, indexOf(flow.step))
  const from = flow.from === null ? now : indexOf(flow.from)
  const hop = now < from ? -30 : 0
  const accent = flow.turn === 'owner' ? '#c98a00' : '#e0532f'
  const stops = STEPS.map(({ id, name }, i) => {
    const skipped = isSkipped(flow, id)
    const fill = i < now && !skipped ? '#7f8a84' : 'none'

    return (
      `<circle cx="${X(i)}" cy="${Y}" r="6" fill="${fill}" stroke="#7f8a84" stroke-width="2"${skipped ? ' stroke-dasharray="2 3"' : ''}/>` +
      `<text x="${X(i)}" y="78" text-anchor="middle" font-size="12" font-weight="${i === now ? 700 : 400}" fill="${i === now ? accent : '#7f8a84'}">${name}</text>`
    )
  }).join('')
  const arc =
    now < from
      ? `<path d="M${X(from)} ${Y} Q${(X(from) + X(now)) / 2} ${Y - 60} ${X(now)} ${Y}" fill="none" stroke="${accent}" stroke-width="2" stroke-dasharray="3 4"/>`
      : ''

  return (
    `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 90" font-family="system-ui,sans-serif"><style>` +
    `@keyframes go{from{transform:translate(${X(from) - X(now)}px,0)}50%{transform:translate(${(X(from) - X(now)) / 2}px,${hop}px)}to{transform:none}}` +
    `@keyframes on{50%{r:14px;opacity:.15}}` +
    `.m{animation:go .9s ease-in-out}.p{animation:on 2.4s ease-in-out infinite}` +
    `@media(prefers-reduced-motion:reduce){.m,.p{animation:none}}</style>` +
    `<path d="M${X(0)} ${Y}H${X(STEPS.length - 1)}" stroke="#7f8a84" stroke-width="2" opacity=".5"/>` +
    `${arc}${stops}<g class="m"><circle class="p" cx="${X(now)}" cy="${Y}" r="11" fill="${accent}" opacity=".3"/>` +
    `<circle cx="${X(now)}" cy="${Y}" r="8" fill="${accent}"/></g></svg>`
  )
}
