# GATE Long word split, after fix 2

Decision: SHIP
Verdict: 2026-03-09-long-word-fix2-VERDICT.md
Fix round: 2

## Re-run

- `python3 -m unittest discover -s tests` -> "Ran 12 tests in 0.008s"
- `python3 -c "import wrapkit; print(wrapkit.wrap('abcdefghij', 4))"` -> "['abcd', 'efgh', 'ij']"

## Why

Two fix rounds are used and the verdict is SHIP: the decision is SHIP, not another FIX.
