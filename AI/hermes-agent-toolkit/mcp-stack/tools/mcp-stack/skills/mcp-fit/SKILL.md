---
name: mcp-fit
description: Use when judging whether per-profile MCP provisioning fits.
---

# mcp-fit

A read-only assessment of whether auditing and provisioning MCP servers per Hermes profile suits a setup. It changes nothing. Load it when someone asks whether to adopt the mcp-stack proposal, and how much of it to take.

## What it covers

- The assumptions: more than one profile, more than one server under consideration, profiles doing different work, a human who will read and correct the table, a wrong tool choice that would cost something real, servers that change slowly, at least one big server, a simpler thing already failing.
- The costs, from the measurements: what the public servers cost in full (M1), that Hermes defers MCP schemas by default (M2), and what first-call input tokens actually were (M3).
- When per-profile provisioning helps and when it does not: one agent and one profile is the clear "does not help" case.
- The alternatives: a skill plus a CLI tool, built-in toolsets, a plugin, one shared list for everyone.
- The eight-question decision table, the three outcomes and the override rule.
- The six-step ladder: assess, audit (read-only), write the provisioning table, switch off what a profile never uses, filter big servers to allowlists, tokens to environment variables, measure.

## What it does not cover

- Running `mcpsize.py` against your own servers (that is `mcp-provision`, step 6).
- Editing any configuration (nothing in this skill writes).
- The raw measurement data (that is `docs/MEASUREMENTS.md`).

## When to Use

When a person or agent asks whether per-profile MCP provisioning suits their setup, and how much of it to take; the assessment is read-only and changes nothing.
