Result: gap

## Question for the owner

When topics go away, where do the topics labelled "later" and the questions filed under any topic go, and what does a question that is tied to neither the MVP nor a feature store?

Why it blocks:
- D-011 (product/decisions/D-011-chef-s-glossary.md:13): "Topic goes away: questions belong to a feature's checklist." AC-016 (product/features/F-010-one-vocabulary-for-chef.md:61) says "topics to checklist points" but not which checklist. Topics are product-wide, labelled MVP or later, and not linked to any feature (DESIGN.md:128, templates/feature.md has no topic field).
- Every question stores `Topic` (templates/question.md:6), and check fails without a known topic (scripts/chef.py:1376, :1381). AC-020 covers only questions tied to the MVP or a feature. A question under a "later" topic has no milestone or feature to point to.
- AC-016 needs "then check passes" after the move. Settled checklist points must name an accepted decision (scripts/chef.py:380). A "covered" topic changed into a settled point with no decision fails that check.
- This sets the interface of the slice that changes the stored layout and does the move-over (the question template, `add-question`, the topic-to-point rule), and it comes before every other slice. In Chef's own folder: `stack` (MVP, covered), `vocabulary` (later, covered, its scope names F-010) and `gaps` (later, open) (product/topics.md:8-10).

Options:
1. MVP topics become points on `checklists/mvp.md`. A "later" topic becomes a point on the mvp checklist, marked out. Each question stores `Milestone: mvp` unless it already has `Item:`, which becomes `Feature:`. A covered topic becomes a settled point that names the decisions answering its questions. (Recommended: nothing new is made, every question gets a home and check can pass.)
2. A "later" topic with open questions becomes a new feature at idea, and its questions go on that feature's checklist. This creates features the owner never added.
3. Questions keep an optional free `Area` field in place of Topic, and topics.md is deleted. This is still a topic under a new name, so it goes against D-011.

## Found while reading (for the next round, no action taken)

- Slice order to propose once this is answered: S1 glossary and DESIGN.md (AC-001, AC-002). S2 the new stored layout, the guard and the move-over in one slice (AC-003 stored values, AC-011, AC-015 to AC-017, AC-020), ending with /chef:start run on Chef's own folder on the owner's yes (D-026). S3 commands and stage rules (AC-004 to AC-010, AC-019). S4 items in the feature file and plan splits (AC-012, AC-013). S5 product glossary (AC-014). S6 skills, agents, templates, README and dashboard in the new words, plus the drift test (AC-018), last.
- Why the stored layout comes in one slice: if the repo's chef.py drives this build, a partial change (e.g. STAGES at scripts/chef.py:57 without the move-over) cannot read Chef's own product.json, plan.md `## Slices` or maps/. If the stored-word changes are split across slices, the build breaks between them. Which chef.py runs this build (installed plugin or repo copy) is not recorded: .claude/settings.json:19-25 does not enable the chef plugin.
- Stage mapping for the move-over is not written anywhere: discovering to exploring (the dashboard already says "Exploring", scripts/chef.py:70) and scoped to settled are implied. D-020 names "stage values" only.
- The `gap` command checks the stage against "scoped" (scripts/chef.py:419) and writes to the `gaps` topic (scripts/chef.py:423-425). Both go away with the answer above.
- The lessons at product/lessons.md:11, :16 and :17 still apply (no `chef.py settings`; check's 41 failures in Chef's own repository; 9 tests already failing on Windows as the baseline).

plan.md not edited: slices, risks and crew wait on the answer above.
