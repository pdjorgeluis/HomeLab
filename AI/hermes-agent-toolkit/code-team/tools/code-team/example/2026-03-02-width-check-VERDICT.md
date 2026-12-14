# VERDICT wrap() width guard

Verdict: SHIP
Build: 2026-03-02-width-check-BUILD.md
Verifier: verifier-a

## Criteria

- C1: a width of 0 raises ValueError | claim: the new test covers width 0 | evidence: `python3 -c "import wrapkit; wrapkit.wrap('a', 0)"` -> "ValueError: width must be at least 1"
- C2: the suite is green | claim: nine tests pass | evidence: `python3 -m unittest discover -s tests` -> "Ran 9 tests in 0.006s"

## Findings

- [note] a negative width is covered by the same guard and the same test.
