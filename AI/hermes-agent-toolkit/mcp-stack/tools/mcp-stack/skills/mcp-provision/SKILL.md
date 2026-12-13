---
name: mcp-provision
description: Use when choosing a profile's MCP servers.
---

# mcp-provision

The procedure for choosing, scoping, authenticating and verifying the MCP servers of one Hermes profile. It changes nothing by itself; every edit is yours to make and to reverse.

## What it covers

**Choose (METHOD A2).** Before adding a server, ask: does a skill plus a CLI tool already do the same job? How many tools does it expose (measure with `mcpsize.py`)? Is it local (stdio) or remote (HTTP)? Does it need a key or token? Does it write anything? A server that writes, or that is remote and needs a key, earns a place in few profiles.

**Provision per profile (METHOD A3).** Each profile gets the servers it needs and nothing more. Record the decision in a provisioning table: one row per profile, one column per server, each cell `on` or `off` followed by a reason in a few words (template: `tools/mcp-stack/templates/provisioning-table.md`).

**Scope (METHOD A4).** Four levers: `enabled: false` keeps the entry but removes the tools (reversible); tool filtering to an allowlist (`mcp_servers.<server>.tools.include`, or `tools.exclude` for large surfaces); tool-search deferral (`tools.tool_search.enabled: auto`, `on` or `off`; `off` restores all schemas in full on every request); and remember the `-t` finding — naming a server restricts MCP to that server, it does not subtract.

**Authenticate (METHOD A5).** Fine-grained, revocable personal access tokens in environment variables, referenced from the config via `${VAR}`, never stored in the config or the repo. Give each token the narrowest scope, rotate on a schedule, revoke when the server is removed. A remote server receives what is sent to it.

**Verify (OPERATIONS B3).** `hermes -p P mcp list` confirms the matrix cell; `hermes -p P mcp test <server>` confirms the server connects and reports the tools you expect; start a new session (or run `/reload mcp`) so the running agent picks up the change; record date, Hermes version, server, profile, previous state, new state, reason. To roll back, set `enabled` back (or restore `tools.include`/`tools.exclude`) and reload.

## When to Use

When a person or agent is about to add, switch off, filter or remove an MCP server in one profile.
