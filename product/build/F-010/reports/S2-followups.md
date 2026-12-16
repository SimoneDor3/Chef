Result: pass

Left by S2's second round, none a criterion failure. For later slices:
- S3: `gap --slice` is not checked for `|` or line breaks (gap goes away in S3; its replacement must check).
- S6: the dashboard counts an open question with no valid Milestone/Feature but shows it in no group.
- S6: a moved checklist keeps the old "Map" title.
- Not planned: `maps/` as a junction, files marked assume-unchanged, an unfinished merge, a hook that hangs; all need an unusual setup.
- Not taken: rollback through git clean (simpler, but it deletes files the move did not create).
- Kept: the guard also stops `deps` on an old folder, as AC-015 says; it clears after the move.
- Still open, medium, from the extra reviewer: an old folder partly changed by hand is not recognised as old
  (S2-extra-reviewer-r2.md, 2); a damaged items.json reads as empty and loses the test lock (S2-extra-reviewer.md, 11).
