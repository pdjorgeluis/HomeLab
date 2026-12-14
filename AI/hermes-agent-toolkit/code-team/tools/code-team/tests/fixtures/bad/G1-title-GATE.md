# DECISION Empty-name greeting

Decision: SHIP
Verdict: T1-minimal-VERDICT.md
Fix round: 0

## Re-run

- `python3 -m unittest discover -s tests` -> "Ran 6 tests in 0.004s"
- `git log --oneline -2` -> "4c5d6e7 fix: greet() falls back to 'friend'"
