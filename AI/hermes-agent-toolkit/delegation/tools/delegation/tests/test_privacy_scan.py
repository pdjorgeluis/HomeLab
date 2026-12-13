"""Privacy scanner tests: patterns always apply; terms come only from an external file."""

import os
import subprocess
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SCAN = os.path.join(REPO, "scripts", "privacy-scan.py")


def scan(root, *args, env_extra=None):
    env = {"HOME": tempfile.mkdtemp(prefix="dg-home-"), "PATH": "/usr/bin:/bin", "LANG": "C.UTF-8"}
    env.update(env_extra or {})
    p = subprocess.run([sys.executable, "-I", "-B", SCAN, "--root", root, *args],
                       capture_output=True, timeout=60, env=env)
    return p.returncode, p.stdout.decode(), p.stderr.decode()


def tree(files):
    root = tempfile.mkdtemp(prefix="dg-tree-")
    for name, text in files.items():
        p = os.path.join(root, name)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w") as f:
            f.write(text)
    return root


class PrivacyScanTests(unittest.TestCase):
    def test_clean_tree_exits_0(self):
        rc, out, _ = scan(tree({"a.md": "plain words\n"}))
        self.assertEqual(rc, 0)
        self.assertIn("clean", out)

    def test_each_generic_pattern_is_found_without_echoing_the_text(self):
        samples = {
            "key": "-----BEGIN " + "PRIVATE KEY-----",
            "sk": "token sk-" + "abcdefgh12345678",
            "home": "see /home/" + "someone/file",
            "mail": "write to a" + "@" + "example.org",
            "ip": "host 192.168." + "1.20",
            "id": "chat 1234" + "567890",
        }
        for kind, text in samples.items():
            with self.subTest(kind):
                rc, out, err = scan(tree({"x.md": text + "\n"}))
                self.assertEqual(rc, 1, (out, err))
                self.assertIn("x.md:1:", out)
                self.assertNotIn(text.split()[-1], out + err)

    def test_terms_file_flag_adds_forbidden_terms(self):
        root = tree({"x.md": "the Rumpelstilzchen word\n"})
        terms = os.path.join(tempfile.mkdtemp(), "terms.txt")
        with open(terms, "w") as f:
            f.write("rumpelstilzchen\n")
        rc, out, _ = scan(root, "--terms-file", terms)
        self.assertEqual(rc, 1)
        self.assertIn("forbidden term", out)
        self.assertNotIn("Rumpelstilzchen", out)

    def test_terms_file_from_environment(self):
        root = tree({"x.md": "the word zebra here\n"})
        terms = os.path.join(tempfile.mkdtemp(), "terms.txt")
        with open(terms, "w") as f:
            f.write("zebra\n")
        rc, _, _ = scan(root, env_extra={"DG_TERMS_FILE": terms})
        self.assertEqual(rc, 1)

    def test_missing_terms_file_is_usage_error(self):
        rc, _, err = scan(tree({"x.md": "ok\n"}), "--terms-file", "/nonexistent/terms.txt")
        self.assertEqual(rc, 2)

    def test_scanner_itself_holds_no_terms(self):
        # The scanner has no built-in word list: with no terms file it only runs patterns.
        rc, _, err = scan(tree({"x.md": "anything with names in it\n"}))
        self.assertEqual(rc, 0)
        self.assertIn("pattern checks only", err)

    def test_git_folder_is_skipped(self):
        rc, _, _ = scan(tree({".git/config": "mail a" + "@" + "example.org\n"}))
        self.assertEqual(rc, 0)


if __name__ == "__main__":
    unittest.main()
