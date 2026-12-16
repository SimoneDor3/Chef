---
name: explore
description: Run a Chef interview on the MVP or a feature that finds every problem and edge case before it is shaped - one question at a time with options and a recommendation, recording decisions, questions, features and MVP-or-later labels on its checklist. Use when the owner wants to explore what the MVP or a feature should do, or to settle open questions, also one found during a build.
argument-hint: "<milestone | feature>"
---

# /chef:explore

Load the `chef` skill first. Target: $ARGUMENTS (default: what `chef.py next` suggests). `mvp` is the
only milestone; `<id>` below is `mvp` or the feature's id.

## Start

- **The MVP or a feature** at `idea`: run `chef.py stage <id> exploring`. If refused,
  say what is missing and stop.
- **A feature labelled MVP**: no stage of its own; explore it as part of the MVP.
- **Questions moved to the MVP** (`chef.py next` says to sort them, after an old product folder was
  moved over): take each open question with a `Moved from` row, one at a time, and ask the owner: it
  stays in the MVP (delete the row), goes to a feature, existing or new at idea (replace the
  `Milestone` row with `| Feature | F-NNN |` and delete the `Moved from` row), or is dropped
  (Status `dropped`). Do the same for each open point of `checklists/mvp.md` marked `(to sort)`: it
  stays (delete the mark), goes to a feature (move the point to its checklist, without the mark),
  or is out (`[-]`). Decided and dropped questions are not asked about again. The MVP's stage does
  not change.
- **The MVP or a feature past exploring with an open question** (`chef.py next` names it, for example one found
  during a build): settle that question as below; the stage does not change. Mark its checklist point
  `[x]` with the decision. If it paused a build, say that the build can resume (`/chef:build <id>`).
- Read `chef.py status`, the vision, `mvp.md` and the files involved. Summarise what is known.
- If a decision is waiting for the owner, settle it first.

## The checklist comes first

Exploring finishes before shaping: an undecided point found later costs a paused build. For the MVP
and every complex feature, run `chef.py checklist <id>` and, before any question-by-question work, list
every point that needs settling: people and journeys, data, screens, rules, outside services,
the stack, failure cases, migration, what is out. Each point is a line on the checklist: an open
question (`- [ ] ... (Q-NNN)`, after `add-question`; at `building` the command adds this line itself),
something already decided (`- [x] ... (D-NNN)`),
or out (`- [-] ... (later: F-NNN)`). Show the owner the checklist and ask what is missing.
Then work the open points. `chef.py checklist <id>` shows what is left; when a question is decided,
mark its point `[x]` with the decision. `/chef:shape` is refused while a point is open.

A small feature (no new screen, data change or outside service; one item) needs no checklist. A feature
too big for one session: ask the owner to chart it with `/mattpocock-skills:wayfinder <id>`, then
put its decisions on the checklist.

## `mvp`

Open with the forcing questions, one at a time, before any feature talk: who exactly has the
problem, what they do about it today, the narrowest version they would use every week, how we will
know it works, and what would make it fail. Then write the MVP's checklist (above), then settle, one at a time:
the MVP's goal, its must-have features, what is out, how success is measured. Write `mvp.md` as you go. Every area that comes up becomes a point
on the checklist; every feature becomes `add-feature --label MVP|later`.
**The tech stack is a required point of the MVP.**

## The interview

Run it yourself, in the same conversation: never send the owner to another command for it. Take the
questions one at a time, blocking ones first, the way `mattpocock-skills:grilling` asks them; keep
terms and their meaning with `mattpocock-skills:domain-modeling`. When the owner agrees a term of the
product's own, run `chef.py add-term "<term>" "<definition>" [--avoid word1,word2]` straight away: it
writes `PRODUCT-GLOSSARY.md` and its `GLOSSARY-MAP.md` at the repository root. `domain-modeling` must not
create or edit a `GLOSSARY.md` of its own. Facts from outside the
repository: `mattpocock-skills:research`. "How should it look or behave": `mattpocock-skills:prototype`.
For each: say it plainly and why it matters; give what is known, with sources (look facts up before
asking); offer two to four options and recommend one. Record straight away:

- owner chose: `add-decision ... --answers Q-NNN --accepted --source "owner, YYYY-MM-DD"`;
- owner leaning: `add-decision` without `--accepted`;
- new uncertainty: `add-question --milestone mvp` or `--feature F-NNN`; no longer relevant: Status `dropped` with a reason.

## The stack decision

When the stack is decided, write `toolset.json`: the stack, its test tools, how to run the product
(`run`, used by QA), where tests live if the usual names do not cover it (`test_paths`), and the
agents and skills that fit it. Tell the owner plainly that a lot can be added for this stack from ECC (a
reviewer for the language, pattern and test skills, a build fixer) and from Chef's catalogue
(`chef.py skills` lists it by category), and install only on their yes. Check the names with
`chef.py skills`, which flags any ECC name that does not exist. Then run `/chef:skills` for what the
stack still lacks. Example:

```json
{"stack": ["python", "fastapi"], "tests": ["pytest"], "run": "uvicorn app.main:app",
 "test_paths": ["tests/**"], "catalogue": ["ecc"],
 "ecc": {"reviewer": "python-reviewer", "build_fix": "build-error-resolver",
         "skills": ["python-patterns", "python-testing", "fastapi-patterns"]},
 "extra_skills": [{"name": "...", "source": "owner/repo@skill", "why": "..."}]}
```

## End

Keep a round to six to eight questions. `chef.py checklist <id>` before you close the round. Then: `check`,
`dashboard`, session note, commit, next move: the next open point, or `/chef:shape <id>` when none is left.
