# delegation

**Should you adopt this?** Maybe not, and this folder is built so you, or your own agents, can find out before you install anything. It describes a layered way for agents to hand work to each other on cards: the human decides whether work happens, a coordinator decides what it is, and leads with their teams decide how. It helps for long, multi-slice, risky or repeated work and costs you extra turns, hand-off waits and upkeep, so it does not help for quick jobs or a single agent. Read [docs/ADOPTION.md](docs/ADOPTION.md): it holds the assumptions, the costs, an eight-question decision table and a read-only command list, and it ends in one of three answers: do not adopt, a minimal first step, or full layering.

**Everything here is a proposal, never a requirement.** Every name, role and number in it (the role words, the lane names, the cap of two fix rounds, the thresholds, the wait times) is a default that you may change. Words like "scout", "builder", "verifier" and "gate" are examples of team roles, not required ones.

**Abstract.** Work moves in three layers. The human decides whether work happens (priorities, anything destructive, anything that spends money). A coordinator frames the request as a self-contained card, hands it to a lead, then verifies the result by re-running the card's acceptance commands. A lead decides how: alone, or through a team in a chain of cards ending at a gate that ships, asks for a fix or escalates. This folder ships the documents, three installable skills, card and gate templates, worked examples, a small checker that tests the shape of a card file, an installer and a check script, all in the Python standard library.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested. See [docs/TARGETS.md](docs/TARGETS.md) for exactly what that means.

As of 2026-12-13, written against Hermes v0.22.6.

## Not the same as `delegate_task`

Hermes has its own feature for handing a task to a helper agent inside a conversation, `delegate_task`. This project is about something else: cards on the shared task board, handed between agents that each have their own profile (Hermes's older word for an agent; "Agents were called profiles before, which is why the CLI manages them with hermes profile", see GROUNDS P1). Hermes explains when to use which: "Use delegate_task when the result belongs in the parent's own context, the work can end with the session, and no other agent or person needs to pick it up." (GROUNDS H13.) In short, as a paraphrase (GROUNDS PP1): the helper agents of `delegate_task` live inside one conversation, while the board is a queue in which any agent or person can read every handoff. For the board and for profiles, read Hermes's own pages instead of this folder: [kanban](https://hermes-agent.nousresearch.com/docs/user-guide/features/kanban) and [profiles](https://hermes-agent.nousresearch.com/docs/user-guide/profiles). This folder does not repeat their flag tables.

## The idea in one picture

```text
human          decides WHETHER work happens (priorities, anything destructive, spending)
  |
coordinator    decides WHAT: frames, splits, dispatches, verifies, integrates, records, reports
  |            hands over a card:  Execution: solo | team | team (lane: <name>)
  |
lead           decides HOW: obeys the Execution line, or chooses when the human hands it work
  |
team members   example roles: scout (read-only), builder, verifier (independent)
               the lead is the gate: re-runs the acceptance, decides ship / fix / escalate
```

A card is a text file: a title, an `Execution:` line, a `Round:` number, and six sections (Request, Goal, Context, Acceptance, Workspace, Output contract). The Acceptance section holds commands a worker can run, each followed by a line `Expected: ...`. A worked example is [tools/delegation/example/card-solo.md](tools/delegation/example/card-solo.md).

## The three skills

Plain files that teach an agent one role each. Each says in plain words when to load it; none claims to be switched on by provider or model.

| Skill | Load it when | What it covers |
|-------|--------------|----------------|
| `delegation-coordinator` | You take a request, frame it, hand it over and verify the result | The three layers; analyze before acting; the self-contained card; the Execution line; independent verification; notifications and bounded waiting |
| `delegation-lead` | A card with an Execution line reaches you, or the human hands you work directly | Obeying the Execution line; solo or team; example roles and lanes; chains; the gate and the fix loop |
| `delegation-fit` | Someone asks whether this system suits their setup | A read-only assessment: eight questions, a read-only command list, a recommendation with reasons. It changes nothing |

## Try it without installing

The checker tests shape only: whether a card has the parts a worker needs. It does not run the commands or judge the content.

```bash
python3 -I -B tools/delegation/cardcheck.py --kind card tools/delegation/example/card-solo.md
```

```text
PASS tools/delegation/example/card-solo.md
RESULT: OK
```

The templates are unfilled on purpose, so the checker rejects them (exit status 1):

```bash
python3 -I -B tools/delegation/cardcheck.py --kind card tools/delegation/templates/card.md
```

```text
FAIL tools/delegation/templates/card.md:3: D2: Execution must be `solo`, `team` or `team (lane: <name>)`; lane text is empty or the value is not recognised
FAIL tools/delegation/templates/card.md:4: D3: Round must be a positive integer
FAIL tools/delegation/templates/card.md:20: D5: fenced block is not followed by an `Expected:` line with text
RESULT: INVALID
```

A gate card has its own checks (a `Decision` section that names ship, fix and escalate):

```bash
python3 -I -B tools/delegation/cardcheck.py --kind gate tools/delegation/example/gate.md
```

```text
PASS tools/delegation/example/gate.md
RESULT: OK
```

## Install

You do not have to install anything to read the documents, copy a template or run the checker. To give your agents the three skills:

```bash
python3 install.py --target hermes --dry-run   # preview, writes nothing
python3 install.py --target hermes             # install the three skills
```

Each skill goes into its own folder. If a skill of that name already exists and differs, the installer leaves it alone, prints a notice and installs ours as `<name>-alt`. It only adds skills: existing profiles, souls, skills and boards are untouched, and `--uninstall` removes what it installed. Details, options and undo: [docs/INSTALL.md](docs/INSTALL.md). If an AI agent is installing for you, send it to [docs/AGENT-INSTALL.md](docs/AGENT-INSTALL.md). Privacy: [docs/PRIVACY.md](docs/PRIVACY.md).

Run every check with:

```bash
bash scripts/check.sh
```

It ends with `ALL CHECKS PASSED` on success. The tests are hermetic: no network, and `HOME` and the `XDG_*` variables point at temporary folders, so your real home folder is not used.

## Where to read next

| Page | Part | Read it to |
|------|------|------------|
| [docs/ADOPTION.md](docs/ADOPTION.md) | C | Decide whether to adopt, and what first step to take |
| [docs/CONTRACT.md](docs/CONTRACT.md) | A | Learn the card contract between a coordinator and a lead |
| [docs/TEAMS.md](docs/TEAMS.md) | B | Learn how a lead runs a team: roles, lanes, chains, the fix loop |
| [docs/GROUNDS.md](docs/GROUNDS.md) |  | See every outside claim with its source, and every Hermes command with the command that was run |
| [docs/INSTALL.md](docs/INSTALL.md), [docs/AGENT-INSTALL.md](docs/AGENT-INSTALL.md) |  | Install, for a person and for an agent |
| [docs/TARGETS.md](docs/TARGETS.md), [docs/PRIVACY.md](docs/PRIVACY.md) |  | See what was tested and what the project reads and writes |

## Repository layout

```text
install.py                          installer (target, prefix, dry run, uninstall)
tools/delegation/cardcheck.py       the shape checker for card and gate files
tools/delegation/skills/            the three skills, one folder each, each with a SKILL.md
tools/delegation/templates/         card.md, gate.md (unfilled) and decision-table.md
tools/delegation/example/           card-solo.md, card-team.md, gate.md (invented, pass the checker)
tools/delegation/tests/             unit tests and one bad fixture per rule
scripts/check.sh                    runs every check
scripts/privacy-scan.py             privacy gate; the word list is kept outside the project
docs/                               ADOPTION, CONTRACT, TEAMS, GROUNDS, INSTALL, AGENT-INSTALL, PRIVACY, TARGETS
README.md  LICENSE  NOTICE.md  CHANGELOG.md  AGENTS.md
```

## Licence and credits

MIT. See `LICENSE`. The method is restated from first principles; no text from another project's documents or skills is included. See [NOTICE.md](NOTICE.md) for what is and is not borrowed. Contributors and agents changing this repository: see [AGENTS.md](AGENTS.md).
