import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.dirname(HERE)
CHECK = os.path.join(TOOL, "chgcheck.py")
FX = os.path.join(HERE, "fixtures")


class CliBase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = self._tmp.name
        self.home = os.path.join(self.dir, "home")
        os.makedirs(self.home)
        self.env = {"PATH": os.environ.get("PATH", ""), "HOME": self.home,
                    "XDG_DATA_HOME": os.path.join(self.dir, "xdg-data"),
                    "XDG_CONFIG_HOME": os.path.join(self.dir, "xdg-config")}

    def run_check(self, *args):
        p = subprocess.run([sys.executable, "-I", "-B", CHECK, *args], capture_output=True,
                           env=self.env, cwd=self.dir, timeout=60)
        return p.returncode, p.stdout.decode(), p.stderr.decode()

    def write(self, name, data):
        path = os.path.join(self.dir, name)
        with open(path, "wb") as f:
            f.write(data if isinstance(data, bytes) else data.encode("utf-8"))
        return path


class ExitCodeTests(CliBase):
    def test_exit_0_and_pass_line_and_result_ok(self):
        good = os.path.join(FX, "good", "entry.md")
        rc, out, _ = self.run_check("--kind", "entry", good)
        self.assertEqual(rc, 0)
        self.assertEqual(out.splitlines(), [f"PASS {good}", "RESULT: OK"])

    def test_exit_1_and_fail_line_format(self):
        bad = os.path.join(FX, "bad", "E1-date.md")
        rc, out, _ = self.run_check("--kind", "entry", bad)
        self.assertEqual(rc, 1)
        lines = out.splitlines()
        self.assertTrue(lines[0].startswith(f"FAIL {bad}:1: E1: "), lines[0])
        self.assertEqual(lines[-1], "RESULT: INVALID")

    def test_missing_path_exits_2(self):
        rc, out, err = self.run_check("--kind", "entry", os.path.join(self.dir, "nope.md"))
        self.assertEqual(rc, 2)
        self.assertEqual(out, "")
        self.assertIn("no such file", err)

    def test_directory_as_path_exits_2(self):
        rc, _, err = self.run_check("--kind", "entry", self.dir)
        self.assertEqual(rc, 2)
        self.assertIn("directory", err)

    def test_empty_file_exits_1_for_every_kind(self):
        empty = self.write("empty.md", b"")
        for kind in ("entry", "runbook", "changelog"):
            rc, out, _ = self.run_check("--kind", kind, empty)
            self.assertEqual(rc, 1, kind)
            self.assertIn("RESULT: INVALID", out)

    def test_whitespace_only_file_exits_1(self):
        rc, _, _ = self.run_check("--kind", "runbook", self.write("ws.md", b"\n \n\t\n"))
        self.assertEqual(rc, 1)

    def test_non_utf8_bytes_exit_2(self):
        bad = self.write("latin.md", b"## 2026-12-12 - caf\xe9\n")
        rc, out, err = self.run_check("--kind", "entry", bad)
        self.assertEqual(rc, 2)
        self.assertEqual(out, "")
        self.assertIn("UTF-8", err)

    def test_no_path_exits_2(self):
        rc, _, _ = self.run_check("--kind", "entry")
        self.assertEqual(rc, 2)

    def test_unknown_kind_exits_2(self):
        rc, _, _ = self.run_check("--kind", "poem", os.path.join(FX, "good", "entry.md"))
        self.assertEqual(rc, 2)

    def test_one_unreadable_path_stops_everything_with_exit_2(self):
        good = os.path.join(FX, "good", "entry.md")
        rc, out, _ = self.run_check("--kind", "entry", good, os.path.join(self.dir, "nope.md"))
        self.assertEqual(rc, 2)
        self.assertEqual(out, "")

    def test_final_line_without_newline_through_the_cli(self):
        with open(os.path.join(FX, "good", "entry.md"), "rb") as f:
            data = f.read().rstrip(b"\n")
        rc, out, _ = self.run_check("--kind", "entry", self.write("nonl.md", data))
        self.assertEqual(rc, 0, out)

    def test_several_files_mixed_gives_exit_1_and_each_verdict(self):
        good = os.path.join(FX, "good", "entry.md")
        bad = os.path.join(FX, "bad", "E3.md")
        rc, out, _ = self.run_check("--kind", "entry", good, bad)
        self.assertEqual(rc, 1)
        self.assertIn(f"PASS {good}", out)
        self.assertIn(f"{bad}:", out)

    def test_output_never_echoes_long_file_text(self):
        secret = "S" * 200
        bad = self.write("long.md", f"## {secret}\n")
        rc, out, _ = self.run_check("--kind", "changelog", bad)
        self.assertEqual(rc, 1)
        self.assertNotIn(secret, out)

    def test_nothing_is_written_in_the_working_directory(self):
        self.run_check("--kind", "entry", os.path.join(FX, "good", "entry.md"))
        self.assertEqual(sorted(os.listdir(self.dir)), ["home"])


class TemplateTests(CliBase):
    def test_X1_unfilled_entry_template_fails(self):
        rc, out, _ = self.run_check("--kind", "entry", os.path.join(TOOL, "templates", "changelog-entry.md"))
        self.assertEqual(rc, 1, out)
        self.assertIn("E1", out)
        self.assertIn("E2", out)

    def test_X1_unfilled_runbook_template_fails(self):
        rc, out, _ = self.run_check("--kind", "runbook", os.path.join(TOOL, "templates", "rollback-runbook.md"))
        self.assertEqual(rc, 1, out)
        self.assertIn("R4", out)
        self.assertIn("R2", out)

    def test_X1_entry_template_also_fails_as_changelog(self):
        rc, _, _ = self.run_check("--kind", "changelog", os.path.join(TOOL, "templates", "changelog-entry.md"))
        self.assertEqual(rc, 1)


if __name__ == "__main__":
    unittest.main()
