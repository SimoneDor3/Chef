# Parts copied from ECC

These files come from ECC (https://github.com/affaan-m/ECC), release v2.2.3, commit
`c05b2d6614f62f6db0047669aa4eefb223d478f9`, under the MIT licence below.

| File in Chef | Changed |
|---|---|
| `agents/planner.md`, `agents/architect.md`, `agents/security-reviewer.md`, `agents/code-reviewer.md`, `agents/a11y-architect.md`, `agents/build-error-resolver.md`, `agents/pr-test-analyzer.md`, `agents/silent-failure-hunter.md`, `agents/database-reviewer.md` | a Chef description, a note on handoff packets and reports, `Write` for the report, references to ECC skills marked optional, a few words changed to fit Chef's glossary; the reviewers and the build fixer preload `caveman:caveman` |
| `skills/browser-qa/`, `skills/codebase-onboarding/` | `user-invocable: false`; in `codebase-onboarding`, a few words changed to fit Chef's glossary |

To move to a newer ECC release: read its changes to these files, copy them again, keep the changes
above, and update the release and commit here.

```
MIT License

Copyright (c) 2026 Affaan Mustafa

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
