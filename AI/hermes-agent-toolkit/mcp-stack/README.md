# mcp-stack

**Should you adopt this?** Maybe not, and this folder is built so you, or your own agents, can find out before you install anything. It is a proposal — never a requirement — for choosing, provisioning, auditing and costing MCP servers across several Hermes agent profiles, with the measurements behind it. Read [docs/ADOPTION.md](docs/ADOPTION.md): it holds the assumptions, the costs from the measurements, how it compares with four alternatives, an eight-question decision table and three invented worked judgments, and it ends in one of three answers: do not adopt, a minimal first step, or adopt fully — each with reasons.

**Everything here is a proposal, never a requirement.** Every name, number, threshold and default in it (server names, the 4,000-token listing budget, the `auto`/`on`/`off` setting, the provisioning table cells) is changeable.

**Abstract.** mcp-stack gives an adopter's own agents what they need to judge whether and how to adopt per-profile MCP provisioning. It ships:

- A read-only audit tool, `tools/mcp-stack/mcpmatrix.py`, that prints a matrix of profiles by servers (`on`, `off` or `-`) from the documented `hermes mcp list` output, and findings that name no secret.
- A tool-size measuring tool, `tools/mcp-stack/mcpsize.py`, that connects to one server with the third-party `mcp` client and prints, per tool and in total, characters of name, description and schema plus an estimated token count (`ceil(characters / 4)`, an estimate, not a tokenizer count).
- Two installable skills: `mcp-fit` (a read-only assessment of fit) and `mcp-provision` (the procedure for choosing, scoping, authenticating and verifying a profile's servers).
- Templates and an invented example: a provisioning table for four invented profiles and the matrix output the audit tool prints for the stub.
- The evidence: `docs/MEASUREMENTS.md` carries M1, M2 and M3 exactly as measured on Hermes v0.22.6 (2026-12-13), each figure with the `ceil(characters / 4)` estimate printed beside it.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested. As of 2026-12-13, written against Hermes v0.22.6.

## The three measurements in one line

- M1: 114 MCP tools across seven public servers (context7, grep_app, codegraph, lsp, exa, the GitHub server and a local read-only knowledge-base server), 113,394 characters in full (`~28,349` estimated tokens).
- M2: by default Hermes does not send MCP schemas in full — the documented Tool Search feature replaces them with three bridge tools and a listing capped near 4,000 tokens.
- M3: with deferral on, first-call input for one prompt went from 7,596 tokens (one 2-tool server) to 9,043 (the GitHub server) to 12,113 (all servers) — about 4,500 tokens for 126 more deferred tools, not the ~29,000 that sending them in full would add.

## The skills

| Skill | Load it when |
|-------|--------------|
| `mcp-fit` | Someone asks whether auditing and provisioning MCP servers per profile suits their setup, and how much of it to take |
| `mcp-provision` | Someone is about to add, switch off, filter or remove an MCP server in one profile |

Each skill is plain text that teaches an agent one role; each says in plain words when to load it; neither changes anything. Skill bodies: [tools/mcp-stack/skills/mcp-fit/SKILL.md](tools/mcp-stack/skills/mcp-fit/SKILL.md) and [tools/mcp-stack/skills/mcp-provision/SKILL.md](tools/mcp-stack/skills/mcp-provision/SKILL.md).

## Try it without installing

```bash
python3 -I -B tools/mcp-stack/mcpmatrix.py --hermes tools/mcp-stack/tests/fixtures/fake-hermes --profiles alpha,beta,gamma
```

```text
hermes version: 0.22.6 (tested: 0.22.6)
profiles: 3  servers: 5

profile  docs-server  code-index  notes-local  web-search  ticker
alpha    on           on          off          off         -
beta     on           off         off          on          -
gamma    on           on          off          -           on

FINDING same-on-everywhere: docs-server
FINDING unused: notes-local
FINDING heavy-on-narrow: alpha: 2 enabled server(s) (a count, not a verdict)
FINDING heavy-on-narrow: beta: 2 enabled server(s) (a count, not a verdict)
FINDING heavy-on-narrow: gamma: 3 enabled server(s) (a count, not a verdict)
RESULT: OK
```

Measure one invented local server (only when the third-party `mcp` package is importable):

```bash
python3 -I -B tools/mcp-stack/mcpsize.py --stdio "python3 tools/mcp-stack/tests/fixtures/tiny_server.py"
```

## Install

You do not have to install anything to read the documents, run the audit tool or measure a server. To give your agents the two skills:

```bash
python3 install.py --target hermes --dry-run   # preview, writes nothing
python3 install.py --target hermes             # install the two skills
```

Each skill goes into its own folder under the target's skills location. If a skill of that name already exists and differs, the installer leaves it alone, prints a notice and installs ours as `<name>-alt`. It only adds skills: it never edits a configuration, creates a service or installs a hook, and `--uninstall` removes what it installed. Details, options and undo: [docs/INSTALL.md](docs/INSTALL.md). If an AI agent is installing for you, send it to [docs/AGENT-INSTALL.md](docs/AGENT-INSTALL.md). Privacy: [docs/PRIVACY.md](docs/PRIVACY.md).

Run every check with:

```bash
bash scripts/check.sh
```

It ends with `ALL CHECKS PASSED` on success. The tests are hermetic: no network, and `HOME` and the `XDG_*` variables point at temporary folders, so your real home folder is not used. Without the `mcp` package the server tests are skipped with a message.

## Where to read next

| Page | Part | Read it to |
|------|------|------------|
| [docs/ADOPTION.md](docs/ADOPTION.md) | C | Decide whether to adopt, and what first step to take |
| [docs/METHOD.md](docs/METHOD.md) | A | Learn the method: choose by what a server earns, provision per profile |
| [docs/OPERATIONS.md](docs/OPERATIONS.md) | B | Run it: the audit tool, the size tool, verify and roll back |
| [docs/MEASUREMENTS.md](docs/MEASUREMENTS.md) | M | The three measurements, with commands, results, controls and the raw data files |
| [docs/GROUNDS.md](docs/GROUNDS.md) | | Every outside claim with its source, access date and quote; every Hermes command with the command that was run |
| [docs/INSTALL.md](docs/INSTALL.md), [docs/AGENT-INSTALL.md](docs/AGENT-INSTALL.md) | | Install, for a person and for an agent |
| [docs/TARGETS.md](docs/TARGETS.md), [docs/PRIVACY.md](docs/PRIVACY.md) | | See what was tested and what the project reads and writes |

## Repository layout

```text
install.py                          installer (target, prefix, dry run, uninstall); skills only
tools/mcp-stack/mcpmatrix.py        read-only audit: matrix of profiles by MCP servers
tools/mcp-stack/mcpsize.py          measure one MCP server's tool list
tools/mcp-stack/skills/             the two skills, one folder each, each with a SKILL.md
tools/mcp-stack/templates/          provisioning-table and decision-table templates
tools/mcp-stack/example/            an invented provisioning table and matrix output
tools/mcp-stack/tests/              unit tests and invented fixtures
data/                               scrubbed measurement files behind docs/MEASUREMENTS.md
scripts/check.sh                    runs every check
scripts/privacy-scan.py             privacy gate; the word list is kept outside the project
docs/                               ADOPTION, METHOD, OPERATIONS, MEASUREMENTS, GROUNDS, INSTALL, AGENT-INSTALL, TARGETS, PRIVACY
README.md  LICENSE  NOTICE.md  CHANGELOG.md  AGENTS.md
```

## Licence and credits

MIT. See `LICENSE`. Contributors and agents changing this repository: see [AGENTS.md](AGENTS.md). The method, the skill bodies and the documentation were written for this project. The installer, the privacy scanner, the check script and the shape of the documentation are adapted from three earlier projects in the same toolkit by the same maintainer, `change-protocol`, `request-budget` and `delegation` (`AI/hermes-agent-toolkit/`), all released under the MIT licence; the words are this project's own. Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.
