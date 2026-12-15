"""Tests for F-010 slice S1: Chef's glossary. Run: python -m unittest discover -s tests"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Terms of D-011 (the ladder, stages, checklist, open question, decision, unchanged words).
TERMS = [
    "milestone", "feature", "item", "task", "release", "backlog", "stage", "checklist",
    "open question", "decision", "product", "vision", "MVP", "idea", "bug", "question",
    "lesson", "review", "acceptance criteria", "design system", "screen", "journey",
    "dashboard", "session",
]
COMING_WITH_F011 = ["milestone", "release", "backlog"]
# Words D-011 says are gone; each must be listed under some _Avoid_ line.
GONE = ["slice", "map", "gap", "topic"]


def read(name):
    path = ROOT / name
    if not path.is_file():
        raise AssertionError(f"{name} is missing at the repository root")
    return path.read_text(encoding="utf-8")


def sections(text):
    """Return {lower-case term: body} for each `## Term` heading."""
    parts = re.split(r"^## +(.+?) *$", text, flags=re.M)
    return {parts[i].strip().lower(): parts[i + 1] for i in range(1, len(parts) - 1, 2)}


def avoid_words(body):
    m = re.search(r"^_Avoid_:\s*(.*)$", body, flags=re.M)
    if not m:
        return None
    return [w.strip() for w in m.group(1).split(",") if w.strip()]


class GlossaryTest(unittest.TestCase):
    def test_ac_001_every_term_has_a_heading(self):
        secs = sections(read("CHEF-GLOSSARY.md"))
        missing = [t for t in TERMS if t.lower() not in secs]
        self.assertEqual(missing, [], f"terms without a '## Term' heading: {missing}")

    def test_ac_001_each_term_is_one_or_two_sentences_then_avoid_line(self):
        secs = sections(read("CHEF-GLOSSARY.md"))
        bad = []
        for t in TERMS:
            body = secs.get(t.lower())
            if body is None:
                bad.append(f"{t}: no heading")
                continue
            lines = [ln.strip() for ln in body.strip().splitlines() if ln.strip()]
            avoid = [ln for ln in lines if ln.startswith("_Avoid_:")]
            if len(avoid) != 1 or lines[-1] != avoid[0]:
                bad.append(f"{t}: needs exactly one _Avoid_ line, last in the section")
                continue
            definition = " ".join(ln for ln in lines if not ln.startswith("_Avoid_:"))
            sentences = [s for s in re.split(r"(?<=[.!?])\s+", definition) if s.strip()]
            if not 1 <= len(sentences) <= 2:
                bad.append(f"{t}: {len(sentences)} sentences")
        self.assertEqual(bad, [], str(bad))

    def test_ac_001_avoid_lists_the_gone_words(self):
        secs = sections(read("CHEF-GLOSSARY.md"))
        listed = set()
        for body in secs.values():
            listed.update(w.lower() for w in (avoid_words(body) or []))
        missing = [w for w in GONE if w not in listed]
        self.assertEqual(missing, [], f"not under any _Avoid_ line: {missing}")

    def test_ac_001_replaced_words_sit_under_their_new_term(self):
        secs = sections(read("CHEF-GLOSSARY.md"))
        expect = {"item": "slice", "checklist": "map", "open question": "gap"}
        bad = []
        for term, word in expect.items():
            words = [w.lower() for w in (avoid_words(secs.get(term, "")) or [])]
            if word not in words:
                bad.append(f"{term} should avoid {word}")
        self.assertEqual(bad, [], str(bad))

    def test_ac_001_milestone_release_backlog_marked_coming_with_f011(self):
        secs = sections(read("CHEF-GLOSSARY.md"))
        bad = [t for t in COMING_WITH_F011
               if "coming with F-011" not in secs.get(t, "")]
        self.assertEqual(bad, [], f"not marked 'coming with F-011': {bad}")

    def test_ac_001_stages_are_named(self):
        text = read("CHEF-GLOSSARY.md")
        for stage in ["idea", "exploring", "shaping", "settled", "designing",
                      "designed", "building", "shipped"]:
            self.assertRegex(text, rf"\b{stage}\b", f"stage {stage} not in glossary")


class GlossaryLinksTest(unittest.TestCase):
    def test_ac_002_glossary_map_points_to_chef_glossary(self):
        text = read("GLOSSARY-MAP.md")
        self.assertIn("CHEF-GLOSSARY.md", text)

    def test_ac_002_design_links_the_glossary(self):
        self.assertIn("CHEF-GLOSSARY.md", read("DESIGN.md"))

    def test_ac_002_shared_rules_skill_links_the_glossary(self):
        self.assertIn("CHEF-GLOSSARY.md", read("skills/chef/SKILL.md"))

    def test_ac_002_design_uses_the_new_stages(self):
        text = read("DESIGN.md")
        for word in ["exploring", "shaping", "settled"]:
            self.assertRegex(text, rf"\b{word}\b", f"DESIGN.md lacks stage {word}")


if __name__ == "__main__":
    unittest.main()
