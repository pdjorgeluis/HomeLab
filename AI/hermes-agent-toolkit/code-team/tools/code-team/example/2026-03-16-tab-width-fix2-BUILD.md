# BUILD Count a tab as four columns, fix round 2

Slice: S1 fix 2, treat a tab as four columns in `wrap()`
Builder: builder-a
Branch: slice/tab-width
Worktree: /tmp/example-worktrees/tab-width
Base commit: d5e6f7a

## Tests

- Red: `python3 -m unittest tests.test_wrap.Tabs` -> "FAIL: test_tab_width (AssertionError: 3 != 4)"
- Green: `python3 -m unittest tests.test_wrap.Tabs` -> "OK"
- Full suite: `python3 -m unittest discover -s tests` -> "Ran 14 tests in 0.009s"

Weakened tests: none

## Commits

- 4d5e6f7 test: a tab counts as four columns
- 0a1b2c3 fix: expand tabs before measuring

Pushed: no

## Not done

- The request does not say whether a tab inside a word should be expanded; nothing was done about it.
