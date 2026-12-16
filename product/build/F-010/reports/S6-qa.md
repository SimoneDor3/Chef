Result: fail

Scope: my folders are under /tmp/tmp.YwUxaqfilc (repo, prod, old, old2), not the scratchpad folders named new, old, chk, t1. Nothing here rests on those; no re-run needed.

Medium
- `chef.py next` at shaping, MVP, suggests `/chef:explore mvp` ("still missing: mvp.md filled in ..."). Stage is shaping, so the next move should be `/chef:shape mvp` (skills/shape says shaping is resumed there). Same output from `status` ("next: /chef:explore mvp"). Steps: init, add-feature, stage mvp exploring, add checklist point, settle it, stage mvp shaping, then `next`. Wrong command for the stage.

Low
- `move-over --yes` outside a git repo prints raw `git status failed: fatal: not a git repository (or any of the parent directories): .git` and rc=1. Owner gets no plain sentence (what to do: run git init / use a repository).
- `log --kind` help still lists `discovery` ("note, build, test, review, design, discovery, ..."); the stage is now exploring.
- Plan template: "Who builds mvp" (templates/build-plan.md rendered in plan.md) reads oddly next to "the MVP".
- Dashboard Build tab for a build with a failed builder step and an open blocking question: "Steps" all show done and "Items 2 of 2 done" (my fixture logged a retro and DONE early; may be fixture-caused, unverified).

Criteria (AC)
- AC-018 pass: `python -m unittest tests.test_words -v` in c:\Dev\Chef: 18 tests OK. Temp copy of the repo with "slice of the discovering map" planted in skills/idea/SKILL.md and "gap" in agents/qa.md: DriftTest fails, naming `agents/qa.md: 'gap' (line 38)`, `skills/idea/SKILL.md: 'discovering', 'map', 'slice' (line 25)`. Real repo unchanged.
- AC-003 pass: stages shown and stored as idea, exploring, shaping, settled, designing, designed, building, shipped. Dashboard Product tab track reads Idea, Exploring, Shaping, Settled, Designing, Designed, Building, Shipped. Evidence: scratchpad dash-product.png (caught mid fade-in; text confirmed by DOM dump). No "Design locked" or "Scope locked".
- AC-006 pass (observed): feature with `Screens: no` at settled; dashboard feature page (#/product/F-002) shows Designing "not needed", Designed "not needed". Moving settled to building is refused only for "the MVP is shipped" (a rule of a later feature); designing is offered as the only step, as the message says "it can only move to building" for settled.
- AC-009 pass: help lists `checklist`, `add-question --item` (found during build), no `map`, `gap` or topic commands; `chef.py map` and `topic` are refused as invalid choices. `--feature F-NNN`, `--milestone {mvp}` in help.
- AC-015 pass: old layout product: status, next, check, stage, dashboard all say "... is in the layout of an earlier Chef. Run /chef:start: it shows what will change and moves it over on your yes".
- AC-016/017/021 pass (partial): old layout copy of Chef's own earlier product folder: move-over lists 48 changes (maps to checklists, topics to checklist points, Topic/Item lines to Milestone/Feature, Acceptance criteria to Items, ## Slices to ## Items, slices.json to items.json); applied only with --yes, one commit; `next` proposes "sort the 1 open question(s) and point(s) moved to the MVP: each one stays, goes to a feature, or is dropped". Activity log was left unchanged on the simple fixture. `check` on the moved Chef folder shows 249 separation errors that come from the product being Chef itself (it scans the repo); not judged.
- AC-004, AC-005, AC-007, AC-008, AC-010 (skill behaviour): read the shape, discover and idea skill texts; wording matches the glossary (discover says "this command is now `/chef:explore`", idea runs explore only on yes). Not run end to end (needs an agent session).
- Words walk (init, add-feature, stage through all eight stages, checklist, add-question, add-decision, accept, plan, plan --approve, task, log, guard, cost, retro, lesson, next, status, check, dashboard, serve not run): every message read; all use feature, item, checklist, open question, stage, MVP as in CHEF-GLOSSARY.md. Task packets read "# Task: QA, item F-001.1", "Result: pass | fail | question". Retro: "Questions that reached build", "by item", cost "by item". Dashboard Inbox: "Found during the build ... item F-001.1 is paused until you settle it." reads well. No old word seen.
- Dashboard tabs checked as text and screenshots: Inbox, Build, Product, Decisions; evidence C:/Users/Simone/AppData/Local/Temp/claude/s/627163201823/scratchpad/dash.png, dash-product.png, dash-build.png, dash-decisions.png.
- Full suite `python -m unittest discover -s tests`: second run 8 failures = the S4 baseline exactly (names match). A first run showed 7 failures and 8 errors (runs overlapped with another checker); not reproduced.

Not checked: `serve` (live page), a real agent session for the skills.
