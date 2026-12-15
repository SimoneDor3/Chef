Result: fail

For the tester, round 2 of VERIFY. One test is suspected wrong on Windows:
tests/test_s2_r3.py, TestLineEndings.test_ac_016_lf_checklists_stay_lf. The helper write()
(tests/test_s2_layout.py:49-51) uses write_text without newline, so on Windows the "LF" maps
are written as CRLF, the same input as test_ac_016_crlf_checklists_stay_crlf. Check this
yourself; if so, make the test write LF bytes.
Then check findings 1 to 10 of S2-findings-r1.md hold, with your own edge cases.
