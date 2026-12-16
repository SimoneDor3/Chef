Result: pass

Orchestrator's note for S4, from AC-012, AC-013, D-014, D-028, DESIGN.md and what S3 left.

1. Items in the feature file: `## Items`, `### F-NNN.n Title`, each with its own `- **AC-001** ...`
   lines (AC-012). `chef.py add-feature` writes a file whose first item is `### F-NNN.1 ...`.
   `check` reports an item heading whose number belongs to another feature, or used twice.
2. A build plan lists items by id: `- F-004.1 Title - how`. A split is one line per piece:
   `- F-004.1a Title - how (split of F-004.1, AC-001, AC-002)`. Each piece keeps its own id
   (`F-004.1a`) in `task`, `log`, `guard` and `add-question --item`.
3. "The same acceptance criteria" means: the pieces of one item, taken together, name exactly the
   criteria the item has in its feature file. A piece may carry only some of them. Missing, unknown
   or another item's criteria, or a split of an item that does not exist: `check` fails and
   `plan <feature> --approve` is refused, both naming the item and the criteria.
   This holds in the MVP's plan too (the item is looked up in its own feature).
   Plans without a split, and ids like S1 in a running build, work as before.
4. The owner's yes on the plan (`plan --approve`) approves the split; no other step. Before that yes
   no task after PLAN starts, as today.
5. A change to criteria during a build is `add-question --feature F-004 --item F-004.1a ...`: the
   feature stays at building, only that item pauses, the other piece goes on (D-028).
6. From S3: `stage <feature> shaping` on a checklist with no points must say it needs a point, not
   that it is not written. `task <feature> --item <id> --role Planner` refuses an id the plan does
   not list, and never writes outside build/<feature>/. skills/explore must not tell the agent to add
   a checklist line that add-question already adds at building. A skill may show `--item F-NNN.n`
   (the old test that bans it contradicts DESIGN.md).
7. skills/shape, the planner's instructions (agents/planner.md, its packet) and
   templates/build-plan.md tell the same: items are ordered, a split is proposed in the plan,
   criteria never change there.

Baseline: 8 Windows failures (test_chef.py and test_flows.py): test_dashboard_escapes_and_shows_next_move,
test_dashboard_has_a_theme_switch, test_ten_commands_plus_the_shared_rules_skill,
test_the_builder_never_edits_a_test, test_deps_names_the_fallback, test_deps_reports_missing,
test_each_task_gets_a_packet_for_one_fresh_agent, test_skills_reports_curated_and_unknown_ecc_names.
Never run anything that writes on c:\Dev\Chef\product, and never use git stash. Work in temp folders,
tests/ (testers only) and your own report.
