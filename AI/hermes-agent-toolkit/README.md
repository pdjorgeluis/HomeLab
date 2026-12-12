# Hermes Agent Toolkit

Features from a working multi-agent [Hermes Agent](https://hermes-agent.nousresearch.com/docs)
household, written up so other Hermes users can adopt them. Each feature lives
in its own folder with install steps, an example and a way to verify it.

> Written from a real setup, with personal paths, names, hosts and keys removed.
> Where a feature has been tested only on Hermes, its page says so.

## Features

| Feature | What it gives you | Status |
|---------|-------------------|--------|
| [Metis and Momus](metis-momus/README.md) | Pre-planning review of a request and a go/no-go read of a drafted spec | Published |

More features are added one at a time. Planned topics, in no fixed order:
provider failover, a multi-agent profile layout, delegation rules, kanban
dispatch, a change-and-rollback protocol, a knowledge-base wiki, repeatable
agent creation, request-budget discipline, an MCP server stack, and small
read-only specialist agents.

## Layout

```
AI/hermes-agent-toolkit/
├── README.md                  # this index
└── metis-momus/
    ├── README.md              # what it is, install, verify
    ├── run-checks.sh          # verifies the snapshot from inside this repo
    └── agent-planning-tools/  # snapshot of the standalone project
```

## Conventions for every feature page

What it is and why adopt it, prerequisites, setup steps with real commands, an
example, how to verify, pitfalls, and links. Keys always come from environment
variables, never from files in this repo.

Back to the [AI stack guide](../ai-stack.md).
