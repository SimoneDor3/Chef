// Draws the states that changed between two runs of states.tsx, before and after, as one page.
// The app draws the board itself, so sizes and colours here are close, not exact.
// bun tests/pictures/draw.ts <before.log> <after.log> <board.html>
import { readFileSync, writeFileSync } from 'node:fs'

type Node = string | number | boolean | null | undefined | Node[] | { type: string; props?: Record<string, unknown>; children?: Node[] }
type Picture = { name: string; columns: number; tree: Node }

const [before = '', after = '', out = ''] = process.argv.slice(2)

const read = (file: string): Map<string, Picture> =>
  new Map(
    readFileSync(file, 'utf8')
      .split('\n')
      .flatMap(line => (line.includes('PICTURE {') ? [JSON.parse(line.slice(line.indexOf('PICTURE ') + 8)) as Picture] : []))
      .map(one => [one.name, one]),
  )

const safe = (text: string) => text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;')
const COLUMN = 8
const size = (value: unknown) => ({ xs: '4px', sm: '8px', md: '12px' })[String(value)] ?? (typeof value === 'number' ? `${value * COLUMN}px` : String(value))
const COLORS: Record<string, string> = { warning: '#bd7d12', suggestion: '#4f7cf0' }

const html = (node: Node): string => {
  if (Array.isArray(node)) return node.map(html).join('')
  if (node === null || node === undefined || typeof node === 'boolean') return ''
  if (typeof node !== 'object') return safe(String(node))
  const props = node.props ?? {}
  const inside = html(node.children ?? [])
  const style: string[] = []
  const add = (name: string, value: unknown, to: (one: unknown) => string = String) => {
    if (value !== undefined) style.push(`${name}:${to(value)}`)
  }
  if (node.type === 'Svg') return `<div>${String(props.source)}</div>`
  if (node.type === 'Box') {
    add('flex-direction', props.flexDirection)
    add('flex-wrap', props.flexWrap)
    add('flex-grow', props.flexGrow)
    add('flex-shrink', props.flexShrink)
    add('align-items', props.alignItems)
    add('width', props.width, size)
    add('gap', props.gap, size)
    add('row-gap', props.rowGap, size)
    add('padding-left', props.paddingLeft, size)
    add('padding-right', props.paddingRight, size)

    return `<div class="box" style="${safe(style.join(';'))}">${inside}</div>`
  }
  add('color', props.color, one => COLORS[String(one)] ?? 'inherit')
  if (props.dimColor) add('opacity', 0.6)
  if (props.weight) add('font-weight', 600)
  if (node.type === 'Button') return `<span class="${props.plain ? 'plain' : `button ${props.variant ?? ''}`}" style="${style.join(';')}">${safe(String(props.label ?? '')) || inside}</span>`

  return `<span style="${style.join(';')}">${inside}</span>`
}

const was = read(before)
const now = read(after)
const look = (one: Picture | undefined) => (one ? `<div style="width:${one.columns * COLUMN}px">${html(one.tree)}</div>` : 'not there')
// What shows is compared, not the trees: those differ on every run.
const changed = [...new Set([...was.keys(), ...now.keys()])].filter(name => look(was.get(name)) !== look(now.get(name)))
console.log(changed.length === 0 ? 'The board looks the same in every state.' : `The board changed in: ${changed.join('; ')}.`)

const panel = (one: Picture | undefined, theme: string) => `<td class="${theme}">${look(one)}</td>`

if (changed.length > 0)
  writeFileSync(
    out,
    `<!doctype html><meta charset="utf-8"><style>
*{box-sizing:border-box;animation:none!important}
body{margin:16px;font:13px/1.5 system-ui,sans-serif;width:max-content}
td,th{padding:12px;text-align:left;vertical-align:top}
.light{background:#fff;color:#222;border:1px solid #ddd}.dark{background:#1f1e1d;color:#eee}
.box{display:flex;min-width:0}.button{border:1px solid #80858d;border-radius:6px;padding:2px 10px}.primary{background:#80858d44}
</style><table><tr><th>State<th>Before<th>After<th>After, dark</tr>${changed
      .map(name => `<tr><th>${safe(name)}</th>${panel(was.get(name), 'light')}${panel(now.get(name), 'light')}${panel(now.get(name), 'dark')}</tr>`)
      .join('')}</table>`,
  )
