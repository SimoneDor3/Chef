Result: fail

One finding of S5's second check, for round 3, the last one.
1. (medium) Lines inside an HTML comment `<!-- ... -->`, on one line or many, are read as headings and
   `_Avoid_:` lines, like those in a fence were: a commented example with the same heading is rewritten
   in place of the real term, and its `-->` is deleted. Treat a closed comment exactly like a closed fence.
   A comment that starts inside a fence is part of the fence, and the other way round.
Only this. Left as they are (low): footnotes and `===` titles directly under a definition; fences or
comments never closed; slow on tens of thousands of unclosed fences; a definition of `---`.
