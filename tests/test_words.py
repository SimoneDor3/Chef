"""F-010 slice S6, AC-018: the drift test. A word under `_Avoid_` in CHEF-GLOSSARY.md must not come back.

It reads every word on the `_Avoid_:` lines of the glossary and scans Chef's skills, agents, templates,
DESIGN.md, README.md, scripts/chef.py and the dashboard (not vendor/, not __pycache__) for whole words:
any capitals, the singular and the plain plural. A failure names the file, the line and the word.
Run: python -m unittest discover -s tests
"""
import re
import shutil
import tempfile
import unittest
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Names kept by decision. They are file names, not words of Chef's, so the scan skips them.
NAMES_KEPT = ["GLOSSARY-MAP.md"]

# Allowed exceptions: (file, text, reason). `text` is the exact allowed text that holds an avoided word,
# never a bare avoided word, so one exception never opens a whole file. One no longer used fails the test.
EXCEPTIONS = [
    ("scripts/dashboard/app.js", ".map(", "the JavaScript array method"),
    ("scripts/dashboard/app.js", ".slice(", "the JavaScript array method"),
    ("scripts/dashboard/app.css", "gap:", "CSS syntax: gap, row-gap, column-gap"),
    ("agents/code-reviewer.md", ".map(", "JavaScript code in the reviewer's examples"),
    ("agents/code-reviewer.md", "spread, map, filter", "the JavaScript array methods, in the reviewer's advice"),
    ("scripts/chef.py", '"discovering"', "the old stage value the move-over reads"),
    ("scripts/chef.py", '"scoped"', "the old stage value the move-over reads"),
    ("scripts/chef.py", "topics.md", "the old file the move-over reads and deletes"),
    ("scripts/chef.py", "maps/", "the old folder the move-over moves to checklists/"),
    ("scripts/chef.py", '"maps"', "the old folder the move-over moves to checklists/"),
    ("scripts/chef.py", "slices.json", "the old build file the move-over renames to items.json"),
    ("scripts/chef.py", "## Slices", "the old plan heading the move-over renames to ## Items"),
    ("scripts/chef.py", '"Slices"', "the old plan heading the move-over renames to Items"),
    ("scripts/chef.py", '"Topic"', "the old question row the move-over reads"),
    ("scripts/chef.py", "# Map:", "the old title line of a moved checklist, which the move-over replaces"),
    ("scripts/chef.py", '"slice"', "the old activity.jsonl key, read as before and never rewritten (AC-017), and the old heading row of a plan's table, which is skipped as before"),
]

SCANNED_DIRS = ["skills", "agents", "templates"]
SCANNED_FILES = ["DESIGN.md", "README.md", "scripts/chef.py"]
DASHBOARD = "scripts/dashboard"
SKIPPED_PARTS = {"vendor", "__pycache__"}


def avoid_words(glossary_text):
    """Every word of every `_Avoid_:` line. An empty line holds none and never swallows the next heading."""
    words = []
    for m in re.finditer(r"^_Avoid_:[ \t]*(.*)$", glossary_text, flags=re.M):
        words += [w.strip() for w in m.group(1).split(",") if w.strip()]
    return words


def word_pattern(word):
    """Whole word, any capitals, the plain plural; a name joined by `_` counts as separate words (see `squash`)."""
    body = r"[ \t]+".join(re.escape(part) for part in word.split())
    return re.compile(r"(?<![A-Za-z0-9])" + body + r"s?(?![A-Za-z0-9])", re.I)


def squash(line):
    return line.replace("_", " ")


def find_words(line, words, kept=()):
    """The avoided words in one line, in order."""
    for name in kept:
        line = line.replace(name, " ")
    line = squash(line)
    found = []
    for word in words:
        found += [(m.start(), word) for m in word_pattern(word).finditer(line)]
    return [w for _, w in sorted(found)]


def scan_text(text, words, rel, exceptions=(), kept=NAMES_KEPT, used=None):
    """[(file, line number, word, line)] for every avoided word that no exception of this file allows."""
    mine = [(t, why) for f, t, why in exceptions if f == rel]
    out = []
    for n, line in enumerate(text.splitlines(), 1):
        base = find_words(line, words, kept)
        if not base:
            continue
        rest = line
        for t, _ in mine:
            if t in rest:
                if used is not None and find_words(rest, words, kept) != find_words(rest.replace(t, " "), words, kept):
                    used.add((rel, t))
                rest = rest.replace(t, " ")
        out += [(rel, n, w, line.strip()) for w in find_words(rest, words, kept)]
    return out


def scanned_files(root=ROOT):
    paths = []
    for d in SCANNED_DIRS:
        paths += [p for p in sorted((root / d).rglob("*")) if p.is_file()]
    paths += [root / f for f in SCANNED_FILES if (root / f).is_file()]
    paths += [p for p in sorted((root / DASHBOARD).rglob("*")) if p.is_file()]
    return [p for p in paths if not SKIPPED_PARTS & set(p.relative_to(root).parts)]


def glossary_words():
    return avoid_words((ROOT / "CHEF-GLOSSARY.md").read_text(encoding="utf-8"))


def scan_repository():
    words, used, hits = glossary_words(), set(), []
    for path in scanned_files():
        rel = path.relative_to(ROOT).as_posix()
        text = path.read_text(encoding="utf-8", errors="replace")
        hits += scan_text(text, words, rel, EXCEPTIONS, used=used)
    return hits, used


def report(hits, limit=10):
    """One line per file and word: how many, and where."""
    where = defaultdict(list)
    for rel, n, word, _ in hits:
        where[(rel, word)].append(n)
    return "\n".join(f"{rel}: '{word}' x{len(ns)} (lines {', '.join(map(str, ns[:limit]))}{', ...' if len(ns) > limit else ''})"
                     for (rel, word), ns in sorted(where.items()))


class DriftTest(unittest.TestCase):
    def test_ac_018_the_glossary_gives_the_words_to_avoid(self):
        words = [w.lower() for w in glossary_words()]
        for must in ("slice", "map", "gap", "topic", "discovering", "scoped", "scope locked", "design locked"):
            self.assertIn(must, words)

    def test_ac_018_chef_files_hold_no_avoided_word(self):
        hits, _ = scan_repository()
        if hits:
            self.fail(f"{len(hits)} avoided words in Chef's own files:\n" + report(hits))

    def test_ac_018_every_scanned_place_exists(self):
        names = {p.relative_to(ROOT).parts[0] for p in scanned_files()}
        for d in SCANNED_DIRS:
            self.assertIn(d, names, f"{d}/ has no file to scan")
        rels = {p.relative_to(ROOT).as_posix() for p in scanned_files()}
        for f in SCANNED_FILES + [DASHBOARD + "/app.js", DASHBOARD + "/app.css"]:
            self.assertIn(f, rels)
        self.assertFalse([r for r in rels if "/vendor/" in r or "__pycache__" in r])

    def test_ac_018_every_exception_is_still_used(self):
        _, used = scan_repository()
        unused = [(f, t) for f, t, _ in EXCEPTIONS if (f, t) not in used]
        if unused:
            self.fail(f"exceptions that match nothing, delete them or write the text they allow: {unused}")

    def test_ac_018_the_exception_list_is_short_and_exact(self):
        words = {w.lower() for w in glossary_words()}
        self.assertLessEqual(len(EXCEPTIONS), 20)
        for f, t, why in EXCEPTIONS:
            self.assertTrue((ROOT / f).is_file(), f"{f} does not exist")
            self.assertTrue(why.strip(), f"{f} {t!r}: no reason")
            self.assertNotIn(t.lower().strip(), {w for w in words} | {w + "s" for w in words}, f"{f}: {t!r} is a bare avoided word")
            self.assertTrue(find_words(t, sorted(words)), f"{f}: {t!r} holds no avoided word")


class ScannerTest(unittest.TestCase):
    """The drift test tested on temp files."""

    WORDS = ["slice", "map", "gap", "scope locked"]

    def scan(self, text, exceptions=(), rel="a.md"):
        return scan_text(text, self.WORDS, rel, exceptions, kept=())

    def test_ac_018_a_planted_word_is_found_with_file_line_and_word(self):
        d = Path(tempfile.mkdtemp())
        try:
            (d / "skills").mkdir()
            (d / "skills" / "x.md").write_text("fine\nThe slice is done.\n", encoding="utf-8")
            hits = []
            for p in scanned_files(d):
                hits += scan_text(p.read_text(encoding="utf-8"), self.WORDS, p.relative_to(d).as_posix())
        finally:
            shutil.rmtree(d, ignore_errors=True)
        self.assertEqual([(h[0], h[1], h[2]) for h in hits], [("skills/x.md", 2, "slice")])

    def test_ac_018_whole_words_only(self):
        self.assertEqual(self.scan("mapping, the gapless, unslice, maps2"), [])

    def test_ac_018_capitals_and_the_plain_plural_are_found(self):
        got = [h[2] for h in self.scan("Slice, SLICES, slices and a Map.")]
        self.assertEqual(got, ["slice", "slice", "slice", "map"])

    def test_ac_018_names_joined_by_an_underscore_are_found(self):
        self.assertEqual([h[2] for h in self.scan("plan_slices(p) and MAP_MARKS")], ["slice", "map"])

    def test_ac_018_a_phrase_is_found_whole(self):
        self.assertEqual([h[2] for h in self.scan("it was Scope locked then")], ["scope locked"])
        self.assertEqual(self.scan("the scope was locked"), [])

    def test_ac_018_a_hyphen_is_a_word_edge(self):
        self.assertEqual([h[2] for h in self.scan("class slice-now, a hyphen-map")], ["slice", "map"])

    def test_ac_018_an_excepted_text_is_not_found(self):
        ex = [("a.md", ".map(", "array method")]
        self.assertEqual(self.scan("rows.map(f)", ex), [])

    def test_ac_018_an_exception_never_opens_the_whole_file(self):
        ex = [("a.md", ".map(", "array method")]
        got = self.scan("rows.map(f)\nthe map of it\ngap: 4px", ex)
        self.assertEqual([(h[1], h[2]) for h in got], [(2, "map"), (3, "gap")])

    def test_ac_018_an_exception_holds_for_its_own_file_only(self):
        ex = [("b.md", ".map(", "array method")]
        self.assertEqual([h[2] for h in self.scan("rows.map(f)", ex)], ["map"])

    def test_ac_018_a_word_beside_an_excepted_text_in_one_line_is_still_found(self):
        ex = [("a.md", ".map(", "array method")]
        self.assertEqual([h[2] for h in self.scan("rows.map(f) // the slice", ex)], ["slice"])

    def test_ac_018_an_unused_exception_is_noticed(self):
        used = set()
        scan_text("nothing here", self.WORDS, "a.md", [("a.md", ".map(", "x")], used=used)
        self.assertEqual(used, set())
        scan_text("rows.map(f)", self.WORDS, "a.md", [("a.md", ".map(", "x")], used=used)
        self.assertEqual(used, {("a.md", ".map(")})

    def test_ac_018_a_kept_file_name_is_not_a_word(self):
        self.assertEqual(scan_text("see GLOSSARY-MAP.md", self.WORDS, "a.md", kept=["GLOSSARY-MAP.md"]), [])
        self.assertEqual([h[2] for h in scan_text("see the MAP", self.WORDS, "a.md", kept=["GLOSSARY-MAP.md"])], ["map"])

    def test_ac_018_an_empty_avoid_line_does_not_swallow_the_next_heading(self):
        text = "## A\n\n_Avoid_:\n\n## B\n\nBody.\n\n_Avoid_: slice, Scope locked\n\n## C\n\n_Avoid_:\n"
        self.assertEqual(avoid_words(text), ["slice", "Scope locked"])
        self.assertEqual(avoid_words("_Avoid_:\n## Next heading\n"), [])


if __name__ == "__main__":
    unittest.main()
