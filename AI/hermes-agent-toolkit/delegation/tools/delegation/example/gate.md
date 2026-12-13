# Gate: package rework of the greeter tool

Round: 1

<!--
A worked example of the last card of a lane. The lead (or whoever the lane names
as gate) runs it. Invented content. A gate card has no Execution line: it is
always run by the lead itself, never by a team member.
-->

## Acceptance

The four commands below are copied word for word from the card they check. Do not edit them here; if a command is wrong, that is a finding.

```
python3 -m unittest discover -s greeter/tests
```
Expected: the last line is `OK`.

```
python3 -m greeter --version
```
Expected: prints `greeter 1.0` and exits 0.

```
python3 -c "import greeter; print(greeter.greet('Ada'))"
```
Expected: prints `Hello, Ada!`.

```
git diff --stat main -- greeter/scripts
```
Expected: prints nothing (the scripts folder is unchanged).

## Decision

First re-run every command above yourself, in the builder's worktree, and read the reports of the scout, builder and verifier cards and the state of the branch (`git log` and `git diff`). Do not accept a report as fact. Then choose exactly one:

- ship: every command prints its expected output, the diff matches the request, the verifier's findings are all closed, and the scripts folder is unchanged. Write the report for whoever dispatched the work.
- fix: at least one command differs or a verifier finding is open, and fewer than two fix rounds have been used. Write a fix card (Round 2, or Round 3 at most) that names the failing command and its real output, then a new gate after it.
- escalate: two fix rounds are used and a command still differs, or the request cannot be met as written, or the change would be destructive. Stop, say who decides next (the coordinator for dispatched work, the human for direct work) and attach the real output.
