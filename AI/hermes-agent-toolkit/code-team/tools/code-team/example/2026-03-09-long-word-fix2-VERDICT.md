# VERDICT Long word split, after fix 2

Verdict: SHIP
Build: 2026-03-09-long-word-fix2-BUILD.md
Verifier: verifier-b

## Criteria

- C1: runs of spaces collapse | claim: wrap("ab    cd", 4) gives two lines | evidence: `python3 -c "import wrapkit; print(wrapkit.wrap('ab    cd', 4))"` -> "['ab', 'cd']"
- C2: the long word and the exact-width cases still hold | claim: all earlier tests pass | evidence: `python3 -m unittest discover -s tests` -> "Ran 12 tests in 0.008s"

## Findings

- [note] tabs are not examined by any test; the handoff says so.
