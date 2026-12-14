# VERDICT Tab width, after fix 2

Verdict: ESCALATE
Build: 2026-03-16-tab-width-fix2-BUILD.md
Verifier: verifier-b

## Criteria

- C1: a tab counts as four columns | claim: the new test passes | evidence: `python3 -m unittest tests.test_wrap.Tabs` -> "OK"
- C2: tabs inside a word behave as the requester wants | claim: not claimed | evidence: none

## Findings

- [note] the two readings of a tab inside a word give different output and the request does not choose.
- [note] a decision from the human is needed before another fix round could help.
