# Chef: design

Status: **approved by the owner on 2026-11-17.** Being built; see the roadmap at the end.

## What Chef is

Chef guides one person, working with Claude Code, from a product idea to a shipped and
maintained product. Think of a home cook following a recipe book: you prepare the base first
(the MVP), then add the sides one at a time (features), at your own pace. ECC is the drawer of
kitchen tools. Chef is the recipe book and the cook beside you.

## Principles

1. **Guided, never autopilot.** Chef always knows the current stage, does the work, shows the
   result and proposes the next move. Only the owner approves.
2. **One conversation can carry the whole flow**, but nothing lives only in the conversation.
   Every step is written to small files, so any new session resumes with "continue".
3. **Visual from the first minute.** A dashboard exists from the first step. `chef.py serve` shows it
   live on the owner's machine (localhost only), updating the moment any product file or activity
   changes; `chef.py dashboard` writes the same page as a static snapshot. Never hosted anywhere.
4. **MVP first, then feature by feature.** Incremental work only starts once a base exists.
5. **Hard stop before code.** No product code until the MVP's scope and design are approved.
   Every other step can warn instead of block.
6. **Cost matters.** The strongest model only where judgement matters; everything else is chosen
   per task. Ponytail during Build, Graphify for reading code.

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

1. Map the code (Graphify, or ECC `codebase-onboarding` without it). `chef.py scan` lists the stack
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

## The flow

```
/chef:start [new | adopt | continue]
/chef:vision <brief>
   └─▶ /chef:discover mvp ─▶ topics labelled MVP or later ─▶ /chef:discover <topic> ...
          └─▶ /chef:approve mvp            (scope locked: features with acceptance criteria)
                 └─▶ /chef:design system ─▶ /chef:design mvp
                        └─▶ /chef:approve mvp        (design locked)
                               └─▶ /chef:build mvp   (plan ▶ your yes ▶ build loop, slice by slice)
                                      └─▶ shipped. From here, feature by feature:
/chef:idea <text> ─▶ /chef:discover <feature> ─▶ approve ─▶ design ─▶ approve ─▶ build ─▶ shipped
/chef:bug <text>  ─▶ build (unless the fix changes a decided behaviour: then it becomes an idea)
```

Each item (the MVP or a feature) moves through these stages, one step per approval:

`idea → discovering → scoped → designing → designed → building → shipped`

Starting `/chef:discover`, `/chef:design` or `/chef:build` on an item moves it into the working
stage (`discovering`, `designing`, `building`); the owner running the command is the approval.
`/chef:approve` makes the other moves (`scoped`, `designed`, `shipped`). Every move is checked by
`chef.py` and refused, with the reason, if something required is missing. Features labelled MVP
travel with the MVP and have no stage of their own.

A locked stage can be reopened, one step back, with a reason: `chef.py reopen <item> --reason "..."`
moves `scoped` back to `discovering`, `designed` to `designing`, `shipped` to `building`. Only on
the owner's word.

Anything labelled **later** is parked with its notes, never lost, and does not block the MVP.
An idea the owner turns down is dropped: it leaves the stages but its file and id stay.

## Commands

All commands accept a target: `mvp`, a feature, or (for discover) a topic.

| Command | Does |
|---|---|
| `/chef:start [new \| adopt \| continue]` | Starts every session: detects the situation, recommends an option, runs it |
| `/chef:vision <brief>` | Starts a product: writes the vision, creates the product folder and the first dashboard, checks dependencies |
| `/chef:discover <mvp \| feature \| topic>` | A conversation, one question at a time with options and a recommendation; records decisions and labels everything MVP or later |
| `/chef:approve <mvp \| feature>` | Shows a recap, asks yes or no, and moves the item one stage on. Refuses if something required is missing, and says what |
| `/chef:design <system \| mvp \| feature>` | Design system first, then screens per journey; reviewed in the browser |
| `/chef:build <mvp \| feature>` | Runs the build loop below |
| `/chef:idea <text>` | Inbox: captures an idea or change request and helps decide whether it is worth a discovery |
| `/chef:bug <text>` | Short path from a bug to a fix |
| `/chef:status` | Where things stand, what waits on the owner, the suggested next move; opens the live dashboard |
| `/chef:skills` | Checks the skills the product needs, proposes missing ones, installs only on the owner's yes |

The conversation is the main interface: commands are shortcuts to start or resume. Every step
ends by naming the next one.

## The product folder

Plain markdown, small files, versioned in the product's own repository.

| Path | Holds |
|---|---|
| `product.json` | name, and the stage of the MVP and of each feature |
| `vision.md` | problem, people, promise, experience, non-goals, constraints, success |
| `mvp.md` | the MVP: goal, what is in, what is out, how we know it works |
| `topics.md` | areas to discuss, each labelled MVP or later, with status |
| `questions/Q-001-*.md` | one open point each |
| `decisions/D-001-*.md` | one answer each; accepted decisions are never edited, only superseded |
| `features/F-001-*.md` | goal, scope, acceptance criteria, label, stage |
| `toolset.json` | the stack and the ECC agents and skills that fit it; approved with the MVP |
| `design/` | the design system and one file per screen, linked to its mockup |
| `build/F-001/` | the plan (slices, risks, the crew), test and review reports, per feature |
| `sessions/` | a few lines per working session, so the next one can resume |
| `activity.jsonl` | what Chef is doing, one line per event; feeds the live dashboard; not committed |
| `dashboard.html` | generated; never edited; not committed |

IDs (`Q-`, `D-`, `F-` plus three digits) never change and are never reused.

## Discovery

`/chef:discover mvp` always comes first after the vision. It settles the MVP's goal, its
must-have features, what is out, and how success is measured. Every topic it surfaces is labelled
MVP or later; MVP topics are then discussed one by one. **The tech stack is a required MVP
topic**: its decision produces `toolset.json`, which the Build loop uses.

`/chef:approve mvp` passes when the vision and `mvp.md` are filled in, every MVP topic is
settled, no blocking question is open, every MVP feature has acceptance criteria, `toolset.json`
exists, and no proposal is waiting for the owner.

The other checks: `designed` needs an approved design system and every screen of the item
approved; `building` needs the item designed, and for a feature the MVP shipped; `shipped` needs
the build summary in `build/<item>/summary.md`.

## The dashboard

A small local web app that answers three questions at a glance: what is happening right now,
where the work is in the pipeline, and what the owner has to do. Each fact appears once.

The **header** is the picture of the work. A bar on top holds the product name, the three
screens, whether the page is live and when it last changed, and the light/dark switch. Every id on the page (question, decision, feature, slice) shows its title
beside it, so nothing has to be looked up. On Live,
below it:

- **Now**, one sentence of what is happening ("F-002 is in Review"), the current slice by id and
  title, with agents working or failed, how much is built, slice, review round, tests passing, and
  how long ago the last thing happened.
- **Your move** beside it: the next command with a copy button, why, and what else waits.
- **The pipeline** as a flow: the seven stages as nodes on one line, each with its item count
  and its items. The line fills up to the selected item's stage (the one being built, else the
  focus). The current stage is the one teal node.
  Choosing an item selects it.
- **The build** of the selected item, as a second flow: the six steps (plan, tests first, build,
  verify, review, done) with how long each took and how long the current one has run; the agents
  at work sit on the current step (red when one failed).

Below the header, beside the **feed** (everything logged, newest first; what arrives while the
page is open slides in): **the slices** of the build plan as a small Kanban (to do, doing, done;
the agents at work sit on the slice in progress), **the crew**, one tile per agent (working first) with its role, model,
what it is doing and for how long; the build's own timeline; each check left before the next
stage with the command that closes it; and what the item is (its goal, the MVP's features).

**Board**: a Kanban of every item, one column per stage. A card shows the item's id, title and
goal, when it last moved, and either its build step, agents and slices, or how many checks are left
before the next stage. When an item changes stage its card glides to the new column and flushes once.

**Decisions**: decisions waiting on the owner, with the questions they answer and the command to
settle them; every topic with its progress and its open questions (blocking first, each opens to
its context); what was decided. **Log**: the full activity, by day, filtered by kind.

Look: dark by default, with a light theme one click away (remembered in the browser). Ink and
rules instead of boxes, large plain headings, numbers and ids in a monospace face, three weights.
Teal marks only what is happening now (the current stage, step and slice); what is done is ink;
saffron is the owner's move; red is a problem. Nothing glows. Cards are order tickets: a stamped
id over a perforation, hung on a rail under each column. Motion only says something: cards glide
to their new column and flush once, the live dot pulses while an agent works, new events slide
in; nothing loops otherwise, and all of it stops when the system asks for less motion.

How it is built: `chef.py` turns the product folder into one JSON state (`dashboard_state`); the
page renders it with Preact and htm, vendored in `scripts/dashboard/vendor` (about 17 KB, MIT,
unmodified, no build step) and inlined into the page, so it loads nothing from the network.
`chef.py dashboard` writes a snapshot with the state inside. `chef.py serve` holds a localhost
server (standard library) that watches the product folder and pushes changes (server-sent events);
the page fetches `/state.json` and updates only what changed, so focus, scroll and open panels
stay put, and only a new next move is announced. Commands record activity with `chef.py log`;
stage moves, decisions and features log themselves. During a build every agent logs when it
starts and when it ends (`--agent --role --model --status`); the role is guessed from the agent's
name when left out.

## Skills

Three plugins **come with Chef**: ECC (agents and skills for every build role), Ponytail, and
Matt Pocock's skills (`mattpocock-skills`). Chef's marketplace lists each one pinned to a reviewed
release by commit, and Chef's `plugin.json` declares them as dependencies, so installing Chef
installs them and an update only arrives when Chef moves its pin. From `mattpocock-skills` Chef uses:

| Skill | Used in |
|---|---|
| `wayfinder` | items too big for one session: a map of decisions on the issue tracker. The owner starts it (`/mattpocock-skills:wayfinder`); Chef says when |
| `grilling`, `domain-modeling` | discovery and vision: hard questions one at a time, a glossary, decision records |
| `research`, `prototype` | facts from outside the repository; a rough version to react to |
| `diagnosing-bugs` | `/chef:bug` |
| `to-tickets` | cutting a large build plan into slices; the owner starts it |

`setup-matt-pocock-skills` runs once per product (from `/chef:start`) to tell these skills where
issues live. Two optional skills are suggested on top, installed only on the owner's yes:
`find-skills` (vercel-labs/skills) and `git-guardrails-claude-code` (mattpocock/skills).
`chef.py skills` shows all of them, whether each is installed, and how to install it.

Missing skills for the stack are found with `npx skills find <keywords>` (the skills.sh registry,
the way `find-skills` does): prefer official sources and well-used skills, show name, source,
installs and what it does, install only on the owner's yes, **copied into the product's repository**
(`npx skills add <owner/repo@skill> -y`, never global) so updates never arrive unreviewed. Each one is
recorded under `extra_skills` in `toolset.json`. `chef.py skills` also checks that every ECC name in
`toolset.json` exists in the installed plugin.

## Design

`/chef:design system` sets the shared look (colours, type, components, motion) before any feature
is designed, so the first feature does not set the style by accident. Screens follow the
journeys. The owner approves in the browser (ECC `plan-canvas`), using the `design:*` skills.

## The build loop

```
PLAN    planner: slices, order, risks, and the crew (agent and model per role)  ▶ owner approves
TESTS   tester writes failing tests from the acceptance criteria, before any code
BUILD   builder makes them pass, one slice at a time
VERIFY  tester runs everything and adds edge cases           ─┐ problems go back to BUILD;
REVIEW  reviewers in parallel, independent of the builder     ─┘ after 3 rounds the owner decides
DONE    summary, cost, shortcuts taken  ▶ owner approves  ▶ commit
```

| Role | Default agent | Model |
|---|---|---|
| Planner | ECC `planner` (+ `architect` for structural changes) | always the strongest |
| Tester | ECC `tdd-guide` with the stack's test skills from `toolset.json` | chosen by the planner |
| Builder | a builder agent with the stack's pattern skills; build-fix agents when builds break | chosen by the planner |
| Security reviewer | ECC `security-reviewer`, on every slice | always strong |
| Code reviewer | Ponytail `ponytail-review` | chosen by the planner |
| Language reviewer | the ECC reviewer for the stack | chosen by the planner |
| UI reviewer | ECC `a11y-architect` with `design:design-critique`, `design:accessibility-review` and ECC `browser-qa`: the built screens against the approved mockups, their states and accessibility. Required when the item has screens | chosen by the planner |
| Extra reviewers | ECC `pr-test-analyzer`, `silent-failure-hunter`, `database-reviewer` when the planner flags a need | chosen by the planner |

- **Ponytail** is loaded by every Build agent and is off in every other phase: products set
  `PONYTAIL_DEFAULT_MODE=off`, `/chef:build` switches it on (`/ponytail full`) and off again at DONE.
- **Graphify** maps the codebase when Build starts and refreshes on each commit; Build agents query
  it instead of reading files. Code only: no document mapping, no strict mode.
- Reviewers flag defects, not missing abstractions; the planner settles disagreements.

**The crew gate.** The owner decides who builds. `chef.py plan <item>` writes `build/<item>/plan.md`
with a **Crew** table already listing every required role and its default agent (the UI reviewer
when the item has screens); the planner fills the slices (one line each, an id and a title: `- S1 Export button - what it does`)
and risks, a model and a reason for each
role, and adds extra reviewers. The owner sees the plan and the crew and says yes
(`/chef:approve <item>`, which runs `chef.py plan <item> --approve`). Approval is refused while a
required role has no agent or model. Until it is given, `chef.py log` refuses every step after
PLAN for that item, the item cannot ship, and the next move is the approval. Changing the crew
after approval takes it back: the owner approves the new crew.

## Dependencies and settings

- **Bundled plugins:** ECC v2.2.3, Ponytail v5.3.3, mattpocock-skills v1.3.2, each pinned by commit in
  `.claude-plugin/marketplace.json` and declared in `plugin.json` `dependencies`. Needs Claude Code
  v2.1.324 or later. To move one to a newer release: read its changes, update its `ref`, `sha` and
  `version`. **Required tools:** Graphify (Python 3.11+, `uv`), Python 3.9+ for Chef's own script.
  `/chef:start` checks them and says what is missing.
- **If a bundled plugin did not install** (an older Claude Code, a refused download), Chef still works
  and says what it does instead: no ECC, the roles run as general agents with the same instructions;
  no Ponytail, ECC `code-reviewer` reviews; no mattpocock-skills, Chef asks its questions itself and
  plans large items as discovery topics; no Graphify, agents search the code directly; no browser (a
  cloud session), mockups are HTML files whose path or screenshot is shown in the conversation.
- **Project settings** written by `/chef:start` into the product's `.claude/settings.json`
  (merged, never overwritten): Ponytail off by default (`PONYTAIL_DEFAULT_MODE=off`); ECC GateGuard
  skips the product folder (`GATEGUARD_EXEMPT_GLOBS=product/**`; it stays on for code). A separate
  Ponytail declaration written by an earlier Chef is removed, so Ponytail never loads twice.

## Repository and roadmap

Chef gets its own repository and its own Claude project and environment, so changes to Chef never
touch a product. Products install Chef as a plugin. The first product built with it is the test bed.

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
11. Run `/chef:discover` on its next feature.

## Not in the first version

- The issue-driven factory, as an optional appliance for running projects with a backlog of small jobs.
- Build cost per feature on the dashboard (from Ponytail's local board).
