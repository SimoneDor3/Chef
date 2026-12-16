Result: pass

Method: temp product folders only (C:/Users/Simone/AppData/Local/Temp/qa2), `python scripts/chef.py --dir <temp>`. Nothing written on c:\Dev\Chef\product but this report. No source read.

Round 1 findings
1. fixed. MVP at shaping, mvp.md still TODO: `next`, `status` and the dashboard give `/chef:shape mvp` ("mvp.md filled in (still empty: Goal, In, Out, How we know it works)"). Open checklist point and open blocking question at shaping still give `/chef:explore mvp`. Feature at shaping: goal/items/criteria missing, then Screens missing, both `/chef:shape F-002`; open blocking question gives `/chef:explore F-002`.
2. fixed. `move-over --yes` outside git: "refused: the product is not in a git repository. The move needs one, so that it can be undone; nothing was changed", rc=1, folder unchanged.
3. fixed. Plan reads "Who builds the MVP, on which model, and why." (checked for the MVP; a feature plan was not generated).
4, 5. not checked: source only, outside what QA may read.
6. fixed. skills/build/SKILL.md:67 "A first line that is none of the three comes from an earlier Chef: read it as `question`."
7. fixed. DESIGN.md:299 "Questions that belong to no milestone or feature come last."

Walk, MVP (suggestion and reason at each stage)
- idea, vision empty: `/chef:vision` "finish the vision: ..." ok.
- idea, vision filled: `/chef:explore mvp` "move mvp to exploring" ok.
- exploring, no checklist point: `/chef:explore mvp` "still missing: checklists/mvp.md has at least one point (chef.py checklist mvp)" ok. Open point: `/chef:explore mvp` "no open point on the checklist (Payment provider)" ok. All closed: `/chef:shape mvp` "move mvp to shaping" ok.
- shaping: mvp.md empty -> `/chef:shape mvp`; blocking question -> `/chef:explore mvp`; item without criteria -> `/chef:shape mvp` "every item of every MVP feature has acceptance criteria (missing: F-001)"; toolset.json missing -> `/chef:explore mvp` (explore writes it, right); all done -> `/chef:approve mvp` "ready to be settled: say yes or no".
- settled: `/chef:design system`. designing: system unapproved -> `/chef:design system`; no screen -> `/chef:design mvp`; screen approved -> `/chef:approve mvp`.
- designed: `/chef:build mvp` "move mvp to building". building: no plan -> `/chef:build mvp` "the planner writes the plan and picks the crew"; plan filled -> `/chef:approve mvp` "the plan and crew of mvp wait for your yes"; approved -> `/chef:build mvp` "start item F-001.1: the tester writes its failing tests"; summary + retro written -> `/chef:approve mvp` "ready to be shipped".
- shipped: `/chef:explore F-002`.
Walk, later feature F-002 (Screens yes) and F-003 (Screens no)
- idea -> `/chef:explore F-002`; exploring (no checklist / open point / closed) -> explore, explore, `/chef:shape F-002`; shaping (no goal; Screens "-"; blocking question; all filled) -> shape, shape, explore, `/chef:approve F-002`; settled -> `/chef:design F-002`; designing no screen -> `/chef:design F-002`; screen approved -> `/chef:approve F-002`; designed -> `/chef:build F-002`; building -> `/chef:build F-002`.
- F-003 (Screens no): settled -> "waiting on you: F-003: ready to start building (/chef:approve F-003)"; moved settled -> building directly; dashboard shows "not needed" for designing and designed.
- Stage words in output are only the eight of AC-003. Help lists `checklist`, no `map`, `gap`, topic commands (AC-009).
- Old layout: `next` and `status` say to run /chef:start; `move-over` lists 4 changes and writes nothing without --yes.

Low (not failing)
- `chef.py drop` help does not say what it takes; `drop --reason x Q-002` and `D-002` print "Q-002 not found" though the question file exists. (drop probably takes features only.)
- designing, screens approved: reason "mvp is ready to be designed: say yes or no" reads as if design had not started; "ready to be marked designed" would read better.
- An MVP whose features all have Screens: no still goes settled -> designing and asks for `/chef:design system` ("set the shared look before designing screens") and an approved screen; no "not needed" path for the MVP. Possibly by design (AC-006 names features only).
- Decision waiting with a question it answers (D-001 answers Q-001, blocking, shaping): `next` gives `/chef:explore mvp` "D-001 (Email login) waits for your yes or no"; `/chef:approve` or similar might fit better.
- Round 1 low items left as they were.
