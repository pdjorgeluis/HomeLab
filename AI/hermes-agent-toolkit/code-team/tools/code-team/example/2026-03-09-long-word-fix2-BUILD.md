# BUILD Long word split, fix round 2

Slice: S1 fix 2, collapse runs of spaces before wrapping
Builder: builder-a
Branch: slice/long-word
Worktree: /tmp/example-worktrees/long-word
Base commit: 8e9f0a1

## Tests

- Red: `python3 -m unittest tests.test_wrap.Spaces` -> "FAIL: test_spaces (AssertionError: ['ab', '', 'cd'] != ['ab', 'cd'])"
- Green: `python3 -m unittest tests.test_wrap.Spaces` -> "OK"
- Full suite: `python3 -m unittest discover -s tests` -> "Ran 12 tests in 0.008s"

Weakened tests: none

## Commits

- 3c4d5e6 test: runs of spaces collapse
- 9f0a1b2 fix: split on any run of whitespace

Pushed: no

## Not done

- Tabs inside a word are not examined.
