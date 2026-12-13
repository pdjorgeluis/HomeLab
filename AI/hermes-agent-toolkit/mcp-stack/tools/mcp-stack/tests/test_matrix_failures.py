"""mcpmatrix.py: loud failures, version warning, no secrets, no spawning unless asked."""

import os
import unittest

from .helpers import FAKE_HERMES, MATRIX, fake_dir, make_env, mkd, read_text, run

ARGS = ("--hermes", FAKE_HERMES, "--profiles", "alpha,beta,gamma")
GOOD_ROW = "  docs-server      npx -y @invented/docs-mcp      all          \u2713 enabled\n"


class UnparsedLines(unittest.TestCase):
    def test_a_line_that_cannot_be_parsed_gives_unparsed_and_exit_1(self):
        d = fake_dir(beta__list__txt="\n  MCP Servers:\n\n" + GOOD_ROW + "  this line is not a table row\n")
        rc, out, err = run(MATRIX, *ARGS, env=make_env(FAKE_HERMES_DIR=d))
        self.assertEqual(rc, 1)
        self.assertIn("UNPARSED beta line 5", out)
        self.assertEqual(out.splitlines()[-1], "RESULT: UNPARSED 1 line(s)")

    def test_the_unparsed_line_text_is_never_echoed(self):
        d = fake_dir(beta__list__txt=GOOD_ROW + "  odd-line-text-xyz\n")
        rc, out, err = run(MATRIX, *ARGS, env=make_env(FAKE_HERMES_DIR=d))
        self.assertNotIn("odd-line-text-xyz", out + err)

    def test_every_bad_line_is_counted(self):
        d = fake_dir(alpha__list__txt="junk one\n" + GOOD_ROW + "junk two\n")
        rc, out, err = run(MATRIX, *ARGS, env=make_env(FAKE_HERMES_DIR=d))
        self.assertEqual(rc, 1)
        self.assertIn("UNPARSED alpha line 1", out)
        self.assertIn("UNPARSED alpha line 3", out)
        self.assertEqual(out.splitlines()[-1], "RESULT: UNPARSED 2 line(s)")

    def test_ansi_colour_codes_do_not_break_parsing(self):
        coloured = GOOD_ROW.replace("\u2713 enabled", "\x1b[32m\u2713 enabled\x1b[0m")
        d = fake_dir(alpha__list__txt=coloured)
        rc, out, err = run(MATRIX, "--hermes", FAKE_HERMES, "--profiles", "alpha", env=make_env(FAKE_HERMES_DIR=d))
        self.assertEqual(rc, 0, out)

    def test_an_empty_profile_is_not_an_error(self):
        empty = ("\n  No MCP servers configured.\n\n  Add one with:\n"
                 "    hermes mcp add <name> --url <endpoint>\n"
                 "    hermes mcp add <name> --command <cmd> --args <args...>\n\n")
        d = fake_dir(alpha__list__txt=empty)
        rc, out, err = run(MATRIX, *ARGS, env=make_env(FAKE_HERMES_DIR=d))
        self.assertEqual(rc, 0, out)
        self.assertIn("alpha    -", out)

    def test_an_unparseable_profile_list_is_unparsed_too(self):
        d = fake_dir(profiles__txt="not a table\n")
        rc, out, err = run(MATRIX, "--hermes", FAKE_HERMES, env=make_env(FAKE_HERMES_DIR=d))
        self.assertEqual(rc, 1)
        self.assertIn("UNPARSED profile-list line 1", out)

    def test_default_label_in_profile_list_is_the_profile_default(self):
        table = read_text(os.path.join(os.path.dirname(FAKE_HERMES), "fake-hermes.d", "profiles.txt"))
        table = table.replace("  alpha           ", "  alpha (default) ")
        d = fake_dir(profiles__txt=table, default__list__txt=GOOD_ROW)
        rc, out, err = run(MATRIX, "--hermes", FAKE_HERMES, env=make_env(FAKE_HERMES_DIR=d))
        self.assertEqual(rc, 0, out)
        self.assertIn("default  on", out)


class HermesProblems(unittest.TestCase):
    def test_hermes_missing_exits_2(self):
        rc, out, err = run(MATRIX, "--hermes", os.path.join(mkd(), "no-such-hermes"), "--profiles", "alpha")
        self.assertEqual(rc, 2)
        self.assertIn("hermes not found", err)

    def test_hermes_not_on_path_exits_2(self):
        rc, out, err = run(MATRIX, "--profiles", "alpha", env=make_env(PATH=mkd()))
        self.assertEqual(rc, 2)
        self.assertIn("hermes not found", err)

    def test_unknown_option_exits_2(self):
        rc, out, err = run(MATRIX, "--no-such-option")
        self.assertEqual(rc, 2)

    def test_bad_profile_name_exits_2(self):
        rc, out, err = run(MATRIX, "--hermes", FAKE_HERMES, "--profiles", "alpha,-x")
        self.assertEqual(rc, 2)

    def test_hermes_failing_for_a_profile_is_an_error_not_a_silent_skip(self):
        rc, out, err = run(MATRIX, "--hermes", FAKE_HERMES, "--profiles", "alpha,nosuch")
        self.assertEqual(rc, 1)
        self.assertIn("ERROR profile nosuch", out)
        self.assertTrue(out.splitlines()[-1].startswith("RESULT: ERROR"))


class VersionPin(unittest.TestCase):
    def test_a_different_version_warns_and_still_succeeds(self):
        d = fake_dir(version__txt="Hermes Agent v9.9.9 (2099.1.1)\n")
        rc, out, err = run(MATRIX, *ARGS, env=make_env(FAKE_HERMES_DIR=d))
        self.assertEqual(rc, 0, out)
        self.assertIn("hermes version: 9.9.9 (tested: 0.22.6)", out)
        self.assertIn("WARNING: parser written against Hermes 0.22.6, this is 9.9.9", out)

    def test_the_tested_version_prints_no_warning(self):
        rc, out, err = run(MATRIX, *ARGS)
        self.assertNotIn("WARNING", out + err)

    def test_an_unreadable_version_warns_not_fails(self):
        d = fake_dir(version__txt="something else\n")
        rc, out, err = run(MATRIX, *ARGS, env=make_env(FAKE_HERMES_DIR=d))
        self.assertEqual(rc, 0, out)
        self.assertIn("hermes version: unknown", out)


class CountTools(unittest.TestCase):
    def _log_run(self, *extra):
        log = os.path.join(mkd(), "calls.txt")
        d = fake_dir(alpha__test__docs_server__txt="  Transport: stdio\n  \u2713 Connected (10ms)\n  \u2713 Tools discovered: 7\n")
        env = make_env(FAKE_HERMES_LOG=log, FAKE_HERMES_DIR=d)
        rc, out, err = run(MATRIX, *ARGS, *extra, env=env)
        calls = read_text(log).splitlines() if os.path.exists(log) else []
        return rc, out, calls

    def test_not_run_by_default(self):
        rc, out, calls = self._log_run()
        self.assertEqual(rc, 0)
        self.assertEqual([c for c in calls if " mcp test " in c], [])
        self.assertNotIn("TOOLS ", out)

    def test_runs_once_per_distinct_server_when_asked(self):
        rc, out, calls = self._log_run("--count-tools")
        tests = [c for c in calls if " mcp test " in c]
        self.assertEqual(len(tests), 5)
        self.assertEqual(len(set(t.split()[-1] for t in tests)), 5)
        self.assertIn("TOOLS docs-server: 7", out)
        self.assertIn("TOOLS code-index: not counted", out)


class NoSecretsPrinted(unittest.TestCase):
    PLANTED = "planted-secret-value-7f3a"

    def test_no_environment_value_and_no_transport_text_in_any_output(self):
        env = make_env(MCP_STACK_FAKE_TOKEN=self.PLANTED, AUTHORIZATION="Bearer " + self.PLANTED)
        seen = ""
        for extra in ((), ("--count-tools",)):
            rc, out, err = run(MATRIX, *ARGS, *extra, env=env)
            seen += out + err
        rc, out, err = run(MATRIX, "--hermes", FAKE_HERMES, env=env)
        seen += out + err
        self.assertNotIn(self.PLANTED, seen)
        self.assertNotIn("Authorization", seen)
        self.assertNotIn("PLANTED1", seen)      # the stub's URL carries a fake key: transport is never printed
        self.assertNotIn("a.invalid", seen)


if __name__ == "__main__":
    unittest.main()
