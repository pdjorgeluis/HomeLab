# code-team

A proposal for running software work through one orchestrator and three workers (a scout, a builder and a verifier), with a human who ratifies. It ships the method, a shape-only checker for the four records the team produces (recon report, build handoff, verdict, gate record), templates, four neutral role charters, an invented worked example, a fit guide and nine skills. Built with the Python standard library only.

**Abstract.** A request becomes a spec the human ratifies, then a chain of small cards: a scout finds out, a builder builds one slice test first in its own worktree, a verifier re-runs the commands and judges, and the orchestrator re-runs them again at a gate and decides: ship, fix (at most two rounds) or escalate. Each worker leaves one short record with a fixed shape, and the orchestrator writes a gate. This project explains the method, ships templates and a checker that confirms the records have the right shape, and includes a way for your own agents to judge whether any of it suits you. It is a proposal and never a requirement: **no benefit has been measured**, and the page says plainly when you should not adopt it.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

What "tested" covers, and what "untested" costs you, is set out target by target in [docs/TARGETS.md](docs/TARGETS.md).

If you are an agent or a person deciding whether to use this, read [docs/ADOPTION.md](docs/ADOPTION.md) first. It contains the section "Should you adopt this? Maybe not", a decision table with read-only commands, a minimal first step and a ladder.

## What it does

| Piece | What it gives you |
|-------|-------------------|
| The method ([docs/METHOD.md](docs/METHOD.md)) | Roles and who may talk to whom, five example lanes with their chains, why a chain and not siblings, the worktree convention, the four records and every checker rule, the gate and the cap of two fix rounds, the trivial self-build test, and a table of what stock Hermes enforces and what is only a convention |
| Operations ([docs/OPERATIONS.md](docs/OPERATIONS.md)) | Provisioning the four roles on stock Hermes with commands read from `--help`, running the checker, reading a failure, and a worked fast lane and bug lane with the records each step leaves |
| The fit guide ([docs/ADOPTION.md](docs/ADOPTION.md)) | What the method assumes and costs, when it helps and when it does not, eight yes/no questions, a minimal first step, a ladder with undo steps, how to adopt without touching existing profiles |
| Role charters ([docs/ROLES.md](docs/ROLES.md)) | Four neutral job descriptions (orchestrator, scout, builder, verifier) as templates, and how to merge or split them |
| The checker (`codecheck.py`) | Confirms that a recon, build, verdict or gate file has the fields and sections it should and that a chain of them agrees. It never runs a command, judges one or contacts a system |
| Templates | The four unfilled records, a card body and a lanes file, and the four charters |
| A worked example | An invented repository with a fast lane and a bug lane (two fix rounds) and one escalation; all records pass the checker |
| Skills | Nine installable skills, listed below; each is described in docs/SKILLS.md |
| Grounds ([docs/GROUNDS.md](docs/GROUNDS.md)) | Every outside claim with its page, access date and quote, and every Hermes command with its `--help` lines |

### The skills, by name

Installed by `install.py`, not linked from here. For the orchestrator: `code-lead-lanes` (choosing a lane, the chain, the gate, the fix cap, close-out) and `code-lead-spec` (turning a request into a spec and into self-contained cards). For the workers: `code-recon`, `code-build`, `code-rootcause`, `code-refactor`, `code-worktree`, `code-verdict` and `code-probe`. The `code-` prefix keeps them from colliding with skills of your own. Hermes loads a skill's full text only when the agent needs it ("The agent only loads the full skill content when it actually needs it.", GROUNDS SL3). The file [docs/SKILLS.md](docs/SKILLS.md) describes each skill: when it triggers, what it produces and what it does not do.

A skill is text that a model reads; it cannot enforce anything.

### What it does not do

- It does not prove that code is correct, that a quoted output line is real or that a verifier ran anything. The checker reads shape only, and a well-formed false verdict passes.
- It does not enforce roles, lanes, the worktree boundary or the ban on pushing. A person enforces them by reading the records ([docs/METHOD.md](docs/METHOD.md) section 10 separates what Hermes enforces from what is only a convention).
- It does not talk to any service, and it makes no network connection.
- It does not give any role a character: the charters are plain job descriptions.

## Requirements

- A Unix-like system (developed and run on Linux). Windows is not supported.
- Python 3.10 or newer. It was developed and run on Python 3.14; older versions are untested.
- `git`, for your repository and its worktrees.
- To use the roles, stock Hermes with profiles and the task board. To read the documents and run the checker, nothing else.
- No packages to install and no network access.

## Quick start

Get the HomeLab repository that this folder belongs to (the project lives in `AI/hermes-agent-toolkit/code-team`), then:

```
cd <path-to-HomeLab>/AI/hermes-agent-toolkit/code-team
bash scripts/check.sh
```

The last line of the check script's output is `ALL CHECKS PASSED`. Try the checker on the worked example, and see it refuse an unfilled template:

```
python3 -I -B tools/code-team/codecheck.py tools/code-team/example/*-RECON.md tools/code-team/example/*-BUILD.md tools/code-team/example/*-VERDICT.md tools/code-team/example/*-GATE.md
python3 -I -B tools/code-team/codecheck.py --as verdict tools/code-team/templates/verdict.md
```

The first prints an `OK` line per file and `RESULT: VALID`. The second prints `FAIL` lines and `RESULT: INVALID`, because the template is deliberately unfilled.

To install the skills, preview first, then install (see [docs/INSTALL.md](docs/INSTALL.md); try it on a scratch prefix first):

```
python3 -I -B install.py --target hermes --dry-run
python3 -I -B install.py --target hermes
```

`--target` takes `hermes`, `claude-code`, `codex`, `opencode` or `generic`. The installer copies the skills only; prints a manifest of every file it wrote; never overwrites a changed file without `--yes`; installs under `<name>-alt` when a name is taken by a different file; and undoes itself with `--uninstall`. It never edits a configuration, a profile, a service or a hook, and creates no board, card or worktree. If an AI agent is doing the installing, point it at [docs/AGENT-INSTALL.md](docs/AGENT-INSTALL.md).

## The checker, in brief

```
python3 -I -B tools/code-team/codecheck.py [--as recon|build|verdict|gate] [--dir DIR] FILE...
```

The kind of a file comes from its name: `-RECON.md`, `-BUILD.md`, `-VERDICT.md` or `-GATE.md`. `--as` forces the kind for every file (needed for the unfilled templates, which are named `recon.md`, `build.md`, `verdict.md` and `gate.md`). `--dir` adds every matching file below a folder and cross-checks the chain: a verdict's `Build:` must name a build file in the set, and a gate's `Verdict:` a verdict file in the set.

| Exit code | Meaning |
|-----------|---------|
| 0 | every file valid |
| 1 | at least one file invalid |
| 2 | usage error, a file with no suffix and no `--as`, or an unreadable file |

Output is `OK <path>` or `FAIL <path>: <rule id>: <message>` per problem, then a final `RESULT: VALID` or `RESULT: INVALID`. The rule ids (R1 to R5 for recon, B1 to B6 for build, V1 to V6 for verdict, G1 to G7 for gate, S1 for secrets) are listed in [docs/METHOD.md](docs/METHOD.md) section 6 and explained in [docs/OPERATIONS.md](docs/OPERATIONS.md). The checker reads files only and writes nothing.

## Your data

Nothing leaves your machine. The checker, the installer and the privacy scanner make no network connections, and nothing here sends telemetry. What the installer writes, and what the scanner looks for, is in [docs/PRIVACY.md](docs/PRIVACY.md). Do not put secrets in cards or records: they are meant to be read, shared and committed.

## Documentation

| File | For |
|------|-----|
| [docs/ADOPTION.md](docs/ADOPTION.md) | deciding whether to use this at all: fit, costs, alternatives, minimal first step, ladder, honest limits |
| [docs/METHOD.md](docs/METHOD.md) | the method in full |
| [docs/OPERATIONS.md](docs/OPERATIONS.md) | setting it up on Hermes, running the checker, a worked flow |
| [docs/ROLES.md](docs/ROLES.md) | the four role charters, merging and splitting |
| [docs/SKILLS.md](docs/SKILLS.md) | one section per skill: when it triggers, what it produces, what it does not do |
| [docs/GROUNDS.md](docs/GROUNDS.md) | every outside claim with page, date and quote; every Hermes command with its `--help` lines |
| [docs/INSTALL.md](docs/INSTALL.md) | people installing by hand |
| [docs/AGENT-INSTALL.md](docs/AGENT-INSTALL.md) | agents installing on a person's behalf |
| [docs/TARGETS.md](docs/TARGETS.md) | one section per supported tool, and what is tested |
| [docs/PRIVACY.md](docs/PRIVACY.md) | what is written where, and the privacy gate for contributors |
| [CHANGELOG.md](CHANGELOG.md) | what changed in this project, by version |
| [NOTICE.md](NOTICE.md) | where the pieces come from, and what is and is not borrowed |

Related pages of the same toolkit (under `AI/hermes-agent-toolkit/` in the HomeLab repository), not restated here: `delegation` (handing cards between agents), `it-team` (a team of agent profiles for a self-hosted lab, with the same documentation standard), `metis-momus` (reviewing a request and a plan), `change-protocol` (one change, one commit, one rollback runbook) and `request-budget` (fewer model requests).

## Repository layout

```
README.md  LICENSE  NOTICE.md  CHANGELOG.md  AGENTS.md
install.py                              installer (target, prefix, dry run, uninstall)
tools/code-team/codecheck.py            the checker
tools/code-team/skills/<name>/SKILL.md  the nine skills the installer places for your agents
tools/code-team/templates/              recon, build, verdict, gate, card body, lanes
tools/code-team/templates/roles/        the four role charters (templates you copy and fill in)
tools/code-team/example/                an invented repository: a fast lane, a bug lane with two fix rounds, an escalation
tools/code-team/tests/                  checker tests and their fixtures (one bad fixture per rule)
tests/                                  installer, scanner and check-script tests
scripts/check.sh                        runs every check
scripts/privacy-scan.py                 privacy gate for contributors
docs/                                   the guides listed above
```

## How to verify

```
bash scripts/check.sh; echo "rc=$?"
```

The output ends with `ALL CHECKS PASSED` and `rc=0`. The check script runs the unit tests (checker rules, command line, templates, example, installer, scanner), runs the checker on the example and on every fixture, checks that every skill's frontmatter name equals its folder and its description starts `Use when` and is at most 60 characters, checks that every document carries the tested-on sentence and that every relative link resolves, runs the privacy scan and does an installer round trip on a scratch prefix. Tests run offline, with `HOME` and the `XDG_*` variables aimed at temporary folders, so nothing in your real home directory is read or written. Setting `CODE_TEAM_STRICT=1` also requires the complete set of documents, skills and templates.

## Licence and credits

MIT. See [LICENSE](LICENSE). Contributors and agents changing this repository: see [AGENTS.md](AGENTS.md). The method is described from first principles and written fresh from the method and the vendors' public documentation; see [NOTICE.md](NOTICE.md) for what is and is not borrowed.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.
