Result: fail

For the tester's last VERIFY pass. Findings to check: S3-findings-r2.md. Two tests are suspected of
contradicting findings 7 and 8; judge each yourself and correct it only if you agree:
1. tests/test_s3_commands.py test_ac_009_checklist_lists_the_open_points refuses any OPEN line naming
   Hosting, but its D-001 does not exist, so that failed check is rightly OPEN.
2. tests/test_s3_r2_verify.py test_ac_009_design_md_example_uses_an_id_the_plan_accepts refuses the
   F-004.1 form that finding 8 asks for; the example should run on a plan that lists F-004.1.
Report `fail` only for a broken criterion or finding; list oddities separately.
