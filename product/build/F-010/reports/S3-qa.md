Result: fail

Method: scratch product in a temp folder (`chef.py --dir <tmp>/product`): init, add-feature, stage, checklist, add-question, plan, retro, dashboard; dashboard opened in headless Chrome (screenshots in `C:\Users\Simone\AppData\Local\Temp\tmp.D50lf3975F\`: `dash.png`, `build.png`, `product.png`). Skills read as the owner would read them. Slash commands (skills) cannot be run here; checked by reading their text only.

- AC-003 fail: dashboard label for `designed` is "Design locked", not "designed" (Product page, stage strip, `product.png`). Glossary lists "design locked" under `_Avoid_`. Other seven labels match.
- AC-004 pass: F-002 exploring with 2 open points, `chef.py stage F-002 shaping` -> `refused: F-002 cannot move to shaping yet` / `MISSING no open point on the checklist (Payment provider (Q-001); Second thing (Q-002))`, rc=1. With points set to out `[-]` it moved to shaping. `/chef:shape` skill text says to refuse and list points (read only).
- AC-005 pass: shaping F-002 with `Screens: maybe` -> `refused ... MISSING F-002 says whether it has screens (Screens: yes or no)`. With template placeholders in the Items -> refused (`has a goal, and every item has acceptance criteria`). With criteria + `Screens: no` -> `shaping -> settled`. Note: the settling command is `chef.py stage <f> settled`; `chef.py plan F-002 --approve` on shaping or settled is refused with "its plan is written once it is building". The slice text says `plan --approve` settles; it does not. Needs a decision on which is meant (see gap question below).
- AC-006 pass: MVP shipped, settled F-002 (`Screens: no`): `stage F-002 designing` refused ("can only move to building"), `stage F-002 building` -> `settled -> building`. Dashboard data has `"designing": "not needed", "designed": "not needed"` and the Product page shows "not needed" under Designing and Design locked (`product.png`). Note: the same "not needed" shows although the MVP itself was designed; it is global, not per item.
- AC-006 note: an MVP whose only feature has `Screens: no` still has to go through designing (needs approved system.md and a screen). Not covered by AC-006 (feature only), reported as a fact.
- AC-007 pass (text only): `skills/explore/SKILL.md` moves idea -> exploring via `chef.py stage <item> exploring` and runs the interview in the same conversation (grilling, domain-modeling named). CLI side: `stage F-002 exploring` -> `idea -> exploring`, writes `checklists/F-002.md`.
- AC-008 pass (text only): `skills/discover/SKILL.md` says this command is now `/chef:explore` and runs `/chef:explore $ARGUMENTS` without waiting.
- AC-009 pass: `chef.py --help` lists `checklist`, `add-question`, no `map`, `gap`; `chef.py map` and `chef.py gap` -> `invalid choice`. `add-question --feature F-NNN [--item S2]`; unknown feature -> `F-999 not found`; `--item` on an exploring feature refused. `checklist F-002` / `checklist mvp` work (`mvp: 0 open, 0 settled, 0 out`).
- AC-010 pass (text only): `skills/idea/SKILL.md` step 5: runs `/chef:explore F-NNN` only on the owner's yes; "Without a yes it waits at `idea`".
- AC-019 pass: all commands show `milestone|feature`, "mvp, the only milestone"; `stage mvp` walks idea -> exploring -> shaping -> settled -> designing -> designed -> building -> shipped. MVP-labelled feature refused as own target: `F-001 is labelled MVP: it travels with the MVP (use mvp)`. `--milestone` accepts only `mvp`.
- AC-020 not checked here (not named in S3 interface beyond `add-question`); `add-question --feature` ok.

Other findings (words of the glossary, fact only):
- `chef.py plan mvp` writes `build/mvp/plan.md` with "TODO: small slices in order ..." and crew rows "plans the slices"; `chef.py retro mvp` writes "No slice logged" and "Gaps that reached build" (generated files, new product). Glossary `_Avoid_`: slice.
- Dashboard Build page (`build.png`): heading "Slices", "listed once the plan is written".
- `skills/build/SKILL.md`, `skills/approve/SKILL.md`, `skills/idea/SKILL.md:14`, `skills/chef/SKILL.md:80,91,106` still say slice / `--item S2` "slice".
- `templates/map.md` still exists next to the new checklist template.
- Snapshot dashboard Inbox error for the scratch product (`refers to unknown F-003`) came from my own test data, not a product fault.

Gap question (does not block the rest): should the slice's "`plan --approve` on a shaping feature settles it" mean `chef.py stage <f> settled` (what works today, and what `/chef:approve` presumably calls), or should `plan --approve` itself settle a shaping feature? Today `plan --approve` on a shaping feature is refused.
