Result: fail

For the tester's VERIFY pass. Three tests are suspected wrong; judge each against the criteria yourself
and correct it only if you agree:
1. tests/test_flows.py test_journey_adopt_existing_code_then_build_a_feature expects `/chef:design system`
   after settling a feature with `Screens: no`; AC-006 says that feature skips design.
2. tests/test_chef.py test_settling_needs_a_checklist_with_nothing_open settles the MVP a second time
   while it is already settled.
3. tests/test_s3_commands.py test_ac_009_checklist_refuses_what_is_not_the_mvp_or_a_feature expects an
   empty checklists/ folder, but a new product's has README.md.
Also test: `add-question --item` with an item id the build's plan does not have.
