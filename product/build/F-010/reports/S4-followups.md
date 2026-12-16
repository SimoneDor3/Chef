Left by S4:
- S6: skills/build/SKILL.md says the planner fills slices as `- S1 Title`.
- Later (a bug of its own, not from this feature as far as checked): six `add-question` runs at the same instant gave
  only three different ids; nothing locks the numbering.
- Later: an item heading inside a code fence is read as an item; `log --item` accepts unlisted ids.
- S6: skills/build/SKILL.md says only a crew change needs a new yes; a changed split does too.
- Later, all low (reports r2): a whole line added beside approved pieces keeps the approval until `check`;
  merging pieces back lifts a piece's pause (shipping stays blocked); piece ids mistyped without a
  split mark (`F-001.1-a`, `f-001.1a`) pass `check`; `add-question --item` on an item already split
  takes only piece ids.
