---
name: discover
description: Run a Chef discovery conversation on the MVP or a feature - one question at a time with options and a recommendation, recording decisions, questions, features and MVP-or-later labels. Use when the owner wants to settle what the MVP or a feature is, or to work through open questions.
argument-hint: "<mvp | feature>"
---

# /chef:discover

Load the `chef` skill first. Target: $ARGUMENTS (default: what `chef.py next` suggests).

## Start

- **An item** (`mvp` or `F-001`) at `idea`: run `chef.py stage <item> exploring`. If refused,
  say what is missing and stop. Once no point is open, `chef.py stage <item> shaping` and write its
  items and their acceptance criteria.
- **A feature labelled MVP**: no stage of its own; settle its scope and acceptance criteria as
  part of the MVP.
- **Questions moved to the MVP** (`chef.py next` says to sort them, after an old product folder was
  moved over): take each open question with a `Moved from` row, one at a time, and ask the owner: it
  stays in the MVP (delete the row), goes to a feature, existing or new at idea (replace the
  `Milestone` row with `| Feature | F-NNN |` and delete the `Moved from` row), or is dropped
  (Status `dropped`). Do the same for each open point of `checklists/mvp.md` marked `(to sort)`: it
  stays (delete the mark), goes to a feature (move the point to its checklist, without the mark),
  or is out (`[-]`). Decided and dropped questions are not asked about again. The MVP's stage does
  not change.
- **An item that is building or designing with a gap** (`chef.py next` names it): settle that
  question as below; the item keeps its stage. Mark its checklist point `[x]` with the decision, then say
  the slice can resume (`/chef:build <item>`).
- Read `chef.py status`, the vision, `mvp.md` and the files involved. Summarise what is known.
- If a decision is waiting for the owner, settle it first.

## The checklist comes first

Discovery finishes before build: an undecided point found later costs a paused build. For the MVP
and every complex feature, run `chef.py map <item>` and, before any question-by-question work, list
every point the item needs settled: people and journeys, data, screens, rules, outside services,
the stack, failure cases, migration, what is out. Each point is a line on the checklist: an open
question (`- [ ] ... (Q-NNN)`, after `add-question`), something already decided (`- [x] ... (D-NNN)`),
or out of this item (`- [-] ... (later: F-NNN)`). Show the owner the checklist and ask what is missing.
Then work the open points. `chef.py map <item>` shows what is left; when a question is decided,
mark its point `[x]` with the decision. An item cannot be settled while a point is open.

A small feature (no new screen, data change or outside service; one slice) needs no checklist. An item
too big for one session: ask the owner to chart it with `/mattpocock-skills:wayfinder <item>`, then
put its decisions on the checklist.

## `mvp`

Open with the forcing questions, one at a time, before any feature talk: who exactly has the
problem, what they do about it today, the narrowest version they would use every week, how we will
know it works, and what would make it fail. Then write the MVP's checklist (above), then settle, one at a time:
the MVP's goal, its must-have features, what is out, how success is measured. Write `mvp.md` as you go. Every area that comes up becomes a point
on the checklist; every feature becomes `add-feature --label MVP|later`.
**The tech stack is a required point of the MVP.**

## A feature

Take its questions one at a time, blocking ones first, the way `mattpocock-skills:grilling` asks
them; keep terms and their meaning with `mattpocock-skills:domain-modeling`. Facts from outside the
repository: `mattpocock-skills:research`. "How should it look or behave": `mattpocock-skills:prototype`.
For each: say it plainly and why it
matters; give what is known, with sources (look facts up before asking); offer two to four
options and recommend one. Record straight away:

- owner chose: `add-decision ... --answers Q-NNN --accepted --source "owner, YYYY-MM-DD"`;
- owner leaning: `add-decision` without `--accepted`;
- new uncertainty: `add-question --milestone mvp` or `--feature F-NNN`; no longer relevant: Status `dropped` with a reason.

Features get acceptance criteria as `- **AC-001** Given ..., when ..., then ...`.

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

Keep a round to six to eight questions. `chef.py map <item>` before you close the round. Then: `check`, `dashboard`, session note, commit, next move (usually the
next open point, or `/chef:approve mvp` when `chef.py stage mvp` shows every check PASS).
