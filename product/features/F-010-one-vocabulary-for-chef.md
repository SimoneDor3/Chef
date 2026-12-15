# F-010: One vocabulary for Chef

| Field | Value |
|---|---|
| Label | later |
| Size | complex |
| Screens | no |
| Journeys | - |
| Decisions | D-007, D-008, D-009, D-010, D-011, D-012, D-013, D-014, D-015, D-016, D-017, D-018, D-019, D-020, D-021, D-023, D-024, D-025, D-026, D-027, D-028, D-029 |

## Goal

A glossary of Chef's own domain, and every command, stage, file, doc and dashboard label renamed
against it, so the owner reads one word for each thing and Chef stores the same word (D-007).

## Scope

- In: `CHEF-GLOSSARY.md` and the glossary map; the stages with shaping and settled; items written
  while shaping; `/chef:explore`, `/chef:shape` and the `/chef:discover` signpost; `chef.py`
  commands; the product folder (`checklists/`, no `topics.md`, items in the feature file); no
  design for features without screens; moving old product folders over; the drift test; DESIGN.md,
  README, skills, agents, templates and the dashboard in the new words.
- Out: milestones other than the MVP, releases and the backlog (F-011 Milestones); the board and timeline
  (F-012); splitting `chef.py` into modules (F-017); the word check for products (F-018).

## Acceptance criteria

By item (D-019). Chef 0.6.2 reads criteria only under this heading; F-010 renames it to Items.

### F-010.1 The glossary

- **AC-001** Given Chef's repository, when it is read, then `CHEF-GLOSSARY.md` at the root defines every term of D-011, each in one or two sentences, with the words it replaces under `_Avoid_`; milestone, release and backlog are marked as coming with F-011.
- **AC-002** Given Chef's repository, when a Matt Pocock skill looks for a glossary, then `GLOSSARY-MAP.md` at the root points it to `CHEF-GLOSSARY.md`, and DESIGN.md and the shared rules skill link it.

### F-010.2 Stages

- **AC-003** Given any feature, when its stage is shown or stored, then it is one of idea, exploring, shaping, settled, designing, designed, building, shipped, and the dashboard label is the same word.
- **AC-004** Given a feature in exploring with an open point on its checklist, when `/chef:shape` runs, then it is refused and the open points are listed.
- **AC-005** Given a feature in shaping, when `/chef:approve` asks to settle it, then it is refused unless every item has acceptance criteria and the feature says whether it has screens.
- **AC-006** Given a settled feature with `Screens: no`, when the owner approves, then it moves to building without designing, and the dashboard shows designing and designed as not needed.

### F-010.3 Commands

- **AC-007** Given a feature at idea, when `/chef:explore <feature>` runs, then it moves to exploring and Chef runs the interview with grilling and domain-modeling in the same conversation.
- **AC-008** Given this release, when the owner types `/chef:discover <feature>`, then Chef says it is now `/chef:explore` and runs it.
- **AC-009** Given `chef.py`, when its help is read, then `checklist` replaces `map`, a question raised during build replaces `gap`, and the topic commands are gone.
- **AC-010** Given `/chef:idea` with "explore now", when the owner says yes, then exploring starts in the same conversation; without a yes the feature stays at idea.
- **AC-019** Given the MVP, when it is shown or named in commands, skills and the dashboard, then it is the MVP milestone, id `mvp`, with its stages as today; commands take `<milestone | feature>` and `mvp` is the only milestone.
- **AC-020** Given a screen or a question tied to the MVP or a feature, when it is written, then it stores `Milestone: mvp` or `Feature: F-NNN`, never `Item:`.

### F-010.4 Product folder and items

- **AC-011** Given a new product, when `/chef:vision` creates the folder, then it has `checklists/` and no `topics.md` or `maps/`.
- **AC-012** Given a feature in shaping, when its items are written, then they sit in an Items section of the feature file, numbered within the feature (F-010.1), each with its own acceptance criteria.
- **AC-013** Given a build plan, when the planner proposes splitting an item, then the plan shows the split with the same acceptance criteria, and the owner's yes on the plan approves it; a change to acceptance criteria becomes an open question, the feature stays at building and only that item pauses.
- **AC-014** Given a product being explored, when a term of its own is agreed, then it is written to `PRODUCT-GLOSSARY.md` at the product's root, with a `GLOSSARY-MAP.md` pointing to it.

### F-010.5 Moving old products over

- **AC-015** Given a product folder in the old layout, when any Chef command other than `/chef:start` runs, then it stops and says to run `/chef:start`.
- **AC-016** Given a product folder in the old layout, when `/chef:start` runs, then it lists every change (stage values, `maps/` to `checklists/`, topics to checklist points, `Item:` lines to `Milestone:` or `Feature:`, each `### F-NNN.n` section kept as an item, one item for a feature with a flat list; a running build's `## Slices` and `slices.json` renamed to `## Items` and `items.json`), and applies them in one commit only on the owner's yes, then `check` passes.
- **AC-017** Given the move, when it is done, then session notes, the activity log and past build reports are unchanged.
- **AC-021** Given the move, when it is done, then every question names a feature or `Milestone: mvp`, topics are points on the MVP's checklist (covered ones settled with their decisions), stages map `discovering` to `exploring` and `scoped` to `settled`, and `next` proposes an interview that sorts each question moved to the MVP that still needs an answer: stays, goes to a feature, or dropped (decided and dropped ones stay as history).

### F-010.6 Keeping the words

- **AC-018** Given a word listed under `_Avoid_` in `CHEF-GLOSSARY.md`, when it appears as a whole word in Chef's skills, agents, templates, DESIGN.md, README, `chef.py` or dashboard, then a unit test fails and names the file and word, unless the use is on the short list of allowed exceptions.

## Open points

None.
