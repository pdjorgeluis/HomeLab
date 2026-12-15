"""Privacy scanner: generic patterns always apply; words come only from the file named by
--terms-file or PR_TERMS_FILE. No word list lives in this repository: term tests use an invented term."""

import os
import unittest

from .helpers import REPO, make_env, mkd, run, tree

SCAN = os.path.join(REPO, "scripts", "privacy-scan.py")
INVENTED_TERM = "zorblax"


def scan(root, *args, **env_extra):
    return run(SCAN, "--root", root, *args, env=make_env(**env_extra))


def terms_file(*words):
    p = os.path.join(mkd("pr-terms-"), "terms.txt")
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
    "cloud key id, longer than sixteen": 'token = "AKIA' + 'IOSFODNN7EXAMPLE12345678"',
    "bearer value": "Authorization: Bear" + "er " + "q" * 24,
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

CLEAN = {
    "documentation IPv4": "host 192.0.2.10 and 198.51.100.7 and 203.0.113.9",
    "documentation IPv6": "host 2001:db8::1",
    "public address": "host 8.8.8.8",
    "short number": "port 8080 and version 3.14",
    "commit id": "snapshot 8d47ca7",
    "digits inside a word": "name abcdefgh12345678 and v12345678x",
    "dotted number": "version 110.64.3.4.5 is not an address",
    "plain prose": "A page about keeping a folder of notes tidy.",
    "short token near a secret word": "token = abc123",
}


class Patterns(unittest.TestCase):
    def test_each_private_shape_exits_1_and_names_its_line(self):
        for label, sample in PRIVATE.items():
            with self.subTest(label):
                d = tree({"a.txt": "fine\n" + sample + "\n"})
                rc, out, err = scan(d)
                self.assertEqual(rc, 1, (label, out, err))
                self.assertIn("a.txt:2:", out)

    def test_findings_never_echo_the_matched_text(self):
        d = tree({"a.txt": PRIVATE["github token"] + "\n"})
        rc, out, err = scan(d)
        self.assertEqual(rc, 1)
        self.assertNotIn("ghp_", out + err)

    def test_documentation_values_and_plain_text_pass(self):
        for label, sample in CLEAN.items():
            with self.subTest(label):
                rc, out, err = scan(tree({"a.txt": sample + "\n"}))
                self.assertEqual(rc, 0, (label, out, err))

    def test_secret_shaped_string_is_a_finding(self):
        rc, out, _ = scan(tree({"a.txt": PRIVATE["cloud key id, longer than sixteen"] + "\n"}))
        self.assertEqual((rc, "a.txt:1: cloud access key id" in out), (1, True))

    def test_email_address_is_a_finding(self):
        rc, out, _ = scan(tree({"a.txt": PRIVATE["email address"] + "\n"}))
        self.assertEqual((rc, "a.txt:1: email address" in out), (1, True))

    def test_home_path_is_a_finding(self):
        rc, out, _ = scan(tree({"a.txt": PRIVATE["home directory path"] + "\n"}))
        self.assertEqual((rc, "a.txt:1: home directory path" in out), (1, True))

    def test_private_address_is_a_finding(self):
        rc, out, _ = scan(tree({"a.txt": PRIVATE["private IPv4 address"] + "\n"}))
        self.assertEqual((rc, "a.txt:1: private IPv4 address" in out), (1, True))

    def test_clean_scratch_folder_exits_0(self):
        rc, out, _ = scan(tree({"b.txt": "plain text\n"}))
        self.assertEqual(rc, 0)
        self.assertIn("clean (1 file(s))", out)

    def test_nested_files_are_scanned(self):
        rc, out, _ = scan(tree({"docs/deep/x.md": PRIVATE["email address"] + "\n"}))
        self.assertEqual(rc, 1)
        self.assertIn("docs/deep/x.md:1: email address", out)

    def test_git_folder_is_skipped(self):
        rc, _, _ = scan(tree({".git/config": PRIVATE["email address"] + "\n", "a.txt": "ok\n"}))
        self.assertEqual(rc, 0)


class Terms(unittest.TestCase):
    def test_term_from_terms_file_is_a_finding(self):
        d = tree({"a.txt": f"about the {INVENTED_TERM.upper()} thing\n"})
        rc, out, _ = scan(d, "--terms-file", terms_file(INVENTED_TERM))
        self.assertEqual(rc, 1)
        self.assertIn("a.txt:1: forbidden term", out)
        self.assertNotIn(INVENTED_TERM, out.lower().replace("forbidden term", ""))

    def test_term_from_environment_variable_is_a_finding(self):
        d = tree({"a.txt": f"about {INVENTED_TERM}\n"})
        rc, out, _ = scan(d, PR_TERMS_FILE=terms_file(INVENTED_TERM))
        self.assertEqual(rc, 1)
        self.assertIn("forbidden term", out)

    def test_term_absent_from_tree_passes(self):
        rc, _, _ = scan(tree({"a.txt": "nothing here\n"}), "--terms-file", terms_file(INVENTED_TERM))
        self.assertEqual(rc, 0)

    def test_comment_lines_in_terms_file_are_not_terms(self):
        d = tree({"a.txt": "a # sign and the word comment\n"})
        rc, _, _ = scan(d, "--terms-file", terms_file("# comment", INVENTED_TERM))
        self.assertEqual(rc, 0)

    def test_no_terms_file_means_patterns_only_and_says_so(self):
        rc, _, err = scan(tree({"a.txt": f"about {INVENTED_TERM}\n"}))
        self.assertEqual(rc, 0)
        self.assertIn("no terms file", err)

    def test_the_script_holds_no_word_list(self):
        with open(SCAN, encoding="utf-8") as f:
            src = f.read()
        self.assertNotIn("forbidden_terms =", src.lower())
        self.assertIn("PR_TERMS_FILE", src)


class Usage(unittest.TestCase):
    def test_missing_root_exits_2(self):
        rc, _, err = scan("/nonexistent-dir-xyz")
        self.assertEqual(rc, 2)
        self.assertIn("not a directory", err)

    def test_unreadable_terms_file_exits_2(self):
        rc, _, err = scan(tree({"a.txt": "x\n"}), "--terms-file", "/nonexistent-terms.txt")
        self.assertEqual(rc, 2)
        self.assertIn("cannot read terms file", err)

    def test_empty_terms_file_exits_2(self):
        rc, _, err = scan(tree({"a.txt": "x\n"}), "--terms-file", terms_file("# only a comment"))
        self.assertEqual(rc, 2)
        self.assertIn("no terms", err)

    def test_unknown_option_exits_2(self):
        rc, _, _ = scan(tree({"a.txt": "x\n"}), "--bogus")
        self.assertEqual(rc, 2)


if __name__ == "__main__":
    unittest.main()
