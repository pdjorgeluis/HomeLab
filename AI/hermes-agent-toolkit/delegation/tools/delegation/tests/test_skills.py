"""CA9: every shipped skill has a valid header and a When to Use section."""

import os
import re
import unittest

TOOL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS_DIR = os.path.join(TOOL, "skills")
EXPECTED = ["delegation-coordinator", "delegation-fit", "delegation-lead"]


def read(name):
    with open(os.path.join(SKILLS_DIR, name, "SKILL.md"), encoding="utf-8") as f:
        return f.read()


def front(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    assert m, "no front matter"
    return dict(line.split(": ", 1) for line in m.group(1).split("\n") if ": " in line)


class SkillTests(unittest.TestCase):
    def test_exactly_the_three_skills_exist(self):
        self.assertEqual(sorted(os.listdir(SKILLS_DIR)), EXPECTED)

    def test_name_matches_folder(self):
        for n in EXPECTED:
            self.assertEqual(front(read(n))["name"], n)

    def test_description_is_short_and_starts_with_use_when(self):
        for n in EXPECTED:
            d = front(read(n))["description"]
            self.assertLessEqual(len(d), 60, (n, len(d)))
            self.assertTrue(d.startswith("Use when"), (n, d))

    def test_has_when_to_use_section(self):
        for n in EXPECTED:
            self.assertRegex(read(n), r"(?m)^## When to Use$", n)


if __name__ == "__main__":
    unittest.main()
