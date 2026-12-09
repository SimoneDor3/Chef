# Lessons: Chef

What past builds taught. Every plan reads this file. Chef adds lines with `chef.py lesson`.

## For the product

## For Chef

Proposals for the owner to take to Chef's repository. Chef never changes its own rules on its own.

- 2026-12-09 mvp: chef.py settings assumes Chef is installed as a plugin; inside Chef's own repository it removed the Ponytail declaration Chef needs for its own development (restored by hand, see the later feature).
- 2026-12-09 mvp: During adoption, the Inbox and chef.py next send the owner to /chef:discover mvp, but adoption skips discovery: the next move should be the adoption itself (accept the stack, chef.py adopt).
- 2026-12-09 mvp: ui-ux-pro-max's --design-system answer for Chef was a generic slate-and-blue developer look that contradicted the decisions; /chef:design system should give it the decisions (vision Experience, DESIGN.md look) as constraints first, and use its rules as checks.
- 2026-12-09 mvp: Hallmark's sloplint runs with Node alone, but its render check needs puppeteer-core; chef.py deps should say so, and the UI reviewer can fall back to Playwright.
