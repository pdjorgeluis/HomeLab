# Metis and Momus — plan review for AI-assisted work

Two small, optional advisors you can add to a Hermes setup (or any agent CLI).

| Tool | Reads | Answers |
|------|-------|---------|
| **Metis** | a request, before any plan exists | "What is unclear, risky or untestable here?" |
| **Momus** | a drafted spec plus the files it cites | "Could a capable developer start this and finish it?" |

Both are **advisory**: they never block, never decide, and write nothing but a
small metadata-only log. They use only the Python standard library, so there is
nothing to `pip install`.

> **Tested on Hermes only.** Other targets (Claude Code, Codex, OpenCode) follow
> the vendors' documented conventions and are untested.

---

## Why adopt them

When an agent (or a person) writes a plan from a vague request, the most
expensive mistakes are made before any code exists. The two advisors catch them
at the two cheapest moments:

1. **Before planning** — Metis turns a fuzzy request into a list of questions
   for the requester.
2. **Before building** — Momus checks that a finished spec is complete,
   consistent and actually refers to files that exist.

In our own multi-agent setup we run Metis when a request is ambiguous or complex, and
skip it for simple ones (a typo, a rename, a one-line fix). We run Momus on
specs that are multi-step, irreversible or expensive.

---

## Prerequisites

- Linux or macOS (Windows is not supported; the tools say so and exit)
- Python 3.11 or newer (`python3 --version`)
- One model backend, any of:
  - the `claude` CLI on your `PATH` (nothing to configure)
  - any OpenAI-compatible endpoint, such as the LiteLLM gateway from
    [AI/ai-stack.md](../../ai-stack.md), or Ollama
  - any command-line tool that reads a prompt on stdin
- Momus also runs with **no model** in a limited, deterministic mode.

---

## Quick start

This folder holds a snapshot of the standalone project. Install from here:

```bash
cd AI/hermes-agent-toolkit/metis-momus/agent-planning-tools

# See what would be written, without writing anything
python3 install.py --tools all --target hermes --dry-run

# Install both tools for Hermes
python3 install.py --tools all --target hermes
```

`--tools` takes `metis`, `momus` or `all`. `--target` takes `hermes`,
`claude-code`, `codex`, `opencode` or `generic`. The installer copies only what
you chose, prints a manifest, never overwrites a changed file without `--yes`
(and then keeps a `.bak-<timestamp>` copy), and can undo itself with
`--uninstall`.

Then tell the tools which model to use. With the `claude` CLI there is nothing
to do. Otherwise copy `config.example.toml` to
`~/.config/agent-planning-tools/config.toml` and edit it. **Keys go in
environment variables, never in the file.**

Try them (paths are where the `generic` target puts files by default):

```bash
python3 ~/.local/share/agent-planning-tools/tools/metis/metis.py \
  "Add a way for users to export their data"

python3 ~/.local/share/agent-planning-tools/tools/momus/momus.py \
  --allow ~/projects/my-app  specs/export.md
```

No model yet? Momus still works offline:

```bash
python3 tools/momus/momus.py --backend none specs/export.md
```

This only checks that the files and line ranges the spec cites exist. It prints
`VERDICT: NONE (deterministic only - no model judgment)`, which is **not** an
approval.

---

## Exit codes

| | Metis | Momus |
|--|-------|-------|
| 0 | answered | OKAY |
| 10 | n/a | ITERATE |
| 11 | n/a | REJECT |
| 2 | bad input or configuration | bad input or configuration |
| 3 | no backend answered | failure |

---

## Documentation inside the snapshot

All paths are relative to [agent-planning-tools/](agent-planning-tools/).

| File | For |
|------|-----|
| [docs/INSTALL.md](agent-planning-tools/docs/INSTALL.md) | installing by hand |
| [docs/AGENT-INSTALL.md](agent-planning-tools/docs/AGENT-INSTALL.md) | an agent installing on your behalf |
| [docs/WORKFLOW.md](agent-planning-tools/docs/WORKFLOW.md) | when to run each tool and how to wire them in |
| [docs/BACKENDS.md](agent-planning-tools/docs/BACKENDS.md) | choosing and configuring the model |
| [docs/TARGETS.md](agent-planning-tools/docs/TARGETS.md) | one section per supported CLI |
| [docs/PRIVACY.md](agent-planning-tools/docs/PRIVACY.md) | what leaves your machine, what is logged |

---

## Verifying the snapshot

```bash
bash AI/hermes-agent-toolkit/metis-momus/run-checks.sh
```

This runs the four test suites, a privacy scan, an offline Momus run and an
install/uninstall round trip. It prints `ALL CHECKS PASSED` on success.

> **Why a wrapper?** The project's own `scripts/check.sh` also scans the git
> history of whatever repository it sits in. Inside this repo that history is
> not the tool's history, so `run-checks.sh` scans a scratch copy of the files
> instead. The snapshot itself is never modified.

---

## Your data

The text you submit goes to the model backend you configure, and nowhere else.
Momus reads only the files the spec cites, only inside directories you allow,
never files that look like secrets, and gives the model no tools. Do not put
secrets in requests or specs. Details: [docs/PRIVACY.md](agent-planning-tools/docs/PRIVACY.md).

---

## Snapshot and upstream

- This folder is a **snapshot** of
  [pdjorgeluis/agent-planning-tools](https://github.com/pdjorgeluis/agent-planning-tools)
  at commit `cd61630`. The standalone repository is the source of truth; the
  snapshot is refreshed from it when the maintainer asks.
- License: MIT (see `agent-planning-tools/LICENSE`).
- Credits: the two roles were inspired by agents of the same names in
  Oh-My-OpenAgent. No text or code from that project is included; see
  `agent-planning-tools/NOTICE.md`.
