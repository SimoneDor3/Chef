Result: fail

Findings of S5's first check, for round 2. Both lose the owner's text, against "everything else the
owner wrote stays as it was" (S5-note.md point 2, DESIGN.md), so both are medium.
1. A list, quote, table or code block directly under a definition, with no blank line between, is
   deleted with the old definition when the term is updated. Only the definition's own lines may go.
2. A `## ` or `# ` line inside a fenced code block counts as a heading: a fenced example with the same
   heading is rewritten in place of the real term, or the term's section is cut short there. Lines inside a fence
   are never headings and never an `_Avoid_:` line.
Left as they are (low): several add-term at the same instant can lose a term; `## Term ##` and links
written `<./X>` are not recognised; a hostile link file in the repository is followed; mixed line
endings get CRLF. Never write the tests' sample product name in a report.
