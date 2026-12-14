"""S1 (secret shapes), the command line contract (exit codes, --as, --dir), and reading only."""

import hashlib
import os
import shutil
import unittest

from .helpers import BAD, GOOD, TOOLS, check, mkd, mutated, read, rules, write

T1 = "T1-minimal-PLAN.md"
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
    "bearer variable": "Authorization: Bearer $EXAMPLE_BEARER_VARIABLE_NAME",
    "prose": "the token is kept in the profile environment file, never here",
}


class SecretShapes(unittest.TestCase):
    def test_S1_bad_fixture_prints_s1_only(self):
        rc, out, _ = check(os.path.join(BAD, "S1-PLAN.md"))
        self.assertEqual((rc, rules(out)), (1, {"S1"}), out)

    def test_S1_each_secret_shape_is_found_in_a_plan_and_in_an_apply(self):
        for kind, line in SAMPLES.items():
            for good, tail in ((T1, "\n"), ("T1-minimal-APPLY.md", "\n")):
                with self.subTest(kind=kind, file=good):
                    p = mutated(good, "\n\n##", "\n\n" + line + "\n\n##")
                    rc, out, _ = check(p)
                    self.assertEqual((rc, rules(out)), (1, {"S1"}), out)

    def test_S1_never_prints_the_secret_or_the_line(self):
        for kind, line in SAMPLES.items():
            with self.subTest(kind):
                rc, out, err = check(mutated(T1, "\n\n##", "\n\n" + line + "\n\n##"))
                self.assertEqual(rules(out), {"S1"})
                for frag in (line, line.split()[-1], "x" * 12, "a" * 20):
                    self.assertNotIn(frag, out + err)
                self.assertRegex(out, r"line \d+")

    def test_S1_variables_placeholders_and_short_values_are_fine(self):
        for kind, line in SAFE.items():
            with self.subTest(kind):
                rc, out, _ = check(mutated(T1, "\n\n##", "\n\n" + line + "\n\n##"))
                self.assertEqual(rc, 0, out)

    def test_S1_a_secret_inside_a_code_fence_still_counts(self):
        rc, out, _ = check(mutated(T1, "\n\n##", "\n\n```\n" + SAMPLES["password"] + "\n```\n\n##"))
        self.assertEqual(rules(out), {"S1"})


class CommandLine(unittest.TestCase):
    def test_no_arguments_is_a_usage_error(self):
        self.assertEqual(check()[0], 2)

    def test_unknown_option_is_a_usage_error(self):
        self.assertEqual(check("--nope", os.path.join(GOOD, T1))[0], 2)

    def test_bad_as_value_is_a_usage_error(self):
        self.assertEqual(check("--as", "both", os.path.join(GOOD, T1))[0], 2)

    def test_help_exits_zero(self):
        self.assertEqual(check("--help")[0], 0)

    def test_missing_file_exits_2(self):
        rc, out, err = check("/nonexistent-PLAN.md")
        self.assertEqual(rc, 2)
        self.assertNotIn("RESULT", out)
        self.assertIn("cannot read", err)

    def test_a_directory_named_like_a_plan_exits_2(self):
        d = os.path.join(mkd(), "x-PLAN.md")
        os.makedirs(d)
        self.assertEqual(check(d)[0], 2)

    def test_non_utf8_file_exits_2(self):
        p = os.path.join(mkd(), "x-PLAN.md")
        with open(p, "wb") as f:
            f.write(b"# PLAN \xff\xfe\n")
        self.assertEqual(check(p)[0], 2)

    def test_unreadable_wins_over_invalid(self):
        rc, out, _ = check(os.path.join(BAD, "P2-PLAN.md"), "/nonexistent-PLAN.md")
        self.assertEqual(rc, 2)

    def test_no_suffix_and_no_as_exits_2(self):
        p = write(os.path.join(mkd(), "plan.md"), read(os.path.join(GOOD, T1)))
        rc, out, err = check(p)
        self.assertEqual(rc, 2)
        self.assertIn("--as", err)

    def test_as_forces_the_kind_for_every_file(self):
        p = write(os.path.join(mkd(), "plan.md"), read(os.path.join(GOOD, T1)))
        self.assertEqual(check("--as", "plan", p)[0], 0)
        self.assertEqual(check("--as", "apply", p)[0], 1)         # a plan read as an apply record fails A1 and more
        q = write(os.path.join(mkd(), "apply.md"), read(os.path.join(GOOD, "T1-minimal-APPLY.md")))
        self.assertEqual(check("--as", "apply", q)[0], 0)

    def test_output_has_one_line_per_file_and_a_result(self):
        rc, out, _ = check(os.path.join(GOOD, T1), os.path.join(GOOD, "T2-pair-PLAN.md"))
        lines = out.splitlines()
        self.assertEqual(rc, 0)
        self.assertEqual([l.split()[0] for l in lines], ["OK", "OK", "RESULT:"])
        self.assertEqual(lines[-1], "RESULT: VALID")

    def test_fail_line_shape_and_one_line_per_broken_rule(self):
        text = read(os.path.join(GOOD, T1)).replace("Tier: T1\n", "").replace("Window: any weekday, outside the quiet hours the human named\n", "")
        p = write(os.path.join(mkd(), T1), text)
        rc, out, _ = check(p)
        self.assertEqual(rc, 1)
        self.assertRegex(out, r"(?m)^FAIL .*T1-minimal-PLAN\.md: P2: ")
        self.assertRegex(out, r"(?m)^FAIL .*T1-minimal-PLAN\.md: P9: ")
        self.assertEqual(out.splitlines()[-1], "RESULT: INVALID")

    def test_dir_checks_every_matching_file_below_it(self):
        d = mkd()
        for sub, name in (("a", T1), ("a/b", "T2-approved-PLAN.md"), ("c", "T1-minimal-APPLY.md")):
            write(os.path.join(d, *sub.split("/"), name), read(os.path.join(GOOD, name)))
        write(os.path.join(d, "a", "notes.md"), "not a record\n")
        rc, out, _ = check("--dir", d)
        self.assertEqual(rc, 0, out)
        self.assertEqual(out.count("OK "), 3)
        self.assertNotIn("notes.md", out)

    def test_dir_missing_or_empty_exits_2(self):
        self.assertEqual(check("--dir", "/nonexistent-dir")[0], 2)
        self.assertEqual(check("--dir", mkd())[0], 2)

    def test_dir_and_files_together(self):
        d = mkd()
        shutil.copy(os.path.join(GOOD, T1), d)
        rc, out, _ = check("--dir", d, os.path.join(BAD, "P2-PLAN.md"))
        self.assertEqual((rc, out.count("OK "), rules(out)), (1, 1, {"P2"}), out)

    def test_the_checker_writes_nothing_and_changes_nothing(self):
        d = mkd()
        shutil.copy(os.path.join(GOOD, T1), d)
        shutil.copy(os.path.join(BAD, "P2-PLAN.md"), d)
        def snap():
            out = {}
            for n in os.listdir(d):
                with open(os.path.join(d, n), "rb") as f:
                    out[n] = hashlib.sha256(f.read()).hexdigest()
            return out
        before = snap()
        check("--dir", d, cwd=d)
        self.assertEqual(before, snap())

    def test_the_source_has_no_subprocess_socket_or_network_import(self):
        src = read(os.path.join(TOOLS, "plancheck.py"))
        for word in ("subprocess", "socket", "urllib", "http.client", "os.system", "shutil", "eval(", "exec("):
            self.assertNotIn(word, src, word)


if __name__ == "__main__":
    unittest.main()
