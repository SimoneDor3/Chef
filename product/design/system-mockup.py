"""Writes system.html: every element of Chef's dashboard. Run: python3 system-mockup.py system.html"""
import math
import sys
from pathlib import Path

OUT = Path(sys.argv[1])


def arc(cx, cy, r, a0, a1):
    """An SVG arc path, angles in degrees, 0 at the top, clockwise."""
    def pt(a):
        t = math.radians(a - 90)
        return cx + r * math.cos(t), cy + r * math.sin(t)
    (x0, y0), (x1, y1) = pt(a0), pt(a1)
    large = 1 if (a1 - a0) % 360 > 180 else 0
    return f"M{x0:.1f} {y0:.1f} A{r} {r} 0 {large} 1 {x1:.1f} {y1:.1f}"


SEGS = [(6, 84), (96, 174), (186, 264), (276, 354)]   # tests, build, verify, review: clockwise from the top
STEP_NAMES = ["tests", "build", "verify", "review"]


def ring(cx, cy, r, states, label):
    """states: one of done, now, ahead per step."""
    parts = [f'<g class="ring" role="img" aria-label="{label}">']
    for (a0, a1), st, nm in zip(SEGS, states, STEP_NAMES):
        parts.append(f'<path class="seg {st}" d="{arc(cx, cy, r, a0, a1)}"><title>{nm}: {st}</title></path>')
    parts.append("</g>")
    return "".join(parts)


def factory_svg():
    rows = [
        (70, ["done"] * 4, "S1", "Glossary", "done in 38 min"),
        (180, ["done", "now", "ahead", "ahead"], "S2", "Rename the commands", "build, 6 min so far"),
        (290, ["ahead"] * 4, "S3", "Dashboard labels", "up next"),
    ]
    rings = []
    for y, st, sid, title, meta in rows:
        rings.append(ring(330, y, 30, st, f"{sid} {title}: {meta}"))
        rings.append(f'<text class="mono" x="374" y="{y - 6}">{sid}</text>'
                     f'<text x="400" y="{y - 6}">{title}</text>'
                     f'<text class="sub{" live" if "build" in meta else ""}" x="374" y="{y + 14}">{meta}</text>')
    bars = [(0, 52), (1, 61), (2, 44), (3, 39), (4, 31)]   # sample: tokens per shipped item, thousands
    bar_svg = "".join(
        f'<rect class="bar{" last" if i == 4 else ""}" x="{800 + i * 30}" y="{262 - v * 1.6:.0f}" width="20" height="{v * 1.6:.0f}" rx="1"><title>item {i + 1}: {v}k tokens (sample)</title></rect>'
        for i, v in bars)
    return f"""
<svg class="factory" viewBox="0 0 1000 400" role="group" aria-labelledby="fx-t">
  <title id="fx-t">The factory: the queue feeds the loops, the owner reviews, items ship, lessons feed the next plan</title>
  <g class="zone">
    <text class="h" x="20" y="28">Queue</text>
    <text class="sub" x="20" y="48">in your order</text>
    <g class="q">
      <rect class="qi now" x="20" y="64" width="190" height="40" rx="3"/><text x="32" y="89">One vocabulary</text><text class="mono" x="166" y="89">F-010</text>
      <rect class="qi" x="20" y="112" width="190" height="40" rx="3"/><text x="32" y="137">Milestones</text><text class="mono" x="166" y="137">F-011</text>
      <rect class="qi" x="20" y="160" width="190" height="40" rx="3"/><text x="32" y="185">Board and timeline</text><text class="mono" x="166" y="185">F-012</text>
      <text class="sub" x="20" y="226">and 5 more</text>
    </g>
  </g>
  <path class="wire" d="M210 84 C 250 84, 260 180, 296 180"/>
  <g class="zone">
    <text class="h" x="300" y="28">Loops</text>
    <text class="sub" x="356" y="28">F-010, one slice at a time</text>
    {''.join(rings)}
  </g>
  <path class="wire" d="M590 58 L 600 58 L 600 302 L 590 302"/><path class="wire live" d="M600 180 L 668 180"/>
  <g class="gate" role="img" aria-label="Your review: the sign-off waits on you once the last slice is done">
    <rect x="676" y="160" width="40" height="40" rx="3" transform="rotate(45 696 180)"/>
    <text class="h" x="696" y="236" text-anchor="middle">Your review</text>
    <text class="sub" x="696" y="254" text-anchor="middle">you decide</text>
  </g>
  <path class="wire" d="M724 180 L 790 180"/>
  <g class="zone">
    <text class="h" x="800" y="28">Shipped</text>
    <text class="fig" x="800" y="76">10</text><text class="sub" x="842" y="76">items</text>
    <text class="sub" x="800" y="110">tokens per item, oldest first</text>
    <line class="axis" x1="796" x2="950" y1="262" y2="262"/>
    {bar_svg}
    <text class="sub" x="800" y="282">sample</text>
  </g>
  <g class="zone">
    <rect class="brain" x="590" y="318" width="200" height="56" rx="3"/>
    <text class="h" x="606" y="343">Lessons</text><text class="fig sm" x="760" y="346" text-anchor="end">7</text>
    <text class="sub" x="606" y="362">every plan reads them</text>
  </g>
  <path class="wire back" d="M696 262 L 696 318"/>
  <path class="wire back" d="M590 346 C 300 346, 120 346, 115 240"/>
  <text class="sub" x="300" y="372">the next plan starts further ahead</text>
</svg>"""


ICON = {
    "copy": '<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V5a2 2 0 0 1 2-2h8"/>',
    "check": '<path d="m5 12 5 5 9-10"/>',
    "x": '<path d="M6 6l12 12M18 6 6 18"/>',
    "pause": '<path d="M9 5v14M15 5v14"/>',
    "step": '<path d="m7 5 8 7-8 7M18 5v14"/>',
    "replay": '<path d="M4 12a8 8 0 1 0 2.3-5.6M4 4v5h5"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
    "chev": '<path d="m9 6 6 6-6 6"/>',
    "alert": '<path d="M12 8v5M12 16.5v.5"/><circle cx="12" cy="12" r="9"/>',
    "pan": '<path d="M3 11h14a0 0 0 0 1 0 0 5 5 0 0 1-5 5H8a5 5 0 0 1-5-5Z"/><path d="M17 12h4"/>',
}


def icon(name, label=None):
    a = f'role="img" aria-label="{label}"' if label else 'aria-hidden="true"'
    return f'<svg class="i" viewBox="0 0 24 24" {a}>{ICON[name]}</svg>'


def cmd(text):
    return f'<span class="cmd"><code>{text}</code><button type="button" class="btn quiet sm" data-copy="{text}">{icon("copy")}<span>Copy</span></button></span>'


STAGES = ["Idea", "Exploring", "Scope locked", "Designing", "Design locked", "Building", "Shipped"]


def stage_flow(here, counts):
    lis = []
    for i, (s, n) in enumerate(zip(STAGES, counts)):
        cls = "done" if i < here else "here" if i == here else "ahead"
        cur = ' aria-current="step"' if cls == "here" else ""
        lis.append(f'<li class="{cls}"{cur}><span class="node">{n}</span><span class="nl">{s}</span></li>')
    return f'<ol class="stageflow">{"".join(lis)}</ol>'


BOARD = {   # sample: Chef a few weeks from now, with the proposed milestones
    "Chef speaks product": {"Shipped": [("F-010", "One vocabulary for Chef", "")],
                            "Building": [("F-011", "Milestones and an explicit order", "S2 of 4")]},
    "See the factory": {"Designing": [("F-012", "Board and timeline", "turn:screens to review")],
                        "Exploring": [("F-014", "Factory view of the live dashboard", "bad:a gap pauses it")]},
    "Close the loop": {"Idea": [("F-013", "Failures come back as work", ""), ("F-016", "Evals for Chef's own skills", "")]},
    "No milestone": {"Idea": [("F-017", "Split chef.py into modules", "")],
                     "Scope locked": [("F-015", "Settings keep Ponytail", "small")]},
}


def board():
    head = "".join(f'<div class="bh" role="columnheader">{s}</div>' for s in STAGES)
    rows = []
    for lane, cols in BOARD.items():
        n = sum(len(v) for v in cols.values())
        rows.append(f'<div class="lane" role="rowheader"><h3 class="lane-h">{lane}</h3><span class="muted">{n} feature{"s" if n != 1 else ""}</span></div>')
        for s in STAGES:
            cards = []
            for fid, title, note in cols.get(s, []):
                kind, _, txt = note.partition(":") if ":" in note else ("", "", note)
                flag = f'<span class="flag {kind}">{txt}</span>' if txt else ""
                cur = " now" if s == "Building" else ""
                cards.append(f'<a class="bcard{cur}{" turn" if kind == "turn" else ""}{" bad" if kind == "bad" else ""}" href="#item"><span class="bt">{title}</span><span class="id">{fid}</span>{flag}</a>')
            rows.append(f'<div class="cell" role="cell" data-stage="{s}" aria-label="{lane}, {s}">{"".join(cards)}</div>')
    return f'<div class="board-wrap" tabindex="0" aria-label="Board, scrolls sideways on narrow screens"><div class="board" role="table" aria-label="Board: features by stage and milestone (sample)"><div class="corner"></div>{head}{"".join(rows)}</div></div>'


def timeline():
    # sample: 10 weeks from 8 December; x = 0..100%
    weeks = ["8 Dec", "15", "22", "29", "5 Jan", "12", "19", "26", "2 Feb", "9"]
    grid = "".join(f'<span style="--x:{i * 10}%">{w}</span>' for i, w in enumerate(weeks))
    items = [
        ("Chef speaks product", [("F-010", "One vocabulary", 0, 14, "done"), ("F-011", "Milestones", 12, 30, "now")], 30),
        ("See the factory", [("F-012", "Board and timeline", 28, 52, "plan"), ("F-014", "Factory view", 48, 70, "plan")], 70),
        ("Close the loop", [("F-013", "Failures come back", 68, 88, "fore"), ("F-016", "Evals", 80, 100, "fore")], 100),
    ]
    out = [f'<div class="tl-scale" aria-hidden="true">{grid}</div><div class="tl-today" style="--x:13%"><span>today</span></div>']
    for ms, feats, end in items:
        out.append(f'<div class="tl-ms"><h3 class="lane-h">{ms}</h3><span class="muted">likely by week {end // 10 + 1}</span></div>')
        for fid, t, a, b, st in feats:
            stname = {"done": "shipped", "now": "building", "plan": "planned", "fore": "forecast"}[st]
            out.append(f'<div class="tl-row"><span class="tl-name">{t} <span class="id">{fid}</span></span>'
                       f'<span class="tl-track"><span class="tl-bar {st}" style="--a:{a}%;--b:{b}%" title="{t}: {stname}"><span class="sr">{stname}</span></span></span></div>')
    return "".join(out)


CSS = r"""
/* Hallmark · shape: app screen · genre: tool · theme: custom (Chef, recipe book) · states: 4 · contrast: pass · data: sample · v2.0.0 */
/* Critique: a reference sheet for every element; the factory loop is the signature, everything else is ink and rules. */
/* Waivers: 38iii, an id after a title is muted mono by decision (titles first, ids after); 64, mono on numeric cells is for figures only. */
*,*::before,*::after{box-sizing:border-box}
html,body{margin:0;overflow-x:clip;background:var(--paper);color:var(--ink)}
body{font:var(--w-regular) var(--t-base)/1.55 var(--face-text);font-variant-numeric:tabular-nums;-webkit-font-smoothing:antialiased}
h1,h2,h3,h4{margin:0;font-family:var(--face-display);font-weight:var(--w-bold);line-height:1.2;text-wrap:balance;overflow-wrap:break-word;min-width:0}
h1{font-size:var(--t-xl)} h2{font-size:var(--t-lg)} h3{font-size:var(--t-md)} h4{font-size:var(--t-base)}
p{margin:0;max-width:var(--measure)}
a{color:inherit;text-decoration-thickness:1px;text-underline-offset:3px}
code,.id,.mono{font-family:var(--face-mono);font-size:var(--t-xs)}
.id{color:var(--ink-2);font-weight:var(--w-regular)}
.muted{color:var(--ink-2)}
.sm{font-size:var(--t-sm)}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
:focus-visible{outline:2px solid var(--ink);outline-offset:2px;border-radius:var(--radius-s)}
.i{width:16px;height:16px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round;flex:none}

/* shell */
.top{position:sticky;top:0;z-index:5;background:var(--paper-2);border-bottom:1px solid var(--rule)}
.bar{display:flex;align-items:center;gap:var(--s-5);max-width:var(--page);margin:0 auto;padding:0 var(--s-6);min-height:56px}
.brand{display:flex;align-items:center;gap:var(--s-2);font-family:var(--face-display);font-weight:var(--w-bold);font-size:var(--t-md);text-decoration:none}
.brand .i{width:22px;height:22px;color:var(--ink)}
.nav{display:flex;gap:var(--s-1);margin:0;padding:0;list-style:none}
.nav a{display:flex;align-items:center;gap:var(--s-2);min-height:40px;padding:0 var(--s-3);text-decoration:none;color:var(--ink-2);font-weight:var(--w-medium);font-size:var(--t-sm);border-bottom:2px solid transparent;transition:color var(--dur-micro) var(--ease-out),border-color var(--dur-micro) var(--ease-out)}
.nav a:hover{color:var(--ink)}
.nav a[aria-current="page"]{color:var(--ink);border-bottom-color:var(--ink)}
.count{min-width:20px;padding:0 var(--s-2);border-radius:10px;background:var(--copper);color:var(--on-copper);font-size:var(--t-xs);font-weight:var(--w-bold);text-align:center;line-height:20px}
.conn{margin-left:auto;display:flex;align-items:center;gap:var(--s-2);font-size:var(--t-sm);color:var(--ink-2)}
.conn{color:var(--basil);font-weight:var(--w-medium)}
.conn.snap{color:var(--ink-2);font-weight:var(--w-regular)}
.conn.down{color:var(--tomato)}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:var(--s-2);min-height:36px;padding:0 var(--s-4);border-radius:var(--radius-m);border:1px solid var(--rule-strong);background:transparent;color:var(--ink);font:var(--w-medium) var(--t-sm) var(--face-text);cursor:pointer;transition:background-color var(--dur-micro) var(--ease-out),border-color var(--dur-micro) var(--ease-out)}
.btn:hover{background:var(--paper-3)}
.btn:active{transform:translateY(1px)}
.btn.primary{background:var(--ink);border-color:var(--ink);color:var(--paper)}
.btn.primary:hover{background:var(--ink-2);border-color:var(--ink-2)}
.btn.yours{background:var(--copper);border-color:var(--copper);color:var(--on-copper)}
.btn.quiet{border-color:transparent;color:var(--ink-2)}
.btn.quiet:hover{color:var(--ink)}
.btn.sm{min-height:32px;padding:0 var(--s-3);font-size:var(--t-xs)}
.btn.icon{width:40px;padding:0}
.btn[disabled]{opacity:.45;cursor:not-allowed}
.cmd{display:inline-flex;align-items:center;gap:var(--s-1);flex-wrap:wrap}
.cmd code{padding:var(--s-1) var(--s-3);border-radius:var(--radius-s);background:var(--paper-3);overflow-wrap:anywhere}
.cmd.big code{font-size:var(--t-md);font-weight:var(--w-bold);padding:var(--s-2) var(--s-4)}
.flag{display:inline-flex;align-items:center;gap:var(--s-1);padding:1px 8px;border-radius:var(--radius-s);font-size:var(--t-xs);font-weight:var(--w-medium);background:var(--paper-3);color:var(--ink-2);white-space:nowrap}
.flag.turn{background:var(--copper-wash);color:var(--copper)}
.flag.bad{background:var(--tomato-wash);color:var(--tomato)}
.flag.now{background:var(--basil-wash);color:var(--basil)}
.flag.small{background:transparent;border:1px solid var(--rule)}
.flag.sample{background:transparent;border:1px dashed var(--rule-strong)}

/* the reference page */
.page{display:grid;grid-template-columns:200px minmax(0,1fr);gap:var(--s-7);max-width:var(--page);margin:0 auto;padding:var(--s-7) var(--s-6) var(--s-8)}
.toc{position:sticky;top:88px;align-self:start;font-size:var(--t-sm)}
.toc ol{margin:var(--s-3) 0 0;padding:0;list-style:none;display:grid;gap:2px}
.toc a{display:block;padding:4px 0;color:var(--ink-2);text-decoration:none}
.toc a:hover{color:var(--ink)}
.switches{display:grid;gap:var(--s-3);margin-top:var(--s-5);padding-top:var(--s-4);border-top:1px solid var(--rule)}
.seg-ctl{display:inline-flex;border:1px solid var(--rule-strong);border-radius:var(--radius-m);overflow:hidden}
.seg-ctl button{min-height:32px;padding:0 var(--s-3);border:0;background:transparent;color:var(--ink-2);font:var(--w-medium) var(--t-xs) var(--face-text);cursor:pointer}
.seg-ctl button[aria-pressed="true"]{background:var(--ink);color:var(--paper)}
main section{padding:var(--s-6) 0;border-top:1px solid var(--rule)}
main section:first-of-type{border-top:0;padding-top:0}
.sh{display:flex;align-items:baseline;gap:var(--s-3);flex-wrap:wrap;margin-bottom:var(--s-2)}
.lede{color:var(--ink-2);margin-bottom:var(--s-5)}
.spec{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:var(--s-5)}
.demo-row{display:flex;flex-wrap:wrap;align-items:center;gap:var(--s-3);margin-bottom:var(--s-4)}
.sub-h{font-family:var(--face-text);font-size:var(--t-sm);font-weight:var(--w-medium);color:var(--ink-2);margin-bottom:var(--s-3)}

/* foundations */
.swatches{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:var(--s-4)}
.sw{display:grid;gap:var(--s-1);font-size:var(--t-sm)}
.sw i{display:block;height:44px;border-radius:var(--radius-s);border:1px solid var(--rule)}
.sw b{font-weight:var(--w-medium)}
.types{display:grid;gap:var(--s-3)}
.types div{display:grid;grid-template-columns:120px minmax(0,1fr);gap:var(--s-4);align-items:baseline;padding-bottom:var(--s-3);border-bottom:1px solid var(--rule)}

/* next move */
.next{display:grid;gap:var(--s-3);padding:var(--s-5);border:1px solid var(--copper);border-radius:var(--radius-m)}
.next.working{border-color:var(--basil)}
.next .why{color:var(--ink-2)}

/* inbox */
.inbox{display:grid;margin:0;padding:0;list-style:none}
.ask{display:grid;gap:var(--s-4);padding:var(--s-5) 0;border-top:1px solid var(--rule)}
.ask:last-child{border-bottom:1px solid var(--rule)}
.ask-head{display:flex;align-items:baseline;gap:var(--s-3);flex-wrap:wrap}
.ask-head h3 a{text-decoration:none}
.kindtag{font-size:var(--t-sm);color:var(--copper);font-weight:var(--w-medium)}
.kindtag.bad{color:var(--tomato)}
.proposal{display:grid;gap:var(--s-1);padding-left:var(--s-4);border-left:1px solid var(--rule-strong)}
.proposal .who{font-size:var(--t-sm);color:var(--ink-2)}
.qs{display:grid;gap:var(--s-3);margin:0;padding:0;list-style:none}
.qs li{display:grid;gap:var(--s-1)}
.opts{display:flex;flex-wrap:wrap;gap:var(--s-2);margin:var(--s-1) 0 0;padding:0;list-style:none}
.opts li{display:inline-flex;padding:var(--s-1) var(--s-3);border:1px solid var(--rule);border-radius:var(--radius-s);font-size:var(--t-sm)}
.opts li.rec{border-color:var(--ink-2);color:var(--ink);font-weight:var(--w-medium)}
.answer{display:flex;flex-wrap:wrap;align-items:center;gap:var(--s-3);font-size:var(--t-sm);color:var(--ink-2)}
.crewline{display:flex;flex-wrap:wrap;align-items:center;gap:var(--s-2);font-size:var(--t-sm)}
.crewline .step{display:grid;gap:2px;padding:var(--s-2) var(--s-3);border:1px solid var(--rule);border-radius:var(--radius-s)}
.crewline .step b{font-weight:var(--w-medium)}
.crewline .step span{color:var(--ink-2);font-size:var(--t-xs)}
.crewline .yes{border-color:var(--copper);color:var(--copper)}
.crewline .arrow{color:var(--ink-2)}
.empty{display:grid;gap:var(--s-2);padding:var(--s-6) 0;color:var(--ink-2)}
.empty h3{color:var(--ink)}

/* stage flow */
.stageflow{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));margin:0;padding:0;list-style:none}
.stageflow li{position:relative;display:grid;justify-items:center;gap:var(--s-2);text-align:center}
.stageflow li+li::before{content:"";position:absolute;top:17px;right:calc(50% + 22px);left:calc(-50% + 22px);height:1px;background:var(--rule)}
.stageflow li.done+li::before{background:var(--rule-strong)}
.node{position:relative;display:grid;place-items:center;width:36px;height:36px;border-radius:50%;border:1px solid var(--rule);font:var(--w-bold) var(--t-sm) var(--face-mono);color:var(--ink-2)}
.done .node{border-color:var(--rule-strong);color:var(--ink)}
.here .node{border-color:var(--basil);background:var(--basil);color:var(--on-basil)}
.nl{font-size:var(--t-sm);color:var(--ink-2)}
.done .nl{color:var(--ink)} .here .nl{color:var(--basil);font-weight:var(--w-medium)}

/* the factory */
.factory{width:100%;height:auto;display:block;font-family:var(--face-text);font-size:13px}
.factory text{fill:var(--ink)}
.factory .h{font-family:var(--face-display);font-weight:var(--w-bold);font-size:16px}
.factory .sub{fill:var(--ink-2);font-size:12px}
.factory .sub.live{fill:var(--basil)}
.factory .mono{font-family:var(--face-mono);fill:var(--ink-2);font-size:12px}
.factory .fig{font-family:var(--face-display);font-size:34px;font-weight:var(--w-bold)}
.factory .fig.sm{font-size:22px}
.factory .qi{fill:none;stroke:var(--rule)}
.factory .qi.now{stroke:var(--basil)}
.factory .seg{fill:none;stroke-width:5;stroke-linecap:round}
.factory .seg.done{stroke:var(--rule-strong)}
.factory .seg.ahead{stroke:var(--rule)}
.factory .seg.now{stroke:var(--basil);stroke-dasharray:6 5;animation:flow 1.4s linear infinite}
.factory .wire{fill:none;stroke:var(--rule-strong);stroke-width:1.5}
.factory .wire.live{stroke:var(--basil);stroke-dasharray:5 5;animation:flow 1.4s linear infinite}
.factory .wire.back{stroke:var(--ink-2);stroke-dasharray:3 5}
.factory .gate rect{fill:var(--copper-wash);stroke:var(--copper);stroke-width:1.5}
.factory .brain{fill:var(--paper-2);stroke:var(--rule)}
.factory .bar{fill:var(--rule-strong)}
.factory .bar.last{fill:var(--ink)}
.factory .axis{stroke:var(--rule)}
@keyframes flow{to{stroke-dashoffset:-22}}
.legend{display:flex;flex-wrap:wrap;gap:var(--s-5);margin-top:var(--s-3);font-size:var(--t-sm);color:var(--ink-2)}
.legend span{display:inline-flex;align-items:center;gap:var(--s-2)}
.legend i{display:inline-block;width:18px;height:3px;border-radius:2px;background:var(--rule-strong)}
.legend i.now{background:var(--basil)} .legend i.ahead{background:var(--rule)} .legend i.you{background:var(--copper)}
.factory-list{display:none}

/* the live map */
.livemap{display:grid;gap:0;justify-items:center}
.chefnode{display:grid;justify-items:center;gap:2px;padding:var(--s-3) var(--s-5);border:1px solid var(--rule-strong);border-radius:var(--radius-m);background:var(--paper-2);text-align:center}
.chefnode.waits{border-color:var(--copper)}
.wires{width:100%;height:48px;display:block}
.wires path{fill:none;stroke:var(--rule-strong);stroke-width:1.5;vector-effect:non-scaling-stroke}
.wires path.live{stroke:var(--basil);stroke-dasharray:5 5;animation:flow 1.4s linear infinite}
.agents{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:var(--s-4);width:100%;margin:0;padding:0;list-style:none}
.agent{display:grid;gap:2px;padding:var(--s-3) var(--s-4);border:1px solid var(--rule);border-radius:var(--radius-m)}
.agent .role{font-weight:var(--w-medium)}
.agent .res{display:inline-flex;align-items:center;gap:var(--s-1);font-size:var(--t-sm)}
.agent.at-work{border-color:var(--basil)}
.agent.at-work .res{color:var(--basil)}
.agent.pass .res{color:var(--ink)}
.agent.fail{border-color:var(--tomato)} .agent.fail .res{color:var(--tomato)}
.breath{width:8px;height:8px;border-radius:50%;background:var(--basil);animation:breathe 2.4s ease-in-out infinite}
@keyframes breathe{50%{opacity:.35}}
.events{width:100%;margin:var(--s-5) 0 0;padding:0;list-style:none;font-size:var(--t-sm)}
.events li{display:grid;grid-template-columns:64px minmax(0,1fr);gap:var(--s-3);padding:var(--s-2) 0;border-top:1px solid var(--rule)}
.events time{font-family:var(--face-mono);font-size:var(--t-xs);color:var(--ink-2)}
.replay{display:flex;flex-wrap:wrap;align-items:center;gap:var(--s-2);margin-top:var(--s-4)}
.replay input[type=range]{flex:1;min-width:160px;accent-color:var(--ink)}

/* build */
.twocol{display:grid;grid-template-columns:minmax(0,1.4fr) minmax(0,1fr);gap:var(--s-6)}
.steps{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));margin:0;padding:0;list-style:none;border-top:1px solid var(--rule)}
.steps li{display:grid;gap:2px;padding:var(--s-3) var(--s-2) var(--s-3) 0;border-top:3px solid transparent;margin-top:-2px;font-size:var(--t-sm)}
.steps li.done{border-top-color:var(--rule-strong)}
.steps li.here{border-top-color:var(--basil)}
.steps li b{font-weight:var(--w-medium)}
.steps li span{color:var(--ink-2);font-size:var(--t-xs);font-family:var(--face-mono)}
.steps li.here b{color:var(--basil)}
.slices{margin:0;padding:0;list-style:none}
.slices li{display:grid;grid-template-columns:28px minmax(0,1fr) auto;gap:var(--s-3);align-items:baseline;padding:var(--s-3) 0;border-top:1px solid var(--rule)}
.slices li.now{padding-left:var(--s-3);padding-right:var(--s-3);background:var(--basil-wash)}
.slices .t{color:var(--ink-2);font-family:var(--face-mono);font-size:var(--t-xs)}
details.fold{border-top:1px solid var(--rule)}
details.fold summary{display:flex;align-items:center;gap:var(--s-2);min-height:44px;cursor:pointer;list-style:none;font-weight:var(--w-medium)}
details.fold summary::-webkit-details-marker{display:none}
details.fold summary .i{transition:transform var(--dur-short) var(--ease-out)}
details.fold[open] summary .i{transform:rotate(90deg)}
.problems{margin:0;padding:0;list-style:none;display:grid;gap:var(--s-2)}
.problems li{display:grid;grid-template-columns:20px minmax(0,1fr);gap:var(--s-2);font-size:var(--t-sm)}
.problems li.open{color:var(--tomato)}
.problems li.fixed{color:var(--ink-2)}
.problems li.fixed s{text-decoration-color:var(--ink-2)}
table.t{width:100%;border-collapse:collapse;font-size:var(--t-sm)}
table.t th,table.t td{text-align:left;padding:8px var(--s-3) 8px 0;border-bottom:1px solid var(--rule);vertical-align:top}
table.t thead th{font-weight:var(--w-medium);color:var(--ink-2)}
table.t td.n,table.t th.n{text-align:right;font-family:var(--face-mono)}
.stat{display:grid;gap:2px}
.stat b{font-family:var(--face-display);font-size:var(--t-xl);font-weight:var(--w-bold);line-height:1}
.stats{display:flex;flex-wrap:wrap;gap:var(--s-6);margin-bottom:var(--s-5)}

/* board */
.board-wrap{overflow-x:auto}
.board{display:grid;min-width:980px;grid-template-columns:124px repeat(7,minmax(0,1fr));border-top:1px solid var(--rule);font-size:var(--t-sm)}
.lane-h{font-size:var(--t-base)}
.bh{padding:var(--s-2) var(--s-2);color:var(--ink-2);font-weight:var(--w-medium);border-bottom:1px solid var(--rule)}
.lane{padding:var(--s-3) var(--s-3) var(--s-3) 0;border-bottom:1px solid var(--rule);display:grid;align-content:start;gap:2px}
.cell{min-width:0;padding:var(--s-2);border-bottom:1px solid var(--rule);border-left:1px solid var(--rule);display:grid;align-content:start;gap:var(--s-2);min-height:72px}
.bcard{display:grid;gap:2px;padding:var(--s-2);border:1px solid var(--rule);border-radius:var(--radius-s);background:var(--paper);text-decoration:none;transition:border-color var(--dur-micro) var(--ease-out)}
.bcard:hover{border-color:var(--rule-strong)}
.bcard.now{border-color:var(--basil)}
.bcard.turn{border-color:var(--copper)}
.bcard.bad{border-color:var(--tomato)}
.bcard .bt{font-weight:var(--w-medium);line-height:1.3}
.bcard .flag{justify-self:start;margin-top:2px;white-space:normal}

/* roadmap */
.horizon{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:var(--s-5);margin-bottom:var(--s-6)}
.horizon h3{padding-bottom:var(--s-2);border-bottom:1px solid var(--rule-strong);margin-bottom:var(--s-2)}
.horizon ol{margin:0;padding:0;list-style:none}
.horizon li{display:flex;justify-content:space-between;gap:var(--s-3);padding:var(--s-2) 0;border-bottom:1px solid var(--rule);font-size:var(--t-sm)}
.timeline{position:relative;display:grid;gap:0;font-size:var(--t-sm)}
.tl-scale{position:relative;height:24px;margin-left:220px;border-bottom:1px solid var(--rule)}
.tl-scale span{position:absolute;left:var(--x);font-family:var(--face-mono);font-size:var(--t-xs);color:var(--ink-2)}
.tl-today{position:absolute;top:0;bottom:0;width:0;left:calc(220px + (100% - 220px) * .13)}
.tl-today::before{content:"";position:absolute;top:24px;bottom:0;border-left:1px solid var(--copper)}
.tl-today span{position:absolute;bottom:-20px;left:4px;font-size:var(--t-xs);color:var(--copper)}
.tl-ms{display:flex;align-items:baseline;gap:var(--s-3);padding:var(--s-3) 0 var(--s-1);border-top:1px solid var(--rule);margin-top:var(--s-2)}
.tl-row{display:grid;grid-template-columns:220px minmax(0,1fr);align-items:center;min-height:30px}
.tl-name{padding-right:var(--s-3);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.tl-track{position:relative;height:12px}
.tl-bar{position:absolute;left:var(--a);width:calc(var(--b) - var(--a));top:0;bottom:0;border-radius:2px}
.tl-bar.done{background:var(--rule-strong)}
.tl-bar.now{background:var(--basil)}
.tl-bar.plan{background:transparent;border:1.5px solid var(--ink-2)}
.tl-bar.fore{background:transparent;border:1.5px dashed var(--rule-strong)}

/* item page */
.item-head{display:grid;gap:var(--s-2);margin-bottom:var(--s-5)}
.crumbs{display:flex;gap:var(--s-2);font-size:var(--t-sm);color:var(--ink-2);margin:0;padding:0;list-style:none}
.crumbs li+li::before{content:"/";margin-right:var(--s-2);color:var(--rule-strong)}
.checks{margin:0;padding:0;list-style:none}
.checks li{display:grid;grid-template-columns:22px minmax(0,1fr);gap:var(--s-2);padding:8px 0;border-top:1px solid var(--rule);font-size:var(--t-sm)}
.checks li.ok .i{color:var(--basil)}
.checks li.todo .i{color:var(--ink-2)}
.checks li .cmd{margin-top:var(--s-1)}
.ac{margin:0;padding:0;list-style:none;counter-reset:ac}
.ac li{display:grid;grid-template-columns:64px minmax(0,1fr);gap:var(--s-2);padding:8px 0;border-top:1px solid var(--rule)}
.tickets{margin:0;padding:0;list-style:none}
.tickets li{display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:var(--s-3);align-items:baseline;padding:8px 0;border-top:1px solid var(--rule);font-size:var(--t-sm)}

/* decisions and activity */
.dec{display:grid;gap:var(--s-2);padding:var(--s-4) 0;border-top:1px solid var(--rule)}
.dec .why{color:var(--ink-2)}
.filters{display:flex;flex-wrap:wrap;gap:var(--s-2);margin-bottom:var(--s-4)}
.filters button{min-height:32px;padding:0 var(--s-3);border:1px solid var(--rule);border-radius:var(--radius-s);background:transparent;color:var(--ink-2);font:var(--w-medium) var(--t-xs) var(--face-text);cursor:pointer}
.filters button[aria-pressed="true"]{border-color:var(--ink);color:var(--ink)}
.day{margin-top:var(--s-4);font-family:var(--face-display);font-size:var(--t-base)}
.log{margin:0;padding:0;list-style:none}
.log li{display:grid;grid-template-columns:64px 90px minmax(0,1fr);gap:var(--s-3);padding:var(--s-2) 0;border-top:1px solid var(--rule);font-size:var(--t-sm)}
.log time,.log .k{font-family:var(--face-mono);font-size:var(--t-xs);color:var(--ink-2)}

/* charts */
.chart{width:100%;height:auto;display:block;font-family:var(--face-text);font-size:12px}
.chart text{fill:var(--ink-2)}
.chart .grid{stroke:var(--rule)}
.chart .b{fill:var(--rule-strong)}
.chart .b.hi{fill:var(--ink)}
.hbar{display:grid;grid-template-columns:110px minmax(0,1fr) 56px;gap:var(--s-3);align-items:center;font-size:var(--t-sm);padding:4px 0}
.hbar .track{height:10px}
.hbar .fill{display:block;height:100%;width:var(--w);background:var(--rule-strong);border-radius:0 2px 2px 0}
.hbar .v{text-align:right;font-family:var(--face-mono);font-size:var(--t-xs)}

/* states */
.states{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:var(--s-5)}
.state{display:grid;gap:var(--s-2);align-content:start;padding-top:var(--s-3);border-top:1px solid var(--rule)}
.skel{height:12px;border-radius:2px;background:var(--paper-3);animation:breathe 1.6s ease-in-out infinite}
.skel.w6{width:60%} .skel.w8{width:80%} .skel.w4{width:40%}
.alert{display:grid;grid-template-columns:20px minmax(0,1fr);gap:var(--s-2);padding:var(--s-3) var(--s-4);border:1px solid var(--tomato);border-radius:var(--radius-s);background:var(--tomato-wash);font-size:var(--t-sm)}
.alert .i{color:var(--tomato)}
.toast{display:inline-flex;align-items:center;gap:var(--s-3);padding:var(--s-3) var(--s-4);border:1px solid var(--rule-strong);border-radius:var(--radius-m);background:var(--paper-2);font-size:var(--t-sm)}
.phone{width:375px;max-width:100%;border:1px solid var(--rule);border-radius:var(--radius-m);overflow:hidden}
.phone .bar{padding:0 var(--s-4);gap:var(--s-3);min-height:52px}
.phone .pbody{padding:var(--s-4);display:grid;gap:var(--s-3)}
.phone .agents{grid-template-columns:1fr}

/* direction B: filled panels instead of rules */
:root[data-direction="pass"] .ask,:root[data-direction="pass"] .dec{padding:var(--s-5);border:1px solid var(--rule);border-radius:var(--radius-m);background:var(--paper-2);margin-bottom:var(--s-3)}
:root[data-direction="pass"] .next{background:var(--copper-wash)}
:root[data-direction="pass"] .cell{background:var(--paper-2)}

@media (max-width:980px){
  .page{grid-template-columns:minmax(0,1fr)}
  .toc{position:static}
  .twocol,.horizon{grid-template-columns:minmax(0,1fr)}
  .states{grid-template-columns:repeat(2,minmax(0,1fr))}
  .board{font-size:var(--t-xs)}
}
@media (max-width:640px){
  .bar{padding:0 var(--s-4)} .nav{display:none}
  .page{padding:var(--s-5) var(--s-4)}
  .factory{display:none} .factory-list{display:block}
  .agents,.states,.steps{grid-template-columns:minmax(0,1fr)}
  .wires{display:none}
  .board{display:block;min-width:0} .board .bh,.board .corner{display:none} .board .cell{border-left:0;min-height:0} .board .cell:empty{display:none} .board .cell::before{content:attr(data-stage);font-size:var(--t-xs);color:var(--ink-2)}
  .stageflow{grid-template-columns:minmax(0,1fr);gap:var(--s-2)} .stageflow li{grid-template-columns:36px minmax(0,1fr);justify-items:start;text-align:left;align-items:center} .stageflow li+li::before{display:none}
  .tl-scale{margin-left:0} .tl-row{grid-template-columns:minmax(0,1fr)} .tl-today{display:none}
}
@media (prefers-reduced-motion:reduce){
  *,*::before,*::after{animation:none !important;transition-duration:1ms !important}
}
"""

JS = r"""
const root=document.documentElement;
function press(group,btn){group.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(b===btn)));}
document.querySelectorAll('[data-set]').forEach(g=>g.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;
  const key=g.dataset.set,val=b.dataset.val;if(val==='default')delete root.dataset[key];else root.dataset[key]=val;press(g,b);}));
document.addEventListener('click',e=>{const b=e.target.closest('[data-copy]');if(!b)return;
  navigator.clipboard&&navigator.clipboard.writeText(b.dataset.copy);const s=b.querySelector('span');if(s){s.textContent='Copied';setTimeout(()=>s.textContent='Copy',1400);}});
document.querySelectorAll('.filters').forEach(g=>g.addEventListener('click',e=>{const b=e.target.closest('button');if(b)press(g,b);}));
"""


def page():
    tocs = [("foundations", "Foundations"), ("shell", "Top bar"), ("actions", "Actions and labels"), ("next", "Next move"),
            ("inbox", "Inbox"), ("stages", "Stage flow"), ("factory", "Factory view"), ("livemap", "Live map"),
            ("build", "Build"), ("board", "Board"), ("roadmap", "Roadmap"), ("item", "Item page"),
            ("decisions", "Decisions"), ("activity", "Activity"), ("charts", "Charts"), ("states", "States"),
            ("phone", "On a phone")]
    toc = "".join(f'<li><a href="#{a}">{t}</a></li>' for a, t in tocs)
    sw = lambda tok, name, use: f'<div class="sw"><i style="background:var(--{tok})"></i><b>{name}</b><span class="muted sm">{use}</span></div>'
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Chef design system</title>
<meta name="description" content="Every element of the Chef dashboard: foundations, the factory view, the board, the roadmap and their states.">
<link rel="stylesheet" href="tokens.css">
<style>{CSS}</style></head>
<body>
<header class="top"><div class="bar">
  <a class="brand" href="#">{icon("pan")}<span>Chef</span></a>
  <nav aria-label="Screens"><ul class="nav">
    <li><a href="#inbox" aria-current="page">Inbox <span class="count" aria-label="3 waiting">3</span></a></li>
    <li><a href="#factory">Live</a></li><li><a href="#board">Board</a></li><li><a href="#roadmap">Roadmap</a></li><li><a href="#decisions">Decisions</a></li>
  </ul></nav>
  <span class="conn" role="status">Live</span>
  <button class="btn quiet icon" type="button" aria-label="Switch light or dark" data-theme-toggle>{icon("sun")}</button>
</div></header>

<div class="page">
<aside class="toc" aria-label="Sections">
  <h2 class="h">Design system</h2>
  <p class="muted sm">Status: draft, for the owner's review. Data marked sample is sample.</p>
  <ol>{toc}</ol>
  <div class="switches">
    <div><h3 class="sub-h">Theme</h3><div class="seg-ctl" data-set="theme"><button type="button" data-val="default" aria-pressed="true">Cast iron</button><button type="button" data-val="light" aria-pressed="false">Paper</button></div></div>
    <div><h3 class="sub-h">Direction</h3><div class="seg-ctl" data-set="direction"><button type="button" data-val="default" aria-pressed="true">A Recipe book</button><button type="button" data-val="pass" aria-pressed="false">B The pass</button></div></div>
  </div>
</aside>

<main>
<section id="foundations" aria-labelledby="h-f">
  <div class="sh"><h2 id="h-f">Foundations</h2></div>
  <p class="lede">From the decisions: a kitchen, not a control room. Warm neutrals with no blue, ink and rules instead of boxes, one meaning per colour. Faces are system stacks, so the page loads nothing.</p>
  <h3 class="sub-h">Colour</h3>
  <div class="swatches">
    {sw("paper", "Paper", "the page")}{sw("paper-2", "Paper 2", "bars, columns, bands")}{sw("paper-3", "Paper 3", "code, skeletons")}
    {sw("ink", "Ink", "text, and what is done")}{sw("ink-2", "Ink 2", "secondary text, ids")}{sw("rule", "Rule", "hairlines")}
    {sw("basil", "Basil", "happening now, only")}{sw("copper", "Copper", "your move, only")}{sw("tomato", "Tomato", "a problem, only")}
  </div>
  <h3 class="sub-h" style="margin-top:var(--s-6)">Type</h3>
  <div class="types">
    <div><span class="muted sm">Screen title</span><h1>Inbox</h1></div>
    <div><span class="muted sm">Section</span><h2>Board and timeline</h2></div>
    <div><span class="muted sm">Item title</span><h3>One vocabulary for Chef <span class="id">F-010</span></h3></div>
    <div><span class="muted sm">Body</span><p>Chef does the work, shows the result and proposes the next move. Only you approve.</p></div>
    <div><span class="muted sm">Label</span><span class="sm">Tokens by role</span></div>
    <div><span class="muted sm">Id, number</span><span><code>F-010</code> <code>38 min</code> <code>52,140</code></span></div>
  </div>
  <p class="muted sm" style="margin-top:var(--s-4)">Display: the system serif. Text: the system sans. Ids, commands and figures: the system mono, tabular. Three weights: 400, 500, 600. Scale 1.2 from 15px.</p>
</section>

<section id="shell" aria-labelledby="h-s">
  <div class="sh"><h2 id="h-s">Top bar</h2></div>
  <p class="lede">The product name, five screens, the connection and the theme. The badge counts only what waits on you.</p>
  <div class="demo-row"><span class="conn">Live</span><span class="conn snap">Snapshot, 9 Dec 18:03</span><span class="conn down">{icon("alert")}Disconnected, retrying</span></div>
  <p class="muted sm">Screens: Inbox (what waits on you), Live (the factory and the build), Board (features by stage and milestone), Roadmap (what comes next and when), Decisions. Activity and each item's page are linked from them.</p>
</section>

<section id="actions" aria-labelledby="h-a">
  <div class="sh"><h2 id="h-a">Actions and labels</h2></div>
  <p class="lede">Chef's page never changes anything by itself: every answer is a command you run in Claude Code, so the main control is a command with Copy.</p>
  <div class="demo-row"><button class="btn primary" type="button">Primary</button><button class="btn yours" type="button">Your move</button><button class="btn" type="button">Secondary</button><button class="btn quiet" type="button">Quiet</button><button class="btn" type="button" disabled>Disabled</button></div>
  <div class="demo-row">{cmd("/chef:approve F-011")}</div>
  <div class="demo-row"><span class="flag">later</span><span class="flag small">small</span><span class="flag now">building</span><span class="flag turn">waits on you</span><span class="flag bad">failed 3 times</span><span class="flag sample">sample</span></div>
  <p class="muted sm">Focus is an ink ring, always visible from the keyboard. Hit targets are at least 32px tall, 44px on a phone.</p>
</section>

<section id="next" aria-labelledby="h-n">
  <div class="sh"><h2 id="h-n">Next move</h2></div>
  <p class="lede">Always on top of the Inbox: one move, why, and the command. Copper when it is yours, basil while agents work and nothing waits on you.</p>
  <div class="next"><h3>Approve the plan and crew of Milestones <span class="id">F-011</span></h3><p class="why">4 slices, 2 risks, 6 roles. Nothing is built until you say yes.</p><div class="cmd big"><code>/chef:approve F-011</code><button type="button" class="btn quiet sm" data-copy="/chef:approve F-011">{icon("copy")}<span>Copy</span></button></div></div>
  <div class="next working" style="margin-top:var(--s-5)"><h3>Agents at work on S2, Rename the commands</h3><p class="why">The builder has run for 6 minutes. Nothing waits on you.</p></div>
</section>

<section id="inbox" aria-labelledby="h-i">
  <div class="sh"><h2 id="h-i">Inbox</h2><span class="muted">3 things wait on you</span></div>
  <p class="lede">Only what waits on you, each with what you need to answer it. Five kinds; the kind is named after the title, never above it.</p>
  <ol class="inbox">
    <li class="ask"><div class="ask-head"><h3><a href="#decisions">The dashboard's framework</a> <span class="id">D-005</span></h3><span class="kindtag">a decision to approve</span></div>
      <ul class="qs"><li><span class="sm muted">It answers</span><span>Which framework should the new dashboard use?</span><ul class="opts"><li class="rec">Keep Preact and htm (recommended)</li><li>React with a build</li><li>Svelte, compiled</li></ul></li></ul>
      <div class="proposal"><span class="who">Chef proposes</span><p>Keep Preact and htm, vendored, no build step; plain CSS tokens; hand-written SVG for charts.</p><p class="muted sm">Why: the new screens fit in 17 KB without a build, and a component kit's defaults look generated.</p></div>
      <div class="answer">Say yes or no in Claude Code {cmd("/chef:status")}</div></li>
    <li class="ask"><div class="ask-head"><h3><a href="#build">Milestones and an explicit order</a> <span class="id">F-011</span></h3><span class="kindtag">a plan and crew to approve</span></div>
      <ol class="slices"><li><span class="id">S1</span><span>Milestones in the product folder</span><span class="t">small</span></li><li><span class="id">S2</span><span>Order of the backlog</span><span class="t">small</span></li><li><span class="id">S3</span><span>chef.py next reads the order</span><span class="t">medium</span></li><li><span class="id">S4</span><span>Board lanes by milestone</span><span class="t">medium</span></li></ol>
      <div class="crewline" aria-label="The crew and the flow"><span class="step yes"><b>Your yes</b><span>the plan</span></span><span class="arrow">{icon("chev")}</span><span class="step"><b>Tests first</b><span>tester</span></span><span class="arrow">{icon("chev")}</span><span class="step"><b>Build</b><span>builder</span></span><span class="arrow">{icon("chev")}</span><span class="step"><b>Verify</b><span>tester, QA</span></span><span class="arrow">{icon("chev")}</span><span class="step"><b>Review</b><span>security, python, UI</span></span><span class="arrow">{icon("chev")}</span><span class="step yes"><b>Your yes</b><span>the sign-off</span></span></div>
      <div class="answer">Say yes in Claude Code {cmd("/chef:approve F-011")}</div></li>
    <li class="ask"><div class="ask-head"><h3><a href="#item">Who can reorder the backlog?</a> <span class="id">Q-006</span></h3><span class="kindtag bad">a gap pauses S3</span></div>
      <p>Found during the build of F-011: nobody decided whether Chef may suggest an order or only you set it. S3 waits until this is settled.</p>
      <div class="answer">Settle it in Claude Code {cmd("/chef:discover F-011")}</div></li>
  </ol>
  <p class="muted sm" style="margin-top:var(--s-5)">The other two kinds use the same layout: a slice that failed its checks three times (tomato, with the last report), and an item ready for its next stage (copper, with its checks).</p>
  <div class="empty"><h3>Nothing waits on you</h3><p>When Chef needs a decision, an approval or a sign-off, it appears here.</p></div>
</section>

<section id="stages" aria-labelledby="h-st">
  <div class="sh"><h2 id="h-st">Stage flow</h2></div>
  <p class="lede">The seven stages on one line, each with how many items are in it. The current stage is basil; done stages are ink.</p>
  {stage_flow(3, [2, 1, 1, 1, 0, 1, 10])}
</section>

<section id="factory" aria-labelledby="h-fx">
  <div class="sh"><h2 id="h-fx">Factory view</h2><span class="flag sample">sample</span></div>
  <p class="lede">The signature of the Live screen: the queue in your order, each slice of the item at work as a loop, your review gate, what shipped and what each item cost, and the lessons that feed the next plan. When the cost bars shrink, Chef is learning.</p>
  {factory_svg()}
  <div class="legend"><span><i></i>done</span><span><i class="now"></i>at work</span><span><i class="ahead"></i>ahead</span><span><i class="you"></i>your gate</span><span>Each ring is one slice: tests, build, verify, review, clockwise from the top.</span></div>
  <ol class="factory-list slices"><li><span class="id">S1</span><span>Glossary</span><span class="t">done</span></li><li class="now"><span class="id">S2</span><span>Rename the commands</span><span class="t">build</span></li><li><span class="id">S3</span><span>Dashboard labels</span><span class="t">next</span></li></ol>
</section>

<section id="livemap" aria-labelledby="h-lm">
  <div class="sh"><h2 id="h-lm">Live map</h2><span class="flag sample">sample</span></div>
  <p class="lede">Under the factory: who is at work on this step, right now. Only what the log records: who started, how long, the result. No progress bars.</p>
  <div class="livemap">
    <div class="chefnode"><b>Chef</b><span class="muted sm">S2 Rename the commands, Verify</span></div>
    <svg class="wires" viewBox="0 0 300 48" preserveAspectRatio="none" aria-hidden="true"><path d="M150 0 C150 24, 50 24, 50 48"/><path class="live" d="M150 0 L150 48"/><path class="live" d="M150 0 C150 24, 250 24, 250 48"/></svg>
    <ul class="agents">
      <li class="agent pass"><span class="role">Tester</span><span class="muted sm">sonnet, 4 min</span><span class="res">{icon("check")}pass, 18,400 tokens</span></li>
      <li class="agent at-work"><span class="role">QA</span><span class="muted sm">sonnet, testing the running product</span><span class="res"><span class="breath"></span>at work, 2 min</span></li>
      <li class="agent fail"><span class="role">Python reviewer</span><span class="muted sm">haiku, the diff</span><span class="res">{icon("x")}fail: back to Build</span></li>
    </ul>
    <ol class="events"><li><time>18:42</time><span>Python reviewer failed: a missing check on an empty order</span></li><li><time>18:40</time><span>QA started on the running product</span></li><li><time>18:39</time><span>Tester passed, 14 of 14 tests</span></li></ol>
    <div class="replay" aria-label="Replay this build"><button class="btn sm" type="button">{icon("pause")}<span>Pause</span></button><button class="btn sm" type="button">{icon("step")}<span>Step</span></button><button class="btn sm" type="button">{icon("replay")}<span>Replay</span></button><label class="sr" for="rp">Position in the build</label><input id="rp" type="range" min="0" max="40" value="31"><span class="mono muted">event 31 of 40</span></div>
  </div>
</section>

<section id="build" aria-labelledby="h-b">
  <div class="sh"><h2 id="h-b">Build</h2><span class="flag sample">sample</span></div>
  <p class="lede">One item being built, laid out like a CI run: the steps of the current slice with their times, the slices, problems and how they were fixed, tests, and the crew.</p>
  <ol class="steps"><li class="done"><b>Plan</b><span>12 min</span></li><li class="done"><b>Tests first</b><span>9 min</span></li><li class="done"><b>Build</b><span>21 min</span></li><li class="here" aria-current="step"><b>Verify</b><span>6 min so far</span></li><li><b>Review</b><span>-</span></li><li><b>Done</b><span>-</span></li></ol>
  <div class="twocol" style="margin-top:var(--s-6)">
    <div>
      <h3 style="margin-bottom:var(--s-3)">Slices</h3>
      <ol class="slices"><li class="now"><span class="id">S2</span><span>Rename the commands</span><span class="t">verify, 48 min</span></li></ol>
      <details class="fold" open><summary>{icon("chev")}Up next <span class="muted">2</span></summary><ol class="slices"><li><span class="id">S3</span><span>Dashboard labels</span><span class="t">-</span></li><li><span class="id">S4</span><span>Docs and README</span><span class="t">-</span></li></ol></details>
      <details class="fold"><summary>{icon("chev")}Done <span class="muted">1</span></summary><ol class="slices"><li><span class="id">S1</span><span>Glossary</span><span class="t">38 min</span></li></ol></details>
    </div>
    <div>
      <h3 style="margin-bottom:var(--s-3)">Problems</h3>
      <ul class="problems"><li class="open">{icon("alert")}<span>Python reviewer: no check on an empty order (round 1)</span></li><li class="fixed">{icon("check")}<span><s>Test for the old command name failed</s>, fixed in round 2</span></li></ul>
      <div class="stats" style="margin-top:var(--s-5)"><div class="stat"><b>14/14</b><span class="muted sm">tests passing</span></div><div class="stat"><b>2</b><span class="muted sm">review round</span></div></div>
    </div>
  </div>
  <details class="fold"><summary>{icon("chev")}Crew</summary>
    <table class="t"><thead><tr><th>Role</th><th>Agent</th><th>Model</th><th>Why</th></tr></thead><tbody>
    <tr><td>Planner</td><td>planner</td><td>opus</td><td>judgement</td></tr><tr><td>Tester</td><td>tester</td><td>sonnet</td><td>tests from the criteria</td></tr><tr><td>Builder</td><td>builder</td><td>sonnet</td><td>plain Python</td></tr><tr><td>Security reviewer</td><td>security-reviewer</td><td>opus</td><td>every slice</td></tr></tbody></table></details>
</section>

<section id="board" aria-labelledby="h-bo">
  <div class="sh"><h2 id="h-bo">Board</h2><span class="flag sample">sample: Chef in a few weeks</span></div>
  <p class="lede">Every feature by stage, one lane per milestone. A card shows its title, id and one flag: basil when building, copper when it waits on you, tomato when blocked. Moving a card is a command, never a drag.</p>
  {board()}
</section>

<section id="roadmap" aria-labelledby="h-r">
  <div class="sh"><h2 id="h-r">Roadmap</h2><span class="flag sample">sample</span></div>
  <p class="lede">What comes next and when. Now, Next and Later follow your order; dates are forecast from how long past builds took, never typed in. Until two builds are logged, the roadmap shows the order only.</p>
  <div class="horizon">
    <div><h3>Now</h3><ol><li><span>Milestones</span><span class="id">F-011</span></li></ol></div>
    <div><h3>Next</h3><ol><li><span>Board and timeline</span><span class="id">F-012</span></li><li><span>Factory view</span><span class="id">F-014</span></li></ol></div>
    <div><h3>Later</h3><ol><li><span>Failures come back as work</span><span class="id">F-013</span></li><li><span>Evals for Chef's skills</span><span class="id">F-016</span></li><li><span>Split chef.py</span><span class="id">F-017</span></li></ol></div>
  </div>
  <div class="timeline" aria-label="Timeline by milestone (sample)">{timeline()}</div>
  <div class="legend" style="margin-top:var(--s-6)"><span><i></i>shipped</span><span><i class="now"></i>building</span><span>outlined: planned</span><span>dashed: forecast, from the pace so far</span></div>
</section>

<section id="item" aria-labelledby="h-it">
  <ol class="crumbs"><li><a href="#board">Board</a></li><li>Chef speaks product</li></ol>
  <div class="item-head"><h2 id="h-it">Milestones and an explicit order <span class="id">F-011</span></h2><div class="demo-row" style="margin:0"><span class="flag now">building</span><span class="flag">complex</span><span class="muted sm">S2 of 4</span></div>
  <p>A level between the vision and features, and an order of the backlog, so Chef knows what comes next and in what sequence.</p></div>
  <div class="twocol">
    <div>
      <h3 style="margin-bottom:var(--s-3)">Acceptance criteria</h3>
      <ol class="ac"><li><span class="id">AC-001</span><span>Given features with a milestone, when the board opens, then each milestone is a lane.</span></li><li><span class="id">AC-002</span><span>Given an order, when chef.py next runs, then the first idea in the order is the next move.</span></li></ol>
      <h3 style="margin:var(--s-5) 0 var(--s-3)">Items</h3>
      <ol class="tickets"><li><span class="id">S1</span><span>Milestones in the product folder</span><span class="flag">done</span></li><li><span class="id">S2</span><span>Order of the backlog</span><span class="flag now">verify</span></li><li><span class="id">S3</span><span>chef.py next reads the order</span><span class="flag bad">paused by Q-006</span></li><li><span class="id">S4</span><span>Board lanes by milestone</span><span class="flag">ahead</span></li></ol>
    </div>
    <div>
      <h3 style="margin-bottom:var(--s-3)">Before it ships</h3>
      <ul class="checks"><li class="ok">{icon("check")}<span>Plan and crew approved</span></li><li class="todo">{icon("chev")}<span>Q-006 settled<br>{cmd("/chef:discover F-011")}</span></li><li class="todo">{icon("chev")}<span>Summary and retro written</span></li></ul>
      <h3 style="margin:var(--s-5) 0 var(--s-3)">Decisions</h3>
      <ul class="checks"><li class="ok">{icon("check")}<span>The dashboard's direction <span class="id">D-004</span></span></li></ul>
    </div>
  </div>
</section>

<section id="decisions" aria-labelledby="h-d">
  <div class="sh"><h2 id="h-d">Decisions</h2></div>
  <p class="lede">Open questions by topic, blocking first, each with its options and Chef's proposal when there is one; then what was decided, each with its why.</p>
  <h3>Open</h3>
  <div class="dec"><div class="ask-head"><h4>graphify or codegraph to map code on adoption <span class="id">Q-001</span></h4><span class="flag">stack</span></div><ul class="opts"><li class="rec">Trial both, keep the winner (recommended)</li><li>codegraph only</li><li>graphify only</li></ul></div>
  <div class="dec"><div class="ask-head"><h4>Which reviewers check a Chef slice <span class="id">Q-002</span></h4><span class="flag">stack</span></div><ul class="opts"><li>Keep all three</li><li>Ponytail and the Python reviewer</li><li class="rec">Let the retro numbers decide (recommended)</li></ul></div>
  <h3 style="margin-top:var(--s-5)">Decided</h3>
  <div class="dec"><h4>Chef runs on itself <span class="id">D-001</span></h4><p class="why">Chef's lessons should come from real builds, and its ideas should be tested on Chef first.</p></div>
  <div class="dec"><h4>The dashboard's direction <span class="id">D-004</span></h4><p class="why">The owner's words: the factory for the live side, a DevOps board for the product side.</p></div>
</section>

<section id="activity" aria-labelledby="h-ac">
  <div class="sh"><h2 id="h-ac">Activity</h2></div>
  <p class="lede">Everything logged, by day, filtered by kind.</p>
  <div class="filters" role="group" aria-label="Filter by kind"><button type="button" aria-pressed="true">All</button><button type="button" aria-pressed="false">Decisions</button><button type="button" aria-pressed="false">Stages</button><button type="button" aria-pressed="false">Build</button><button type="button" aria-pressed="false">Design</button></div>
  <h3 class="day">Tuesday 9 December</h3>
  <ol class="log"><li><time>18:20</time><span class="k">decision</span><span>D-004 The dashboard's direction, accepted</span></li><li><time>18:12</time><span class="k">stage</span><span>MVP adopted as shipped: existing code (v0.6.2)</span></li><li><time>17:58</time><span class="k">adopt</span><span>Vision, stack and features drafted</span></li></ol>
</section>

<section id="charts" aria-labelledby="h-c">
  <div class="sh"><h2 id="h-c">Charts</h2><span class="flag sample">sample</span></div>
  <p class="lede">Hand-written SVG, one series that argues, the rest neutral; bars start at zero; every chart has its numbers as text too.</p>
  <div class="twocol">
    <div><h3 style="margin-bottom:var(--s-3)">Tokens per shipped item</h3>
      <svg class="chart" viewBox="0 0 360 180" role="img" aria-label="Tokens per shipped item, sample: 52k, 61k, 44k, 39k, 31k">
        <line class="grid" x1="30" x2="350" y1="150" y2="150"/><line class="grid" x1="30" x2="350" y1="100" y2="100"/><line class="grid" x1="30" x2="350" y1="50" y2="50"/>
        <text x="0" y="154">0</text><text x="0" y="104">25k</text><text x="0" y="54">50k</text>
        <rect class="b" x="50" y="46" width="24" height="104"/><rect class="b" x="110" y="28" width="24" height="122"/><rect class="b" x="170" y="62" width="24" height="88"/><rect class="b" x="230" y="72" width="24" height="78"/><rect class="b hi" x="290" y="88" width="24" height="62"/>
        <text x="50" y="170">F-010</text><text x="110" y="170">F-011</text><text x="170" y="170">F-012</text><text x="230" y="170">F-013</text><text x="290" y="170">F-014</text>
      </svg></div>
    <div><h3 style="margin-bottom:var(--s-3)">Tokens by role, this item</h3>
      <div class="hbar"><span>Builder</span><span class="track"><span class="fill" style="--w:100%"></span></span><span class="v">21,300</span></div>
      <div class="hbar"><span>Tester</span><span class="track"><span class="fill" style="--w:86%"></span></span><span class="v">18,400</span></div>
      <div class="hbar"><span>Reviewers</span><span class="track"><span class="fill" style="--w:52%"></span></span><span class="v">11,100</span></div>
      <div class="hbar"><span>QA</span><span class="track"><span class="fill" style="--w:30%"></span></span><span class="v">6,400</span></div></div>
  </div>
</section>

<section id="states" aria-labelledby="h-sx">
  <div class="sh"><h2 id="h-sx">States</h2></div>
  <p class="lede">Every region that loads data has four states. Shown here for a list.</p>
  <div class="states">
    <div class="state"><h3 class="sub-h">Loading</h3><div class="skel w8"></div><div class="skel w6"></div><div class="skel w4"></div></div>
    <div class="state"><h3 class="sub-h">Empty</h3><p>No features yet.</p><p class="muted sm">Capture the first idea.</p>{cmd("/chef:idea")}</div>
    <div class="state"><h3 class="sub-h">Error</h3><div class="alert" role="alert">{icon("alert")}<span>features/F-012 has no stage in product.json. Run <code>chef.py check</code> for the fix.</span></div></div>
    <div class="state"><h3 class="sub-h">Full</h3><ol class="tickets"><li><span class="id">F-010</span><span>One vocabulary</span><span class="flag now">building</span></li><li><span class="id">F-011</span><span>Milestones</span><span class="flag">idea</span></li></ol></div>
  </div>
  <div class="demo-row" style="margin-top:var(--s-5)"><span class="toast" role="status">A new next move: approve the plan of F-011</span></div>
</section>

<section id="phone" aria-labelledby="h-p">
  <div class="sh"><h2 id="h-p">On a phone</h2></div>
  <p class="lede">The same screens, one column: the nav becomes a menu, the factory becomes the slice list, the live map becomes a list with no lines, the board stacks by lane.</p>
  <div class="phone"><div class="bar"><a class="brand" href="#">{icon("pan")}<span>Chef</span></a><span class="conn">Live</span><button class="btn quiet sm" type="button">Menu</button></div>
    <div class="pbody"><div class="next"><h3>Approve the plan of F-011</h3><p class="why">4 slices, nothing built until you say yes.</p>{cmd("/chef:approve F-011")}</div>
    <ul class="agents"><li class="agent at-work"><span class="role">QA</span><span class="res"><span class="breath"></span>at work, 2 min</span></li></ul></div></div>
</section>
</main></div>
<script>{JS}
document.querySelector('[data-theme-toggle]').addEventListener('click',()=>{{const b=document.querySelector('[data-set=theme] [data-val='+(root.dataset.theme==='light'?'default':'light')+']');b.click();}});
</script>
</body></html>
"""


import re
html_out = page()
head, _, rest = html_out.partition("<body>")
body, _, tail = rest.partition("<script>")
body = re.sub(r">([^<]*)<", lambda m: ">" + m.group(1).replace("'", "\u2019") + "<", body)
OUT.write_text(head + "<body>" + body + "<script>" + tail, encoding="utf-8")
print("wrote", OUT)
