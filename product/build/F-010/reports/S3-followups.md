Left by S3, for later slices:
- S4: skills/explore/SKILL.md tells the agent to add the checklist line after `add-question`; at
  building the command adds it itself, so the line would be doubled.
- S4: DESIGN.md shows `add-question --item F-004.1`; test_s3_r2_verify.py still bans that form in skills.
- S4: `stage <feature> shaping` with a checklist that has no points says the checklist is not
  written; say it needs at least one point.
- S4: `task <feature> --item ../x --role Planner` is not checked against the plan and writes outside
  build/<feature>/tasks; refuse an item the plan does not list, as for the other roles.
- S6: dashboard labels and the words slice and gap; help shows `--feature ITEM`; the dead
  `Screens: no` branch for designed may go only if its test still passes.
- For the summary: an MVP whose features all have no screens still goes through design. S3's plan
  line says `plan --approve` settles a feature; AC-005 and the code use `stage <feature> settled`.

Done in S3's round 3: a question on a feature labelled MVP counts for the MVP's build.
