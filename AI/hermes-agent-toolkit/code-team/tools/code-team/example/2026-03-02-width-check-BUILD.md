# BUILD wrap() rejects a width below 1

Slice: S1, raise ValueError when width is below 1 in `wrap()`
Builder: builder-a
Branch: slice/width-check
Worktree: /tmp/example-worktrees/width-check
Base commit: a1b2c3d

## Tests

- Red: `python3 -m unittest tests.test_wrap.WidthCheck` -> "FAIL: test_zero_width (ValueError not raised)"
- Green: `python3 -m unittest tests.test_wrap.WidthCheck` -> "OK"
- Full suite: `python3 -m unittest discover -s tests` -> "Ran 9 tests in 0.006s"

Weakened tests: none

## Commits

- 5e6f7a8 test: wrap() must reject width 0 and negative widths
- b9c0d1e fix: raise ValueError for width below 1

Pushed: no

## Not done

- Nothing; the slice was one guard clause.
