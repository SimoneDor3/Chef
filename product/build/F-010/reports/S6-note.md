Result: pass

Orchestrator's note for S6, from AC-003, AC-018, AC-017, D-007, D-011, D-021, CHEF-GLOSSARY.md and what
S2 to S5 left.

The drift test (AC-018), tests/test_words.py, written by the tester:
1. It reads every word on the `_Avoid_:` lines of CHEF-GLOSSARY.md (an empty line must not swallow the next
   heading) and scans skills/, agents/, templates/, DESIGN.md, README.md, scripts/chef.py and
   scripts/dashboard/ (not vendor/, not __pycache__). Whole words, any capitals, the singular and the
   plain plural (slice, slices). A failure names the file, the line and the word.
2. Not words of Chef's: file names kept by decision (GLOSSARY-MAP.md). Names joined by an underscore
   (plan_slices) are one word to a reader too: the test also splits names at `_`, so plan_slices is found.
3. Exceptions are a short list `(file, text, reason)` in the test. `text` is the exact allowed
   text that holds the avoided word (like `.map(`, `.slice(`, `gap:` in CSS, `"discovering"` of the
   move-over), never a bare avoided word, so one exception never opens a whole file. An exception
   no longer used fails the test. The tester writes the ones it can justify now: language and CSS
   syntax, the old names the move-over must read, plain English in agents and skills copied from elsewhere only
   when rewording is silly. Aim for about 20 or fewer; prefer rewording.
4. The test also has tests of itself on temp files: a planted word is found, an excepted one is not.

The words (AC-003 and the rest), built by the builder:
5. Dashboard and chef.py stage labels are the stage's own word: Idea, Exploring, Shaping, Settled,
   Designing, Designed ("Design locked" goes), Building, Shipped; for the MVP and features.
6. slice -> item everywhere people or agents read it: messages, help, packets ("# Task: Tester, item
   S1"), agents, skills, README, retro, cost ("by item"), dashboard. What the old texts called "item" in
   the sense of MVP or feature becomes "feature" or "the MVP or a feature" where it would now be confusing:
   an item is only a piece of a feature. Help shows `--feature F-NNN`, not `--feature ITEM`.
7. A report's first line becomes `Result: pass | fail | question` (was gap). Readers of old reports
   accept `gap` too. Retro: "Questions that reached build".
8. map -> checklist: templates/map.md becomes templates/checklist.md; README, messages. A checklist
   moved from an old layout that still says "Map" in its title line gets the new title from the move-over.
   topic: templates/session.md and the sessions README use other words ("subject").
9. activity.jsonl: new lines store `feature` (F-NNN) or `milestone` (mvp) and `item` (S1, F-004.1). Old lines
   (`item` = mvp or F-NNN, `slice`) are read as before and never rewritten (AC-017); the dashboard, cost,
   retro, next and the running build F-010, whose log has both kinds, count them together.
10. product.json, items.json and stored files keep their meaning; nothing else stored changes.
11. skills/build: the planner writes `- F-NNN.n Title`, not `- S1 Title`; a changed split needs a new yes,
    like a changed crew.
12. An open question with no valid home is shown on the dashboard, not only counted.
Behaviour otherwise stays the same. Existing tests that assert an old word are corrected by the tester,
in this step, before the build.

Baseline: the 8 Windows failures of S4-note.md. Never run anything that writes on c:\Dev\Chef\product;
never use git stash. Work in temp folders, tests/ (testers only) and your own report. Never write the tests'
sample product name in a report.
