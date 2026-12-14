# BUILD Long word split, fix round 1

Slice: S1 fix 1, no empty line between words of exactly the width
Builder: builder-a
Branch: slice/long-word
Worktree: /tmp/example-worktrees/long-word
Base commit: 7d8e9f0

## Tests

- Red: `python3 -m unittest tests.test_wrap.ExactWidth` -> "FAIL: test_exact_width (AssertionError: ['abcd', '', 'efgh'] != ['abcd', 'efgh'])"
- Green: `python3 -m unittest tests.test_wrap.ExactWidth` -> "OK"
- Full suite: `python3 -m unittest discover -s tests` -> "Ran 11 tests in 0.007s"

Weakened tests: none

## Commits

- 2b3c4d5 test: two words of exactly the width give two lines
- 8e9f0a1 fix: flush the line before a full word

Pushed: no

## Not done

- Words followed by several spaces are not examined.
