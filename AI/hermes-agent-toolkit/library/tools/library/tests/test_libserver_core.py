"""libserver core and cli: read-only search, read, index, log, query and suggest (stdlib only)."""

import json
import os
import unittest

from tools.library.tests.helpers import EXAMPLE, TOOLS, files_under, make_env, mkd, read_bytes, run, write_tree

CLI = os.path.join(TOOLS, "libserver", "cli.py")


def snapshot(root):
    return {rel: read_bytes(os.path.join(root, rel)) for rel in files_under(root)}


def cli(*args, env=None):
    return run(CLI, *args, env=env)


class CoreSearchTests(unittest.TestCase):
    def test_search_returns_example_page_names_only(self):
        rc, out, err = cli("search", "compost", "--root", EXAMPLE)
        self.assertEqual(rc, 0, (out, err))
        names = [r["name"] for r in json.loads(out)]
        self.assertIn("composting", names)
        compiled = {os.path.splitext(f)[0] for d in ("entities", "concepts", "comparisons", "queries")
                    for f in os.listdir(os.path.join(EXAMPLE, d))}
        self.assertTrue(set(names) <= compiled, names)

    def test_search_never_returns_raw_text(self):
        root = write_tree({
            "SCHEMA.md": "# Schema\n",
            "index.md": "# Index\n\n- [[alpha]] - the only page\n",
            "log.md": "# Log\n",
            "entities/alpha.md": "---\ntitle: Alpha\ntags: [x]\n---\n\nAlpha is a page about bees.\n",
            "raw/articles/2026-01-01-zeta.md": "---\nsource: s\n---\n\nzzyzx quartz unique-marker words.\n",
        })
        rc, out, err = cli("search", "zzyzx quartz", "--root", root)
        self.assertEqual(rc, 0, (out, err))
        self.assertEqual(json.loads(out), [])
        rc, out, _ = cli("query", "zzyzx quartz", "--root", root)
        self.assertNotIn("zzyzx", out)
        rc, out, _ = cli("inject", "zzyzx quartz", "--root", root)
        self.assertNotIn("zzyzx", out)

    def test_search_empty_query_gives_empty_list(self):
        rc, out, _ = cli("search", "the and of", "--root", EXAMPLE)
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(out), [])

    def test_search_max_results(self):
        rc, out, _ = cli("search", "garden", "--max-results", "2", "--root", EXAMPLE)
        self.assertEqual(rc, 0)
        self.assertLessEqual(len(json.loads(out)), 2)


class CoreReadTests(unittest.TestCase):
    def test_read_returns_body_without_frontmatter(self):
        rc, out, _ = cli("read", "composting", "--root", EXAMPLE)
        self.assertEqual(rc, 0)
        self.assertIn("three bins", out)
        self.assertNotIn("sources:", out)

    def test_read_unknown_page_exits_1(self):
        rc, out, err = cli("read", "no-such-page", "--root", EXAMPLE)
        self.assertEqual(rc, 1)
        self.assertIn("not found", err)

    def test_read_refuses_path_tricks(self):
        for bad in ("../SCHEMA", "raw/articles/2026-03-02-composting-guide", "/etc/passwd"):
            rc, out, err = cli("read", bad, "--root", EXAMPLE)
            self.assertEqual(rc, 1, bad)
            self.assertEqual(out, "")

    def test_index_and_log(self):
        rc, out, _ = cli("index", "--root", EXAMPLE)
        self.assertEqual(rc, 0)
        self.assertIn("[[composting]]", out)
        rc, out, _ = cli("log", "--root", EXAMPLE)
        self.assertEqual(rc, 0)
        self.assertIn("## [2026-04-12] lint", out)
        rc, out, _ = cli("log", "2", "--root", EXAMPLE)
        self.assertEqual(len([l for l in out.splitlines() if l.startswith("## [")]), 2)

    def test_missing_index_exits_1(self):
        root = write_tree({"SCHEMA.md": "x\n"})
        rc, out, err = cli("index", "--root", root)
        self.assertEqual(rc, 1)
        self.assertIn("index.md", err)


class CoreQueryTests(unittest.TestCase):
    def test_query_cites_wikilinks(self):
        rc, out, _ = cli("query", "How should I run the compost bins?", "--root", EXAMPLE)
        self.assertEqual(rc, 0)
        self.assertIn("[[composting]]", out)

    def test_query_without_match_says_so(self):
        rc, out, _ = cli("query", "quantum chromodynamics", "--root", EXAMPLE)
        self.assertEqual(rc, 0)
        self.assertIn("No relevant", out)


class InjectTests(unittest.TestCase):
    def test_inject_prints_context_json_with_page_names_and_summaries(self):
        rc, out, _ = cli("inject", "when to plant garlic", "--root", EXAMPLE)
        self.assertEqual(rc, 0)
        ctx = json.loads(out)["context"]
        self.assertIn("[[when-to-plant-garlic]]", ctx)
        self.assertIn("a rule-of-thumb answer", ctx)  # the one-line summary from index.md

    def test_inject_without_match_gives_empty_context(self):
        rc, out, _ = cli("inject", "quantum chromodynamics", "--root", EXAMPLE)
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(out), {"context": ""})

    def test_inject_never_quotes_page_body_text(self):
        rc, out, _ = cli("inject", "compost bins", "--root", EXAMPLE)
        ctx = json.loads(out)["context"]
        self.assertNotIn("wrung-out sponge", ctx)


class RootAndWriteTests(unittest.TestCase):
    def test_no_root_exits_2_naming_both_ways(self):
        env = make_env()
        rc, out, err = cli("index", env=env)
        self.assertEqual(rc, 2)
        self.assertIn("--root", err)
        self.assertIn("LIBRARY_ROOT", err)

    def test_root_from_environment(self):
        rc, out, _ = cli("index", env=make_env(LIBRARY_ROOT=EXAMPLE))
        self.assertEqual(rc, 0)
        self.assertIn("[[composting]]", out)

    def test_bad_root_exits_2(self):
        rc, out, err = cli("index", "--root", os.path.join(mkd(), "nope"))
        self.assertEqual(rc, 2)

    def test_unknown_command_exits_2(self):
        rc, out, err = cli("frobnicate", "--root", EXAMPLE)
        self.assertEqual(rc, 2)

    def test_every_command_leaves_the_library_untouched(self):
        root = mkd("lb-copy-")
        import shutil
        shutil.copytree(EXAMPLE, root, dirs_exist_ok=True)
        before = snapshot(root)
        for args in (["search", "garden"], ["read", "composting"], ["index"], ["log"],
                     ["query", "compost"], ["inject", "compost"]):
            rc, _, err = cli(*args, "--root", root)
            self.assertEqual(rc, 0, (args, err))
        self.assertEqual(snapshot(root), before)

    def test_server_log_defaults_to_none(self):
        import re
        src = read_bytes(os.path.join(TOOLS, "libserver", "core.py")).decode("utf-8")
        self.assertNotIn("mcp-server.log", src)
        self.assertIsNone(re.search(r"expanduser\(", src))


if __name__ == "__main__":
    unittest.main()
