# GATE Long word split, first look

Decision: FIX
Verdict: 2026-03-09-long-word-VERDICT.md
Fix round: 0

## Re-run

- `python3 -c "import wrapkit; print(wrapkit.wrap('abcd efgh', 4))"` -> "['abcd', '', 'efgh']"

## Why

The re-run shows the blocker. FIX with a new builder card, a new verifier card and a new gate. Fix rounds used so far: 0.
