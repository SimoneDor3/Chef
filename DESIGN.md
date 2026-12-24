# Chef: design

Status: **approved by the owner on 2026-11-17**; the orchestrator refactor approved on 2026-12-06.
Being built; see the roadmap at the end.

Every word here is the one in [Chef's glossary](CHEF-GLOSSARY.md), used alike in commands, stored
files, docs, agents and the dashboard. A unit test keeps the words it replaces from coming back.

## The next Chef (draft, waiting for the owner)

Agreed as a direction on 2026-12-24. The rest of this document describes 0.7.1, tagged `v0.7.1`, until the
owner approves the draft and the old parts are removed.

- **Chef is one skill**, `next/chef/SKILL.md`; the plugin is only its box. Its main job is deciding the next
  move with the owner: it proposes, starts what is decided and can be undone, calls the owner for the rest,
  and disagrees.
- **Four stages**: plan, build, review, deploy, plus later. A label says whose turn it is.
- **Memory** is the project's tracker and a few files in its repository; Chef keeps them.
- **Done means shown**: every check in the plan has proof before review. Screenshots for what stays still, a live
  test for behaviour, a recording or the owner's own try for movement, and a list of what was not checked.
- **Hiring**: the standard Claude Code crew first, then agents already in the project, then one specialist from
  ECC, copied into the project after the owner's yes. ECC is a pinned list to pick from, not an installed plugin.
  The model is chosen for each job, the cheapest that fits.
- **Ponytail** is used for all code; Matt Pocock's skills give the method for each kind of job.
- **Not in the first version**: a dashboard, `chef.py`, and starting work while no session is open.
- **Stable** when, of 10 moves proposed on a real product, the owner agrees with at least 8 or is convinced by
  them, and no serious problem gets past review.

## What Chef is

Chef guides one person, working with Claude Code, from a product idea to a shipped and
maintained product. Think of a home cook following a recipe book: you prepare the base first
(the MVP), then add the sides one at a time (features), at your own pace. The bundled plugins and
the catalogue are the drawer of kitchen tools. Chef is the recipe book and the head cook: it hands
each task to the right cook and has the dish tasted by someone who did not cook it.

## Principles

1. **Guided, never autopilot.** Chef always knows the current stage, does the work, shows the
   result and proposes the next move. Only the owner approves.
2. **One conversation can carry the whole flow**, but nothing lives only in the conversation.
   Every step is written to small files, so any new session resumes with "continue".
3. **Visual from the first minute.** A dashboard exists from the first step. `chef.py serve` shows it
   live on the owner's machine (localhost only), updating the moment any product file or activity
   changes; `chef.py dashboard` writes the same page as a static snapshot. Never hosted anywhere.
4. **MVP first, then feature by feature.** Incremental work only starts once a base exists.
5. **Hard stop before code.** No product code until the MVP is settled and its design approved.
   Every other step can warn instead of block.
6. **Precise.** Each agent gets one task and only the files and facts it needs (a handoff packet),
   never the whole conversation.
7. **Token-efficient.** The strongest model only where judgement matters; everything else is chosen
   per task. Workers write terse (caveman), code stays simple (Ponytail). Tokens are logged per
   agent, so a tool that does not save stays on trial or goes.
8. **Independent checks.** Whoever checks the work never sees how it was built: tests come from the
   acceptance criteria before any code, QA tests the running product, the builder never edits a test.
9. **Self-improving.** Every build ends with a short retro. Its lessons feed the next plan, and
   lessons about Chef itself become proposals for the owner.

## Starting a session

Every session starts with `/chef:start`. With no option it looks at the repository and recommends one:

| Option | When | Does |
|---|---|---|
| `new` | no product folder, no code | dependencies, settings, product folder, then `/chef:vision` |
| `adopt` | code exists, no product folder | the adoption flow below, for a project already under way |
| `continue` | a product folder exists | a one-screen recap from the last session note and `next`, then starts the next move |

`chef.py detect` makes the call: a product folder means `continue`; source files or a package
manifest outside it mean `adopt`; otherwise `new`.

## Adopting a project already under way

The existing code is the MVP, already shipped. Chef reads it, drafts, and the owner corrects:

1. Read the code (`codebase-onboarding`, or codegraph when installed). `chef.py scan` lists the stack
   it can see from manifest files.
2. Draft `vision.md` from the README, docs and code, section by section, owner correcting.
3. Write `toolset.json` from the stack, and propose missing skills (see Skills).
4. Record what already works as MVP features, with acceptance criteria describing today's behaviour.
5. Turn existing notes (TODOs, issues, docs) into questions, proposed decisions and later ideas.
6. `chef.py adopt --reason "..."` marks the MVP `shipped` without the build loop. It needs the vision
   filled in and `toolset.json`; the reason and date are kept in `product.json`.
7. `/chef:design system` writes the design system from the look the product already has.

From there every change goes through the normal feature flow. A product folder that already holds
older notes is initialised with `init --keep`: Chef adds only the files that are missing.

## Moving an old product folder over

A product folder written by an earlier Chef uses older words. Until it is moved, every command but
`/chef:start` stops and says to run it. `/chef:start` lists every change (`chef.py move-over`) and
applies them in one commit only on the owner's yes (`chef.py move-over --yes`), then runs `check`:

- stages take their new names, and the old folders and files become `checklists/`, each file titled
  Checklist unless the owner gave it a title of its own;
- each `### F-NNN.n` section stays an item; a feature with a flat list of acceptance criteria gets
  one item holding them all; a running build keeps its ids;
- a question that names a feature keeps it, every other one goes to the MVP. `next` then proposes a
  short interview that sorts those still open: stays in the MVP, goes to a feature, or dropped.

Session notes, the activity log and past build reports stay as written. Old lines of the activity log
are read and counted together with new ones.

## The flow

```
/chef:start [new | adopt | continue]
/chef:vision <brief>
   └─▶ /chef:explore mvp ─▶ /chef:shape mvp     (features labelled MVP or later, cut into items)
          └─▶ /chef:approve mvp            (settled: every item has acceptance criteria)
                 └─▶ /chef:design system ─▶ /chef:design mvp
                        └─▶ /chef:approve mvp        (designed)
                               └─▶ /chef:build mvp   (plan ▶ your yes ▶ build loop, item by item)
                                      └─▶ shipped. From here, feature by feature:
/chef:idea <text> ─▶ /chef:explore <feature> ─▶ shape ─▶ approve ─▶ design ─▶ approve ─▶ build ─▶ shipped
                                                        (no screens: approve ─▶ build)
/chef:bug <text>  ─▶ build (unless the fix changes a decided behaviour: then it becomes an idea)
during a build, an open question ─▶ /chef:explore <feature> ─▶ the paused item resumes
```

The MVP (the first milestone, id `mvp`) and each feature move through these stages:

`idea → exploring → shaping → settled → designing → designed → building → shipped`

Starting `/chef:explore`, `/chef:shape`, `/chef:design` or `/chef:build` moves the MVP or a feature
into the working stage (`exploring`, `shaping`, `designing`, `building`); the owner running the
command is the approval. `/chef:approve` makes the other moves (`settled`, `designed`, `shipped`).
Every move is checked by `chef.py` and refused, with the reason, if something required is missing.
Features labelled MVP travel with the MVP and have no stage of their own.

A feature with no screens (`Screens: no`) skips design: on the owner's approval it goes from
`settled` to `building`, and the dashboard shows designing and designed as not needed.

An approved stage can be reopened, one step back, with a reason:
`chef.py reopen <milestone | feature> --reason "..."` moves `settled` back to `shaping`, `designed`
to `designing`, `shipped` to `building`. Only on the owner's word.

Anything labelled **later** is parked with its notes, never lost, and does not block the MVP.
An idea the owner turns down is dropped: it leaves the stages but its file and id stay.

## Commands

Commands take `<milestone | feature>`: a feature, or `mvp`, the only milestone until F-011.

| Command | Does |
|---|---|
| `/chef:start [new \| adopt \| continue]` | Starts every session: detects the situation, recommends an option, runs it |
| `/chef:vision <brief>` | Starts a product: writes the vision, creates the product folder and the first dashboard, checks dependencies |
| `/chef:explore <milestone \| feature>` | An interview, one question at a time with options and a recommendation, that finds every problem and edge case; records decisions and the checklist |
| `/chef:shape <milestone \| feature>` | Cuts it into items with acceptance criteria, and records whether it has screens. Refused while the checklist has an open point, and lists them |
| `/chef:approve <milestone \| feature>` | Shows a recap, asks yes or no, and moves it one stage on. Refuses if something required is missing, and says what |
| `/chef:design <system \| milestone \| feature>` | Design system first, then screens per journey; reviewed in the browser |
| `/chef:build <milestone \| feature>` | Runs the build loop below |
| `/chef:idea <text>` | Inbox: captures an idea or change request and helps decide: explore now, park or drop. Exploring starts only on the owner's yes |
| `/chef:bug <text>` | Short path from a bug to a fix |
| `/chef:status` | Where things stand, what waits on the owner, the suggested next move; opens the live dashboard |
| `/chef:skills` | Checks the skills the product needs, proposes missing ones, installs only on the owner's yes |

`/chef:discover` stays for one release as a signpost: it says it is now `/chef:explore` and runs it.

The conversation is the main interface: commands are shortcuts to start or resume. Every step
ends by naming the next one.

## The product folder

Plain markdown, small files, versioned in the product's own repository.

| Path | Holds |
|---|---|
| `product.json` | name, and the stage of the MVP and of each feature |
| `vision.md` | problem, people, promise, experience, non-goals, constraints, success |
| `mvp.md` | the MVP: goal, what is in, what is out, how we know it works |
| `questions/Q-001-*.md` | one question each, tied to its `Milestone:` or `Feature:` |
| `decisions/D-001-*.md` | one answer each; accepted decisions are never edited, only superseded |
| `features/F-001-*.md` | goal, scope, items with their acceptance criteria, label, size (`small` or `complex`), whether it has screens |
| `checklists/<mvp \| F-001>.md` | every point the MVP or a feature needs settled: open, settled or out |
| `toolset.json` | the stack, its test and run commands, and the catalogue entries chosen for it |
| `lessons.md` | what past builds taught, read by every plan |
| `design/` | the design system and one file per screen, tied to its `Milestone:` or `Feature:` and linked to its mockup |
| `build/F-001/` | the plan (items, risks, the crew), one handoff packet per task, reports, summary, retro |
| `sessions/` | a few lines per working session, so the next one can resume |
| `activity.jsonl` | what Chef is doing, one line per event with its `milestone` or `feature` and its `item`; feeds the live dashboard; not committed |
| `dashboard.html` | generated; never edited; not committed |

IDs (`Q-`, `D-`, `F-` plus three digits) never change and are never reused. Items are numbered
within their feature: `F-001.1`, `F-001.2`.

A product's own words live in `PRODUCT-GLOSSARY.md` at the root of its repository (the folder that
holds `product/`), beside a `GLOSSARY-MAP.md` that points other skills to it. `chef.py add-term` writes
both. Each term is a `## Term` section: its definition, then the words it replaces on an `_Avoid_:`
line. A term already there, whatever its capitals, gets the new definition in place; its avoided words
change only with `--avoid`. Everything else the owner wrote in either file stays as it was. When
`GLOSSARY-MAP.md` points to `CHEF-GLOSSARY.md`, as in Chef's own repository, terms go there and it stays as it is.

## Exploring and shaping

`/chef:explore mvp` always comes first after the vision. It settles the MVP's goal, its
must-have features, what is out, and how success is measured. Every feature it surfaces is labelled
MVP or later. **The tech stack is a required point of the MVP's checklist**: its decision produces
`toolset.json`, which the build loop uses. At that point Chef tells the
owner, in plain words, what the catalogue can add for this stack (ECC's reviewers, pattern and test
skills for the language and framework, and the rest below), and installs only on their yes.

`/chef:explore mvp` opens with a few forcing questions before any feature talk: who exactly has the
problem, what they do today, the narrowest version they would use, how we will know it works, and
what would make it fail.

Chef runs the interview itself, in the same conversation: `grilling` for the questions and
`domain-modeling` for the words, recorded in Chef's own questions and decisions. A term of the
product's own, once agreed, goes to its `PRODUCT-GLOSSARY.md` (`chef.py add-term`);
`domain-modeling` writes no `GLOSSARY.md` of its own.

**The checklist.** Exploring finishes before shaping. Before going question by question, Chef lists
in `checklists/<mvp | F-NNN>.md` (`chef.py checklist`) every point that needs settling (people and
journeys, data, screens, rules, outside services, the stack, failure cases, migration), one line each:

```
- [ ] Payment provider (Q-004)        open: a question
- [x] Sign-in method (D-002)          settled: an accepted decision
- [-] Offline mode (later: F-009)     out, with where it went
```

A checklist, with at least one point, is required for the MVP and for every **complex** feature. A feature is **small** when it
adds no screen, no data change, no outside service and fits one item (a button colour, a label); the
owner agrees the size, and anything unclear is complex. For a feature too big for one session, the
owner runs `/mattpocock-skills:wayfinder` to chart it and the checklist links its decisions.

**Items.** `/chef:shape` cuts a feature into items with the owner, in the Items section of the feature
file, each a `### F-NNN.n Title` with its own acceptance criteria. A small feature is one item.
`chef.py check` reports an item numbered in another feature, or a number used twice.

**Questions found during build.** If a build reaches a point nobody decided, the agent stops and
reports it; `chef.py add-question --feature F-004 --item F-004.1` records it as a blocking question,
adds it to the checklist and pauses the item it blocks. `--item` is only for a running build, with an
id its plan lists; anything else is refused. A question on an item also pauses its pieces if the item
is split later. Without `--item` no item pauses, but the feature cannot
be shipped until it is settled. While the MVP is building, a question on one of its features counts
for the MVP's build: it goes on the MVP's checklist and blocks shipping the MVP.
`/chef:explore <feature>` settles it (the feature stays `building`); then the item resumes. Build
never decides scope.

`/chef:approve mvp` settles the MVP when the vision and `mvp.md` are filled in, its checklist has no
open point, no blocking question is open, every item of every MVP feature has acceptance criteria,
`toolset.json` exists, and no proposal is waiting for the owner. A feature is settled when its
checklist (if complex) has no open point, every item has acceptance criteria and its file says
whether it has screens.

The other checks: `designed` needs an approved design system and every screen of the MVP or
feature approved; `building` needs `designed`, or `settled` for a feature whose file says
`Screens: no`, and for a feature the MVP shipped; `shipped` needs the build summary and the retro in
`build/<mvp | F-NNN>/`, and no open question.

## The dashboard

A small local web app with two sides: the **live side** shows the build as a factory at work, and
the **product side** works like a DevOps board, with milestones, features and their items, and what
comes next and when. Five screens answer the owner's questions: what waits on me (Inbox), how the
build is going (Live), where every feature stands (Board), what comes next and when (Roadmap), and
what was decided (Decisions). Each fact has one home. Titles come first everywhere, ids after them,
muted. The design system is `product/design/system.md` in Chef's own product folder, with its
tokens and a reference page showing every element; `live-build.html` beside it shows the Live
screen through a whole build.

A thin bar on top holds the product name, the five screens, the connection (live, a snapshot, or
disconnected) and the light/dark switch.

**Inbox** (the home screen) lists only what waits on the owner, each with what is needed to answer
it and the command that answers it. The kind is named after the title, never above it:

- a proposed decision, with the questions it answers (context and options), the proposal and why;
- a plan and crew to approve, with the items, the risks and the crew as a flow;
- an open question found during the build, with the item it pauses;
- an item that failed its checks three times, with the last report: the owner's call;
- the MVP or a feature ready for its next stage, with its checks.

The next move sits on top: copper when it is the owner's, basil while agents work and nothing waits
on the owner. It is always right for where the MVP or the feature is: during a build it comes from the plan and
the agents' log (the planner's turn, the plan to approve, the next item and step, a fix round, or
the summary and retro). The nav badge counts only the cards.

**Live** (the build as a factory):

- **The factory**, on top: the queue in the owner's order; the feature at work, each item of its plan
  as a loop (tests, build, verify, review); the owner's review gate; what shipped, with the tokens
  each feature cost, oldest first; and the lessons, with a line back to the queue, because every plan
  reads them. When the cost bars shrink, Chef is learning.
- **The line**: the six build steps (plan, tests first, build, verify, review, done) as stations,
  each with the crew members who work there. Chef, the orchestrator, runs above the line, with a
  line down to each agent at work. The owner's two yeses (the plan and crew, the sign-off) sit at
  either end as copper gates. A failed check draws the way back to Build, with the round.
- **The handoff packet** of the agent at work: its task, what it reads, what it never reads, where
  it writes and when it is done, so the independence of every check is visible.
- Beside it: tests (a count, never a bar), the test guard, open problems and how they were fixed,
  tokens by role, and the last events, newest first, sliding in.
- Pause, step and replay over the activity log, to watch a past build again.

The line shows only what the log records. There are no progress bars, percentages or scores,
because Chef knows when an agent starts and ends, not how far along it is. An agent card shows its
role, agent, model, what it is doing and for how long; when it ends, its result and tokens. Lines
of agents at work flow slowly; a result shows as an icon and a word as well as a colour. On a
phone the factory becomes the list of items and the line a list of stations. In a snapshot,
nothing moves. For screen readers, the stations and cards are lists; the lines are decoration.

**Board**: every feature by stage (the eight stages as columns, each named with the stage's own
word), one lane per milestone, so a vision reads as milestones, features and their items. A card
shows its title, id and one flag: basil while building, copper when it waits on the owner, tomato
when blocked. Moving a card is a command, never a drag. On a phone the lanes stack, and each card
names its stage.

**Roadmap**: Now, Next and Later in the owner's order, and a timeline by milestone with shipped,
building, planned and forecast bars, and today marked. Dates are forecast from how long past
builds took, never typed in; until two builds are logged, the roadmap shows the order only.

**Feature page**, from the Board or anywhere an id appears: goal, scope, its items with their
acceptance criteria, open points and decisions, and the checks before the next stage in
plain words, each with the command that closes it.

**Decisions**: open questions by milestone or feature, blocking first, each with its context and options and,
when there is one, the proposal that answers it. Questions that belong to no milestone or feature come
last. Then what was decided, each with its why.

**Activity**, linked from Live and the footer: everything logged, by day, filtered by kind.

Every region that loads data has four states: loading, empty (what belongs here and the command
that fills it), error (what broke and what to do) and full.

Look: a kitchen, not a control room, set like a recipe book. Warm neutrals with no blue in them:
cast iron when dark (the default), paper when light (one click away, remembered in the browser).
Ink and rules between things instead of boxes; serif headings, the system sans for text, ids,
commands and numbers in the system monospace, tabular; three weights; system faces only, so the
page loads nothing. One meaning per colour: basil is only what is happening now (the current
stage, step and item, an agent at work); copper is only the owner's move (the next move, the
Inbox, the gates, the badge); tomato is only a problem. Everything else, focus and emphasis
included, is ink. Motion is state, never decoration: lines of agents at work flow, an agent at work
breathes, events slide in, folded lists open softly; all of it stops when the system asks for less
motion.

How it is built: `chef.py` turns the product folder into one JSON state (`dashboard_state`); the
page renders it with Preact, htm and Preact Signals, vendored in `scripts/dashboard/vendor` (about
19 KB, MIT, unmodified, no build step; D-005) and inlined into the page, so it loads nothing from the network. Its
styles are plain CSS custom properties from the design system's tokens; the factory, the line and
the charts are hand-written SVG and CSS, with no chart library. `chef.py dashboard` writes a
snapshot with the state inside. `chef.py serve` holds a localhost server (standard library) that
watches the product folder and pushes changes (server-sent events); the page fetches `/state.json`
and updates only what changed, so focus, scroll and open panels stay put, and only a new next move
is announced. Commands record activity with `chef.py log`; stage moves, decisions and features log
themselves. During a build every agent logs when it starts and when it ends (`--agent --role
--model --status`); when the role is left out, it is the agent's role in the plan's crew, else
guessed from its name the same way as the default crew. For the line, each crew member in the
state also carries its item, step, result, end time and tokens.

Milestones, the order of the backlog and forecast dates need F-011 and F-012; tokens per shipped
feature and the lessons in the factory need F-014. Until they are built, the dashboard shows the
screens it has the data for.

## The bundle and the catalogue

**Bundled** (installed with Chef): what every product needs.

| Part | What Chef uses it for |
|---|---|
| Chef's own agents | `builder`, `tester`, `qa`: written for Chef's build loop |
| Agents and skills copied from ECC (MIT, pinned release, `NOTICE-ECC.md`) | `planner`, `architect`, `security-reviewer`, `code-reviewer`, `a11y-architect`, `build-error-resolver`, `pr-test-analyzer`, `silent-failure-hunter`, `database-reviewer`; the skills `browser-qa`, `codebase-onboarding` |
| `mattpocock-skills` | vision and exploring: `grilling`, `domain-modeling`, `research`, `prototype`; `diagnosing-bugs` in `/chef:bug`; `wayfinder` and `to-tickets`, which the owner starts |
| Ponytail | the simplest code that works, during Build |
| caveman | terse output for worker agents, on trial (see Tokens) |

Each bundled plugin is pinned by commit in Chef's marketplace and declared in `plugin.json`, so an
update only arrives when Chef moves its pin. Chef copies only from MIT or Apache sources.

**The catalogue** (`catalogue.json` in Chef): optional tools by category, each with its source, licence,
install command and why. **Optional** means Chef keeps the reference and nothing else: the tool is not
installed, not loaded and never needed. When a task calls for it (screens to design, the stack decision, a
need the owner names), Chef proposes it once, with what it adds to this task. On the owner's yes it is
installed, used and recorded in `toolset.json`; on a no, Chef works without it. `chef.py skills` lists them
by category and shows which are installed.

| Category | Entries |
|---|---|
| Design | frontend-design (Anthropic: the look of new screens), hallmark (`/hallmark audit`: a website that does not look generated; pinned in Chef's marketplace) |
| Stack agents and skills | ECC (language reviewers, pattern and test skills, build fixers, `plan-canvas`; pinned in Chef's marketplace: `/plugin install ecc@chef`), addyosmani/agent-skills |
| QA | gstack (`/qa-only`: a browser QA report with evidence) |
| A second opinion | the Codex plugin (`/codex:adversarial-review`): a checker on another model |
| Test discipline | tdd-guard (blocks code written before a failing test) |
| Tokens (on trial) | context-mode (tool output kept out of the context; Elastic licence), codegraph (an index of the code, for large codebases; telemetry off) |
| Product | Product-Manager-Skills |
| Finding skills and safety | `find-skills`, `git-guardrails-claude-code` |

A need nothing covers is searched on skills.sh (`npx skills find <keywords>`): prefer official and
well-used sources, show name, source, installs and what it does, install only on the owner's yes,
**copied into the product's repository** (`npx skills add <owner/repo@skill> -y`, never global), and
record it under `extra_skills` in `toolset.json`.

## Design

`/chef:design system` sets the shared look (colours, type, components, motion) before any feature
is designed, so the first feature does not set the style by accident: Chef proposes the style, palette and
type from the vision, the decisions and the stack, with `frontend-design` when the owner has said yes to it. Screens follow the journeys, each with its
states (default, empty, loading, error), plain words and accessibility checked by Chef. Mockups are
plain HTML files next to their screen file. For a website, with hallmark installed, `/hallmark audit`
flags what looks generated before the owner sees it. The owner reviews them in the browser (with ECC installed, `plan-canvas` lets them
annotate); in a cloud session Chef shows screenshots and paths instead.

## The build loop

Chef's session is the **orchestrator**: it plans with the planner, hands each task to a fresh agent,
runs the checks, commits and talks to the owner. It never writes product code or tests itself.

```
PLAN    planner: order of the items, risks, and the crew (agent and model per role)  ▶ owner approves
TESTS   tester writes failing tests from the acceptance criteria, before any code
BUILD   builder makes them pass, one item at a time; never edits a test
VERIFY  tester runs everything and adds edge cases; QA tests the running product ─┐ problems go back
REVIEW  reviewers in parallel, independent of the builder                          ─┘ to BUILD; after 3
DONE    summary, tokens, shortcuts taken, retro  ▶ owner approves  ▶ commit          rounds the owner decides
```

| Role | Default agent | Sees | Model |
|---|---|---|---|
| Planner | `planner` (+ `architect` for structural changes) | everything, and `lessons.md` | always the strongest |
| Tester | Chef `tester` with the stack's test skills | the acceptance criteria, the screens, the item and its interface, existing tests; never the builder's work | chosen by the planner |
| Builder | Chef `builder` with the stack's pattern skills; `build-error-resolver` (or the stack's build fixer) when builds break | the item, its failing tests (read only), the code | chosen by the planner |
| QA | Chef `qa` | the acceptance criteria, the approved screens, how to run the product; never the code, the diff or the builder's notes | chosen by the planner |
| Security reviewer | `security-reviewer`, every item | the diff | always strong |
| Code reviewer | Ponytail `ponytail-review` | the diff | chosen by the planner |
| Language reviewer | the stack's reviewer from `toolset.json` (ECC), else `code-reviewer` | the diff | chosen by the planner |
| UI reviewer | `a11y-architect` with `browser-qa`, and `/hallmark audit` when installed: the built screens against the approved mockups, states, accessibility. Required when the feature has screens | the screens and mockups | chosen by the planner |
| Extra reviewers | `pr-test-analyzer`, `silent-failure-hunter`, `database-reviewer` when the planner flags a need | the diff | chosen by the planner |

**Tasks and handoff packets.** For every task the orchestrator runs `chef.py task <feature> --item F-004.1
--role Tester`, with an id the plan lists. It writes `build/F-004/tasks/F-004.1-tester.md`: the task, the agent and model from the
crew, what to read, what not to read, where to write the report, and when it is done. It logs the
start, so the dashboard shows who works on what. The orchestrator starts a fresh agent with just the
packet; the agent writes its report to `build/F-004/reports/` whose first line is
`Result: pass`, `fail` or `question`.
Then the orchestrator logs the end with the tokens the agent used. Each round a failing check
becomes a new builder task with the report as its input.

**Independence, enforced.** The tests of an item are committed before its builder task can start;
`chef.py task` records that commit. `chef.py guard <feature> --item F-004.1` fails if any test file changed
since then, and every task after BUILD refuses to start until the guard passes. Checkers run in a
fresh context by default; the planner can put a checker on another model (the Codex plugin) for a
second opinion.

- **Ponytail** is on for every Build agent and off in every other phase: products set
  `PONYTAIL_DEFAULT_MODE=off`, `/chef:build` switches it on (`/ponytail full`) and off again at DONE.
- Reviewers flag defects, not missing abstractions; the planner settles disagreements.
- An agent that hits an undecided point stops and reports `Result: question`; the orchestrator records it with
  `chef.py add-question`.

**The crew gate.** The owner decides who builds. `chef.py plan <milestone | feature>` writes
`plan.md` in its build folder, with a **Crew** table already listing every required role and its
default agent (the UI reviewer when there are screens); the planner orders the items (one line each,
an id and a title: `- F-004.1 Export button - how it is built`), writes the risks, a model and a
reason for each role, and adds extra reviewers. It may split an item that is too big, with the same
acceptance criteria, one line per piece (`- F-004.1a Title - ... (split of F-004.1, AC-001)`). A piece
may carry only some of them, but the pieces together name exactly the criteria the item has in its
feature file, each piece has the item's id and one small letter, and the plan never lists an item both
whole and split; if not, `chef.py check` fails and the approval is refused. The owner's yes on the
plan approves the split; each piece then runs under its own id. The planner never adds, drops or changes acceptance criteria: that is an
open question. The owner sees the plan and the crew and says yes (`/chef:approve <feature>`, which
runs `chef.py plan <feature> --approve`). Approval is refused while a required role has no agent or
model. Until it is given, `chef.py log` refuses every step after PLAN for that feature, it cannot
ship, and the next move is the approval. Changing the crew or the split after approval takes it back:
the owner approves the new one. A split changes when its pieces, or the criteria a piece names, change;
a new title, how text or order needs no new yes.

## Tokens

Worker agents (builder, tester, QA, reviewers) write terse: they load the caveman skill, while
everything the owner reads stays in plain words (`CAVEMAN_DEFAULT_MODE=off` for the session). Every
agent's end is logged with its tokens (`chef.py log ... --tokens N`); `chef.py cost <milestone | feature>` and the
dashboard show them by role and by item, and the build summary carries the totals. Tools marked
"on trial" (caveman, context-mode, codegraph) stay only if the numbers show they save: each retro
says keep or drop, with the numbers.

## Learning

At DONE, `chef.py retro <milestone | feature>` writes `retro.md` in its build folder with the facts from the build: what
each checker caught, the open questions that reached build, the rounds, the tokens by role, and the trials.
Chef adds a few lessons in plain words: `chef.py lesson "..." --feature F-004` adds one to `lessons.md`,
which every plan reads. A lesson about Chef itself (`--about chef`) is a proposal for the owner to
take to Chef's repository; Chef never changes its own rules on its own.

## Dependencies and settings

- **Bundled plugins:** mattpocock-skills, Ponytail and caveman, each pinned by
  commit in `.claude-plugin/marketplace.json` and declared in `plugin.json` `dependencies`. Needs
  Claude Code v2.1.324 or later. To move one to a newer release: read its changes, update its `ref`,
  `sha` and `version`. The ECC parts are copied into Chef from a pinned release (see
  `NOTICE-ECC.md`); the full ECC is a catalogue entry. **Required:** Python 3.9+ for Chef's script.
  `/chef:start` checks what is missing.
- **If a bundled plugin did not install** (an older Claude Code, a refused download), Chef still works
  and says what it does instead: no Ponytail, `code-reviewer` reviews; no mattpocock-skills, Chef asks
  its questions itself and plans large features as checklist points; no caveman, workers write plainly;
  no browser (a cloud
  session), mockups are HTML files whose path or screenshot is shown in the conversation.
- **Project settings** written by `/chef:start` into the product's `.claude/settings.json`
  (merged, never overwritten): Ponytail and caveman off for the session (`PONYTAIL_DEFAULT_MODE=off`,
  `CAVEMAN_DEFAULT_MODE=off`); ECC's hooks off if it is installed (`ECC_HOOKS_ENABLED=false`), and its
  GateGuard skips the product folder should the owner turn them back on. A
  separate Ponytail declaration written by an earlier Chef is removed, so Ponytail never loads twice.

## Repository and roadmap

Chef gets its own repository and its own Claude project and environment, so changes to Chef never
touch a product. Products install Chef as a plugin. The first product built with it is the test bed.

**Chef runs on itself.** Chef's repository holds its own product folder, `product/`, adopted with
`/chef:start adopt`. This document stays the approved design; `product/` holds what Chef is
working on: the backlog of features, open questions, decisions, lessons and builds. A change to
Chef goes through the normal feature flow, and lessons about Chef land in Chef's own `lessons.md`.
The separation check does not apply to it, because the product is Chef.

1. Owner approves this design. *(done)*
2. Owner creates an empty `chef` repository on GitHub. *(done)*
3. Move the kit there with its git history, rename it, and keep its tests passing. *(done)*
4. Build the commands, the stages and the new dashboard in the Chef repository. *(done)*
5. `/chef:start` with new, adopt and continue; adoption of a project under way; reopening a stage. *(done)*
6. The live dashboard: `chef.py serve`, the activity log, the board. *(done)*
7. Skills: `/chef:skills` with the skills.sh search, toolset name checks. *(done)*
8. Plain words, fallbacks without a dependency, end-to-end tests of new, adopt and continue. *(done)*
9. ECC, Ponytail and mattpocock-skills (wayfinder) bundled with Chef as pinned dependencies. *(done)*
   Released as open source under the MIT licence, v0.4.0. *(done)*
10. In the first product's repository: install Chef, `/chef:start adopt`, convert its notes.
11. Run `/chef:explore` on its next feature.

The orchestrator refactor (v0.6), one commit per step:

12. This design: principles, the cast, the bundle and the catalogue. *(done)*
13. Exploring finishes before build: forcing questions, the checklist, questions raised during build. *(done)*
14. The orchestrator: `chef.py task`, handoff packets, Chef's `builder` agent. *(done)*
15. Independent checks: Chef's `tester` and `qa`, `chef.py guard`. *(done)*
16. The bundle and the catalogue: ECC parts copied, `catalogue.json`, design plugins, ECC hooks off. *(done)*
17. Tokens: `--tokens`, `chef.py cost`, caveman for workers. *(done)*
18. Learning: `chef.py retro`, `chef.py lesson`, `lessons.md`. *(done)*

From here, Chef's roadmap is its own backlog in `product/` (`/chef:status`).

19. Chef adopted into itself: `product/` with its vision, the MVP as shipped and the backlog. *(done)*
20. The dashboard redesigned from the decisions: two sides, five screens, the recipe-book look;
    approved as a design on 2026-12-09, built through Chef's own features (F-011, F-012, F-014).
21. One vocabulary (F-010): the glossary, then `chef.py checklist`, `chef.py add-term`, `chef.py move-over`
    and the rest of Chef in its words, v0.7.0. *(done)*

## Not in the first version

- The issue-driven factory, as an optional appliance for running projects with a backlog of small jobs.
