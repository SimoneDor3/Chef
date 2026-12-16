Result: pass

No over-engineering worth a change now. Small points, optional:

- scripts/chef.py:1448-1462 write_owned: temp file + os.replace + copymode + symlink resolve + read-only precheck for two small text files. No other writer in chef.py does this. Plain `path.write_bytes(text.encode("utf-8"))` inside the same try/except would do the same job for these files; keep only if "never half-written" is a stated requirement.
- scripts/chef.py:1440 read_owned: `path.exists()` is redundant next to the try; catch FileNotFoundError instead. Minor.
- scripts/chef.py:1517-1521 cmd_add_term: the first loop of three checks (`args.avoid or "-"` sentinel trick) is hard to read; two plain `if` lines would be shorter to follow.
- scripts/chef.py:1528-1531 cmd_add_term: map-writing branch re-derives eol and gap by hand (4 lines) and wraps write_owned in a second try/except only to reword the error; one SystemExit message from write_owned would do.
- scripts/chef.py:2709 dispatch line: add-term added to the already very long one-line dict; no change needed, just noting it is the existing style.
- put_term (chef.py:1473-1510) is long but covers the required in-place update, case-insensitive match, kept avoided words and CRLF; no cut found that keeps the spec.

net: about -12 lines possible (write_owned and the checks), not required.
