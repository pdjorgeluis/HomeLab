# Add a --shout flag to the greeter tool

Execution: solo
Round: 1

<!--
A worked example. Everything in it is invented: the greeter tool, its files and
its output. Copy the shape, not the content. Comments like this one are ignored
by the checker.
-->

## Request

The human wrote: "Can greeter print its greeting in capital letters when I pass --shout?"

## Goal

`greeter --shout NAME` prints the greeting in capital letters and exits 0. Without the flag, the output is exactly what it was before.

## Context

- The tool is one file, `greeter/greeter.py`. Its tests are in `greeter/tests/test_greeter.py` (unittest, standard library only).
- Arguments are read in one place, the function `parse_args` in `greeter.py`. Nothing else reads them.
- Decisions already made: the flag is spelled `--shout` (long form only, no short form), and it changes only the case of the greeting, never its wording.
- Do not touch anything outside `greeter/`.
- Why this card is `solo`: one slice, in one file, fully specified, small enough for one session, and re-running the three commands below is enough independent check. This is the coordinator's judgement and it is final for the worker. If it does not fit once you have read the code, stop, write a short mismatch note on the card, and block it. Do not switch to a team on your own.
- The worker sees only this card. It does not see the chat the request came from, and it does not see sibling cards.

## Acceptance

```
python3 greeter/greeter.py Ada
```
Expected: prints `Hello, Ada!` and exits 0.

```
python3 greeter/greeter.py --shout Ada
```
Expected: prints `HELLO, ADA!` and exits 0.

```
python3 -m unittest discover -s greeter/tests
```
Expected: the last line is `OK`, and the run includes at least one new test for `--shout`.

## Workspace

A scratch copy of the `greeter/` folder. Work only there.

## Output contract

A short report with: the list of changed files; each of the three commands above with its real output, copied from your terminal; and one line saying what you did not test. State nothing you did not run.
