"""Privacy scanner: generic patterns always apply; words come only from the file named by CODE_TERMS_FILE."""

import os
import re
import unittest

from .helpers import REPO, make_env, mkd, run, tree

SCAN = os.path.join(REPO, "scripts", "privacy-scan.py")


def scan(root, *args, **env_extra):
    return run(SCAN, "--root", root, *args, env=make_env(**env_extra))


def terms_file(*words):
    p = os.path.join(mkd("ct-terms-"), "terms.txt")
    with open(p, "w", encoding="utf-8") as f:
        f.write("\n".join(words) + "\n")
    return p


# Samples are assembled from pieces so this very file stays clean under the scanner.
PRIVATE = {
    "private key header": "-----BEGIN " + "OPENSSH PRIVATE KEY-----",
    "secret key prefix": "key sk-" + "abcdefgh12345678",
    "github token": "ghp_" + "a1b2c3d4e5f6g7h8",
    "slack token": "xoxb-" + "1234" + "5678-abcdefgh",
    "cloud key id": "AKIA" + "ABCDEFGHIJKLMNOP",
    "bearer value": "Authorization: Bearer " + "q" * 24,
    "long token near a secret word": "api_key = " + "Zz9" * 11,
    "home directory path": "see /home/" + "someone/notes",
    "user directory path": "see /Users/" + "someone/notes",
    "email address": "write to someone" + "@" + "example.com",
    "private IPv4 address": "host 192.168." + "7.20",
    "private IPv4 ten": "host 10." + "1.2.3",
    "private IPv4 172": "host 172.16." + "0.9",
    "shared address space": "host 100.64." + "3.4",
    "link-local address": "host 169.254." + "1.1",
    "private IPv6 address": "host f" + "d12:3456::1",
    "long digit id": "chat 1234" + "567890",
}


class Patterns(unittest.TestCase):
    def test_clean_tree_exits_0(self):
        rc, out, _ = scan(tree({"a.md": "plain words about 192.0.2.10 and host.example.com\n"}))
        self.assertEqual(rc, 0)
        self.assertIn("clean", out)

    def test_each_generic_pattern_is_found_and_never_echoed(self):
        for kind, text in PRIVATE.items():
            with self.subTest(kind):
                rc, out, err = scan(tree({"x.md": "line one\n" + text + "\n"}))
                self.assertEqual(rc, 1, (out, err))
                self.assertIn("x.md:2:", out)
                for frag in text.split()[-1:] + [text[-12:]]:
                    self.assertNotIn(frag, out + err)

    def test_documentation_ranges_and_example_domains_are_allowed(self):
        text = "a 192.0.2.5 b 198.51.100.7 c 203.0.113.9 d docs.example.com e 2001:db8::1\n"
        rc, out, _ = scan(tree({"x.md": text}))
        self.assertEqual(rc, 0, out)

    def test_private_address_close_to_a_documentation_one_still_fails(self):
        rc, _, _ = scan(tree({"x.md": "a 192.0.2.5 and 192.168." + "0.1\n"}))
        self.assertEqual(rc, 1)

    def test_172_outside_the_private_block_is_not_flagged(self):
        rc, out, _ = scan(tree({"x.md": "version 172.32.0.1 is not private\n"}))
        self.assertEqual(rc, 0, out)

    def test_git_folder_is_skipped(self):
        rc, _, _ = scan(tree({".git/config": "mail a" + "@" + "example.org\n"}))
        self.assertEqual(rc, 0)

    def test_a_secret_shaped_fixture_below_32_characters_is_not_flagged(self):
        # The checker's own bad fixture (S1) uses a 13-character fake value; the scanner stays at its threshold.
        rc, out, _ = scan(tree({"x.md": "password: " + "n" * 13 + "\n"}))
        self.assertEqual(rc, 0, out)


class Terms(unittest.TestCase):
    def test_terms_file_flag(self):
        root = tree({"x.md": "the Rumpelstilzchen word\n"})
        rc, out, _ = scan(root, "--terms-file", terms_file("rumpelstilzchen"))
        self.assertEqual(rc, 1)
        self.assertIn("forbidden term", out)
        self.assertNotIn("Rumpelstilzchen", out)

    def test_terms_file_from_the_environment_variable(self):
        root = tree({"x.md": "the word zebra here\n"})
        rc, out, _ = scan(root, CODE_TERMS_FILE=terms_file("zebra"))
        self.assertEqual(rc, 1)
        self.assertIn("forbidden term", out)

    def test_flag_beats_the_environment(self):
        root = tree({"x.md": "the word zebra here\n"})
        rc, _, _ = scan(root, "--terms-file", terms_file("giraffe"), CODE_TERMS_FILE=terms_file("zebra"))
        self.assertEqual(rc, 0)

    def test_comment_and_blank_lines_in_the_terms_file_are_ignored(self):
        root = tree({"x.md": "a # hash and an empty line follow\n"})
        rc, out, _ = scan(root, "--terms-file", terms_file("# a comment", "", "zebra"))
        self.assertEqual(rc, 0, out)

    def test_missing_terms_file_is_a_usage_error(self):
        rc, _, err = scan(tree({"x.md": "ok\n"}), "--terms-file", "/nonexistent/terms.txt")
        self.assertEqual(rc, 2)
        self.assertIn("terms file", err)

    def test_empty_terms_file_is_a_usage_error(self):
        rc, _, _ = scan(tree({"x.md": "ok\n"}), "--terms-file", terms_file("# only a comment"))
        self.assertEqual(rc, 2)

    def test_without_a_terms_file_only_patterns_run_and_it_says_so(self):
        rc, _, err = scan(tree({"x.md": "anything with names in it\n"}))
        self.assertEqual(rc, 0)
        self.assertIn("pattern checks only", err)

    def test_scanner_holds_no_word_list_of_its_own(self):
        # Behaviour, not text: ordinary names pass with no terms file, and the source has no word list.
        names = ("alder", "birch", "cedar", "dune", "ember", "fjord", "glen", "heath", "iris", "juniper", "kelp", "linden")
        root = tree({"names.md": " ".join(names) + "\n"})
        rc, _, err = scan(root)
        self.assertEqual(rc, 0, err)
        self.assertIn("pattern checks only", err)
        with open(SCAN, encoding="utf-8") as f:
            for n, line in enumerate(f, 1):
                quoted = re.findall(r"""["'][a-z]{3,}["']""", line)
                self.assertLess(len(quoted), 5, "line %d reads like a word list" % n)

    def test_the_terms_file_inside_the_scanned_tree_is_still_scanned(self):
        # A word list kept inside the project would itself be a leak; the scanner does not exempt it.
        root = tree({"terms.txt": "zebra\n"})
        rc, _, _ = scan(root, "--terms-file", os.path.join(root, "terms.txt"))
        self.assertEqual(rc, 1)


if __name__ == "__main__":
    unittest.main()
