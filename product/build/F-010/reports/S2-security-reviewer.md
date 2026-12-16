Result: fail

Reviewed the working tree (uncommitted). Findings reproduced in temporary repositories; nothing was run with `--yes` on Chef's own folder.

## To fix

- MEDIUM, permanent data loss: `move-over --yes` deletes files git ignores. scripts/chef.py:1641 checks only that `product.json` is tracked, and `status --porcelain` (next line) does not show ignored files, so the move passes its "has a way back" check. Tried with `product/topics.md` in `.gitignore` and the line `free notes by owner` under its table: exit 0, `topics.md` gone, `git log --all -- product/topics.md` empty, the text found nowhere. The dry run says only `topics.md: deleted`, not that text outside the table is dropped. Fix: before writing, refuse when a file the move deletes or rewrites is not tracked.
- MEDIUM, same cause, the other way: with `checklists/` ignored, `--yes` exits 0 and prints `3 change(s) applied`, but the commit holds only the deletion of `maps/mvp.md`; the new files are ignored and in no commit. A clone or a `git clean -X` loses the checklists. Breaks AC-016 "in one commit". Fix: refuse when `git check-ignore` matches a file the move writes.

## Low, does not block

- scripts/chef.py:1230-1237 `add-question` takes line breaks in `--title`, which is written above the field table. A title with `\n\n| Item | mvp |\n\n` becomes the file's first table, so `old_layout` is true and every command stops with "Run /chef:start" (exit 1, tried). The missing check is older than S2; the lock-out is new. `gap` already refuses such titles.
- scripts/chef.py:1574 (the outside-folder check) lets `maps/` be a junction to another folder inside the product. With `maps` pointing to `product/sessions`, `--yes` moved `sessions/s1.md` to `checklists/s1.md` and emptied `sessions/`, against AC-017. Git keeps the file; an unusual setup.

## Checked, no defect

- `maps/` as a junction to a folder outside the product: refused, nothing written.
- A failing pre-commit hook and an existing `.git/index.lock`: exit with an error, git tree clean afterwards.
- `map` and `add-question --feature` with `../x` and `F-001/../../x`: refused, no path escape.
- git calls: argument lists, no shell, no file content used as an argument.
- Dashboard: new question groups go through htm/Preact text, no raw HTML; the state JSON is still escaped by `script_json`; the server is still local only.
- `/chef:start` runs `move-over --yes` only on the owner's yes; no setting pre-approves it.
- Secrets: none found in scripts, templates, skills or tests. No new dependency.
