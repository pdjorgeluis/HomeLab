"""skillcheck.py --split: the loss check SP1. Frontmatter is excluded; lines are normalised; every
original line must appear in the union of the parts. All text is invented."""

import os
import unittest

from .helpers import REPO, make_env, run, tree

CHECK = os.path.join(REPO, "tools", "skill-craft", "skillcheck.py")
SPLIT = os.path.join(REPO, "tests", "fixtures", "split")


def split(*paths):
    return run(CHECK, "--split", *paths, env=make_env())


def fx(name):
    return os.path.join(SPLIT, name)


def doc(body, name="x-skill", desc="d"):
    return f"---\nname: {name}\ndescription: {desc}\n---\n{body}"


class Split(unittest.TestCase):
    def test_SP1_fixture_with_one_dropped_line_names_the_original_line_number(self):
        rc, out, err = split(fx("original.md"), fx("part-a.md"), fx("part-b.md"))
        self.assertEqual(rc, 1)
        found = [l for l in out.split("\n") if l]
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0], f"{fx('original.md')}:11: SP1: line not found in any part: delta step")
        self.assertIn("1 lost", err)

    def test_SP1_lossless_fixture_split_prints_nothing_and_exits_0(self):
        rc, out, _ = split(fx("original.md"), fx("part-a.md"), fx("part-b-full.md"))
        self.assertEqual((rc, out), (0, ""))

    def test_SP1_frontmatter_changes_alone_do_not_fail(self):
        body = "# T\n\none\ntwo\n"
        t = tree({"o.md": doc(body, "old-name", "old description"),
                  "p.md": doc(body, "new-name", "a different description\nextra: more")})
        self.assertEqual(split(os.path.join(t, "o.md"), os.path.join(t, "p.md"))[:2], (0, ""))

    def test_SP1_a_lost_line_inside_the_frontmatter_is_not_judged(self):
        t = tree({"o.md": doc("body\n", desc="only here"), "p.md": doc("body\n", desc="changed")})
        self.assertEqual(split(os.path.join(t, "o.md"), os.path.join(t, "p.md"))[0], 0)

    def test_SP1_whitespace_is_normalised_and_blank_lines_ignored(self):
        t = tree({"o.md": doc("  a   b\t c  \n\n\nnext\n"), "p.md": doc("a b c\n   \nnext line aside\nnext\n")})
        self.assertEqual(split(os.path.join(t, "o.md"), os.path.join(t, "p.md"))[:2], (0, ""))

    def test_SP1_added_lines_in_the_parts_are_not_judged(self):
        t = tree({"o.md": doc("one\n"), "p.md": doc("one\nbrand new line\nanother\n")})
        self.assertEqual(split(os.path.join(t, "o.md"), os.path.join(t, "p.md"))[0], 0)

    def test_SP1_lines_may_be_spread_over_any_number_of_parts(self):
        t = tree({"o.md": doc("one\ntwo\nthree\n"), "a.md": doc("one\n"), "b.md": doc("two\n"), "c.md": doc("three\n")})
        p = lambda n: os.path.join(t, n)
        self.assertEqual(split(p("o.md"), p("a.md"), p("b.md"), p("c.md"))[0], 0)
        rc, out, _ = split(p("o.md"), p("a.md"), p("c.md"))
        self.assertEqual(rc, 1)
        self.assertIn(":6: SP1: line not found in any part: two", out)

    def test_SP1_every_lost_line_is_reported_with_its_own_number(self):
        t = tree({"o.md": doc("keep\nlost one\nkeep\nlost two\n"), "p.md": doc("keep\n")})
        rc, out, _ = split(os.path.join(t, "o.md"), os.path.join(t, "p.md"))
        self.assertEqual(rc, 1)
        self.assertEqual([l.split(": SP1")[0].rsplit(":", 1)[1] for l in out.split("\n") if l], ["6", "8"])

    def test_SP1_message_shows_at_most_80_characters_of_the_line(self):
        t = tree({"o.md": doc("z" * 200 + "\n"), "p.md": doc("other\n")})
        rc, out, _ = split(os.path.join(t, "o.md"), os.path.join(t, "p.md"))
        self.assertTrue(out.strip().endswith(": " + "z" * 80))

    def test_SP1_a_file_without_frontmatter_counts_whole(self):
        t = tree({"o.md": "plain one\nplain two\n", "p.md": "plain one\n"})
        rc, out, _ = split(os.path.join(t, "o.md"), os.path.join(t, "p.md"))
        self.assertEqual(rc, 1)
        self.assertIn(":2: SP1:", out)

    def test_SP1_the_line_number_counts_from_the_top_of_the_file(self):
        t = tree({"o.md": "---\nname: a\n---\nlost\n", "p.md": "other\n"})
        rc, out, _ = split(os.path.join(t, "o.md"), os.path.join(t, "p.md"))
        self.assertIn(":4: SP1:", out)

    def test_SP1_usage_errors_exit_2(self):
        t = tree({"o.md": "a\n"})
        o = os.path.join(t, "o.md")
        self.assertEqual(split()[0], 2)
        self.assertEqual(split(o)[0], 2)
        self.assertEqual(split(o, os.path.join(t, "missing.md"))[0], 2)
        self.assertEqual(split(o, t)[0], 2)


if __name__ == "__main__":
    unittest.main()
