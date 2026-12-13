"""init.py: scaffold a new library from the templates; it must pass lint straight away."""

import os
import shutil
import unittest

from tools.library.tests.helpers import TOOLS, files_under, mkd, read_text, run, write_tree

INIT = os.path.join(TOOLS, "init.py")
LINT = os.path.join(TOOLS, "lint.py")
HAS_GIT = shutil.which("git", path="/usr/bin:/bin") is not None
EXPECTED_FILES = ["README.md", "SCHEMA.md", "_meta/tangent-ledger.md", "index.md", "log.md"]
EXPECTED_DIRS = ["_meta/audit", "comparisons", "concepts", "entities", "queries", "raw"]


class InitTests(unittest.TestCase):
    def setUp(self):
        self.dir = os.path.join(mkd("lb-init-"), "lib")

    def test_scaffold_creates_files_and_folders(self):
        rc, out, err = run(INIT, self.dir)
        self.assertEqual(rc, 0, (out, err))
        for f in EXPECTED_FILES:
            self.assertTrue(os.path.isfile(os.path.join(self.dir, f)), f)
        for d in EXPECTED_DIRS:
            self.assertTrue(os.path.isdir(os.path.join(self.dir, d)), d)
        self.assertIn("SCHEMA.md", out)  # the tree is printed

    def test_fresh_scaffold_passes_lint(self):
        run(INIT, self.dir)
        rc, out, err = run(LINT, "--root", self.dir)
        self.assertEqual(rc, 0, (out, err))
        self.assertEqual(out.splitlines()[-1], "RESULT: OK")

    def test_non_empty_directory_exits_2_and_changes_nothing(self):
        root = write_tree({"keep.txt": "mine\n"})
        rc, out, err = run(INIT, root)
        self.assertEqual(rc, 2)
        self.assertIn("--force", err)
        self.assertEqual(files_under(root), ["keep.txt"])

    def test_force_scaffolds_but_never_overwrites_a_file(self):
        root = write_tree({"SCHEMA.md": "# my own schema\n"})
        rc, out, err = run(INIT, root, "--force")
        self.assertEqual(rc, 0, (out, err))
        self.assertEqual(read_text(os.path.join(root, "SCHEMA.md")), "# my own schema\n")
        self.assertIn("kept", out)
        self.assertTrue(os.path.isfile(os.path.join(root, "index.md")))

    def test_every_template_is_present(self):
        names = ["SCHEMA.md", "README.md", "index.md", "log.md", "page-entity.md", "page-concept.md",
                 "raw-frontmatter.md", "audit-note.md", "tangent-ledger.md"]
        for n in names:
            self.assertTrue(os.path.isfile(os.path.join(TOOLS, "templates", n)), n)

    @unittest.skipUnless(HAS_GIT, "git is not installed")
    def test_git_init_when_not_inside_a_repository(self):
        rc, out, err = run(INIT, self.dir)
        self.assertEqual(rc, 0, (out, err))
        self.assertTrue(os.path.isdir(os.path.join(self.dir, ".git")))
        self.assertIn("git init", out)

    @unittest.skipUnless(HAS_GIT, "git is not installed")
    def test_no_git_init_inside_an_existing_repository(self):
        outer = mkd("lb-outer-")
        run_git = __import__("subprocess").run
        run_git(["git", "init", "-q", outer], check=True, env={"PATH": "/usr/bin:/bin", "HOME": outer})
        inner = os.path.join(outer, "lib")
        rc, out, err = run(INIT, inner)
        self.assertEqual(rc, 0, (out, err))
        self.assertFalse(os.path.exists(os.path.join(inner, ".git")))
        self.assertIn("already inside a repository", out)

    def test_missing_directory_argument_is_a_usage_error(self):
        rc, _, _ = run(INIT)
        self.assertEqual(rc, 2)


if __name__ == "__main__":
    unittest.main()
