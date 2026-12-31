# Working on Chef

Chef is one skill (`skills/lets-cook/SKILL.md`) and a small board (`hooks/`). Keep both small.

- Before every commit: `claude plugin validate .` and `claude plugin test .`
- A pull request that touches the board (`hooks/`) gets pictures from GitHub, before and after: the `board` file of the Check run. Look at them, and say in the pull request what changed, why, and what each test proves. A change of text only needs no pictures.
- Before a release that changes the board, look at it in the desktop app: the tests do not see how the app draws it.
- Never copy or rewrite Matt Pocock's skills. Chef only says which one comes next.
- The skill and the board share the **Now** and **Tickets** sections of `docs/chef.md`: change `SKILL.md` and `hooks/flow.ts` together.
- Products that use Chef live in other repositories. Never mention a specific product here.
- Keep explanations and docs plain and short.
