---
name: idea
description: Chef's inbox - capture an idea or change request as a later feature and help the owner decide whether it is worth exploring. Use when the owner has a new idea, feature request or change of mind.
argument-hint: "<text>"
---

# /chef:idea

Load the `chef` skill first. The idea: $ARGUMENTS

1. Check it is new: search `features/`, `questions/` and decisions. If it changes an accepted
   decision, say which one; exploring will need a decision that supersedes it.
2. Restate it in one sentence: who gets what, and why it matters.
3. **Size it with the owner.** Small: no new screen, no data change, no outside service, one slice
   (a button colour, a label). Anything else, or anything unclear, is complex and gets a checklist
   before it is settled.
4. Capture it: `chef.py add-feature --title "..." --label later --goal "..." --size small|complex`.
   Ideas never enter the MVP this way; that takes `/chef:explore mvp`.
5. Help decide: value for the people in the vision, risk, what it depends on. Offer:
   explore now, park it, or drop it (`chef.py drop F-NNN --reason "..."`; the file stays so its id is
   never reused). Only on the owner's yes to explore now: run `/chef:explore F-NNN` in this same
   conversation. Without a yes it waits at `idea`.
6. `check`, `dashboard`, commit, next move.
