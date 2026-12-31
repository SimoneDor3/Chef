# Working on Chef

Chef is one skill (`skills/lets-cook/SKILL.md`) and a small board (`hooks/`). Keep both small.

- Before every commit: `claude plugin validate .` and `claude plugin test .`
- After a change of the map: `npx bun tests/map-states.ts`, look at `assets/map-states.svg` and commit it.
- Before a release that changes the board, look at it in the desktop app: the tests do not see how the app draws it.
- Never copy or rewrite Matt Pocock's skills. Chef only says which one comes next.
- The skill and the board share the **Now** and **Tickets** sections of `docs/chef.md`: change `SKILL.md` and `hooks/flow.ts` together.
- Products that use Chef live in other repositories. Never mention a specific product here.
- Keep explanations and docs plain and short.
