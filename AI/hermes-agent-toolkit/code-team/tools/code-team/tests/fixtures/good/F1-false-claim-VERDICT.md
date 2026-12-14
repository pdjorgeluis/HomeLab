# VERDICT A well-formed verdict whose evidence is not real

Verdict: SHIP
Build: T1-minimal-BUILD.md
Verifier: verifier-b

## Criteria

- C1: the greeting is localised | claim: localisation was added | evidence: `python3 greet.py --lang xx` -> "Bonjour, friend"

## Findings

- [note] this fixture is shaped correctly and says something untrue; the checker looks at shape, not truth.
