Result: pass

Orchestrator's note for S5, from AC-014, D-012, D-013, DESIGN.md and S1's format.

1. `chef.py add-term <term> "<definition>" [--avoid w1,w2]` writes to `PRODUCT-GLOSSARY.md` at the
   product's repository root: the parent of the product folder, beside `product/`, not in it.
   A missing file is created with a title. One section per term, S1's format: `## Term`, the
   definition, then a last line `_Avoid_: w1, w2` (empty after the colon when there is none).
2. A term already there (whatever its capitals) is updated in place, never listed twice: the
   definition is replaced; its avoided words stay unless `--avoid` is given. Every other section and
   any text the owner wrote stay exactly as they were, accents included (UTF-8).
3. `GLOSSARY-MAP.md` at the same root points to it: created when missing with one line
   `- [<product name>](./PRODUCT-GLOSSARY.md): ...`; an existing map keeps all its lines and gets that
   line only when it does not point to PRODUCT-GLOSSARY.md yet. Running twice adds nothing twice.
4. Chef's own repository (D-013): when the map points to CHEF-GLOSSARY.md, that file is the product
   glossary: add-term writes there, the map stays as it is, no PRODUCT-GLOSSARY.md appears.
5. Refused with a plain message and nothing written: an empty term or definition, a line break in any
   of them, a comma or line break trick that would break the format (a term starting with `#`).
6. skills/explore: when a term of the product's own is agreed with the owner, run `add-term`; the
   domain-modeling skill must not create its own GLOSSARY.md. `add-term` shows in `chef.py --help`.
Keep it small: no list, remove or rename command; nobody asked for them.

Baseline: the same 8 Windows failures as in S4-note.md. Never run anything that writes on
c:\Dev\Chef\product or Chef's own glossary files; never use git stash. Work in temp folders, tests/ (testers
only) and your own report.
