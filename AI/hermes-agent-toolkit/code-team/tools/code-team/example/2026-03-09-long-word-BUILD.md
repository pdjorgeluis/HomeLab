# BUILD Break a word longer than the width

Slice: S1, split words longer than `width` in `wrap()`
Builder: builder-a
Branch: slice/long-word
Worktree: /tmp/example-worktrees/long-word
Base commit: c3d4e5f

## Tests

- Red: `python3 -m unittest tests.test_wrap.LongWord` -> "FAIL: test_long_word (AssertionError: ['abcdefghij'] != ['abcd', 'efgh', 'ij'])"
- Green: `python3 -m unittest tests.test_wrap.LongWord` -> "OK"
- Full suite: `python3 -m unittest discover -s tests` -> "Ran 10 tests in 0.007s"

Weakened tests: none

## Commits

- 1a2b3c4 test: a word longer than the width is split
- 7d8e9f0 fix: split long words at the width

Pushed: no

## Not done

- Words of exactly the width are untouched; not examined.
