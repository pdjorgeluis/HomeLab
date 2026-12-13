"""ingest.py: pinned body hash, idempotent re-run, refusal instead of overwrite, root rules."""

import hashlib
import os
import unittest

from tools.library.tests.helpers import TOOLS, files_under, make_env, mkd, read_bytes, read_text, run

INGEST = os.path.join(TOOLS, "ingest.py")
BODY = b"Garden notes: compost needs air.\n"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def source_file(data, name="Compost Notes.md"):
    d = mkd("lb-src-")
    p = os.path.join(d, name)
    with open(p, "wb") as f:
        f.write(data)
    return p


class IngestTests(unittest.TestCase):
    def setUp(self):
        self.root = mkd("lb-root-")
        self.args = ["--kind", "articles", "--source", "https://example.org/a", "--date", "2026-01-02"]

    def ingest(self, path, *extra, root=True, env=None):
        a = [path, *self.args, *extra]
        if root:
            a += ["--root", self.root]
        return run(INGEST, *a, env=env)

    def target(self):
        return os.path.join(self.root, "raw", "articles", "2026-01-02-compost-notes.md")

    def test_no_root_exits_2_naming_both_ways(self):
        rc, out, err = self.ingest(source_file(BODY), root=False)
        self.assertEqual(rc, 2)
        self.assertIn("--root", err)
        self.assertIn("LIBRARY_ROOT", err)

    def test_root_from_environment(self):
        env = make_env(LIBRARY_ROOT=self.root)
        rc, out, err = self.ingest(source_file(BODY), root=False, env=env)
        self.assertEqual(rc, 0, (out, err))
        self.assertTrue(os.path.isfile(self.target()))

    def test_first_ingest_stamps_body_only_sha256(self):
        rc, out, err = self.ingest(source_file(b"---\nsource: x\n---\n\n\n" + BODY))
        self.assertEqual(rc, 0, (out, err))
        data = read_bytes(self.target())
        self.assertIn(b"sha256: " + sha(BODY).encode(), data)
        self.assertTrue(data.endswith(BODY))
        self.assertTrue(data.startswith(b"---\nsource: https://example.org/a\n"))
        self.assertNotIn(b"deliverable", data)
        self.assertNotIn(b"supersedes", data)

    def test_file_without_frontmatter_hashes_whole(self):
        rc, _, err = self.ingest(source_file(BODY))
        self.assertEqual(rc, 0, err)
        self.assertIn(sha(BODY), read_text(self.target()))

    def test_same_file_again_is_unchanged_exit_0(self):
        src = source_file(BODY)
        self.ingest(src)
        before = read_bytes(self.target())
        rc, out, _ = self.ingest(src)
        self.assertEqual(rc, 0)
        self.assertIn("unchanged", out)
        self.assertEqual(read_bytes(self.target()), before)

    def test_different_body_same_slug_and_date_is_refused_and_file_untouched(self):
        self.ingest(source_file(BODY))
        before = sha(read_bytes(self.target()))
        rc, out, err = self.ingest(source_file(BODY + b"changed\n"))
        self.assertEqual(rc, 2)
        self.assertIn("refused", err)
        self.assertEqual(sha(read_bytes(self.target())), before)

    def test_dry_run_writes_nothing(self):
        rc, out, _ = self.ingest(source_file(BODY), "--dry-run")
        self.assertEqual(rc, 0)
        self.assertIn("dry-run", out)
        self.assertEqual(files_under(self.root), [])

    def test_deliverable_and_supersedes_only_when_passed(self):
        rc, _, err = self.ingest(source_file(BODY), "--deliverable", "files/x.pdf",
                                 "--supersedes", "raw/articles/2025-01-01-old.md")
        self.assertEqual(rc, 0, err)
        text = read_text(self.target())
        self.assertIn("deliverable: files/x.pdf", text)
        self.assertIn("supersedes: raw/articles/2025-01-01-old.md", text)

    def test_unknown_kind_is_refused(self):
        rc, _, err = run(INGEST, source_file(BODY), "--kind", "memes", "--source", "s", "--root", self.root)
        self.assertEqual(rc, 2)
        self.assertIn("kind", err)

    def test_bad_date_is_refused(self):
        rc, _, err = run(INGEST, source_file(BODY), "--kind", "articles", "--source", "s",
                         "--date", "2026-02-31", "--root", self.root)
        self.assertEqual(rc, 2)

    def test_missing_root_directory_is_refused(self):
        rc, _, err = run(INGEST, source_file(BODY), "--kind", "articles", "--source", "s",
                         "--root", os.path.join(self.root, "nope"))
        self.assertEqual(rc, 2)

    def test_writes_only_under_raw(self):
        self.ingest(source_file(BODY))
        self.assertEqual([f.split(os.sep)[0] for f in files_under(self.root)], ["raw"])

    def test_self_test_passes(self):
        rc, out, err = run(INGEST, "--self-test")
        self.assertEqual(rc, 0, (out, err))
        self.assertIn("SELF-TEST: 4/4 PASS", out)


if __name__ == "__main__":
    unittest.main()
