# it-team

A proposal for running a small IT operations team of agent profiles over a self-hosted lab, with a human who approves. It ships the method, a shape-only checker for plan and apply records, templates, neutral role charters, a worked example in an invented lab, a read-only fit assessment and skills for a handful of infrastructure products. Built with the Python standard library only.

**Abstract.** Every change to a lab gets a tier (T0 observe, T1 easy to undo, T2 risky, T3 irreversible), a restore point taken first, a written plan, and, when it is risky, a human's approval before it is applied; afterwards an apply record says what really happened. Agents with different roles (a lead, operators, a reviewer) do the reading and the drafting; the human approves and runs the irreversible steps. This project explains the method, ships templates and a checker that confirms plan and apply files have the right shape, and includes a way for your own agents to judge whether any of it suits you. It is a proposal and never a requirement: **no benefit has been measured**, and the page says plainly when you should not adopt it.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested. See [docs/TARGETS.md](docs/TARGETS.md) for exactly what that means.

If you are an agent or a person deciding whether to use this, read [docs/ADOPTION.md](docs/ADOPTION.md) first. It contains the section "Should you adopt this? Maybe not", a decision table with read-only commands, a minimal first step and a ladder.

## What it does

| Piece | What it gives you |
|-------|-------------------|
| The method ([docs/METHOD.md](docs/METHOD.md)) | Roles and who may talk to whom, four risk tiers, the gates per tier, the rules (round up, restore point first, a backout you could follow at 2 a.m., one change per system at a time), the management-path pair, two credentials per operator, and a table of what stock Hermes enforces and what is only a convention |
| Operations ([docs/OPERATIONS.md](docs/OPERATIONS.md)) | Provisioning the roles on stock Hermes with commands read from `--help`, the runbooks repository, running the checker, reading a failure, and a worked T1 and T2 flow |
| The fit guide ([docs/ADOPTION.md](docs/ADOPTION.md)) | What the method assumes and costs, when it helps and when it does not, eight yes/no questions, a minimal first step, a ladder with undo steps, how to adopt without touching existing profiles |
| Role charters ([docs/ROLES.md](docs/ROLES.md)) | Six neutral job descriptions (IT lead, network operator, access operator, storage and platform operator, smart-home operator, reviewer) as templates, and how to merge or split them |
| The checker (`plancheck.py`) | Confirms that a plan or apply file has the fields and sections it should and that they agree. It never runs a command, judges one or contacts a system |
| Templates | An unfilled plan and apply record, a card body, a decision request, a tier table, and a README for your own runbooks repository |
| A worked example | An invented lab with a T1 plan and apply, a T2 plan and apply on the management path, and a T3 plan for a human to run; all pass the checker |
| Skills | Thirteen installable skills, listed below |
| Products ([docs/PRODUCTS.md](docs/PRODUCTS.md)) | For each product named as an example: what its skill covers, its least-privilege reality, how to save a restore point, and the vendor documentation behind each statement |
| Grounds ([docs/GROUNDS.md](docs/GROUNDS.md)) | Every outside claim with its page, access date and quote, and every Hermes command with its `--help` lines |

### The skills, by name

Installed by `install.py`, not linked from here. Method skills: `it-tiers-and-gates`, `it-lead-routing`, `it-operator-card`, `it-team-fit`. Product skills: `it-proxmox`, `it-opnsense`, `it-dns-and-proxy`, `it-zero-trust-access`, `it-truenas`, `it-docker-stacks`, `it-home-assistant`, `it-backup-restore`, `it-linux-host`. The `it-` prefix keeps them from colliding with skills of your own. Hermes loads a skill's full text only when the agent needs it ("The agent only loads the full skill content when it actually needs it.", GROUNDS K3).

The commands in the product skills come from vendor documentation. They were not run against your versions, and the setup the method came from runs only some of these products, on a few versions. A skill is text that a model reads; it cannot enforce anything.

### What it does not do

- It does not prove that a plan is safe, that a restore point restores or that a backout works. The checker reads shape only.
- It does not enforce tiers, gates or credentials. A person enforces them by reading cards ([docs/METHOD.md](docs/METHOD.md) section 8 separates what Hermes enforces from what is only a convention).
- It does not talk to any product, and it makes no network connection.
- It does not carry any agent personality: the charters are job descriptions.

## Requirements

- A Unix-like system (developed and run on Linux). Windows is not supported.
- Python 3.10 or newer. It was developed and run on Python 3.14; older versions are untested.
- `git`, for your own runbooks repository.
- To use the roles, stock Hermes with profiles and the kanban board. To read the documents and run the checker, nothing else.
- No packages to install and no network access.

## Quick start

Get the HomeLab repository that this folder belongs to (the project lives in `AI/hermes-agent-toolkit/it-team`), then:

```
cd <path-to-HomeLab>/AI/hermes-agent-toolkit/it-team
bash scripts/check.sh
```

The last line of the check script's output is `ALL CHECKS PASSED`. Try the checker on the worked example, and see it refuse an unfilled template:

```
python3 -I -B tools/it-team/plancheck.py tools/it-team/example/*-PLAN.md tools/it-team/example/*-APPLY.md
python3 -I -B tools/it-team/plancheck.py --as plan tools/it-team/templates/plan.md
```

The first prints an `OK` line per file and `RESULT: VALID`. The second prints `FAIL` lines and `RESULT: INVALID`, because the template is deliberately unfilled.

To install the skills, preview first, then install (see [docs/INSTALL.md](docs/INSTALL.md); try it on a scratch prefix first):

```
python3 -I -B install.py --target hermes --dry-run
python3 -I -B install.py --target hermes
```

`--target` takes `hermes`, `claude-code`, `codex`, `opencode` or `generic`. The installer copies the skills only; prints a manifest of every file it wrote; never overwrites a changed file without `--yes`; installs under `<name>-alt` when a name is taken by a different file; and undoes itself with `--uninstall`. It never edits a configuration, a profile, a service or a hook. If an AI agent is doing the installing, point it at [docs/AGENT-INSTALL.md](docs/AGENT-INSTALL.md).

## The checker, in brief

```
python3 -I -B tools/it-team/plancheck.py [--as plan|apply] [--dir DIR] FILE...
```

The kind of a file comes from its name: `-PLAN.md` or `-APPLY.md`. `--as` forces the kind for every file (needed for the unfilled templates, which are named `plan.md` and `apply.md`). `--dir` adds every matching file below a folder; when an apply record names a plan that is in the same set, the tiers and the executor are compared.

| Exit code | Meaning |
|-----------|---------|
| 0 | every file valid |
| 1 | at least one file invalid |
| 2 | usage error, a file with neither suffix and no `--as`, or an unreadable file |

Output is `OK <path>` or `FAIL <path>: <rule id>: <message>` per problem, then a final `RESULT: VALID` or `RESULT: INVALID`. The rule ids (P1 to P9 for plans, A1 to A6 for apply records, S1 for secrets) are explained in [docs/OPERATIONS.md](docs/OPERATIONS.md). The checker reads files only and writes nothing.

## Your data

Nothing leaves your machine. The checker, the installer and the privacy scanner make no network connections, and nothing here sends telemetry. What the installer writes, and what the scanner looks for, is in [docs/PRIVACY.md](docs/PRIVACY.md). Do not put secrets in plans, apply records or cards: they are meant to be read, shared and committed.

## Documentation

| File | For |
|------|-----|
| [docs/ADOPTION.md](docs/ADOPTION.md) | deciding whether to use this at all: fit, costs, alternatives, minimal first step, ladder, honest limits |
| [docs/METHOD.md](docs/METHOD.md) | the method in full |
| [docs/OPERATIONS.md](docs/OPERATIONS.md) | setting it up on Hermes, running the checker, a worked flow |
| [docs/ROLES.md](docs/ROLES.md) | the six role charters, merging and splitting |
| [docs/PRODUCTS.md](docs/PRODUCTS.md) | one row per product the project ships a skill for |
| [docs/GROUNDS.md](docs/GROUNDS.md) | every outside claim with page, date and quote; every Hermes command with its `--help` lines |
| [docs/INSTALL.md](docs/INSTALL.md) | people installing by hand |
| [docs/AGENT-INSTALL.md](docs/AGENT-INSTALL.md) | agents installing on a person's behalf |
| [docs/TARGETS.md](docs/TARGETS.md) | one section per supported tool, and what is tested |
| [docs/PRIVACY.md](docs/PRIVACY.md) | what is written where, and the privacy gate for contributors |
| [CHANGELOG.md](CHANGELOG.md) | what changed in this project, by version |
| [NOTICE.md](NOTICE.md) | where the pieces come from, and what is and is not borrowed |

Related pages of the same toolkit (under `AI/hermes-agent-toolkit/` in the HomeLab repository), not restated here: `change-protocol` (one change, one commit, one rollback runbook), `delegation` (handing cards to leads), `request-budget` (fewer model requests), `metis-momus` (reviewing a request and a plan) and `mcp-stack` (provisioning MCP servers per profile).

## Repository layout

```
README.md  LICENSE  NOTICE.md  CHANGELOG.md  AGENTS.md
install.py                              installer (target, prefix, dry run, uninstall)
tools/it-team/plancheck.py              the checker
tools/it-team/skills/<name>/SKILL.md    the skills the installer places for your agents
tools/it-team/templates/                plan, apply, card body, decision request, tier table, runbooks README
tools/it-team/templates/roles/          the six role charters (templates you copy and fill in)
tools/it-team/example/                  an invented lab: a T1, a T2 and a T3 plan, and their apply records
tools/it-team/tests/                    checker tests and their fixtures (one bad fixture per rule)
tests/                                  installer, scanner and check-script tests
scripts/check.sh                        runs every check
scripts/privacy-scan.py                 privacy gate for contributors
docs/                                   the guides listed above
```

## How to verify

```
bash scripts/check.sh; echo "rc=$?"
```

The output ends with `ALL CHECKS PASSED` and `rc=0`. The check script runs the unit tests (checker rules, command line, templates, example, installer, scanner), runs the checker on the example and on every fixture, checks that every skill's frontmatter name equals its folder and its description starts `Use when` and is at most 60 characters, checks that every document carries the tested-on sentence and that every relative link resolves, runs the privacy scan and does an installer round trip on a scratch prefix. The tests are hermetic: no network, and `HOME` and the `XDG_*` variables point at temporary folders, so your real home directory is not used. Setting `IT_TEAM_STRICT=1` also requires the complete set of documents, skills and templates.

## Licence and credits

MIT. See [LICENSE](LICENSE). Contributors and agents changing this repository: see [AGENTS.md](AGENTS.md). The method is described from first principles and written fresh from the method and the vendors' public documentation; see [NOTICE.md](NOTICE.md) for what is and is not borrowed.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.
