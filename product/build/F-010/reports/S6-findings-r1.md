Result: fail

Findings of S6's first check, for round 2.
1. (medium) An MVP at shaping whose mvp.md is not filled in yet: `next`, `status` and the dashboard suggest
   `/chef:explore mvp`. /chef:shape is the command that fills mvp.md and the items, so they must suggest
   `/chef:shape mvp`. An open checklist point or an open blocking question still leads to /chef:explore. The same for a feature
   at shaping: what shaping writes (goal, items, criteria, Screens) leads to /chef:shape.
Small ones, in the same round:
2. `move-over --yes` outside a git repository prints git's raw "fatal: not a git repository". Say plainly that
   the move needs the product in a git repository, so that it can be undone, and change nothing.
3. The plan of the MVP says "Who builds mvp": it must read well for the MVP and for a feature.
4. scripts/chef.py cmd_add_term: the path of GLOSSARY-MAP.md is called `checklist_path`, which is also a function.
   Give it a name that says what it is.
5. scripts/chef.py plan_lines: the check that skips a table's heading row was rewritten to avoid a word and changed
   slightly. It must skip what it skipped before S6 (a heading row starting with "slice |", "item |", "id |") and nothing more.
6. skills/build step 3: "may use another word for it" is vague. Say: a first line that is none of the three comes from an
   earlier Chef and is read as `question`.
7. DESIGN.md, the sentence on questions "whose file names no milestone or feature" reads badly.
Left as they are (low): `items` in the dashboard's data means two things; the `reopened` record in
product.json keeps the key `item`; hand-edited log lines with lists as values crash cost and retro; the drift
test's exceptions hold for a whole file.
