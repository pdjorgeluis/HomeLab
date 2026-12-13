# Operations (Part B)

Auditing, measuring, verifying and rolling back MCP provisioning.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

As of 2026-12-13, checked against Hermes v0.22.6.

## B1. The audit tool: a matrix of profiles by servers

`tools/mcp-stack/mcpmatrix.py` prints which MCP servers are on or off in which Hermes profile.

```bash
python3 -I -B tools/mcp-stack/mcpmatrix.py --profiles P1,P2 [--hermes PATH] [--count-tools]
```

Without `--profiles` it reads the profile names from `hermes profile list`. For each profile it runs `hermes -p P mcp list` and parses the table the command prints (name, transport, tools column, enabled/disabled). It prints a matrix — one row per profile, one column per server, each cell `on`, `off` or `-` when the profile does not have the server — then findings, one per line, each starting `FINDING <kind>:`:

- `same-on-everywhere: <server>` — a server enabled in every profile (reported only with two or more profiles).
- `unused: <server>` — a server configured and off in every profile that has it.
- `heavy-on-narrow: <profile>: N enabled server(s) (a count, not a verdict)` — per profile, the number of enabled servers: a count, never a verdict.

The last line is `RESULT: OK` (exit 0) or `RESULT: UNPARSED n line(s)` (exit 1; the line numbers are named, nothing is skipped silently). `hermes` missing or a usage error: exit 2. Any other failure of `hermes` itself prints `RESULT: ERROR ...` and exits 1.

The tool changes nothing. It prints no environment value, no transport text (a URL can carry a secret) and no HTTP header. It reads `hermes --version`, prints it, and warns (never fails) when it differs from the version the parser was written against (tested against Hermes v0.22.6). Stdlib only.

With `--count-tools` it additionally runs `hermes -p P mcp test <server>` once per distinct server to count tools. That starts the servers and may use the network, so it is off by default and never run by the tests.

How to read the matrix: look for `same-on-everywhere` (candidate: does every profile really need it?), `unused` (candidate for removal) and the per-profile count (the `heavy-on-narrow` row is information, not a judgement). The audit answers "what is on where"; the provisioning table (METHOD A3) answers "what should be on where".

## B2. The size tool: measure your own servers

`tools/mcp-stack/mcpsize.py` connects to one server with the third-party `mcp` client (imported lazily; clear message and exit 2 when missing) and lists its tools.

```bash
python3 -I -B tools/mcp-stack/mcpsize.py --stdio "CMD ARGS" [--json]
python3 -I -B tools/mcp-stack/mcpsize.py --http URL [--header-env NAME] [--json]
```

It prints, per tool and in total: the characters of the name, of the description and of the input-schema JSON (compact JSON, as the measurement did), the characters of the whole tool, the words of the description, and an estimated token count `ceil(characters / 4)`. The formula is printed with every report; the estimate is not a tokenizer count.

`--header-env NAME` reads an Authorization header value from the environment variable NAME (--http only). It lives in memory only and is never printed. Exit 0 on success, 1 when the server cannot be reached or listed (the reason is named; no header and no URL query is echoed), 2 on a usage error or when `mcp` is not installed.

This tool is how an adopter reproduces M1 for their own servers. M1's reference figures (public servers, Hermes v0.22.6, client mcp 2.3.0) are in docs/MEASUREMENTS.md.

## B3. Verify a change, then roll it back

After editing a profile's servers:

1. `hermes -p P mcp list` — confirm the matrix cell is what you intended (`on`, `off` or `-`).
2. `hermes -p P mcp test <server>` — confirm the server connects and reports the tools you expect.
3. Start a new session (or run `/reload mcp`) so the running agent picks up the change ([GROUNDS MCP-5b](GROUNDS.md)).
4. Record it: date, Hermes version, server, profile, previous state, new state, reason.

To roll back, set `enabled` back to its previous value (or restore the previous `tools.include`/`tools.exclude`) and reload. Because `enabled: false` keeps the entry, rollback is re-enabling; because filtering edits names, rollback is restoring the list. Nothing in this project writes your config for you: the change, the check and the rollback are all yours.

## B4. Caveat: a running gateway

A running gateway may keep a session's tool list until restart, so a change made in config can take effect only in new sessions until the gateway restarts; cards and one-shot runs read the config at start. This was not tested here (not measured), and it is stated as such.
