# Screen: Live, during a build

| Field | Value |
|---|---|
| Status | draft |
| Feature | F-014 |
| Journeys | - |
| Mockup | live-build.html (from live-build-mockup.py) |

## Purpose

Show the build factory at work: which item is on the line, which slice, which agent holds it,
what that agent was handed, and where the owner is needed. Follows the dashboard section of
`DESIGN.md` and `system.md` (direction A).

## Content and states

The mockup plays one sample build of F-011 in 13 moments: plan, your yes, tests first, build,
verify, review, a check fails, round 2, a slice done, a gap, the last review, your sign-off,
shipped. `?m=N` opens moment N.

Each moment shows the next move, the factory strip (queue, one ring per slice, the sign-off gate,
shipped, lessons), Chef over the line of six stations with one agent card per task, the handoff
packet of the selected agent (reads, never reads, writes, done when), and the side column (tests,
guard, round, problems, tokens by role, last events).

- A failed check: the card turns tomato and a dashed line goes back to Build.
- A gap: the slice pauses, the question opens, the next move is `/chef:discover`.
- Your gates (yes, sign-off): copper only when they wait for you.
- On a phone the line stacks into one column.

## Review notes

- Lint: sloplint `--scope app`, 0 fail, one waived reflex (ids after titles).
- No sideways overflow at 1280px or on a phone; no console errors.
- Every agent, round and number is sample.
