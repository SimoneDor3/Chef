Result: gap

## Question for the owner

What is the one word for "the MVP or a feature", the thing that has a stage, a build folder and screens?

Why it blocks:
- D-011 (product/decisions/D-011-chef-s-glossary.md:13) removes "item meaning the MVP or a feature" and gives "item" a new meaning (a piece of a feature, F-010.1). It names no replacement word. D-007 asks for one word everywhere, stored ids included.
- That word is in the interface of almost every slice: the `Item` field of screens (scripts/chef.py:444, :632), of questions raised during build (scripts/chef.py:388, :430), of checklists (templates/map.md, product/maps/F-010.md:5) and of task packets (templates/task.md); the `<item>` argument of every chef.py command and skill; `build/<item>/`; the dashboard's per-stage `items` list (scripts/chef.py:1983); DESIGN.md throughout (e.g. DESIGN.md:356 "when the item has screens").
- After F-010, a file that says `Item: F-010` would mean a feature, while "item" means F-010.1. The drift test (AC-018) cannot catch this because "item" is a valid word.
- If the stored field is renamed, /chef:start also has to rename it. D-020 does not list that change, so the owner needs to agree to it.
- AC-003 says "Given any feature" but the MVP keeps a stage in product.json until F-011 makes it a milestone, so the AC wording does not settle it either.

Options:
1. "feature" is the stage holder, and the MVP is called "the MVP". Stored field `Feature: mvp | F-xxx`. /chef:start renames `Item:` to `Feature:` in screens, questions and checklists. (Recommended: it matches AC-003 and AC-007 ("/chef:explore <feature>"), and F-011 renames the MVP to a milestone later.)
2. "milestone" for the MVP now, and "feature" for the rest. This pulls part of F-011 into F-010, which is out of scope per the feature file, line 23.
3. Keep "item" for both until F-011. This contradicts D-011 and D-007.

## Found while reading (for the next round, no action taken)

- Chef's own product folder is in the old layout: product/maps/F-010.md and product/topics.md exist, and features use `## Acceptance criteria`. Once the old-layout guard (AC-015) lands, every chef.py command stops this build until /chef:start runs with the owner's yes. The guard and Chef's own move-over have to come in the last slice.
- The move-over rule "one item per feature past shaping" (D-020) would merge F-010's six `### F-010.n` sections (product/features/F-010-one-vocabulary-for-chef.md:30-64) into one item, unless the move keeps existing numbered sections.
- This build's own plan uses `## Slices` and `slices.json` (scripts/chef.py:604-622). Renaming them in chef.py during the build breaks the build that is running. D-020's move-over list does not cover in-progress build plans.
- For the drift test (AC-018), avoid words also appear as code and in third-party files: `gap` in scripts/dashboard/app.css (CSS property), Python `map(` in scripts/chef.py, vendor files scripts/dashboard/vendor/*.umd.js, and ECC agents (agents/a11y-architect.md and others) in ordinary English. The list of allowed exceptions will not stay short unless vendor/ and the CSS and Python keywords are excluded by rule.
- Lesson (product/lessons.md:16): `check` fails 41 times in Chef's own repository, so AC-016's "then check passes" can only be checked on a temporary product, not on Chef itself.
- Lesson (product/lessons.md:17): 9 tests already fail on Windows. The tester and builder need that list as a baseline.
- Lesson (product/lessons.md:11): do not run `chef.py settings` during this build. It removes the Ponytail declaration, and the code reviewer (ponytail-review) needs it.
- In Chef's own repository, GLOSSARY-MAP.md points to CHEF-GLOSSARY.md (AC-002). A product term written per AC-014 must not overwrite that pointer.

plan.md not edited: slices, risks and crew wait on the answer above.
