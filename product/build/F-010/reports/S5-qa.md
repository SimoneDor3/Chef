Result: pass

Run in temp product folders (scratchpad qa/r1, r2, r3), `chef.py --dir <tmp>/product add-term ...`. No screen in this slice.

- AC-014 pass: new product, `add-term "Order" "..." --avoid "purchase,basket"` wrote `PRODUCT-GLOSSARY.md` beside `product/` (not in it): `## Order`, definition, `_Avoid_: purchase, basket`. `GLOSSARY-MAP.md` created with `- [Tasty Shop](./PRODUCT-GLOSSARY.md): the product's own words`. `check` on the folder: 0 problem(s).
- Re-run same term: prints "already in ...", files byte-identical (md5). Map line not repeated (grep count 1).
- Term "order" (other case) updates in place, one section; without `--avoid` the avoided words stay; `--avoid ""` empties them.
- Owner-written file with accents, intro text, free-note section, existing map lines: all untouched except the changed term; accents/UTF-8 kept; map keeps its lines and gets one new line.
- Chef mode: map pointing to `./CHEF-GLOSSARY.md`: term written there, map unchanged, no `PRODUCT-GLOSSARY.md` created.
- Refusals, nothing written (files identical after): empty or blank term, `#Bad` term, line break in term, empty definition, line break in definition, definition starting `#` or `_Avoid_:`, line break in `--avoid`, term with comma (message: "the term cannot start with '#' or contain a comma; add one term at a time"). Missing product folder: plain message, rc=1.
- `add-term` shows in `chef.py --help`.
- skills/explore/SKILL.md:61 tells to run `add-term` when a term is agreed and forbids a `GLOSSARY.md` from domain-modeling.

Low findings (not failing):
- `--avoid ",,"` accepted (rc 0): writes an empty `_Avoid_:` line, no message.
- A legitimate term containing a comma ("A, B") is refused; message is clear.
- `--avoid` words with CRLF / `\r` in a definition: refused as line break (ok); not otherwise tested.
