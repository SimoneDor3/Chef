Result: fail

Round 1 findings of S3 to fix, gathered by the orchestrator. All in scripts/chef.py.

1. `add-question --item` with an id the approved plan does not have must be refused, naming the plan's
   items (security, tester). Test exists: test_ac_009_an_item_the_plan_does_not_have_is_refused.
2. A question raised while the feature is at building without `--item` (blocking) must be recorded as
   found during build, go on the checklist and block `shipped`, as `gap` without `--slice` did (security).
3. `next` for a settled feature with `Screens: no` whose building check fails never proposes
   `/chef:design`; it names what closes the check, e.g. `/chef:build mvp` (Python review).
4. `stage <feature> shaping` is refused for a complex feature with no checklist file, as settling is
   (Python review). A small feature needs none.
5. `add-question` checks everything before writing: a failure never leaves a question without its
   checklist point (Python review).
6. `checklist` prints its labels aligned, with the same words as `stage` (PASS / OPEN).
7. DESIGN.md's example `--item F-004.1` must match what finding 1 accepts: inside a running build the
   ids are the plan's items.

Known slip, not a finding: the plan says `plan --approve` settles; AC-005 and the code use `stage`.
Not in this slice: dashboard labels and "slice"/"gap" wording (S6).

Note on 3: the tester found no command that reaches it today (`next` picks the MVP first). Make the
branch right if it stays, or remove it if it can never run; the guard test stays.
