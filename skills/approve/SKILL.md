---
name: approve
description: Ask the owner to approve the MVP or a feature into its next stage (settled, designed or shipped) - show a recap, ask yes or no, and move it only if Chef's checks pass. Use when the owner wants to lock scope, lock design, or sign off a build.
argument-hint: "<milestone | feature>"
---

# /chef:approve

Load the `chef` skill first. Item: $ARGUMENTS (default: the item `chef.py next` names).

0. If the item is building and `chef.py plan <item>` shows the plan and crew not approved yet:
   show the slices, the risks and the Crew table (role, agent, model, why), and ask one plain yes or
   no. Only on yes: `chef.py plan <item> --approve`. To change the crew, edit the Crew table in
   `build/<item>/plan.md` and ask again. Then go back to `/chef:build <item>`; stop here.
1. Run `chef.py stage <item>`. If the next stage is one a command starts (exploring,
   shaping, designing, building), say which command to run instead and stop.
   One exception: a `settled` feature with `Screens: no` skips design:
   your question here moves it to `building`.
2. If any check is OPEN, show each with what would close it and which command does that. Stop:
   never approve past a failing check, even if asked.
3. Show a short recap of what is being locked:
   - **settled:** goal, features in and out with their items, each with its acceptance criteria, and for a
     feature whether it has screens (`Screens` must be yes or no, or the move is refused), the stack, what is later,
     and the checklist (`chef.py checklist <item>`): every point settled or out;
   - **building** (`Screens: no` only): the settled items, and that there is nothing to design;
   - **designed:** the design system and every screen, with links to the mockups;
   - **shipped:** the build summary (what was built, tests and reviews, tokens, shortcuts taken) and
     the retro's lessons, with any proposal for Chef.
4. Ask one plain yes or no. Only on yes: `chef.py stage <item> <next>`.
5. `check`, `dashboard`, session note, commit (the message names the item and stage), next move.

To undo a lock (the owner wants to change agreed scope, an approved design, or a shipped item turns
out incomplete): on their explicit word, `chef.py reopen <item> --reason "..."`. It goes back one
step; say which command picks it up.
