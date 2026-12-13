# Add a version flag to the greeter tool

Execution: solo
Round: 1
Execution: team

## Request

Add a `--version` flag to the toy `greeter` tool.

## Goal

`greeter --version` prints the version and exits 0.

## Context

The tool is one file, `greeter.py`. Nothing else reads its arguments.

## Acceptance

```
python3 greeter.py --version
```
Expected: prints `greeter 1.0` and exits 0.

## Workspace

A scratch copy of the `greeter` folder.

## Output contract

A short report: the command run and its real output.
