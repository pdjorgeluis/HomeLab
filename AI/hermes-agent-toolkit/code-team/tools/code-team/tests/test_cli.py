"""S1 secret shapes, the command line contract (exit codes, --as, --dir), reading only."""

import hashlib
import os
import shutil
import unittest

from .helpers import BAD, GOOD, TOOLS, check, mkd, mutated, read, rules, write

BUILD = "T1-minimal-BUILD.md"
SAMPLES = {
    "private key header": "-----BEGIN " + "RSA PRIVATE KEY-----",
    "bearer": "Authorization: Bearer " + "a" * 20,
    "password": "password: " + "x" * 12,
    "token equals": "api_token=" + "y1" * 8,
    "secret quoted": 'client_secret: "' + "z" * 14 + '"',
    "api_key": "API_KEY=" + "k9" * 7,
}
SAFE = {
    "variable": "token: $EXAMPLE_API_TOKEN_VALUE_NAME",
    "braced variable": "password=${EXAMPLE_PASSWORD_VARIABLE}",
    "placeholder": "secret: <value-lives-in-the-profile-environment-file>",
    "short": "token: abc",
    "prose": "the token is kept in the profile environment file, never here",
}


def with_line(name, line):
    return mutated(name, "\n\n##", "\n\n" + line + "\n\n##")


class SecretShapes(unittest.TestCase):
    def test_S1_each_secret_shape_is_found_in_every_kind(self):
        for kind, line in SAMPLES.items():
            for name in ("T1-minimal-RECON.md", BUILD, "T1-minimal-VERDICT.md"):
                with self.subTest(kind=kind, file=name):
                    rc, out, _ = check(with_line(name, line))
                    self.assertEqual((rc, rules(out)), (1, {"S1"}), out)
            with self.subTest(kind=kind, file="gate"):
                p = mutated("T1-minimal-GATE.md", "\n\n## Re-run", "\n\n" + line + "\n\n## Re-run")
                self.assertEqual(rules(check(p)[1]), {"S1"})

    def test_S1_never_prints_the_secret_or_the_line(self):
        for kind, line in SAMPLES.items():
            with self.subTest(kind):
                rc, out, err = check(with_line(BUILD, line))
                self.assertEqual(rules(out), {"S1"})
                for frag in (line, line.split()[-1], "x" * 12, "a" * 20):
                    self.assertNotIn(frag, out + err)
                self.assertRegex(out, r"line \d+")

    def test_S1_variables_placeholders_and_short_values_are_fine(self):
        for kind, line in SAFE.items():
            with self.subTest(kind):
                rc, out, _ = check(with_line(BUILD, line))
                self.assertEqual(rc, 0, out)

    def test_S1_a_secret_inside_a_code_fence_still_counts(self):
        p = mutated(BUILD, "\n\n##", "\n\n```\n" + SAMPLES["password"] + "\n```\n\n##")
        self.assertEqual(rules(check(p)[1]), {"S1"})


class CommandLine(unittest.TestCase):
    def test_all_good_fixtures_pass_with_one_ok_line_each_and_a_result(self):
        files = sorted(os.path.join(GOOD, n) for n in os.listdir(GOOD))
        rc, out, _ = check(*files)
        self.assertEqual(rc, 0, out)
        self.assertEqual(out.count("\nOK ") + (1 if out.startswith("OK ") else 0), len(files))
        self.assertTrue(out.rstrip().endswith("RESULT: VALID"))

    def test_no_arguments_is_exit_2(self):
        self.assertEqual(check()[0], 2)

    def test_a_file_with_no_suffix_and_no_as_is_exit_2(self):
        p = write(os.path.join(mkd(), "notes.md"), "# BUILD x\n")
        rc, out, err = check(p)
        self.assertEqual(rc, 2)
        self.assertIn("--as", err)

    def test_as_forces_the_kind_for_every_file(self):
        p = write(os.path.join(mkd(), "notes.md"), read(os.path.join(GOOD, BUILD)))
        self.assertEqual(check("--as", "build", p)[0], 0)
        rc, out, _ = check("--as", "gate", p)
        self.assertEqual(rc, 1)
        self.assertIn("G1", out)

    def test_an_unknown_kind_is_exit_2(self):
        self.assertEqual(check("--as", "plan", os.path.join(GOOD, BUILD))[0], 2)

    def test_a_missing_file_is_exit_2(self):
        self.assertEqual(check("/nonexistent-VERDICT.md")[0], 2)

    def test_a_binary_file_is_exit_2(self):
        p = os.path.join(mkd(), "x-BUILD.md")
        with open(p, "wb") as f:
            f.write(b"\xff\xfe\x00\x80" * 8)
        self.assertEqual(check(p)[0], 2)

    def test_a_file_over_1_mib_is_exit_2(self):
        p = write(os.path.join(mkd(), "big-BUILD.md"), "x" * ((1 << 20) + 1))
        self.assertEqual(check(p)[0], 2)

    def test_dir_that_is_not_a_directory_is_exit_2(self):
        self.assertEqual(check("--dir", "/nonexistent-dir")[0], 2)

    def test_dir_with_no_record_is_exit_2(self):
        self.assertEqual(check("--dir", mkd())[0], 2)

    def test_dir_finds_records_below_it_and_skips_hidden_folders(self):
        d = mkd()
        write(os.path.join(d, "a", "x-BUILD.md"), read(os.path.join(GOOD, BUILD)))
        write(os.path.join(d, ".hidden", "y-BUILD.md"), "# not checked\n")
        rc, out, _ = check("--dir", d)
        self.assertEqual(rc, 0, out)
        self.assertNotIn(".hidden", out)

    def test_a_failure_line_never_prints_file_content(self):
        p = mutated(BUILD, "Branch: slice/s1-empty-name\n", "")
        rc, out, _ = check(p)
        self.assertNotIn("empty-name", out.replace(os.path.basename(p), ""))

    def test_it_writes_nothing_and_changes_nothing(self):
        d = mkd()
        shutil.copytree(GOOD, os.path.join(d, "g"))
        before = {n: hashlib.sha256(read(os.path.join(d, "g", n)).encode()).hexdigest() for n in os.listdir(os.path.join(d, "g"))}
        check("--dir", d)
        after = {n: hashlib.sha256(read(os.path.join(d, "g", n)).encode()).hexdigest() for n in os.listdir(os.path.join(d, "g"))}
        self.assertEqual(before, after)
        self.assertEqual(sorted(os.listdir(d)), ["g"])

    def test_the_checker_imports_only_the_standard_library(self):
        import ast
        tree = ast.parse(read(os.path.join(TOOLS, "codecheck.py")))
        import sys
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for a in node.names:
                    self.assertIn(a.name.split(".")[0], sys.stdlib_module_names)
            elif isinstance(node, ast.ImportFrom):
                self.assertIn(node.module.split(".")[0], sys.stdlib_module_names)


if __name__ == "__main__":
    unittest.main()
