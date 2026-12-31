// Draws the map in each state, on a light and a dark panel, to look at in a pull request.
// Run it after every change of the map: npx bun tests/map-states.ts
import { writeFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'

import { EMPTY, moveTo, readPage } from '../hooks/flow'
import { drawMap, sizeOf } from '../hooks/map'
import type { Flow } from '../types'

const at = (step: string, turn = 'chef', size = 'big'): Flow =>
  readPage(EMPTY, `## Now\n- Feature: Search\n- Size: ${size}\n- Step: ${step}\n- Turn: ${turn}\n`)

const STATES: readonly [string, Flow, number][] = [
  ['Interview, size not known', { ...EMPTY, isOn: true, step: 'interview' }, 0],
  ['Interview, your turn', at('interview', 'owner'), 0],
  ['Spec, working', at('spec'), 1],
  ['Tickets, your turn', at('tickets', 'owner'), 0],
  ['Build, 3 agents', at('build'), 3],
  ['Build, small work', at('build', 'chef', 'small'), 1],
  ['Review, 2 agents', at('review'), 2],
  ['Build again after a review', moveTo(moveTo(at('build'), 'review'), 'build'), 1],
  ['Ship, your turn', at('ship', 'owner'), 0],
]

const COLUMNS = 80
const { width, height } = sizeOf(COLUMNS)
const PAD = 16
const ROW = height + 36
const WIDE = width + PAD * 2
const TALL = STATES.length * ROW + PAD

const panel = (x: number, back: string, ink: string) =>
  `<rect x="${x}" width="${WIDE}" height="${TALL}" fill="${back}"/>\n` +
  STATES.map(([name, flow, agents], i) => {
    const y = PAD + i * ROW
    const map = drawMap(flow, agents, COLUMNS).replace('<svg ', `<svg x="${x + PAD}" y="${y + 20}" `)

    return `<text x="${x + PAD}" y="${y + 12}" font-family="system-ui,sans-serif" font-size="13" fill="${ink}">${name}</text>\n${map}\n`
  }).join('')

writeFileSync(
  fileURLToPath(new URL('../assets/map-states.svg', import.meta.url)),
  `<svg xmlns="http://www.w3.org/2000/svg" width="${WIDE * 2}" height="${TALL}" viewBox="0 0 ${WIDE * 2} ${TALL}">\n` +
    `${panel(0, '#ffffff', '#222222')}${panel(WIDE, '#1f1e1d', '#eeeeee')}</svg>\n`,
)
