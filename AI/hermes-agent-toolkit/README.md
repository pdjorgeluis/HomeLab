# Hermes Agent Toolkit

Features from a working multi-agent [Hermes Agent](https://hermes-agent.nousresearch.com/docs)
setup, written up so other Hermes users can adopt them. Each feature lives
in its own folder with install steps, an example and a way to verify it.

New here? Read the [overview](OVERVIEW.md) first: a short map of the pages, which one to read for which problem, and what the toolkit does not prove.

> Written from a real setup, with personal paths, names, hosts and keys removed.
> Where a feature has been tested only on Hermes, its page says so.

## Features

| Feature | What it gives you | Status |
|---------|-------------------|--------|
| [Metis and Momus](metis-momus/README.md) | Pre-planning review of a request and a go/no-go read of a drafted spec | Published |
| [Change protocol](change-protocol/README.md) | One change, one commit, one dated changelog entry, one rollback runbook, with a shape-only checker and an installable skill | Published |
| [Request budget](request-budget/README.md) | Fewer model requests and tokens per task: three installable skills (core, Claude plan, capped free tier) and a log-measuring tool | Published |
| [Delegation](delegation/README.md) | A proposal for layered delegation: a coordinator hands cards to leads and their teams. Starts with a way for your own agents to judge whether it fits you; three installable skills and a card checker | Published |
| [Library](library/README.md) | A compiled markdown knowledge base that agents keep: a fit guide so your own agents can judge it, an ingest tool, a lint, a scaffold, three installable skills, and an optional read-only search server with a session-start hook (with the costs of the hook spelled out) | Published |
| [MCP stack](mcp-stack/README.md) | Choose, provision and audit MCP servers per agent profile, with the context cost measured on Hermes: an audit matrix tool, a tool-size tool, two installable skills and a fit guide | Published |
| [IT team](it-team/README.md) | A proposal for running a small IT operations team of agent profiles over a self-hosted lab, with a human who approves: risk tiers and gates, plan and apply records with a shape-only checker, neutral role charters, a fit guide, and thirteen installable skills (four method, nine for products such as Proxmox, OPNsense, TrueNAS, Docker and Home Assistant) | Published |
| [Code team](code-team/README.md) | A proposal for running software work through one orchestrator and three workers (scout, builder, verifier) with a human who ratifies: lanes, a chain of cards, four records with a shape-only checker, neutral role charters, a fit guide, and nine installable skills (two for the orchestrator, seven for the craft) | Published |
| [Watchdog](watchdog/README.md) | A fit guide, a read-only decision table, an arming guide and the lessons of one rate-wall incident for an existing public watchdog repository for failing model requests. A documentation page: no installer and no skills, and no code copied from the repository | Published |
| [Skill craft](skill-craft/README.md) | A proposal for keeping a folder of Hermes skills tidy: the official guidance first, five small habits from one setup, and a read-only checker for shape problems in a folder of skills. It claims no benefit and says so | Published |
| [Plugin rehearsal](plugin-rehearsal/README.md) | A proposal, in documents only, for trying a Hermes plugin on a throwaway clone of a profile before installing it into a live one: the official guidance first, a read-only decision table and eight optional steps from one setup. It claims no benefit and says so | Published |

More features are added one at a time. Planned topics, in no fixed order:
a multi-agent profile layout, task-board dispatch, repeatable agent creation, and small
read-only specialist agents.

## Layout

```
AI/hermes-agent-toolkit/
├── README.md                  # this index
├── metis-momus/
│   ├── README.md              # what it is, install, verify
│   ├── run-checks.sh          # verifies the snapshot from inside this repo
│   └── agent-planning-tools/  # snapshot of the standalone project
├── change-protocol/           # self-contained project: method, checker, skill
│   ├── README.md
│   ├── install.py
│   ├── scripts/check.sh
│   └── tools/changeprotocol/  # checker, templates, example, skill
├── request-budget/            # self-contained project: three skills and a log tool
│   ├── README.md
│   ├── install.py
│   ├── scripts/check.sh
│   └── tools/request-budget/  # measuring tool, tests, three skills
├── delegation/                # self-contained project: fit guide, contract, teams, card checker
│   ├── README.md
│   ├── install.py
│   ├── scripts/check.sh
│   └── tools/delegation/      # checker, templates, examples, three skills
├── library/                   # self-contained project: compiled knowledge base, tools, optional server
│   ├── README.md
│   ├── install.py
│   ├── scripts/check.sh
│   └── tools/library/         # ingest, lint, scaffold, server, templates, example, three skills
├── mcp-stack/                 # self-contained project: MCP provisioning, audit and size tools, measurements
│   ├── README.md
│   ├── install.py
│   ├── scripts/check.sh
│   └── tools/mcp-stack/       # audit matrix, size tool, templates, example, two skills
├── it-team/                   # self-contained project: IT operations method, plan checker, charters, 13 skills
│   ├── README.md
│   ├── install.py
│   ├── scripts/check.sh
│   └── tools/it-team/         # checker, templates, roles, example, four method and nine product skills
├── code-team/                 # self-contained project: code team method, record checker, charters, 9 skills
│   ├── README.md
│   ├── install.py
│   ├── scripts/check.sh
│   └── tools/code-team/       # checker, templates, roles, example, two orchestrator and seven craft skills
├── watchdog/                  # documentation page: fit guide, arming guide, incident lessons, doc checks (no installer, no skills)
│   ├── README.md
│   ├── docs/
│   └── scripts/check.sh
├── skill-craft/               # documentation page and read-only checker for a folder of skills (no installer, no skills)
│   ├── README.md
│   ├── docs/
│   ├── tools/skill-craft/     # skillcheck.py
│   └── scripts/check.sh
└── plugin-rehearsal/          # documentation page: trying a plugin on a throwaway clone (no tool, no installer, no skills)
    ├── README.md
    ├── docs/
    └── scripts/check.sh
```

## Conventions for every feature page

What it is and why adopt it, prerequisites, setup steps with real commands, an
example, how to verify, pitfalls, and links. Keys always come from environment
variables, never from files in this repo.

Back to the [AI stack guide](../ai-stack.md).
