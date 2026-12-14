# VERDICT Long word split, after fix 1

Verdict: FIX
Build: 2026-03-09-long-word-fix1-BUILD.md
Verifier: verifier-b

## Criteria

- C1: exact-width words give two lines | claim: wrap("abcd efgh", 4) gives two lines | evidence: `python3 -c "import wrapkit; print(wrapkit.wrap('abcd efgh', 4))"` -> "['abcd', 'efgh']"
- C2: several spaces between words collapse | claim: not claimed | evidence: `python3 -c "import wrapkit; print(wrapkit.wrap('ab    cd', 4))"` -> "['ab', '', 'cd']"

## Findings

- [blocker] several spaces between words still produce an empty line (criterion C2).
