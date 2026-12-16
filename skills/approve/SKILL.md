---
name: approve
description: Ask the owner to approve the MVP or a feature into its next stage (settled, designed or shipped) - show a recap, ask yes or no, and move it only if Chef's checks pass. Use when the owner wants to settle what is built, approve the design, or sign off a build.
argument-hint: "<milestone | feature>"
---

# /chef:approve

Load the `chef` skill first. Target: $ARGUMENTS (default: what `chef.py next` names). `<id>` below is `mvp` or the feature's id.

0. If it is building and `chef.py plan <id>` shows the plan and crew not approved yet:
   show the items, the risks and the Crew table (role, agent, model, why), and ask one plain yes or
   no. Only on yes: `chef.py plan <id> --approve`. To change the crew, edit the Crew table in
   `build/<id>/plan.md` and ask again. Then go back to `/chef:build <id>`; stop here.
1. Run `chef.py stage <id>`. If the next stage is one a command starts (exploring,
   shaping, designing, building), say which command to run instead and stop.
   One exception: a `settled` feature with `Screens: no` skips design:
   your question here moves it to `building`.
2. If any check is OPEN, show each with what would close it and which command does that. Stop:
   never approve past a failing check, even if asked.
3. Show a short recap of what is being approved:
   - **settled:** goal, features in and out with their items, each with its acceptance criteria, and for a
     feature whether it has screens (`Screens` must be yes or no, or the move is refused), the stack, what is later,
     and the checklist (`chef.py checklist <id>`): every point settled or out;
   - **building** (`Screens: no` only): the settled items, and that there is nothing to design;
   - **designed:** the design system and every screen, with links to the mockups;
   - **shipped:** the build summary (what was built, tests and reviews, tokens, shortcuts taken) and
     the retro's lessons, with any proposal for Chef.
4. Ask one plain yes or no. Only on yes: `chef.py stage <id> <next>`.
5. `check`, `dashboard`, session note, commit (the message names the MVP or the feature, and the stage), next move.

To undo an approval (the owner wants to change the agreed scope or an approved design, or something
shipped turns out incomplete): on their explicit word, `chef.py reopen <id> --reason "..."`. It goes back one
step; say which command picks it up.
