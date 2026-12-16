# Lessons: Chef

What past builds taught. Every plan reads this file. Chef adds lines with `chef.py lesson`.

## For the product

- 2026-12-16 F-010: Before each item, a one-page note that settles every unclear word of the plan's line saved rounds: the tester and the builder read the same answers. Write it at planning, not at the item's start.

## For Chef

Proposals for the owner to take to Chef's repository. Chef never changes its own rules on its own.

- 2026-12-09 mvp: chef.py settings assumes Chef is installed as a plugin; inside Chef's own repository it removed the Ponytail declaration Chef needs for its own development (restored by hand, see the later feature).
- 2026-12-09 mvp: During adoption, the Inbox and chef.py next send the owner to /chef:discover mvp, but adoption skips discovery: the next move should be the adoption itself (accept the stack, chef.py adopt).
- 2026-12-09 mvp: ui-ux-pro-max's --design-system answer for Chef was a generic slate-and-blue developer look that contradicted the decisions; /chef:design system should give it the decisions (vision Experience, DESIGN.md look) as constraints first, and use its rules as checks.
- 2026-12-09 mvp: Hallmark's sloplint runs with Node alone, but its render check needs puppeteer-core; chef.py deps should say so, and the UI reviewer can fall back to Playwright.
- 2026-12-09 F-010: When talking to the owner, never name an item by id alone: give its title, id in brackets. Owners do not remember what F-011 or Q-006 stand for.
- 2026-12-16 F-010: The 41 separation errors in Chef's own repository came from running the installed copy of Chef there; the repository's own chef.py shows 0. In Chef's repository, always run scripts/chef.py. (Corrects the note of 2026-12-09.)
- 2026-12-09 F-010: chef's own tests fail 9 on Windows, before any change: files read without encoding='utf-8' (cp1252 UnicodeDecodeError), paths compared with / against \, temp git repos not removable (WinError 5), and deps/skills tests that assume the bundled plugins are missing.
- 2026-12-16 F-010: A wide rename touches many files and little logic: give it a smaller crew (tester, QA, one reviewer), or cut it into parts, so that not every checker reads the whole change.
- 2026-12-16 F-010: When the tester corrects a wrong test after the build, the guard refuses the checks as if the builder had done it. Today the way out is to commit the correction and reissue the builder's task; the build skill should say so, or the guard should know.
- 2026-12-16 F-010: A usage limit stops every agent at once, and nothing restarts them. Before each round, the build should tell the owner what it may cost, and log each agent's tokens on its end line, so the numbers are there.
