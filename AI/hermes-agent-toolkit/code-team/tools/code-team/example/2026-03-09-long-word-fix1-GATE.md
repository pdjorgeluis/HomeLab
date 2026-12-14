# GATE Long word split, after fix 1

Decision: FIX
Verdict: 2026-03-09-long-word-fix1-VERDICT.md
Fix round: 1

## Re-run

- `python3 -c "import wrapkit; print(wrapkit.wrap('ab    cd', 4))"` -> "['ab', '', 'cd']"

## Why

The blocker is real and the cap allows one more round. Fix rounds used so far: 1.
