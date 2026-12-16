"""Writes live-build.html: the Live screen through one whole build (sample). Run: python3 live-build-mockup.py live-build.html"""
import html
import math
import sys
from pathlib import Path

OUT = Path(sys.argv[1])
E = html.escape

# ------------------------------------------------------------------ the sample build of F-011
STATIONS = [("plan", "Plan"), ("tests", "Tests first"), ("build", "Build"), ("verify", "Verify"), ("review", "Review"), ("done", "Done")]
CREW = {   # station: [(key, role, agent, model)]
    "plan": [("planner", "Planner", "planner", "opus")],
    "tests": [("tester", "Tester", "tester", "sonnet")],
    "build": [("builder", "Builder", "builder", "sonnet"), ("fixer", "Build fixer", "build-error-resolver", "haiku")],
    "verify": [("vtester", "Tester", "tester", "sonnet"), ("qa", "QA", "qa", "sonnet")],
    "review": [("security", "Security", "security-reviewer", "opus"), ("code", "Code", "ponytail-review", "sonnet"),
               ("python", "Python", "python-reviewer", "sonnet")],
    "done": [("chef", "Summary and retro", "Chef", "opus")],
}
SLICES = [("S1", "Milestones in the product folder"), ("S2", "Order of the backlog"),
          ("S3", "chef.py next reads the order"), ("S4", "Board lanes by milestone")]

PACKETS = {
    "planner": ("Plan F-011: slices, order, risks, and a model and a reason for each role of the crew.",
                ["features/F-011 (goal, scope, acceptance criteria)", "vision.md", "lessons.md", "toolset.json", "the code"],
                ["nothing is off limits for the planner"], "build/F-011/plan.md", "every required role has an agent and a model"),
    "tester": ("Write failing tests for {s} from the acceptance criteria, before any code.",
               ["the acceptance criteria", "plan.md, slice {s} and its interface", "the existing tests", "toolset.json (unittest)"],
               ["the builder's work", "the diff", "the builder's notes"], "tests/, then reports/{s}-tester.md", "the new tests fail for the right reason, and are committed"),
    "builder": ("Make the failing tests of {s} pass, with the simplest code that works (Ponytail on).",
                ["plan.md, slice {s}", "the failing tests (read only)", "the code", "toolset.json (pattern skills)"],
                ["permission to edit a test: the guard fails the slice if one changes"], "the code, then reports/{s}-builder.md", "every test passes; Result: pass"),
    "builder2": ("Round 2 for {s}: fix what the Python reviewer found.",
                 ["reports/{s}-python.md (the finding)", "plan.md, slice {s}", "the failing tests (read only)", "the code"],
                 ["permission to edit a test"], "the code, then reports/{s}-builder-2.md", "the finding is fixed and every test passes"),
    "vtester": ("Run every test for {s} and add the edge cases the criteria imply.",
                ["the acceptance criteria", "the tests", "how to run them"], ["the builder's notes"], "reports/{s}-verify.md", "all tests pass, edge cases included"),
    "qa": ("Use the running product the way its owner would, against the acceptance criteria of {s}.",
           ["the acceptance criteria", "how to run the product (toolset.json)"], ["the code", "the diff", "the builder's notes"], "reports/{s}-qa.md, with evidence", "each criterion checked by hand: pass or fail"),
    "security": ("Review the diff of {s} for security problems.", ["the diff"], ["the builder's notes"], "reports/{s}-security.md", "Result: pass or fail, with findings"),
    "python": ("Review the diff of {s} as a Python reviewer: defects, not missing abstractions.", ["the diff", "toolset.json"], ["the builder's notes"], "reports/{s}-python.md", "Result: pass or fail, with findings"),
    "chef": ("Write the summary, tokens and retro of F-011; add the lessons.", ["build/F-011/ (plan, reports, the log)"], ["-"], "summary.md, retro.md, lessons.md", "the owner has what they need to sign off"),
}

# Each frame: what the Live screen shows at one moment of the build.
# agents: key -> (status, note); status: work | pass | fail | idle | stopped | call
FRAMES = [
    dict(label="Plan", time="10:02", slice=None, step="plan", rnd=1,
         next=("work", "The planner is writing the plan", "Nothing waits on you."),
         agents={"planner": ("work", "4 min")}, packet=("planner", None),
         rings=["ahead"] * 4, tests=None, guard=None, gates=("ahead", "ahead"),
         events=["10:02 Chef wrote build/F-011/plan.md with the default crew", "10:02 Planner started"],
         tokens={}),
    dict(label="Your yes", time="10:09", slice=None, step="plan", rnd=1,
         next=("you", "Approve the plan and crew of F-011", "4 slices, 2 risks, 8 roles. Nothing is built until you say yes.", "/chef:approve F-011"),
         agents={"planner": ("pass", "7 min, 9,800 tokens")}, packet=("planner", None),
         rings=["ahead"] * 4, tests=None, guard=None, gates=("waits", "ahead"),
         events=["10:09 Planner finished: 4 slices, 2 risks", "10:02 Planner started"],
         tokens={"Planner": 9800}),
    dict(label="Tests first", time="10:21", slice="S1", step="tests", rnd=1,
         next=("work", "The tester is writing failing tests for S1", "From the acceptance criteria only; it never sees the code being built."),
         agents={"planner": ("pass", "9,800 tokens"), "tester": ("work", "5 min")}, packet=("tester", "S1"),
         rings=["tests", "ahead", "ahead", "ahead"], tests=None, guard=None, gates=("yes", "ahead"),
         events=["10:16 Tester started on S1", "10:15 You approved the plan and crew"],
         tokens={"Planner": 9800}),
    dict(label="Build", time="10:34", slice="S1", step="build", rnd=1,
         next=("work", "The builder is making S1's tests pass", "The tests were committed first; the guard watches them."),
         agents={"planner": ("pass", ""), "tester": ("pass", "6 failing tests, committed"), "builder": ("work", "6 min"), "fixer": ("call", "on call if the build breaks")},
         packet=("builder", "S1"), rings=["build", "ahead", "ahead", "ahead"], tests="0 of 6", guard="baseline 4f1c2a0",
         gates=("yes", "ahead"), events=["10:28 Builder started on S1", "10:27 Tester: 6 failing tests, committed as 4f1c2a0"],
         tokens={"Planner": 9800, "Tester": 7200}),
    dict(label="Verify", time="10:52", slice="S1", step="verify", rnd=1,
         next=("work", "S1 is being verified", "The tester runs everything; QA uses the running product."),
         agents={"planner": ("pass", ""), "tester": ("pass", ""), "builder": ("pass", "18 min, 12,400 tokens"), "vtester": ("work", "3 min"), "qa": ("work", "3 min")},
         packet=("qa", "S1"), rings=["verify", "ahead", "ahead", "ahead"], tests="6 of 6", guard="pass: no test changed",
         gates=("yes", "ahead"), events=["10:49 QA started on the running product", "10:49 Tester started verifying", "10:48 Guard passed: no test changed", "10:46 Builder passed, 6 of 6"],
         tokens={"Planner": 9800, "Tester": 7200, "Builder": 12400}),
    dict(label="Review", time="11:03", slice="S1", step="review", rnd=1,
         next=("work", "Three reviewers are reading the diff of S1", "In parallel, each on its own, none of them sees the builder's notes."),
         agents={"planner": ("pass", ""), "tester": ("pass", ""), "builder": ("pass", ""), "vtester": ("pass", "added 2 edge cases"), "qa": ("pass", "4 of 4 criteria"),
                 "security": ("work", "2 min"), "code": ("work", "2 min"), "python": ("work", "2 min")},
         packet=("python", "S1"), rings=["review", "ahead", "ahead", "ahead"], tests="8 of 8", guard="pass",
         gates=("yes", "ahead"), events=["11:01 Three reviewers started", "11:00 QA passed: 4 of 4 criteria", "10:58 Tester passed: 8 of 8, with 2 edge cases"],
         tokens={"Planner": 9800, "Tester": 10100, "Builder": 12400, "QA": 5300}),
    dict(label="A check fails", time="11:07", slice="S1", step="review", rnd=1, back=True,
         next=("work", "Back to Build: round 2 of S1", "The Python reviewer's finding becomes the builder's next task."),
         agents={"planner": ("pass", ""), "tester": ("pass", ""), "builder": ("pass", ""), "vtester": ("pass", ""), "qa": ("pass", ""),
                 "security": ("pass", "no findings"), "code": ("pass", "simple enough"), "python": ("fail", "no check on an empty order")},
         packet=("python", "S1"), rings=["review", "ahead", "ahead", "ahead"], tests="8 of 8", guard="pass",
         problems=[("open", "Python reviewer: an empty order is not checked (round 1)")],
         gates=("yes", "ahead"), events=["11:07 Python reviewer failed: an empty order is not checked", "11:06 Code reviewer passed", "11:05 Security reviewer passed"],
         tokens={"Planner": 9800, "Tester": 10100, "Builder": 12400, "QA": 5300, "Reviewers": 6900}),
    dict(label="Round 2", time="11:15", slice="S1", step="build", rnd=2, back=True,
         next=("work", "The builder is fixing the finding, round 2", "Then verify and review run again."),
         agents={"planner": ("pass", ""), "tester": ("pass", ""), "builder": ("work", "round 2, 4 min"), "fixer": ("call", "on call"),
                 "vtester": ("pass", ""), "qa": ("pass", ""), "security": ("pass", ""), "code": ("pass", ""), "python": ("fail", "")},
         packet=("builder2", "S1"), rings=["build", "ahead", "ahead", "ahead"], tests="8 of 8", guard="pass",
         problems=[("open", "Python reviewer: an empty order is not checked (round 1)")],
         gates=("yes", "ahead"), events=["11:11 Builder started round 2 with the review report", "11:07 Python reviewer failed"],
         tokens={"Planner": 9800, "Tester": 10100, "Builder": 12400, "QA": 5300, "Reviewers": 6900}),
    dict(label="S1 done", time="11:41", slice="S2", step="tests", rnd=1,
         next=("work", "S1 is done and committed; S2 starts with its tests", "One slice at a time: S2's tester starts from its criteria."),
         agents={"planner": ("pass", ""), "tester": ("work", "S2, 3 min")}, packet=("tester", "S2"),
         rings=["done", "tests", "ahead", "ahead"], tests=None, guard=None,
         problems=[("fixed", "Python reviewer: an empty order is not checked, fixed in round 2")],
         gates=("yes", "ahead"), events=["11:38 Tester started on S2", "11:37 S1 committed: 3 files, 9 tests", "11:36 Review round 2: all passed"],
         tokens={"Planner": 9800, "Tester": 13900, "Builder": 16100, "QA": 8000, "Reviewers": 11600}),
    dict(label="A gap", time="12:10", slice="S2", step="build", rnd=1,
         next=("you", "A point nobody decided pauses S2", "Who may reorder the backlog: Chef, or only you? The builder stopped instead of deciding.", "/chef:discover F-011"),
         agents={"planner": ("pass", ""), "tester": ("pass", "5 failing tests"), "builder": ("stopped", "stopped: an undecided point")},
         packet=("builder", "S2"), rings=["done", "paused", "ahead", "ahead"], tests="2 of 5", guard="pass",
         problems=[("gap", "Q-006 Who can reorder the backlog? S2 is paused")],
         gates=("yes", "ahead"), events=["12:10 Chef recorded the gap as Q-006; S2 paused", "12:09 Builder stopped: who may reorder the backlog?"],
         tokens={"Planner": 9800, "Tester": 16800, "Builder": 19900, "QA": 8000, "Reviewers": 11600}),
    dict(label="S4 review", time="14:22", slice="S4", step="review", rnd=1,
         next=("work", "The last slice is in review", "Q-006 was settled by D-007; S2 and S3 are done."),
         agents={"planner": ("pass", ""), "tester": ("pass", ""), "builder": ("pass", ""), "vtester": ("pass", ""), "qa": ("pass", "with screenshots"),
                 "security": ("pass", ""), "code": ("work", "1 min"), "python": ("work", "1 min")},
         packet=("python", "S4"), rings=["done", "done", "done", "review"], tests="27 of 27", guard="pass",
         problems=[("fixed", "Q-006 settled by D-007: only you set the order; Chef may suggest")],
         gates=("yes", "ahead"), events=["14:21 Security reviewer passed S4", "14:20 Reviewers started on S4", "14:18 QA passed S4, with screenshots"],
         tokens={"Planner": 9800, "Tester": 31200, "Builder": 38500, "QA": 17900, "Reviewers": 24300}),
    dict(label="Your sign-off", time="14:40", slice=None, step="done", rnd=1,
         next=("you", "Sign off F-011", "4 slices, 27 tests, 1 fix round, 1 gap; 131,000 tokens. The summary and retro are ready.", "/chef:approve F-011"),
         agents={"planner": ("pass", ""), "tester": ("pass", ""), "builder": ("pass", ""), "vtester": ("pass", ""), "qa": ("pass", ""),
                 "security": ("pass", ""), "code": ("pass", ""), "python": ("pass", ""), "chef": ("pass", "summary, retro, 2 lessons")},
         packet=("chef", None), rings=["done"] * 4, tests="27 of 27", guard="pass",
         gates=("yes", "waits"), events=["14:39 Retro: 2 lessons for lessons.md", "14:37 Summary written", "14:31 S4 passed review"],
         tokens={"Planner": 9800, "Tester": 31200, "Builder": 38500, "QA": 17900, "Reviewers": 33600}),
    dict(label="Shipped", time="14:46", slice=None, step=None, rnd=1, shipped=True,
         next=("you", "Plan the next feature: Board and timeline", "F-011 shipped. F-012 is next in your order.", "/chef:build F-012"),
         agents={}, packet=None, rings=["done"] * 4, tests=None, guard=None,
         gates=("yes", "yes"), events=["14:46 F-011 shipped and committed", "14:45 You signed off F-011"],
         tokens={"Planner": 9800, "Tester": 31200, "Builder": 38500, "QA": 17900, "Reviewers": 33600}),
]

STATUS_WORD = {"work": "at work", "pass": "pass", "fail": "fail", "stopped": "stopped", "call": "on call", "idle": "waiting"}


# ------------------------------------------------------------------ drawing
def arc(cx, cy, r, a0, a1):
    def pt(a):
        t = math.radians(a - 90)
        return cx + r * math.cos(t), cy + r * math.sin(t)
    (x0, y0), (x1, y1) = pt(a0), pt(a1)
    return f"M{x0:.1f} {y0:.1f} A{r} {r} 0 0 1 {x1:.1f} {y1:.1f}"


SEGS = [(8, 82), (98, 172), (188, 262), (278, 352)]
ORDER = ["tests", "build", "verify", "review"]


def ring(cx, cy, state, sid):
    out = []
    for i, (a0, a1) in enumerate(SEGS):
        if state == "done":
            cls = "done"
        elif state in ORDER:
            k = ORDER.index(state)
            cls = "done" if i < k else "now" if i == k else "ahead"
        elif state == "paused":
            cls = "done" if i == 0 else "bad" if i == 1 else "ahead"
        else:
            cls = "ahead"
        out.append(f'<path class="seg {cls}" d="{arc(cx, cy, 20, a0, a1)}"/>')
    word = {"done": "done", "ahead": "ahead", "paused": "paused"}.get(state, state)
    lab = "now" if state in ORDER else word
    return (f'<g role="img" aria-label="{sid}: {word}">{"".join(out)}'
            f'<text class="mono" x="{cx}" y="{cy + 4}" text-anchor="middle">{sid}</text>'
            f'<text class="sub {"live" if state in ORDER else "bad" if state == "paused" else ""}" x="{cx}" y="{cy + 40}" text-anchor="middle">{lab}</text></g>')


def factory(f):
    shipped = 11 if f.get("shipped") else 10
    lessons = 9 if f["label"] in ("Your sign-off", "Shipped") else 7
    queue = [("Board and timeline", "F-012"), ("Factory view", "F-014"), ("Failures come back", "F-013")]
    if not f.get("shipped"):
        queue = [("Milestones", "F-011")] + queue[:2]
    q = "".join(f'<rect class="qi{" now" if i == 0 and not f.get("shipped") else ""}" x="0" y="{18 + i * 30}" width="168" height="24" rx="3"/>'
                f'<text x="8" y="{34 + i * 30}">{t}</text><text class="mono" x="160" y="{34 + i * 30}" text-anchor="end">{fid}</text>'
                for i, (t, fid) in enumerate(queue))
    rings = "".join(ring(250 + i * 66, 52, st, SLICES[i][0]) for i, st in enumerate(f["rings"]))
    gate = f["gates"][1]
    gcls = "waits" if gate == "waits" else "yes" if gate == "yes" else ""
    bars = [52, 61, 44, 39] + ([131 * .4] if f.get("shipped") else [])
    b = "".join(f'<rect class="bar{" last" if i == len(bars) - 1 and f.get("shipped") else ""}" x="{612 + i * 16}" y="{86 - v * .9:.0f}" width="11" height="{v * .9:.0f}"/>' for i, v in enumerate(bars))
    return f"""<svg class="fx" viewBox="0 0 860 112" role="group" aria-label="The factory: queue, loops of F-011, your review, shipped, lessons">
<text class="h" x="0" y="10">Queue</text>{q}
<path class="wire" d="M170 31 C 200 31, 205 52, 226 52"/>
<text class="h" x="226" y="10">Loops{"" if f.get("shipped") else " of F-011"}</text>{rings}
<path class="wire{" live" if f["step"] else ""}" d="M494 52 L 532 52"/>
<g class="gate {gcls}" role="img" aria-label="Your sign-off: {gate}"><rect x="538" y="40" width="24" height="24" rx="2" transform="rotate(45 550 52)"/>
<text class="sub" x="550" y="94" text-anchor="middle">your sign-off</text></g>
<path class="wire" d="M568 52 L 600 52"/>
<text class="h" x="606" y="10">Shipped</text><text class="fig" x="690" y="40" text-anchor="end">{shipped}</text>{b}
<line class="axis" x1="606" x2="700" y1="86" y2="86"/><text class="sub" x="606" y="104">tokens per item</text>
<rect class="brain" x="728" y="18" width="132" height="54" rx="3"/><text class="h" x="740" y="40">Lessons</text><text class="fig sm" x="848" y="62" text-anchor="end">{lessons}</text>
<text class="sub" x="740" y="62">plans read them</text>
</svg>"""


def icon(name):
    paths = {"check": '<path d="m5 12 5 5 9-10"/>', "x": '<path d="M6 6l12 12M18 6 6 18"/>', "stop": '<rect x="7" y="7" width="10" height="10" rx="1"/>',
             "copy": '<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V5a2 2 0 0 1 2-2h8"/>', "alert": '<path d="M12 8v5M12 16.5v.5"/><circle cx="12" cy="12" r="9"/>',
             "pause": '<path d="M9 5v14M15 5v14"/>', "play": '<path d="m7 5 12 7-12 7Z"/>', "step": '<path d="m7 5 8 7-8 7M18 5v14"/>', "back": '<path d="m17 5-8 7 8 7M6 5v14"/>',
             "replay": '<path d="M4 12a8 8 0 1 0 2.3-5.6M4 4v5h5"/>', "pan": '<path d="M3 11h14a5 5 0 0 1-5 5H8a5 5 0 0 1-5-5Z"/><path d="M17 12h4"/>',
             "phone": '<rect x="7" y="3" width="10" height="18" rx="2"/>', "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2"/>'}
    return f'<svg class="i" viewBox="0 0 24 24" aria-hidden="true">{paths[name]}</svg>'


def agent_card(key, role, agent, model, f):
    st, note = f["agents"].get(key, ("idle", ""))
    ic = {"pass": icon("check"), "fail": icon("x"), "stopped": icon("stop")}.get(st, "")
    res = '<span class="breath" aria-hidden="true"></span>' if st == "work" else ic
    return (f'<li class="ag {st}"><span class="role">{role}</span><span class="who">{agent}, {model}</span>'
            f'<span class="res">{res}{STATUS_WORD[st]}{": " + E(note) if note else ""}</span></li>')


def line(f):
    cols = []
    idx = [k for k, _ in STATIONS].index(f["step"]) if f["step"] else 99
    g1, g2 = f["gates"]
    gate = lambda st, name: f'<li class="gatecol {st}" aria-label="{name}: {"waits on you" if st == "waits" else "yes" if st == "yes" else "ahead"}"><span class="dia" aria-hidden="true"></span><span class="gl">{name}</span><span class="gs">{"waits on you" if st == "waits" else "yes" if st == "yes" else ""}</span></li>'
    for i, (k, name) in enumerate(STATIONS):
        cls = "here" if i == idx else "done" if i < idx or f.get("shipped") else "ahead"
        cards = "".join(agent_card(*c, f) for c in CREW[k])
        cur = ' aria-current="step"' if cls == "here" else ""
        cols.append(f'<li class="st {cls}"{cur}><h4>{name}</h4><ul class="ags">{cards}</ul></li>')
        if k == "plan":
            cols.append(gate(g1, "Your yes"))
    cols.append(gate(g2, "Your sign-off"))
    back = (f'<div class="back" aria-label="A failed check goes back to Build"><span>{"round 2: " if f["rnd"] > 1 else ""}a failed check goes back to Build with its report</span></div>'
            if f.get("back") else "")
    return f'<div class="lineframe"><div class="chefbar"><b>Chef</b><span>the orchestrator: one fresh agent per task, each with its handoff packet</span></div><ol class="line">{"".join(cols)}</ol>{back}</div>'


def packet(f):
    if not f["packet"]:
        return '<div class="packet empty"><h3>Handoff packet</h3><p class="muted">No agent at work. The next plan starts from the queue and the lessons.</p></div>'
    key, s = f["packet"]
    task, reads, never, writes, done = PACKETS[key]
    sub = lambda x: x.replace("{s}", s or "")
    role = {"builder2": "Builder"}.get(key, next((r for st in CREW.values() for kk, r, *_ in st if kk == key), key))
    li = lambda xs: "".join(f"<li>{E(sub(x))}</li>" for x in xs)
    return f"""<div class="packet"><h3>Handoff packet <span class="id">build/F-011/tasks/{(s or 'F-011')}-{key.rstrip('2')}.md</span></h3>
<p class="task"><b>{role}</b>: {E(sub(task))}</p>
<dl><dt>Reads</dt><dd><ul>{li(reads)}</ul></dd><dt>Never reads</dt><dd><ul>{li(never)}</ul></dd><dt>Writes</dt><dd>{E(sub(writes))}</dd><dt>Done when</dt><dd>{E(sub(done))}</dd></dl></div>"""


def side(f):
    out = ['<div class="side">']
    facts = []
    if f["tests"]:
        facts.append(f'<div class="fact"><b>{f["tests"]}</b><span>tests passing</span></div>')
    if f["guard"]:
        facts.append(f'<div class="fact"><b class="sm">{E(f["guard"])}</b><span>test guard</span></div>')
    facts.append(f'<div class="fact"><b>{f["rnd"]}</b><span>round</span></div>')
    out.append(f'<div class="facts">{"".join(facts)}</div>')
    if f.get("problems"):
        out.append('<h3>Problems</h3><ul class="probs">' + "".join(
            f'<li class="{k}">{icon("check") if k == "fixed" else icon("alert")}<span>{E(t)}</span></li>' for k, t in f["problems"]) + "</ul>")
    tok = f["tokens"]
    if tok:
        top = max(tok.values())
        rows = "".join(f'<div class="hbar"><span>{r}</span><span class="track"><span class="fill" style="--w:{v / top * 100:.0f}%"></span></span><span class="v">{v:,}</span></div>' for r, v in tok.items())
        out.append(f'<h3>Tokens by role</h3><p class="muted sm">{sum(tok.values()):,} in all</p>{rows}')
    out.append('<h3>Last events</h3><ol class="events">' + "".join(
        f'<li><time>{e[:5]}</time><span>{E(e[6:])}</span></li>' for e in f["events"]) + "</ol></div>")
    return "".join(out)


def nextmove(f):
    kind, title, why, *cmd = f["next"]
    c = (f'<span class="cmd big"><code>{cmd[0]}</code><button type="button" class="btn quiet sm" data-copy="{cmd[0]}">{icon("copy")}<span>Copy</span></button></span>' if cmd else "")
    return f'<div class="next {"yours" if kind == "you" else "working"}"><h3>{E(title)}</h3><p class="why">{E(why)}</p>{c}</div>'


def frame(i, f):
    sl = f["slice"]
    sname = dict(SLICES).get(sl, "")
    where = (f"{sl} {sname}, round {f['rnd']}" if sl else "shipped" if f.get("shipped") else "the plan" if f["step"] == "plan" else "the sign-off")
    flag = '<span class="flag done">shipped</span>' if f.get("shipped") else '<span class="flag now">building</span>'
    return f"""<section class="frame" data-i="{i}" aria-label="Moment {i + 1} of {len(FRAMES)}: {f['label']}">
<header class="ihead"><div><h2>Milestones and an explicit order <span class="id">F-011</span></h2>
<p class="meta">{flag}<span>{E(where)}</span><span class="mono">{f['time']}</span><span class="flag sample">sample</span></p></div></header>
{nextmove(f)}
<h3 class="sr">The factory</h3>{factory(f)}
<h3 class="sr">The line</h3>{line(f)}
<div class="lower">{packet(f)}{side(f)}</div>
</section>"""


CSS = r"""
/* Hallmark · shape: app screen · genre: tool · theme: custom (Chef, recipe book) · states: 4 · contrast: pass · data: sample · v2.0.0 */
/* Critique: the Live screen through one whole build; the line of stations is the second signature after the factory. */
/* Waivers: 38iii, an id after a title is muted mono by decision (titles first, ids after). */
*,*::before,*::after{box-sizing:border-box}
html,body{margin:0;overflow-x:clip;background:var(--paper);color:var(--ink)}
body{font:var(--w-regular) var(--t-base)/1.55 var(--face-text);font-variant-numeric:tabular-nums;-webkit-font-smoothing:antialiased}
h1,h2,h3,h4{margin:0;font-family:var(--face-display);font-weight:var(--w-bold);line-height:1.2;text-wrap:balance;overflow-wrap:break-word;min-width:0}
h2{font-size:var(--t-xl)} h3{font-size:var(--t-md)} h4{font-size:var(--t-base)}
p{margin:0;max-width:var(--measure)}
code,.id,.mono{font-family:var(--face-mono);font-size:var(--t-xs)}
.id{color:var(--ink-2);font-weight:var(--w-regular)}
.muted{color:var(--ink-2)} .sm{font-size:var(--t-sm)}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
:focus-visible{outline:2px solid var(--ink);outline-offset:2px;border-radius:var(--radius-s)}
.i{width:16px;height:16px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round;flex:none}
.top{position:sticky;top:0;z-index:5;background:var(--paper-2);border-bottom:1px solid var(--rule)}
.bar{display:flex;align-items:center;gap:var(--s-5);max-width:var(--page);margin:0 auto;padding:0 var(--s-6);min-height:56px}
.brand{display:flex;align-items:center;gap:var(--s-2);font-family:var(--face-display);font-weight:var(--w-bold);font-size:var(--t-md);color:var(--ink);text-decoration:none}
.brand .i{width:22px;height:22px}
.nav{display:flex;gap:var(--s-1);margin:0;padding:0;list-style:none}
.nav a{display:flex;align-items:center;gap:var(--s-2);min-height:40px;padding:0 var(--s-3);text-decoration:none;color:var(--ink-2);font-weight:var(--w-medium);font-size:var(--t-sm);border-bottom:2px solid transparent}
.nav a[aria-current="page"]{color:var(--ink);border-bottom-color:var(--ink)}
.count{min-width:20px;padding:0 var(--s-2);border-radius:10px;background:var(--copper);color:var(--on-copper);font-size:var(--t-xs);font-weight:var(--w-bold);line-height:20px;text-align:center}
.conn{margin-left:auto;color:var(--basil);font-weight:var(--w-medium);font-size:var(--t-sm)}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:var(--s-2);min-height:36px;padding:0 var(--s-4);border-radius:var(--radius-m);border:1px solid var(--rule-strong);background:transparent;color:var(--ink);font:var(--w-medium) var(--t-sm) var(--face-text);cursor:pointer;transition:background-color var(--dur-micro) var(--ease-out)}
.btn:hover{background:var(--paper-3)} .btn:active{transform:translateY(1px)}
.btn.quiet{border-color:transparent;color:var(--ink-2)} .btn:disabled{opacity:.45;cursor:not-allowed} .btn.sm{min-height:32px;padding:0 var(--s-3);font-size:var(--t-xs)}
.cmd{display:inline-flex;align-items:center;gap:var(--s-1);flex-wrap:wrap}
.cmd code{padding:var(--s-1) var(--s-3);border-radius:var(--radius-s);background:var(--paper-3)}
.cmd.big code{font-size:var(--t-md);font-weight:var(--w-bold);padding:var(--s-2) var(--s-4)}
.flag{display:inline-flex;align-items:center;padding:1px var(--s-2);border-radius:var(--radius-s);font-size:var(--t-xs);font-weight:var(--w-medium);background:var(--paper-3);color:var(--ink-2)}
.flag.now{background:var(--basil-wash);color:var(--basil)} .flag.done{color:var(--ink)}
.flag.sample{background:transparent;border:1px dashed var(--rule-strong)}

.page{max-width:var(--page);margin:0 auto;padding:var(--s-6) var(--s-6) var(--s-8)}
.intro{display:grid;gap:var(--s-2);margin-bottom:var(--s-5)}
.player{position:sticky;top:57px;z-index:4;display:grid;gap:var(--s-3);padding:var(--s-3) 0;background:var(--paper);border-bottom:1px solid var(--rule);margin-bottom:var(--s-5)}
.controls{display:flex;flex-wrap:wrap;align-items:center;gap:var(--s-2)}
.controls .pos{margin-left:auto;font-family:var(--face-mono);font-size:var(--t-xs);color:var(--ink-2)}
.moments{display:flex;flex-wrap:wrap;gap:var(--s-1);margin:0;padding:0;list-style:none}
.moments button{min-height:32px;padding:0 var(--s-3);border:1px solid var(--rule);border-radius:var(--radius-s);background:transparent;color:var(--ink-2);font:var(--w-medium) var(--t-xs) var(--face-text);cursor:pointer;transition:border-color var(--dur-micro) var(--ease-out),color var(--dur-micro) var(--ease-out)}
.moments button:hover{color:var(--ink)}
.moments button[aria-current="true"]{border-color:var(--ink);color:var(--ink)}
.js .frame{display:none} .js .frame.on{display:block;animation:fade var(--dur-medium) var(--ease-out)}
.frame{padding-bottom:var(--s-7)} .frame+.frame{border-top:1px solid var(--rule);padding-top:var(--s-6)}
@keyframes fade{from{opacity:0}}
.ihead{margin-bottom:var(--s-4)}
.meta{display:flex;flex-wrap:wrap;align-items:center;gap:var(--s-3);margin-top:var(--s-2);font-size:var(--t-sm);color:var(--ink-2)}
.next{display:grid;gap:var(--s-2);padding:var(--s-4) var(--s-5);border:1px solid var(--basil);border-radius:var(--radius-m);margin-bottom:var(--s-5)}
.next.yours{border-color:var(--copper)}
.next .why{color:var(--ink-2)}

.fx{width:100%;height:auto;display:block;margin-bottom:var(--s-5);font-family:var(--face-text);font-size:12px}
.fx text{fill:var(--ink)}
.fx .h{font-family:var(--face-display);font-weight:var(--w-bold);font-size:13px}
.fx .sub{fill:var(--ink-2);font-size:11px} .fx .sub.live{fill:var(--basil)} .fx .sub.bad{fill:var(--tomato)}
.fx .mono{fill:var(--ink-2);font-family:var(--face-mono);font-size:11px}
.fx .fig{font-family:var(--face-display);font-weight:var(--w-bold);font-size:26px} .fx .fig.sm{font-size:20px}
.fx .qi{fill:none;stroke:var(--rule)} .fx .qi.now{stroke:var(--basil)}
.fx .seg{fill:none;stroke-width:4;stroke-linecap:round}
.fx .seg.done{stroke:var(--rule-strong)} .fx .seg.ahead{stroke:var(--rule)} .fx .seg.bad{stroke:var(--tomato)}
.fx .seg.now{stroke:var(--basil);stroke-dasharray:5 4;animation:flow 1.4s linear infinite}
.fx .wire{fill:none;stroke:var(--rule-strong);stroke-width:1.5}
.fx .wire.live{stroke:var(--basil);stroke-dasharray:5 5;animation:flow 1.4s linear infinite}
.fx .gate rect{fill:none;stroke:var(--rule-strong);stroke-width:1.5}
.fx .gate.waits rect{fill:var(--copper-wash);stroke:var(--copper)} .fx .gate.yes rect{fill:var(--ink);stroke:var(--ink)}
.fx .bar{fill:var(--rule-strong)} .fx .bar.last{fill:var(--ink)} .fx .axis{stroke:var(--rule)}
.fx .brain{fill:var(--paper-2);stroke:var(--rule)}
@keyframes flow{to{stroke-dashoffset:-18}}

.lineframe{display:grid;margin-bottom:var(--s-6)}
.chefbar{display:flex;flex-wrap:wrap;align-items:baseline;gap:var(--s-3);padding:var(--s-2) var(--s-4);border:1px solid var(--rule-strong);border-radius:var(--radius-m);background:var(--paper-2);font-size:var(--t-sm)}
.chefbar b{font-family:var(--face-display);font-size:var(--t-base)} .chefbar span{color:var(--ink-2)}
.line{display:grid;grid-template-columns:minmax(0,1fr) 72px repeat(5,minmax(0,1fr)) 72px;margin:0;padding:0;list-style:none}
.st{display:grid;align-content:start;gap:var(--s-2);padding:var(--s-4) var(--s-2) 0;border-top:3px solid var(--rule);margin-top:var(--s-4);position:relative}
.st.done{border-top-color:var(--rule-strong)} .st.here{border-top-color:var(--basil)}
.st h4{font-size:var(--t-sm)} .st.here h4{color:var(--basil)} .st.ahead h4{color:var(--ink-2);font-weight:var(--w-medium)}
.ags{display:grid;gap:var(--s-2);margin:0;padding:0;list-style:none}
.ag{position:relative;display:grid;gap:2px;padding:var(--s-2) var(--s-3);border:1px solid var(--rule);border-radius:var(--radius-s);font-size:var(--t-xs);background:var(--paper)}
.ag .role{font-size:var(--t-sm);font-weight:var(--w-medium)}
.ag .who{color:var(--ink-2);font-family:var(--face-mono)}
.ag .res{display:inline-flex;align-items:flex-start;gap:var(--s-1);color:var(--ink-2)}
.ag .res .i{width:14px;height:14px;margin-top:2px}
.ag.idle{border-style:dashed;opacity:.75}
.ag.work{border-color:var(--basil)} .ag.work .res{color:var(--basil)}
.ag.pass .res{color:var(--ink)}
.ag.fail,.ag.stopped{border-color:var(--tomato)} .ag.fail .res,.ag.stopped .res{color:var(--tomato)}
.ag.call .res{color:var(--ink-2)}
.st.here::after{content:"";position:absolute;left:var(--s-4);top:calc(-1 * var(--s-4) - 3px);height:var(--s-4);width:2px;background:repeating-linear-gradient(to bottom,var(--basil) 0 4px,transparent 4px 8px);background-size:2px 8px;animation:drop 1s linear infinite}
@keyframes drop{to{background-position:0 8px}}
.breath{width:8px;height:8px;margin-top:4px;border-radius:50%;background:var(--basil);flex:none;animation:breathe 2.4s ease-in-out infinite}
@keyframes breathe{50%{opacity:.35}}
.gatecol{display:grid;justify-items:center;align-content:start;gap:var(--s-1);padding-top:var(--s-6);margin-top:var(--s-4);border-top:3px dotted var(--rule);text-align:center;font-size:var(--t-xs);color:var(--ink-2)}
.gatecol .dia{width:18px;height:18px;transform:rotate(45deg);border:1.5px solid var(--rule-strong);border-radius:2px}
.gatecol.waits .dia{background:var(--copper-wash);border-color:var(--copper)} .gatecol.waits{color:var(--copper);border-top-color:var(--copper)}
.gatecol.yes .dia{background:var(--ink);border-color:var(--ink);color:var(--paper)} .gatecol.yes{color:var(--ink)}
.gl{font-weight:var(--w-medium);margin-top:var(--s-2)}
.back{margin:var(--s-3) 0 0 calc((100% - 144px) / 6 * 2 + 72px);width:calc((100% - 144px) / 6 * 3);padding:var(--s-2) 0 0;border-top:1.5px dashed var(--tomato);font-size:var(--t-xs);color:var(--tomato);text-align:center}

.lower{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:var(--s-6)}
.packet{display:grid;gap:var(--s-3);align-content:start}
.packet .task{max-width:none}
.packet dl{display:grid;grid-template-columns:110px minmax(0,1fr);gap:var(--s-2) var(--s-4);margin:0;font-size:var(--t-sm)}
.packet dt{color:var(--ink-2)} .packet dd{margin:0}
.packet dd ul{margin:0;padding-left:var(--s-4)}
.side{display:grid;gap:var(--s-3);align-content:start}
.facts{display:flex;flex-wrap:wrap;gap:var(--s-6)}
.fact{display:grid;gap:2px} .fact b{font-family:var(--face-display);font-size:var(--t-lg);line-height:1.1} .fact b.sm{font-family:var(--face-mono);font-size:var(--t-sm);font-weight:var(--w-medium)}
.fact span{color:var(--ink-2);font-size:var(--t-xs)}
.side h3{font-size:var(--t-base);margin-top:var(--s-2)}
.probs{margin:0;padding:0;list-style:none;display:grid;gap:var(--s-1)}
.probs li{display:grid;grid-template-columns:20px minmax(0,1fr);gap:var(--s-1);font-size:var(--t-sm)}
.probs li.open,.probs li.gap{color:var(--tomato)} .probs li.fixed{color:var(--ink-2)}
.hbar{display:grid;grid-template-columns:84px minmax(0,1fr) 64px;gap:var(--s-3);align-items:center;font-size:var(--t-sm)}
.hbar .track{height:8px} .hbar .fill{display:block;height:100%;width:var(--w);background:var(--rule-strong);border-radius:0 2px 2px 0}
.hbar .v{text-align:right;font-family:var(--face-mono);font-size:var(--t-xs)}
.events{margin:0;padding:0;list-style:none;font-size:var(--t-sm)}
.events li{display:grid;grid-template-columns:48px minmax(0,1fr);gap:var(--s-3);padding:var(--s-1) 0;border-top:1px solid var(--rule)}
.events li:first-child{animation:slidein var(--dur-medium) var(--ease-out)}
.events time{font-family:var(--face-mono);font-size:var(--t-xs);color:var(--ink-2)}
@keyframes slidein{from{opacity:0;transform:translateY(-6px)}}

@media (max-width:1000px){
  .line{grid-template-columns:minmax(0,1fr)} .st,.gatecol{margin-top:var(--s-3)}
  .gatecol{grid-template-columns:18px auto auto;justify-content:start;justify-items:start;align-items:center;padding-top:var(--s-3);gap:var(--s-3)}
  .gl{margin-top:0} .ags{grid-template-columns:repeat(auto-fill,minmax(180px,1fr))}
  .st.here::after{display:none} .back{margin-left:0;width:100%}
  .lower{grid-template-columns:minmax(0,1fr)}
}
@media (max-width:640px){ .bar{padding:0 var(--s-4)} .nav{display:none} .page{padding:var(--s-5) var(--s-4)} .packet dl{grid-template-columns:minmax(0,1fr)} .player{top:53px} }
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none !important;transition-duration:1ms !important}}
"""

JS = r"""
const root=document.documentElement;root.classList.add('js');
const frames=[...document.querySelectorAll('.frame')],moms=[...document.querySelectorAll('.moments button')];
const pos=document.querySelector('.pos'),playBtn=document.querySelector('[data-act=play]');
const still=matchMedia('(prefers-reduced-motion: reduce)').matches;
let i=0,timer=null;
function show(n){i=(n+frames.length)%frames.length;frames.forEach((f,k)=>f.classList.toggle('on',k===i));
  moms.forEach((b,k)=>b.setAttribute('aria-current',String(k===i)));pos.textContent='moment '+(i+1)+' of '+frames.length;}
function play(on){clearInterval(timer);timer=null;if(on){timer=setInterval(()=>{if(i===frames.length-1)play(false);else show(i+1);},3800);}
  playBtn.querySelector('span').textContent=timer?'Pause':'Play';playBtn.setAttribute('aria-pressed',String(!!timer));}
document.querySelector('.controls').addEventListener('click',e=>{const b=e.target.closest('[data-act]');if(!b)return;const a=b.dataset.act;
  if(a==='play')play(!timer);if(a==='next'){play(false);show(i+1);}if(a==='prev'){play(false);show(i-1);}if(a==='replay'){show(0);play(true);}});
moms.forEach((b,k)=>b.addEventListener('click',()=>{play(false);show(k);}));
document.addEventListener('keydown',e=>{if(e.key==='ArrowRight'){play(false);show(i+1);}if(e.key==='ArrowLeft'){play(false);show(i-1);}});
document.addEventListener('click',e=>{const b=e.target.closest('[data-copy]');if(!b)return;navigator.clipboard&&navigator.clipboard.writeText(b.dataset.copy);
  const s=b.querySelector('span');if(s){s.textContent='Copied';setTimeout(()=>s.textContent='Copy',1400);}});
document.querySelector('[data-theme-toggle]').addEventListener('click',()=>{root.dataset.theme=root.dataset.theme==='light'?'dark':'light';});
const q=new URLSearchParams(location.search).get('m');show(q?Number(q)-1:0);if(!still&&!q)play(true);
"""


def page():
    moments = "".join(f'<li><button type="button" aria-current="false">{E(f["label"])}</button></li>' for f in FRAMES)
    frames = "\n".join(frame(i, f) for i, f in enumerate(FRAMES))
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Chef Live screen: a build from plan to shipped</title>
<meta name="description" content="Chef's Live screen through one whole build: the factory, the line of build stations, the agents at work and their handoff packets.">
<link rel="stylesheet" href="tokens.css"><style>{CSS}</style></head>
<body>
<header class="top"><div class="bar"><a class="brand" href="system.html">{icon("pan")}<span>Chef</span></a>
<nav aria-label="Screens"><ul class="nav"><li><a href="system.html#inbox">Inbox <span class="count">1</span></a></li><li><a href="#" aria-current="page">Live</a></li>
<li><a href="system.html#board">Board</a></li><li><a href="system.html#roadmap">Roadmap</a></li><li><a href="system.html#decisions">Decisions</a></li></ul></nav>
<span class="conn" role="status">Live</span><button class="btn quiet sm" type="button" aria-label="Switch light or dark" data-theme-toggle>{icon("sun")}</button></div></header>
<main class="page">
<div class="intro"><h1 class="sr">Live</h1><p class="muted">A mockup of the Live screen through one whole build of F-011, from the plan to shipped. Every agent, round and number is sample. Play it, or pick a moment.</p></div>
<div class="player"><div class="controls">
<button class="btn sm" type="button" data-act="prev" aria-label="Previous moment">{icon("back")}</button>
<button class="btn sm" type="button" data-act="play" aria-pressed="false">{icon("play")}<span>Play</span></button>
<button class="btn sm" type="button" data-act="next" aria-label="Next moment">{icon("step")}</button>
<button class="btn sm quiet" type="button" data-act="replay">{icon("replay")}<span>Replay</span></button>
<span class="pos" aria-live="polite">moment 1 of {len(FRAMES)}</span></div>
<ol class="moments" aria-label="Moments of the build">{moments}</ol></div>
{frames}
</main>
<script>{JS}</script>
</body></html>
"""


OUT.write_text(page(), encoding="utf-8")
print("wrote", OUT)
