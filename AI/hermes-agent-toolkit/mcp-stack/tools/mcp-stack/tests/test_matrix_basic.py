"""mcpmatrix.py: the matrix and findings for the invented stub (exact text fixed in a fixture)."""

import os
import unittest

from .helpers import FAKE_HERMES, FIXTURES, MATRIX, read_text, run

ARGS = ("--hermes", FAKE_HERMES, "--profiles", "alpha,beta,gamma")


class MatrixOfTheStub(unittest.TestCase):
    def test_exact_expected_output_and_exit_0(self):
        rc, out, err = run(MATRIX, *ARGS)
        self.assertEqual(rc, 0, err)
        self.assertEqual(out, read_text(os.path.join(FIXTURES, "expected-matrix.txt")))

    def test_profiles_come_from_profile_list_when_not_given(self):
        rc, out, err = run(MATRIX, "--hermes", FAKE_HERMES)
        self.assertEqual(rc, 0, err)
        self.assertEqual(out, read_text(os.path.join(FIXTURES, "expected-matrix.txt")))

    def test_stderr_is_empty_on_a_clean_run(self):
        rc, out, err = run(MATRIX, *ARGS)
        self.assertEqual(err, "")


if __name__ == "__main__":
    unittest.main()
