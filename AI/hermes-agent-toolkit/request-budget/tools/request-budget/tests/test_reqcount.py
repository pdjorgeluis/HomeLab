import os
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
REQCOUNT = os.path.join(REPO, "tools", "request-budget", "reqcount.py")
FIXTURES = os.path.join(REPO, "tools", "request-budget", "tests", "fixtures")


def run_reqcount(*args, env_extra=None):
    env = {
        "HOME": tempfile.mkdtemp(prefix="rb-home-"),
        "XDG_CONFIG_HOME": tempfile.mkdtemp(prefix="rb-xdgc-"),
        "XDG_DATA_HOME": tempfile.mkdtemp(prefix="rb-xdg-"),
        "TMPDIR": tempfile.mkdtemp(prefix="rb-tmp-"),
        "PATH": "/usr/bin:/bin",
        "LANG": "C.UTF-8",
    }
    if env_extra:
        env.update(env_extra)
    p = subprocess.run(
        [sys.executable, "-I", "-B", REQCOUNT, *args],
        capture_output=True, timeout=60, env=env, cwd=env["HOME"],
    )
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def fixture(name):
    return os.path.join(FIXTURES, name)


class SessionBoundaryTests(unittest.TestCase):
    """P1: a session starts at `API call #1`."""

    def test_p1_no_hash_one_means_no_session(self):
        rc, out, err = run_reqcount(fixture("bad_P1.log"))
        self.assertEqual(rc, 1, (rc, out, err))
        self.assertIn("RESULT: NO CALLS", out)

    def test_p1_session_starts_at_hash_one(self):
        tmp = tempfile.mkdtemp(prefix="rb-p1-")
        good = os.path.join(tmp, "good_P1.log")
        with open(good, "w") as f:
            f.write(
                "API call #1: model=a provider=p in=100 out=50 total=150 "
                "latency=1.0s write=0 id=a1\n"
            )
        self.addCleanup(lambda p=tmp: shutil.rmtree(p, True))
        rc, out, err = run_reqcount(good)
        self.assertEqual(rc, 0, (rc, out, err))
        self.assertIn("SESSION 1:", out)
        self.assertIn("calls=1", out)


class SessionEndTests(unittest.TestCase):
    """P2: a session ends at the next `API call #1` or EOF."""

    def test_p2_hash_one_closes_previous_session(self):
        rc, out, err = run_reqcount(fixture("bad_P2.log"))
        self.assertEqual(rc, 0, (rc, out, err))
        self.assertIn("SESSION 1:", out)
        self.assertIn("SESSION 2:", out)
        self.assertEqual(out.count("SESSION "), 2)
        self.assertIn("calls=2", out.split("SESSION 1:")[1].split("SESSION 2:")[0])


class MalformedLineTests(unittest.TestCase):
    """P3: malformed line: skip and count; summary lists `skipped: N`."""

    def test_p3_malformed_line_skipped_and_counted(self):
        rc, out, err = run_reqcount(fixture("bad_P3.log"))
        self.assertEqual(rc, 0, (rc, out, err))
        self.assertIn("skipped=1", out)
        self.assertIn("calls=2", out)


class MissingCacheTests(unittest.TestCase):
    """P4: missing cache field on a non-first call: R=0, not an error."""

    def test_p4_missing_cache_is_zero_not_error(self):
        rc, out, err = run_reqcount(fixture("bad_P4.log"))
        self.assertEqual(rc, 0, (rc, out, err))
        self.assertIn("calls_without_cache=1", out)
        self.assertIn("cache_read_share=0.1000", out)


class SessionIdTests(unittest.TestCase):
    """P5: session boundary is `API call #` only; an id= change does not split."""

    def test_p5_id_change_does_not_split_session(self):
        rc, out, err = run_reqcount(fixture("bad_P5.log"))
        self.assertEqual(rc, 0, (rc, out, err))
        self.assertEqual(out.count("SESSION "), 1)
        self.assertIn("calls=3", out)


class UsageErrorTests(unittest.TestCase):
    """P6: empty file -> exit 1; missing path -> exit 2; directory -> exit 2."""

    def test_p6_empty_file_exit_1(self):
        empty = os.path.join(tempfile.mkdtemp(prefix="rb-empty-"), "empty.log")
        with open(empty, "w") as f:
            f.write("")
        self.addCleanup(os.remove, empty)
        rc, out, err = run_reqcount(empty)
        self.assertEqual(rc, 1, (rc, out, err))
        self.assertIn("RESULT: NO CALLS", out)

    def test_p6_missing_path_exit_2(self):
        rc, out, err = run_reqcount("/tmp/rb-no-such-file-xyz.log")
        self.assertEqual(rc, 2, (rc, out, err))

    def test_p6_directory_exit_2(self):
        rc, out, err = run_reqcount(tempfile.mkdtemp(prefix="rb-dir-"))
        self.assertEqual(rc, 2, (rc, out, err))


REAL_FORMAT = os.path.join(REPO, "examples", "real-format.log")
REAL_FORMAT_EXPECTED = (
    "SESSION 1: calls=3 input=3400 output=30 total=3430 median_latency=1.5s "
    "cache_read_share=0.7917 write_calls=3 large_input_calls=0 "
    "calls_without_cache=1 skipped=0\n"
    "SESSION 2: calls=2 input=1100 output=45 total=1145 median_latency=2.5s "
    "cache_read_share=0.6667 write_calls=2 large_input_calls=0 "
    "calls_without_cache=1 skipped=0\n"
    "RESULT: OK\n"
)


def line(n, key=None, cache="", inp=100, prefix="2026-01-01 00:00:00,000 INFO"):
    k = f" [{key}]" if key is not None else ""
    return (f"{prefix}{k} agent.loop: API call #{n}: model=m provider=p "
            f"in={inp} out=10 total={inp + 10} latency=1.0s{cache} write=0 id=x\n")


def run_text(text):
    tmp = tempfile.mkdtemp(prefix="rb-q-")
    path = os.path.join(tmp, "q.log")
    with open(path, "w") as f:
        f.write(text)
    return run_reqcount(path)


class RealLineTests(unittest.TestCase):
    """Q1: any line containing `API call #N:` is a call; prefix is ignored."""

    def test_q1_prefix_ignored(self):
        rc, out, err = run_text(line(1) + line(2))
        self.assertEqual(rc, 0, (rc, out, err))
        self.assertIn("calls=2", out)
        self.assertIn("skipped=0", out)

    def test_q1_unrelated_line_ignored_not_skipped(self):
        rc, out, err = run_text(
            line(1) + "2026-01-01 00:00:01,000 INFO gateway.run: hello\n" + line(2))
        self.assertEqual(rc, 0, (rc, out, err))
        self.assertIn("calls=2", out)
        self.assertIn("skipped=0", out)

    def test_q1_malformed_prefixed_line_skipped_and_counted(self):
        rc, out, err = run_text(
            line(1) + "2026-01-01 INFO x: API call #2: model=m provider=p\n")
        self.assertEqual(rc, 0, (rc, out, err))
        self.assertIn("calls=1", out)
        self.assertIn("skipped=1", out)


class SessionKeyTests(unittest.TestCase):
    """Q2: group by first bracketed id; `#1` restarts a segment under one key."""

    def test_q2_interleaved_sessions_are_separated(self):
        rc, out, err = run_text(
            line(1, "a") + line(1, "b") + line(2, "a") + line(2, "b") + line(3, "a"))
        self.assertEqual(rc, 0, (rc, out, err))
        self.assertEqual(out.count("SESSION "), 2)
        s1 = out.split("SESSION 1:")[1].split("SESSION 2:")[0]
        s2 = out.split("SESSION 2:")[1]
        self.assertIn("calls=3", s1)
        self.assertIn("calls=2", s2)

    def test_q2_hash_one_restarts_under_one_key(self):
        rc, out, err = run_text(
            line(1, "a") + line(2, "a") + line(1, "a") + line(2, "a") + line(3, "a"))
        self.assertEqual(rc, 0, (rc, out, err))
        self.assertEqual(out.count("SESSION "), 2)
        self.assertIn("calls=2", out.split("SESSION 1:")[1].split("SESSION 2:")[0])
        self.assertIn("calls=3", out.split("SESSION 2:")[1])

    def test_q2_line_without_id_uses_none_key(self):
        rc, out, err = run_text(line(1) + line(1, "a") + line(2) + line(2, "a"))
        self.assertEqual(rc, 0, (rc, out, err))
        self.assertEqual(out.count("SESSION "), 2)
        self.assertEqual(out.count("calls=2"), 2)

    def test_q2_sessions_numbered_by_first_appearance(self):
        rc, out, err = run_text(
            line(1, "z", inp=111) + line(1, "a", inp=222) + line(2, "a", inp=222))
        self.assertEqual(rc, 0, (rc, out, err))
        self.assertIn("calls=1 input=111", out.split("SESSION 1:")[1].split("SESSION 2:")[0])
        self.assertIn("calls=2 input=444", out.split("SESSION 2:")[1])


class CacheFieldTests(unittest.TestCase):
    """Q3: cache=R/I with optional (pct%) and optional square brackets."""

    def test_q3_unbracketed_cache_with_pct(self):
        rc, out, err = run_text(line(1, "a", cache=" cache=50/100 (50%)"))
        self.assertEqual(rc, 0, (rc, out, err))
        self.assertIn("cache_read_share=0.5000", out)
        self.assertIn("calls_without_cache=0", out)

    def test_q3_bracketed_cache_with_pct(self):
        rc, out, err = run_text(line(1, "a", cache=" [cache=25/100 (25%)]"))
        self.assertEqual(rc, 0, (rc, out, err))
        self.assertIn("cache_read_share=0.2500", out)
        self.assertIn("calls_without_cache=0", out)

    def test_q3_cache_without_pct(self):
        rc, out, err = run_text(line(1, "a", cache=" cache=10/100"))
        self.assertEqual(rc, 0, (rc, out, err))
        self.assertIn("cache_read_share=0.1000", out)

    def test_q3_no_cache_field_counted_without_cache(self):
        rc, out, err = run_text(line(1, "a"))
        self.assertEqual(rc, 0, (rc, out, err))
        self.assertIn("calls_without_cache=1", out)


class RealFormatFixtureTests(unittest.TestCase):
    """Q1-Q4: the real-format fixture prints exactly three fixed lines."""

    def test_q4_real_format_fixture_exact_output(self):
        rc, out, err = run_reqcount(REAL_FORMAT)
        self.assertEqual(rc, 0, (rc, out, err))
        self.assertEqual(out, REAL_FORMAT_EXPECTED)


if __name__ == "__main__":
    unittest.main()
