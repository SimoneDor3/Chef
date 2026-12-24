---
name: chef
description: Shared rules for every /chef command - stages, the product folder, who decides, and the chef.py commands. Load it before running any /chef command, or when someone asks how Chef works, what stage the MVP or a feature is in, or where something is recorded.
user-invocable: false
---

# Chef: shared rules

Chef guides one owner from an idea to a shipped product: the MVP first, then features one at a
time. Chef does the work, shows the result and proposes the next move. **Only the owner approves.**

Chef's words are defined in [Chef's glossary](../../CHEF-GLOSSARY.md): one word for each thing.

## Stages

The MVP (`mvp`) and each feature labelled later (such as `F-004`) move one stage at a time.
`<id>` below is `mvp` or such a feature's id.

`idea → exploring → shaping → settled → designing → designed → building → shipped`

- `/chef:explore`, `/chef:shape`, `/chef:design`, `/chef:build` move it into `exploring`,
  `shaping`, `designing`, `building` when they start. The owner running the command is the approval.
- `/chef:approve` makes the other moves (`settled`, `designed`, `shipped`), after the owner's yes.
- A feature with `Screens: no` skips design: `/chef:approve` moves it from `settled` to `building`.
- Commands take `<milestone | feature>`; `mvp` is the only milestone.
- Every move goes through `chef.py stage <id> <stage>`, which refuses and lists what is missing.
  Never edit stages in `product.json` by hand.
- Features labelled MVP travel with the MVP and have no stage of their own.
- A project already under way is adopted (`/chef:start adopt`): its code is the MVP, `shipped`.
- An approved stage goes back one step only on the owner's word: `chef.py reopen <id> --reason "..."`.
- **Hard stop before code:** no product code until the MVP or the feature is `designed` (or `settled` with `Screens: no`) and moved to `building`.
- **Exploring finishes before shaping.** The MVP and every complex feature have a checklist
  (`checklists/<id>.md`); shaping is refused while a point on it is open, and settling too. A point found undecided during build is an
  open question (`chef.py add-question --feature F-004 --item F-004.1`): that item of the plan pauses until the owner settles it.

## The product folder (default `product/`)

`product.json` (name, stages), `vision.md`, `mvp.md`,
`questions/Q-*` (each with its `Milestone` or `Feature`), `decisions/D-*`, `features/F-*` (items with
their acceptance criteria, a size: small or complex, `Screens`: yes or no), `checklists/<id>.md`, `toolset.json`, `design/` (`system.md` and one
file per screen with its `Milestone` or `Feature`), `build/<id>/`, `sessions/`, `activity.jsonl` and
`dashboard.html` (generated, not committed). Templates are in Chef's `templates/` folder.

## Rules

1. Propose freely (`add-decision` without `--accepted`). Accepting a decision, approving a screen or a stage needs the owner's explicit word. Silence is not a yes.
2. A question is decided only by an accepted decision that lists it under Answers.
3. Accepted decisions are never edited; a new decision supersedes them.
4. Facts about the outside world carry their source; unverified ones become questions.
5. Chef never mentions a product; `check` fails if it does.
6. **Keep the dashboard live.** Stage moves, decisions and features log themselves. Log the rest as
   it happens: `chef.py log "what you are doing" --kind discovery|design|build|review|test --command "/chef:..."`;
   during a build `chef.py task` logs each agent's start, and you log its end: `--feature` (or
   `--milestone`) `--phase --agent --model --status` (and `--item --round --tests`), so the owner sees who works on what.
7. **After every step:** `check`, `dashboard`, a few lines in `sessions/`, commit, then name the
   next move (`chef.py next`).
8. **Chef's agents, Ponytail, caveman and `mattpocock-skills` come with Chef**, pinned. Everything in the
   catalogue (`chef.py skills`) is **optional**: a reference, not installed. When a task calls for an entry,
   propose it once and say what it adds to this task; on the owner's yes, install, use and record it in
   `toolset.json`; on a no, work without it. Plugin skills are namespaced:
   `mattpocock-skills:grilling`, `mattpocock-skills:domain-modeling`, `mattpocock-skills:research`,
   `mattpocock-skills:prototype`, `mattpocock-skills:diagnosing-bugs` you can call;
   `wayfinder`, `to-tickets` and `setup-matt-pocock-skills` only the owner can start: give them the
   exact command (`/mattpocock-skills:wayfinder ...`) and say why.
9. **A missing dependency is never a dead end.** Say what is missing (`chef.py deps`), then use the
   fallback: no Ponytail, Chef's `code-reviewer` reviews; no mattpocock-skills, ask the questions
   yourself and plan large features as points on the checklist; no caveman, workers write plainly;
   no browser, show mockups as file paths or screenshots in the conversation.

## Commands

The script is `scripts/chef.py` in the Chef plugin (`${CLAUDE_PLUGIN_ROOT}`). Python 3.9+, no
dependencies. Add `--dir <path>` before the command if the folder is not `./product`.

```
chef.py detect | scan              # used by /chef:start
chef.py init --name "..." [--keep]
chef.py adopt --reason "..."       # the existing code is the MVP: shipped
chef.py reopen F-004 --reason "..."
chef.py log "..." [--kind build --feature F-004 --phase TESTS --item F-004.1 --round 1 --tests 12/14]
chef.py add-question --milestone mvp|--feature F-004 --title "..." --context "..." [--blocking] [--item F-004.1]   # --item: found during build
chef.py add-decision --title "..." --decision "..." --why "..." --answers "Q-004" [--accepted]
chef.py accept D-007
chef.py add-feature --title "..." --label MVP|later --goal "..." [--size small]
chef.py add-term "..." "definition" [--avoid word1,word2]   # a term of the product's own, for PRODUCT-GLOSSARY.md
chef.py checklist mvp|F-004        # write it, show what is open
chef.py drop F-007 --reason "..."  # an idea the owner turned down; the file stays
chef.py stage mvp                 # where it is, and the checks for the next move
chef.py stage mvp settled         # move it, or refuse with what is missing
chef.py plan F-004 [--approve]     # the build plan and its crew; --approve on the owner's yes
chef.py task F-004 --item F-004.1 --role Tester   # a handoff packet for one fresh agent
chef.py guard F-004 --item F-004.1     # fail if the builder changed a test file
chef.py cost F-004                 # tokens by role, item, agent and model
chef.py retro F-004                # at DONE: build/F-004/retro.md with the facts from the log
chef.py lesson "..." --feature F-004|--milestone mvp [--about chef]   # a lesson for lessons.md; about Chef: a proposal
chef.py move-over [--yes]         # an old product folder: list what moves; --yes on the owner's yes
chef.py next | status | check
chef.py dashboard [--open]        # a static snapshot
chef.py serve [--open]            # the live dashboard on localhost; run it in the background
chef.py deps | settings | skills
```

## How to talk to the owner

One question at a time, with two to four concrete options and your recommendation. Plain words:
the owner does not need to know how a software factory works. The first time a word comes up,
say what it means: "settled" (what it does is agreed), "acceptance criteria" (how we check it
works), "MVP" (the smallest version worth using), "item" (a small piece of a feature, built and checked on its
own). Use the dashboard's stage names: Idea, Exploring, Shaping, Settled, Designing, Designed,
Building, Shipped. End every step with the next move, as a command the owner can copy.
