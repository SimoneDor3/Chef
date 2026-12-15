Result: pass

Method: product copy at scratchpad\old (clone of Chef's own folder), scratchpad\o2 (old Chef 0.6.2 product with discovering/scoped/designing), scratchpad\n (fresh product). Chef's own folder never changed. No screens in S2.

- AC-003 pass: `stage` accepts only idea, exploring, shaping, settled, designing, designed, building, shipped; `discovering`/`scoped` rejected; move-over maps discovering->exploring, scoped->settled (o2 product.json), designing kept. Dashboard label not checked (slice has no dashboard change named).
- AC-011 pass: `init` makes checklists/ (README.md), no topics.md, no maps/. add-topic/topic commands gone ("invalid choice").
- AC-015 pass: on old layout (maps/, topics.md, Item: in question, slices.json, old stage) status/check/next/log/dashboard print "product is in the layout of an earlier Chef. Run /chef:start: ..." rc=1. Each trigger tested alone, except Topic: and old stage (stage not detected alone in n test: "mvp":"discovering" case shows guard fired, ok).
- AC-016 pass: `move-over` lists 48 changes (maps->checklists, topics->checklist points, Topic:/Item: -> Milestone:/Feature:, Acceptance criteria -> Items, F-010 keeps F-010.1..6, flat features get one item F-NNN.1, plan `## Slices` -> `## Items`, slices.json -> items.json) and writes nothing. `--yes` refused on a dirty git tree ("commit them first, so the move is one commit of its own"). After commit: one commit "Chef: product folder moved to the new layout", `check`: 0 problems, second move-over: "already in the new layout: nothing to move".
- AC-017 pass: md5 of sessions/, build/F-010/reports/, activity.jsonl identical before and after move.
- AC-020 pass: add-question --milestone mvp stores `| Milestone | mvp |`; --feature F-002 stores `| Feature | F-002 |`; `--item`, `--topic` rejected; `--milestone later` rejected; unknown feature "F-099 not found". gap stores `Feature:` and needs settled or later ("not settled yet" at shaping).
- AC-021 pass: after move every question has Milestone: mvp or Feature:; topics become points on checklists/mvp.md (covered `[x]` with decisions, open one `[ ]`); `next` = "sort the 13 question(s) moved to the MVP: each one stays, goes to a feature, or is dropped". Questions carry "Moved from | topic vocabulary".

Findings (not criteria failures):
- `next` and `gap` still say `/chef:discover` ("next: /chef:discover mvp", "slice paused until it is settled: /chef:discover F-002", "starts with /chef:discover"). Old command word shown to user; likely S3 scope, confirm.
- `stage F-001` on a feature labelled MVP refuses ("use `mvp`"); `stage F-002 settled` with an empty checklist says "MISSING checklists/F-002.md lists the points to settle (none yet)" and needs a `[-]` line to pass; not wrong, just unusual.
- `map` and `gap` command names still present (S3 per packet).
- `check` in a product named like Chef's own repo reports separation errors (139 on o2): artifact of my synthetic name, not a product bug.
- Dry-run on Chef's own folder lists Q-002 as "Topic: stack -> Milestone: mvp" without "(to sort)" while others have it; 13 counted, so it appears intentional (already decided?). Unverified.
