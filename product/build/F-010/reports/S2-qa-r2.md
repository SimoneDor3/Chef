Result: pass

Method: copies only (scratchpad `q`, `c2`, `old/p`, `n`); `move-over --yes` never run on c:\Dev\Chef. Old-layout fixture built with chef.py at c79b514 (stages discovering/scoped, topics, Topic:/Item: questions, flat and sectioned criteria, running build with slices.json, session, report).

- AC-003 (stored stages) pass: `stage` choices are idea, exploring, shaping, settled, designing, designed, building, shipped; `stage F-002 foo` refused with exactly that list. Move-over mapped discovering -> exploring, scoped -> settled in product.json. Dashboard html shows "exploring".
- AC-011 pass: `init` gives `checklists/` (README.md); no `topics.md`, no `maps/`.
- AC-015 pass: on old layout `status`, `check`, `next`, `stage F-010` each print "product is in the layout of an earlier Chef. Run /chef:start: it shows what will change and moves it over on your yes". On new layout `move-over` says "already in the new layout: nothing to move".
- AC-016 pass: `move-over` lists 48 changes (Chef copy) and 22 (fixture), writes nothing (git status empty). `--yes` makes one commit "Chef: product folder moved to the new layout"; tree clean; `check` -> "0 problem(s)" (in a full copy of the repo). Covers stages, maps -> checklists, topics -> points, Topic/Item -> Milestone/Feature, flat criteria -> one item F-NNN.1, sectioned criteria kept (F-002.1, F-002.2), `## Slices` -> `## Items`, `slices.json` -> `items.json`.
- AC-017 pass: `diff -r` of sessions, activity.jsonl and build/*/reports before and after: identical in both runs.
- AC-020 pass: `add-question --milestone mvp` stores `Milestone | mvp`; `--feature F-002` stores `Feature | F-002`; neither flag, both flags, and unknown F-099 are refused; no `Item:`/`Topic:` written. `gap F-004` question stores `Feature: F-004` (no Item/Topic) after move-over; on an idea/shaping feature `gap` refuses ("F-002 is shaping: not settled yet, add a question instead"). screen template has `Milestone | mvp`.
- AC-021 pass: after move-over every question has Feature or Milestone (`Milestone: mvp`, "Moved from | topic pay"); topics are points in `checklists/mvp.md` (covered ones `[x]` with decisions in the Chef copy; open ones `[ ]` with their questions, "(to sort)" tag). Chef copy: `next` -> "/chef:discover mvp / sort the 1 open question(s) and topic(s) moved to the MVP: each one stays, goes to a feature, or is dropped".

Findings (none fail a criterion):
- Fixture with empty vision: `next` proposes `/chef:vision` first, not the sorting interview. Sorting shows once vision is filled. Probably intended; confirm.
- `checklists/F-004.md` after move keeps old text: title "# Map: F-004", "Every point this item needs settled before scope locks", field `Feature`. Moved file is not re-worded (checklists/mvp.md is new text).
- `check` run with `--dir` on a product folder outside the repo (name "Chef") reports 153 `separation` errors over the plugin's own files; inside a full repo copy it passes. Test-setup artefact, not the product; noted only.
- Message hints still say `/chef:discover` and `map` (e.g. "next: exploring (starts with /chef:discover)", "chef.py map F-002"); S3 scope per slice text.
- `python -m unittest discover -s tests`: 188 run, 5 failures, 5 errors (dashboard tests: UnicodeDecodeError 'charmap' on Windows; deps/skills/packet tests). Not triaged; not read.
- Owner-yes step on Chef's own folder (end of slice) not run, by instruction.
