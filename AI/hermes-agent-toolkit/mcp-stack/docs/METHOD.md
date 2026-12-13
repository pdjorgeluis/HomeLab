# Method (Part A)

How to choose MCP servers by what they earn and provision them per profile.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

As of 2026-12-13, checked against Hermes v0.22.6.

## The proposal in one minute

MCP lets an agent use tools that live outside Hermes itself — databases, file systems, browsers, internal APIs and more ([Hermes MCP page](https://hermes-agent.nousresearch.com/docs/user-guide/features/mcp), GROUNDS MCP-1). Each server you add brings its whole tool list into every session that uses the profile, whether the agent needs those tools or not. This page is the method for deciding, per profile, which servers earn their place, how they are scoped and authenticated, and how the decision is checked and reversed.

## A1. What MCP adds to an agent, and where Hermes documents it

Hermes discovers MCP servers at startup and registers their tools into the normal tool registry. A server uses either stdio (a local command) or HTTP (a remote URL). Hermes's own page describes what MCP gives you — access to external tool ecosystems without writing a native tool first, local and remote servers in the same config, automatic tool discovery, and per-server filtering so you expose only the tools you actually want ([GROUNDS MCP-1, MCP-2](GROUNDS.md)).

The commands an adopter needs are `hermes mcp add`, `hermes mcp list`, `hermes mcp test`, `hermes mcp configure` and `hermes mcp remove`, plus `hermes profile list` to see which profile is being edited. They are documented on the MCP page; this page quotes the behaviour it relies on and records the commands that were run (GROUNDS, section "Commands").

This page does not restate Hermes's flag tables. It points at them: [Hermes MCP page](https://hermes-agent.nousresearch.com/docs/user-guide/features/mcp), [Hermes Tool Search page](https://hermes-agent.nousresearch.com/docs/user-guide/features/tool-search), [Hermes Skills System page](https://hermesagent.com/docs/user-guide/features/skills).

## A2. Choose servers by what they earn

Before a server is added to a profile, answer these questions about it. None of them requires installing anything:

- Does a skill plus a CLI tool already do the same job? If yes, the server probably does not earn its place.
- How many tools does it expose? (Measure with `mcpsize.py`, Part B2; M1 gives the public servers as a reference.)
- Is it local (stdio, spawned by Hermes) or remote (HTTP, reached over the network)?
- Does it need a key or token?
- Does it write anything?

A server that writes, or that is remote and needs a key, earns a place in few profiles. A small read-only local server earns a place in many.

## A3. Provision per profile by least privilege

Do not maintain one list for every profile. Each profile gets the servers it needs and nothing more: a profile that never touches code does not need the code index; a profile that never goes outside does not need the web-search server. Record the decision in a provisioning table: one row per profile, one column per server, each cell `on` or `off` followed by a reason in a few words.

Template: [tools/mcp-stack/templates/provisioning-table.md](../tools/mcp-stack/templates/provisioning-table.md). Invented example: [tools/mcp-stack/example/provisioning-table.md](../tools/mcp-stack/example/provisioning-table.md).

The audit tool prints the current state as a matrix (Part B1); a server that is `off` everywhere is a candidate for removal, and a server that is `on` everywhere is worth a second look — neither is a verdict, just a count-driven prompt.

## A4. Scoping

Four levers, each changeable:

1. **`enabled: false`** keeps the server's entry in the config but removes its tools from the agent. It is reversible: set it back to `true` and start a new session (or run `/reload mcp`) to bring the tools back ([GROUNDS MCP-5, MCP-5b](GROUNDS.md)). The dashboard and `hermes mcp configure` can toggle the same switch without deleting the entry.
2. **Tool filtering to an allowlist.** Hermes saves the chosen tools under `mcp_servers.<server>.tools.include`; for large surfaces, edit `tools.exclude` instead — a block-list of names and glob patterns ([GROUNDS MCP-2](GROUNDS.md)). The allowlist is the sharper lever: expose only what the profile needs.
3. **Tool-search deferral.** By default Hermes does not send MCP schemas in full. The documented Tool Search feature (`tools.tool_search.enabled: auto`, `on` or `off`; `auto` currently behaves as `on`) replaces every MCP tool by three bridge tools — `tool_search`, `tool_describe`, `tool_call` — with a catalog listing in the bridge description; a tool's full schema is fetched only when the model asks ([GROUNDS TS-1, TS-2, TS-3, TS-6, TS-7, TS-8](GROUNDS.md)). `off` restores all schemas in full on every request. The listing budget is `listing_max_tokens: 4000` ([GROUNDS TS-4](GROUNDS.md)). Note on "opt-in": The Hermes documentation describes Tool Search as opt-in, with `enabled: auto` as the documented default ([GROUNDS TS-1, TS-2](GROUNDS.md)). On the measured installation it was nonetheless ACTIVE with no `tool_search` key in any config examined: the Hermes log printed "tool_search activated (tier 1)" on every run, and the source function `should_activate` returns true for `auto` whenever any deferrable tool exists ([GROUNDS M2-5, M2-8](GROUNDS.md)). This project cannot tell whether the documentation or the behaviour will change. To see what your own installation does, run `grep 'tool_search activated' ~/.hermes/logs/agent.log | tail -3`.
4. **The `-t` finding.** In the M3 measurement, `-t <non-MCP toolsets>` did NOT exclude MCP servers: naming a server restricts MCP to that server, it does not subtract from it. A true no-MCP baseline was therefore not obtained ([M3](MEASUREMENTS.md)).

## A5. Authentication

Use fine-grained, revocable personal access tokens, kept in environment variables and referenced from the config — never stored in the config file or in the repo. Hermes resolves `${VAR}` placeholders in a server's `command`, `args`, `url` and `headers` at connect time, drawing on `~/.hermes/.env`; the page quotes "Use this to keep a secret out of `config.yaml`" ([GROUNDS MCP-4, MCP-4b](GROUNDS.md)).

Give each token the narrowest scope that lets the server do its job (read-only issues, one repository, one folder), rotate it on a schedule, and revoke it when the server is removed from the profile. A remote server receives whatever is sent to it — including any token in a header — so treat every token as exposed to that server's operator.

## A6. The local read-only server pattern

A local server binds to `127.0.0.1` only, writes nothing into its data source, and fails open. This project links to the published library page; when published beside `library/` the relative link is `../library/README.md`. That page names it "a local read-only knowledge-base server" and covers its port, its five tools and its risks. The local server measured in M1 is exactly that pattern (5 tools, connected over HTTP to `http://127.0.0.1:<port>/mcp`, M1).

## A7. Safety

A remote server sees what is sent to it. Tool descriptions and tool results are untrusted text: a description can over-promise, and a result can contain instructions aimed at the agent. Treat both as evidence to check, not commands to obey.

A write-capable server in a profile that does not need to write widens what a mistake — or a compromised server — can do. Prefer read-only servers everywhere, and add write capability to the few profiles that genuinely need it, one at a time.

## A8. Template drift

Profiles cloned from a template inherit its servers. Inheritance is silent: nobody re-consents to each server. Audit inherited servers with the matrix tool (Part B1) and re-answer the provisioning questions (A2) for each one, because what fit the template's profile may not fit yours.
