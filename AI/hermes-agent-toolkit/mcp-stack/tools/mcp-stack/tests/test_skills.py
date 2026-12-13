"""The two skills: names, frontmatter, the required section."""

import os
import re
import unittest

from .helpers import TOOLS, read_text

SKILLS = os.path.join(TOOLS, "skills")
EXPECTED = ["mcp-fit", "mcp-provision"]


def front(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    assert m, "no frontmatter"
    out = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        out[k.strip()] = v.strip()
    return out


class Skills(unittest.TestCase):
    def test_exactly_the_two_skills(self):
        self.assertEqual(sorted(os.listdir(SKILLS)), EXPECTED)

    def test_name_matches_folder(self):
        for n in EXPECTED:
            self.assertEqual(front(read_text(os.path.join(SKILLS, n, "SKILL.md")))["name"], n)

    def test_description_is_short_and_starts_with_use_when(self):
        for n in EXPECTED:
            d = front(read_text(os.path.join(SKILLS, n, "SKILL.md")))["description"]
            self.assertLessEqual(len(d), 60, n)
            self.assertTrue(d.startswith("Use when "), n)

    def test_has_a_when_to_use_section(self):
        for n in EXPECTED:
            self.assertIn("\n## When to Use\n", read_text(os.path.join(SKILLS, n, "SKILL.md")), n)


if __name__ == "__main__":
    unittest.main()
