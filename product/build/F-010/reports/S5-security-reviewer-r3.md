Result: pass

Reviewed: the uncommitted diff on HEAD (04a2058), `scripts/chef.py`. No finding of medium severity or higher.

Round 2's finding (lines in a closed HTML comment read as headings and `_Avoid_:` lines): fixed, `scripts/chef.py` `HIDDEN` and `put_term`.
Tried with LF and CRLF, comment before and inside the term's section: comments on one or many lines, with blank lines, after a BOM,
at the end of the file without a line break, `<!-->`, a comment holding a fence, a fence holding a comment. The real term is updated and the comment stays byte for byte.
The `test_s5*.py` tests pass: 69.

Speed of `HIDDEN`: no exponential case found; the worst cases grow with the square of the size or a little faster.
- Normal glossary, 5000 terms (377 KB), each with a closed comment and a closed fence: 0.06 s for the whole update.
- 4000 comments never closed (20 KB): 0.39 s. 4000 fences with an info word never closed (24 KB): 0.45 s.
- Worst found: lines of three backticks, 200 spaces and a letter. 205 KB 2.5 s, 410 KB 6 s, 820 KB 23 s. Not plausible in a glossary; the file is the owner's own, so no attacker gains by it.
- `BLOCK`: a first line of 12000 `a|` followed by 12000 dashes and a letter (36 KB): 2 s. Not plausible either.

Low, none blocks:
- (low) A comment that starts after other text on its line is not hidden: `HIDDEN` only opens at the start of a line. With `text <!--`, `_Avoid_: z`, `-->` in the section, the commented `_Avoid_:` is rewritten and the real one stays old. The same for a second comment opened on the line where one closes (`<!-- a --> <!-- b`): a commented heading is taken for the term.
- (low) A comment between the heading and the definition: the new definition goes above the comment and the old one stays below it, so the term shows two definitions. Nothing is lost. `put_term`, the `first`/`stop` loop.
- (low) A comment on the heading's line (`## Foo <!-- n -->`): the term is not recognised and is added a second time at the end.
- (low) A comment at the end of the definition's own line is replaced with the definition.
