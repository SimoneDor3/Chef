Result: pass

Orchestrator's note for S3, from the criteria, the decisions and what S1 and S2 left. Where it
differs from the plan's interface line, this note holds.

1. Settling goes through `chef.py stage <feature> settled`, the way every stage move does (AC-005;
   the plan's "plan --approve settles it" is a slip: `plan --approve` approves the build plan only).
   It refuses unless every item has acceptance criteria and `Screens` is yes or no.
2. A settled feature with `Screens: no` moves with `chef.py stage <feature> building` (AC-006).
   With `Screens: yes`, settled goes to designing only.
3. Flags follow the glossary, as DESIGN.md already writes them: `--slice S1` becomes `--item S1`
   (or F-004.1), and the old `--item F-004` of log, lesson and the like becomes `--feature F-004`
   or `--milestone mvp`. Positional arguments stay `<milestone | feature>`.
4. A question raised during build: `add-question --feature F-004 --item S2 ...` is blocking, is put
   on the checklist and pauses only that item; the feature stays at building (D-028). The item id
   is refused when it has a `|` or a line break.
5. Reopen: settled goes back to shaping, one step.
6. After the move-over `next` and the skills say `/chef:explore`, never `/chef:discover`, except the
   signpost itself.
Baseline: the 9 Windows failures of lessons.md. Never run anything that writes on c:\Dev\Chef\product.
