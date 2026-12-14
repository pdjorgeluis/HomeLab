---
name: it-team-fit
description: "Use when judging whether this IT team method suits a lab."
version: 1.0.0
---

# Fit assessment

This skill helps you say whether the it-team method (roles, risk tiers, approval gates, plan and apply records) is worth adopting for a lab: adopt fully, take the minimal first step, or do not adopt. It is read-only. It reads Hermes and asks the human about the lab. It calls no product API, prints no secret or header, installs nothing and creates nothing. It is a heuristic. No measurement shows that the method helps.

## When to use

- Before anything from this project is installed or copied.
- When the human asks "should I use this?"
- After a few weeks on a step of the ladder, to ask again.

## Rules for this skill

- Run only the commands listed below. Each only reads.
- Do not run commands that create, change, assign, link, comment on, block, complete, archive or delete anything. Do not install or enable anything.
- Do not run `hermes config show`, or `hermes config get` with `--raw`. Do not print environment files or credentials.
- Do not contact any lab system or product.
- Keep command output in your report to what a verdict needs. The output can hold names and card titles from the human's setup.

## Read-only commands

| Command | What it shows | Helps answer |
|---------|---------------|--------------|
| `hermes --version` | The Hermes version | currency |
| `hermes profile list` | The profiles that exist | 2 |
| `hermes kanban boards list` | The boards and their card counts | 3 |
| `hermes kanban assignees` | Profiles known to the board and their card counts | 2, 3 |
| `hermes kanban stats` | Cards per status and per assignee on the current board | 3, 7 |
| `hermes kanban list --status done` | Recent finished cards | 7 |
| `hermes gateway status` | Whether a gateway is running (it hosts the dispatcher) | 3 |
| `hermes skills list` | Installed skills, to predict a name collision with the `it-` names | (install risk) |
| `hermes -p <profile> tools list` | The tools enabled for one profile | 2 |
| `hermes config get approvals.mode` | One setting: how Hermes treats dangerous commands today (context; not a criterion) | context |
| `python3 --version`, `git --version` | Whether the tools run and the runbooks repository can be a git repository | (prerequisite) |

## Steps

1. **Ask the human the lab questions** (the ones marked Ask below). Quote the answer in your report.
2. **Run the read-only commands you need** and note what each shows.
3. **Answer the eight criteria.** Each gets a verdict of yes, no or unknown, with its evidence. Unknown counts as no, and you say so.
4. **Count the yes answers and apply the rule.**
5. **Report** in the form at the end.

## The eight criteria

| # | Criterion | Observe or ask |
|---|-----------|----------------|
| 1 | The lab has at least two systems that can hurt you if changed wrongly (for example a firewall and the host it runs on, or storage holding data you cannot recreate) | Ask |
| 2 | There is more than one agent profile, or there will be | `hermes profile list` |
| 3 | A shared board exists that those profiles can use, and a gateway runs to start cards | `hermes kanban boards list`, `hermes gateway status` |
| 4 | A human will read plans and approve the risky ones within a day or two | Ask |
| 5 | Slower changes by design are acceptable: a plan before every non-trivial change | Ask |
| 6 | Read-only credentials can be had for the systems an agent would observe, or the human accepts that some products cannot issue them | Ask |
| 7 | A wrong change would cost something real: data, hours, or a lockout; and changes are not only quick one-line edits | Ask; `hermes kanban list --status done` |
| 8 | Someone will keep the tier table and the product skills current | Ask |

## The rule

| Yes answers | Outcome |
|-------------|---------|
| 0 to 3 | **Do not adopt.** The overhead will cost more than it returns. Copying one template on its own is still free. |
| 4 to 6 | **Take the minimal first step**: the tier table and the PLAN template with one agent. |
| 7 or 8 | **Adopt fully, one step at a time**, with the ladder. |

Overrides: if criterion 1 or criterion 4 is no, the outcome is **do not adopt**, whatever the count (nothing to protect, or no human to approve). If criterion 2 or criterion 3 is no, the outcome is at most the minimal first step.

The thresholds are defaults. If the human weighs the criteria differently, use theirs and say that you did.

## Pitfalls

- A skill cannot enforce anything, this one included. It reads and reports.
- Counting `hermes kanban list` output can expose card titles; summarise, do not paste.
- "Unknown" is a valid verdict. Do not guess to reach a clean count.
- A config value may be missing; say "not set" instead of assuming a default.
- Do not recommend a step the human did not need: the best outcome may be "do not adopt".

## What this skill does not do

- It does not install, create or change anything, and it does not call any product API.
- It does not measure benefit. It does not prove the method works.
- It does not decide for the human.

## Report format

1. **Outcome:** `do not adopt`, `minimal first step` or `adopt fully`, with the rule that produced it (including any override).
2. **A verdict per criterion**, one line each: number, yes / no / unknown, evidence (the command, or "asked").
3. **Count** of yes answers.
4. **Reasons:** two or three sentences naming the criteria that decided it.
5. **Unknowns:** what you could not observe, and the one question that would settle each.
6. **If the outcome is not "do not adopt":** the first step, what it changes, how to undo it, what could break.
7. **One honest sentence:** this is a heuristic; nothing here measures a benefit.
