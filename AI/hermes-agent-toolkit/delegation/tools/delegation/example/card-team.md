# Rework the greeter tool into a package

Execution: team (lane: standard)
Round: 1

<!--
A worked example. Everything in it is invented. This is the card a coordinator
hands to a lead. The lead then creates the cards of the lane (here: scout,
builder, verifier, gate) and keeps the gate for last. Lane names and roles are
free text and are only examples.
-->

## Request

The human wrote: "Split greeter into a command-line part and a library part, so other scripts can import it. Behaviour must not change."

## Goal

The same behaviour as before, now also importable as a library: `import greeter` gives a function `greet(name, shout=False)` that returns the greeting text, and the command-line tool is a thin wrapper around it.

## Context

- Today the tool is a single file, `greeter/greeter.py`, with tests in `greeter/tests/`. It has three entry points that this card's author has not mapped: the command line, a function used by a test helper, and a script in `greeter/scripts/`.
- Why this card is `team (lane: standard)`: the code has several entry points nobody has mapped yet (a scout should map them first), the change is hard to undo once other scripts import the new names, and a second reviewer is worth having. The Execution line is final for the lead. If it does not fit, stop, write a mismatch note and escalate to the coordinator. Do not override it.
- Suggested lane (a default; change it if you have a better one): scout, builder, verifier, gate. The cards form a chain, each depending on the one before; the gate card is created last.
- Fix loop: if the gate decides `fix`, write a fix card (Round 2) and a new gate. After two fix rounds, stop and escalate to the coordinator with what you know.
- Do not publish, tag or push anything. Work on a new branch only.
- The lead and its team see only this card. They do not see the chat the request came from.

## Acceptance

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

## Workspace

A git worktree of the `greeter` repository on a new branch named for this card. Preserve it after completion so the coordinator can re-run the acceptance there.

## Output contract

The lead's report: the gate decision (ship, fix or escalate) and the reason; the branch name and commit hash; the changed files; each acceptance command with its real output; the number of fix rounds used; and anything not tested. The lead re-ran the acceptance itself and says so. Reports of team members are attached by reference, not pasted.
