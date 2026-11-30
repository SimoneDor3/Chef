---
name: status
description: Where a Chef product stands - stages, what waits on the owner, the suggested next move - and open the live dashboard. Use when the owner asks where things are or what is next. For "continue" at the start of a session, use /chef:start.
---

# /chef:status

Load the `chef` skill first.

1. Run `chef.py check`. Fix any problem it reports, or show it to the owner if fixing needs them.
2. Open the live dashboard: `chef.py serve --open` in the background (localhost only, never
   published). If it is already running, say where. If you are not on the owner's machine, run
   `chef.py dashboard` and give the file path, and the `serve` command for their machine.
3. Run `chef.py status` and read the latest note in `sessions/`.
4. Answer in a few lines: where the MVP and each feature stand, what waits on the owner, and the
   next move. On "continue", start that move.
