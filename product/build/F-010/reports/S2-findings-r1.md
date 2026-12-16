Result: fail

Round 1 findings of S2 to fix, gathered by the orchestrator from the six reports. All in scripts/chef.py.

Must fix:
1. `move-over --yes` deletes or rewrites files git does not track, or writes files git ignores (security, ~1641). Before writing anything, refuse and name the files when a file the move deletes or rewrites is untracked, or a file it writes is ignored.
2. Rollback claims success when `git reset` failed (silent failures, ~1626-1630). Report a failed restore as such; keep the original error's type and text (~1615).
3. A listed change whose row pattern does not match is silently skipped (~1539). Stop and name the file.
4. Rollback leaves the empty folders it created (`checklists/`). Remove them.
5. Topics labelled `later` become points marked "(to sort)"; MVP topics do not (simplicity, ~1500; D-027).
6. A question whose `Item:` names no existing feature goes to `Milestone: mvp`, to sort (D-027: every question not naming a feature goes to the MVP). Test: test_ac_021_a_question_naming_an_unknown_feature_still_names_something_valid.
7. `add-question` refuses an empty title and one with a line break or a `|`, as `gap` already does. Test: test_ac_020_an_empty_title_is_refused.
8. Moved checklists keep their line endings (~671, ~1514).
9. `old_layout` is also true for a screen with an `Item:` row (~1431).
10. Only open questions and open later topics moved to the MVP count as to sort; decided and dropped ones do not, and `next` proposes no interview when none is left (D-029).

Small cuts: `in OLD_STAGES` instead of `in list(OLD_STAGES)`; fold `git_or_stop` into `git()` if it stays simple.

Not in this round: invalid JSON in items.json read as empty (older than this slice).
