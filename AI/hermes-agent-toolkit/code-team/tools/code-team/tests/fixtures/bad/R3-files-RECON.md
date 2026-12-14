# RECON Where does the greeter build its message

Question: Which function builds the greeting text in the invented greeter package?
Files changed: src/greeter/core.py

## Findings

- The greeting text is built in `greet()` [src/greeter/core.py:12]
- The command-line entry point only calls `greet()` [src/greeter/cli.py:8]
- The test file covers the empty-name case [grep -n empty tests/test_core.py -> "21:def test_empty_name():"]

## Commands run

- `grep -rn "def greet" src` -> "src/greeter/core.py:12:def greet(name):"

## Unknowns

- Whether other packages import `greet()`: the search covered this repository only.
