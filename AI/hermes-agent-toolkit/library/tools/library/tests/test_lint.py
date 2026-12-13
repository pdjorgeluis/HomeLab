"""lint.py: one test per check, the usage rules, the taxonomy read from SCHEMA.md, --fix vs WOULD FIX."""

import hashlib
import os
import unittest

from tools.library.tests.helpers import EXAMPLE, FIXTURES, TOOLS, make_env, read_text, run, write_tree

LINT = os.path.join(TOOLS, "lint.py")

SCHEMA = "# Schema\n\n## Tag taxonomy\n\nAllowed: `soil`, `water`, `plants`.\n\n## Other\n\nNot a tag: `bogus`.\n"
INDEX = ("# Index\n\n## Entities\n\n## Concepts\n- [[alpha]] - first\n- [[beta]] - second\n\n"
         "## Comparisons\n\n## Queries\n")
LOG = "# Log\n\n## [2026-01-10] create | alpha\n"


def page(title="T", extra="", links="[[alpha]] [[beta]]", tags="[soil]", created="2026-01-10",
         updated="2026-01-10", body_pad=""):
    fm = f"title: {title}\n"
    if created:
        fm += f"created: {created}\n"
    if updated:
        fm += f"updated: {updated}\n"
    fm += f"type: concept\ntags: {tags}\n{extra}"
    return f"---\n{fm}---\n\n# {title}\n\n{links}\n{body_pad}"


def base(**over):
    files = {
        "SCHEMA.md": SCHEMA, "index.md": INDEX, "log.md": LOG,
        "concepts/alpha.md": page("Alpha", links="[[beta]] [[beta]]"),
        "concepts/beta.md": page("Beta", links="[[alpha]] [[alpha]]"),
    }
    files.update(over)
    return {k: v for k, v in files.items() if v is not None}


def lint(files, *extra):
    root = write_tree(files)
    rc, out, err = run(LINT, "--root", root, *extra)
    return rc, out, err, root


def check_lines(out, check):
    return [l for l in out.splitlines() if l.startswith(f"  {check}:")]


class LintUsageTests(unittest.TestCase):
    def test_no_root_exits_2_naming_both_ways(self):
        rc, out, err = run(LINT)
        self.assertEqual(rc, 2)
        self.assertIn("--root", err)
        self.assertIn("LIBRARY_ROOT", err)

    def test_root_from_environment(self):
        root = write_tree(base())
        rc, out, err = run(LINT, env=make_env(LIBRARY_ROOT=root))
        self.assertEqual(rc, 0, (out, err))

    def test_unreadable_root_exits_2(self):
        rc, _, err = run(LINT, "--root", "/nonexistent/library/root")
        self.assertEqual(rc, 2)

    def test_missing_schema_exits_2(self):
        rc, _, err, _ = lint(base(**{"SCHEMA.md": None}))
        self.assertEqual(rc, 2)
        self.assertIn("SCHEMA.md", err)

    def test_schema_without_taxonomy_section_exits_2(self):
        rc, _, err, _ = lint(base(**{"SCHEMA.md": "# Schema\n\nno taxonomy here\n"}))
        self.assertEqual(rc, 2)
        self.assertIn("taxonomy", err.lower())

    def test_clean_library_is_ok(self):
        rc, out, err, _ = lint(base())
        self.assertEqual(rc, 0, (out, err))
        lines = out.splitlines()
        self.assertEqual(lines[0], "AUTO-FIXED: 0")
        self.assertEqual(lines[-1], "RESULT: OK")


class LintCheckTests(unittest.TestCase):
    def assert_only(self, out, check, rc):
        self.assertEqual(rc, 1, out)
        self.assertTrue(check_lines(out, check), out)
        others = [l for l in out.splitlines() if l.startswith("  ") and not l.startswith(f"  {check}:")]
        self.assertEqual(others, [], out)
        self.assertRegex(out.splitlines()[-1], r"^RESULT: FAIL - \d+ report-only item\(s\)$")

    def test_orphan(self):
        files = base(**{"concepts/gamma.md": page("Gamma", links="[[alpha]] [[beta]]"),
                        "index.md": INDEX.replace("- [[beta]] - second", "- [[beta]] - second\n- [[gamma]] - third")})
        rc, out, _, _ = lint(files)
        self.assert_only(out, "orphan", rc)
        self.assertIn("concepts/gamma.md", check_lines(out, "orphan")[0])

    def test_broken_link(self):
        rc, out, _, _ = lint(base(**{"concepts/alpha.md": page("Alpha", links="[[beta]] [[nowhere]]")}))
        self.assert_only(out, "broken-link", rc)
        self.assertIn("[[nowhere]]", out)

    def test_broken_link_accepts_alias_and_anchor(self):
        rc, out, _, _ = lint(base(**{"concepts/alpha.md": page("Alpha", links="[[beta|the second]] [[beta#part]]")}))
        self.assertEqual(rc, 0, out)

    def test_contradiction_contested_without_list(self):
        rc, out, _, _ = lint(base(**{"concepts/alpha.md": page("Alpha", extra="contested: true\n", links="[[beta]] [[beta]]")}))
        self.assert_only(out, "contradiction", rc)

    def test_contradiction_target_missing(self):
        extra = "contested: true\ncontradictions: [ghost]\n"
        rc, out, _, _ = lint(base(**{"concepts/alpha.md": page("Alpha", extra=extra, links="[[beta]] [[beta]]")}))
        self.assert_only(out, "contradiction", rc)
        self.assertIn("ghost", out)

    def test_contradiction_with_valid_list_is_fine(self):
        extra = "contested: true\ncontradictions: [beta]\n"
        rc, out, _, _ = lint(base(**{"concepts/alpha.md": page("Alpha", extra=extra, links="[[beta]] [[beta]]")}))
        self.assertEqual(rc, 0, out)

    def test_staleness(self):
        extra = "sources: [raw/reports/2021-01-01-old-report.md]\n"
        rc, out, _, _ = lint(base(**{"concepts/alpha.md": page("Alpha", extra=extra, links="[[beta]] [[beta]]",
                                                               updated="2020-01-01", created="2020-01-01")}))
        self.assert_only(out, "staleness", rc)

    def test_staleness_needs_a_newer_source(self):
        extra = "sources: [raw/reports/2019-01-01-old-report.md]\n"
        rc, out, _, _ = lint(base(**{"concepts/alpha.md": page("Alpha", extra=extra, links="[[beta]] [[beta]]",
                                                               updated="2020-01-01", created="2020-01-01")}))
        self.assertEqual(rc, 0, out)

    def test_tag(self):
        rc, out, _, _ = lint(base(**{"concepts/alpha.md": page("Alpha", tags="[soil, weather]", links="[[beta]] [[beta]]")}))
        self.assert_only(out, "tag", rc)
        self.assertIn("weather", out)

    def test_page_size(self):
        pad = "line\n" * 205
        rc, out, _, _ = lint(base(**{"concepts/alpha.md": page("Alpha", links="[[beta]] [[beta]]", body_pad=pad)}))
        self.assert_only(out, "page-size", rc)

    def test_sha256_drift(self):
        body = "Original words.\n"
        good = hashlib.sha256(body.encode()).hexdigest()
        raw = f"---\nsource: s\ningested: 2026-01-02\nsha256: {good}\n---\n{body}"
        rc, out, _, root = lint(base(**{"raw/reports/2026-01-02-x.md": raw}))
        self.assertEqual(rc, 0, out)
        rc, out, _, _ = lint(base(**{"raw/papers/2026-01-02-x.md": raw.replace("Original", "Edited")}))
        self.assert_only(out, "sha256-drift", rc)

    def test_sha256_drift_scans_every_kind_and_skips_superseded(self):
        body = "Words.\n"
        bad = f"---\nsource: s\nsha256: {'0' * 64}\n---\n{body}"
        successor = (f"---\nsource: s\nsha256: {hashlib.sha256(b'New.').hexdigest()}\n"
                     f"supersedes: raw/articles/2026-01-02-a.md\n---\nNew.")
        rc, out, _, _ = lint(base(**{"raw/articles/2026-01-02-a.md": bad, "raw/articles/2026-02-02-b.md": successor}))
        self.assertEqual(rc, 0, out)
        rc, out, _, _ = lint(base(**{"raw/assets/2026-01-02-c.md": bad}))
        self.assertTrue(check_lines(out, "sha256-drift"), out)

    def test_log_rotation(self):
        log = "# Log\n\n" + "".join(f"## [2026-01-10] query | q{i}\n" for i in range(501))
        rc, out, _, _ = lint(base(**{"log.md": log}))
        self.assert_only(out, "log-rotation", rc)

    def test_taxonomy_is_read_from_schema(self):
        schema = "# Schema\n\n### TAG TAXONOMY (changeable)\n\n`weather` and `soil`\n\n## Next\n\n`plants`\n"
        rc, out, _, _ = lint(base(**{"SCHEMA.md": schema, "concepts/alpha.md": page("Alpha", tags="[weather]", links="[[beta]] [[beta]]")}))
        self.assertEqual(rc, 0, out)
        rc, out, _, _ = lint(base(**{"SCHEMA.md": schema, "concepts/alpha.md": page("Alpha", tags="[plants]", links="[[beta]] [[beta]]")}))
        self.assertTrue(check_lines(out, "tag"), out)

    def test_every_fixture_fires_exactly_its_own_check(self):
        names = ["orphan", "broken-link", "contradiction", "staleness", "tag", "page-size",
                 "sha256-drift", "log-rotation"]
        self.assertEqual(sorted(os.listdir(FIXTURES)), sorted(names))
        for name in names:
            with self.subTest(name):
                rc, out, err = run(LINT, "--root", os.path.join(FIXTURES, name))
                self.assertEqual(rc, 1, (out, err))
                self.assertTrue(check_lines(out, name), out)
                others = [l for l in out.splitlines()
                          if l.startswith("  ") and not l.startswith(f"  {name}:")]
                self.assertEqual(others, [], out)

    def test_example_library_passes(self):
        rc, out, err = run(LINT, "--root", EXAMPLE)
        self.assertEqual(rc, 0, (out, err))
        self.assertEqual(out.splitlines()[-1], "RESULT: OK")


class LintFixTests(unittest.TestCase):
    def test_missing_updated_is_listed_as_would_fix_without_fix(self):
        files = base(**{"concepts/alpha.md": page("Alpha", updated="", links="[[beta]] [[beta]]")})
        rc, out, _, root = lint(files)
        self.assertEqual(rc, 1, out)
        self.assertIn("WOULD FIX:", out)
        self.assertTrue(check_lines(out, "frontmatter"), out)
        self.assertEqual(out.splitlines()[0], "AUTO-FIXED: 0")
        self.assertNotIn("updated:", read_text(os.path.join(root, "concepts/alpha.md")))

    def test_fix_applies_missing_updated_and_then_passes(self):
        files = base(**{"concepts/alpha.md": page("Alpha", updated="", created="", links="[[beta]] [[beta]]")})
        root = write_tree(files)
        rc, out, _ = run(LINT, "--root", root, "--fix")
        self.assertEqual(rc, 0, out)
        self.assertEqual(out.splitlines()[0], "AUTO-FIXED: 2 (frontmatter x2)")
        text = read_text(os.path.join(root, "concepts/alpha.md"))
        self.assertIn("created: ", text)
        self.assertIn("updated: ", text)
        rc, out, _ = run(LINT, "--root", root)
        self.assertEqual(rc, 0, out)
        self.assertEqual(out.splitlines()[0], "AUTO-FIXED: 0")

    def test_missing_index_entry_would_fix_then_fix_adds_it(self):
        files = base(**{"concepts/gamma.md": page("Gamma", links="[[alpha]] [[beta]]"),
                        "concepts/alpha.md": page("Alpha", links="[[beta]] [[gamma]]")})
        root = write_tree(files)
        rc, out, _ = run(LINT, "--root", root)
        self.assertEqual(rc, 1, out)
        self.assertTrue(check_lines(out, "index-entry"), out)
        rc, out, _ = run(LINT, "--root", root, "--fix")
        self.assertEqual(rc, 0, out)
        self.assertEqual(out.splitlines()[0], "AUTO-FIXED: 1 (index-entry x1)")
        index = read_text(os.path.join(root, "index.md"))
        self.assertLess(index.index("## Concepts"), index.index("[[gamma]]"))
        self.assertLess(index.index("[[gamma]]"), index.index("## Comparisons"))

    def test_log_shape_clarify_becomes_query_with_fix_only(self):
        log = LOG + "\n## [2026-01-11] clarify | what is compost\n"
        root = write_tree(base(**{"log.md": log}))
        rc, out, _ = run(LINT, "--root", root)
        self.assertEqual(rc, 1, out)
        self.assertTrue(check_lines(out, "log-shape"), out)
        self.assertIn("clarify", read_text(os.path.join(root, "log.md")))
        rc, out, _ = run(LINT, "--root", root, "--fix")
        self.assertEqual(rc, 0, out)
        self.assertEqual(out.splitlines()[0], "AUTO-FIXED: 1 (log-shape x1)")
        self.assertIn("query | what is compost", read_text(os.path.join(root, "log.md")))


if __name__ == "__main__":
    unittest.main()
