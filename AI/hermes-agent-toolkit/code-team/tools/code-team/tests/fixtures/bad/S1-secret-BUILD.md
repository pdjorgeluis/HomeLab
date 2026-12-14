# BUILD Return a default greeting for an empty name

Slice: S1, the empty-name case in `greet()`
Builder: builder-a
Branch: slice/s1-empty-name
Worktree: /tmp/example-worktrees/s1-empty-name
Base commit: 1a2b3c4

## Tests

- Red: `python3 -m unittest tests.test_core.EmptyName` -> "FAIL: test_empty_name (AssertionError: 'Hello, ' != 'Hello, friend')"
- Green: `python3 -m unittest tests.test_core.EmptyName` -> "OK"
- Full suite: `python3 -m unittest discover -s tests` -> "Ran 6 tests ... OK"

Weakened tests: none

## Commits

- 9f8e7d6 test: an empty name gets the default greeting
- 4c5d6e7 fix: greet() falls back to 'friend'

Pushed: no

api_key = abcd1234efgh5678

## Not done

- The command-line help text still says "name is required"; it is outside this slice.
