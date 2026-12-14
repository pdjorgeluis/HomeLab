# VERDICT Long word split, first look

Verdict: FIX
Build: 2026-03-09-long-word-BUILD.md
Verifier: verifier-a

## Criteria

- C1: a long word is split at the width | claim: wrap("abcdefghij", 4) gives three pieces | evidence: `python3 -c "import wrapkit; print(wrapkit.wrap('abcdefghij', 4))"` -> "['abcd', 'efgh', 'ij']"
- C2: a word of exactly the width stays whole | claim: not claimed | evidence: `python3 -c "import wrapkit; print(wrapkit.wrap('abcd efgh', 4))"` -> "['abcd', '', 'efgh']"

## Findings

- [blocker] two words of exactly the width produce an empty line between them (criterion C2).
- [note] the new test only uses a single word.
