Result: fail

One test looks wrong, so the tester must decide: tests/test_s5_r3.py, test_ac_014_fence_inside_comment_is_comment_content (LF and CRLF). The other 11 tests of the round pass.

Why:
- Its text is `<!--`, a fence line, `-->`, blank line, `## Chapter`, EXAMPLE, `_Avoid_: ex`, a fence line, `-->`, then a second `## Chapter`. It expects the second one to be updated.
- S5-findings-r2.md says a fence that starts inside a comment is part of the comment. The comment then closes at the first `-->`, as in HTML and Markdown. The first `## Chapter` is outside it: a visible heading, so it is the one updated.
- The test passed before this change only because the two fence lines were paired across the `-->`, which is what the finding rules out.
- Suggested fix, for the tester: remove the first `-->` from the test's text, so the example is really inside the comment.

File changed: scripts/chef.py only. FENCE is now HIDDEN: a closed fence or a closed comment, whichever opens first, found in one pass; put_term uses it. No test file, no dependency.

Commands:
- `python -m unittest tests.test_s5_r3`: 11 / 12 pass (2 subtest failures, both the test above).
- `python -m unittest discover -s tests -p "test_s5*.py"`: 65 / 66 pass, same test.
- `python -m unittest discover -s tests`: 504 run; the failures are the 8 of the Windows baseline in S4-note.md and the test above.

For the reviewers:
- Only a comment that starts its line is hidden, as with fences. One that starts after other text on a line is read as before.
- The rest of the line after `-->` is hidden too, as Markdown does.
