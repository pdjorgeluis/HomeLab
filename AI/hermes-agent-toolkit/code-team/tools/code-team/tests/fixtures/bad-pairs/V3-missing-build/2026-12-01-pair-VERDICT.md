# VERDICT Empty-name greeting

Verdict: SHIP
Build: 2026-12-01-other-BUILD.md
Verifier: verifier-a

## Criteria

- C1: an empty name returns the default greeting | claim: the new test passes | evidence: `python3 -m unittest tests.test_core.EmptyName` -> "OK"
- C2: the existing tests still pass | claim: six tests pass | evidence: `python3 -m unittest discover -s tests` -> "Ran 6 tests in 0.004s"

## Findings

- [note] the help text is stale, as the handoff says (out of scope).
