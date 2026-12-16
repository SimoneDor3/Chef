Result: fail

Findings of S4's first check, for round 2.
1. (medium) A split added or changed after the owner's yes keeps the approval. AC-013: the owner's yes
   on the plan approves the split, so a split the owner has not seen is not approved. Like a crew
   change: when the pieces, or the criteria each piece names, differ from what was approved,
   `plan` shows the approval as open and says the split changed since, tasks after PLAN are refused,
   and `plan <feature> --approve` approves the new split. Changing only a title or the how text, or
   the order, needs no new yes. A plan approved before this existed, with no split, stays approved.
2. (low) A question that pauses F-001.1 must also pause its pieces: after F-001.1 is split, a task for
   F-001.1a is refused while that question is open.
3. (low) `- F-001.1A Title` (capital letter) is read as `F-001` and skips the split check; `check`
   must report it as a wrong piece id.
4. (low) A plan that lists an item whole and also split is refused by `check` and by the approval:
   the work would be done twice.
Out of scope, for later: ids that clash when several records are added at the same instant; item
headings inside a code fence; `log --item` accepting an id the plan does not list.
