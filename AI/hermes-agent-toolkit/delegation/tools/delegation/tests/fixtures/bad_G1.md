# Gate: package rework of the greeter tool

Round: 1

## Acceptance

```
python3 -m unittest discover -s tests
```
Expected: the last line is `OK`.

## Decision

Re-run the acceptance commands above and read the reports of every earlier card.
- ship: every command prints its expected output and the diff matches the request.
- fix: a command differs; write a fix card and a new gate (at most two rounds).
