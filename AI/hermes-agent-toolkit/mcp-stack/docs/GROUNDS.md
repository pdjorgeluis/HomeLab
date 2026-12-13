# Grounds

Every outside claim with its source, access date (2026-12-13) and a quote, and every statement about a Hermes command with the command that was run. Quotes were checked against their pages by a script (see the check recipe below); where a quote could not be verified word-for-word the row says "paraphrase" and names the section relied on. What the pages establish is what their authors wrote; none of them measures this project.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

## How to read this page

- **Accessed** is 2026-12-13 (UTC). **Found** is how many times the quote was found on the page by the check on that date.
- **Quote** is a sentence that exists on the page, copied with the page's markup removed. Where the page's text breaks across lines, the quote is joined into one line. In the tables, the characters `<` and `>` inside a quote are written as `&lt;` and `&gt;` so that they display.
- A row proves what the source says. It does not prove the claim is true of your setup, and it does not prove this project's method works. For that, see ADOPTION.md C7.

## How to check a quote yourself

```bash
curl -sL -A "Mozilla/5.0" "<URL>" | python3 -I -B -c 'import sys,re,html
t=re.sub(r"<(script|style)[^>]*>.*?</\1>"," ",sys.stdin.read(),flags=re.S|re.I)
t=html.unescape(re.sub(r"<[^>]*>","",t)).translate({0x2018:39,0x2019:39,0x201c:34,0x201d:34})
t=t.replace("**","").replace("*","")
f=lambda s:" ".join(s.split())
print(f(t).count(f(sys.argv[1])))' "<quote>"
```

The pipeline removes the markup, turns HTML entities into characters, makes typographic apostrophes and quotation marks plain, collapses all whitespace, and counts the quote. It prints 1 or more when the quote is on the page and 0 when it is not. A control, run on 2026-12-13 with the same function: a sentence that is not on the page -> 0.

## Outside pages

### Hermes: MCP (Model Context Protocol)

Page: <https://hermes-agent.nousresearch.com/docs/user-guide/features/mcp> (the Hermes documentation domain redirects; a browser-like `User-Agent` header was used).

| ID | Used for | Source | Accessed | Found | Quote |
|----|----------|--------|----------|-------|-------|
| MCP-1 | METHOD A1: what MCP adds | section "MCP (Model Context Protocol)" | 2026-12-13 | 1 | "MCP lets Hermes Agent connect to external tool servers so the agent can use tools that live outside Hermes itself — GitHub, databases, file systems, browser stacks, internal APIs, and more." |
| MCP-2 | METHOD A1, A4: per-server filtering | section "What MCP gives you" | 2026-12-13 | 1 | "Per-server filtering so you can expose only the MCP tools you actually want Hermes to see" |
| MCP-4 | METHOD A5: keep secrets out of config | section "Runtime `${ENV_VAR}` substitution" | 2026-12-13 | 1 | "Inside a server's `command`, `args`, `url` and `headers`, `${VAR}` placeholders are resolved at server-connect time from environment variables (which include everything in `~/.hermes/.env`)." |
| MCP-4b | METHOD A5 | same section | 2026-12-13 | 1 | "keep a secret out of `config.yaml`" |
| MCP-5 | OPERATIONS B3: disabled is reversible | section "Adding a server from the command line" | 2026-12-13 | 1 | "Hermes offers to save it disabled so you can fix the problem and run `hermes mcp test ` later." |
| MCP-5b | OPERATIONS B3 | same section | 2026-12-13 | 1 | "Start a new session, or run `/reload mcp`, to load a newly added server into a running session." |

### Hermes: Tool Search

Page: <https://hermes-agent.nousresearch.com/docs/user-guide/features/tool-search> (accessed with a browser-like `User-Agent` header).

| ID | Used for | Source | Accessed | Found | Quote |
|----|----------|--------|----------|-------|-------|
| TS-1 | MEASUREMENTS M2, METHOD A4 | section "Tool Search" | 2026-12-13 | 1 | "Tool Search is Hermes' opt-in progressive-disclosure layer for that problem. When activated, MCP and plugin tools are replaced in the model-visible tools array by three bridge tools, and the model loads each specific tool's schema on demand." |
| TS-2 | METHOD A4: the setting and its values | section "Configuration" table | 2026-12-13 | 1 | "enabled: auto # auto (default), on, or off" |
| TS-3 | METHOD A4: off | same table | 2026-12-13 | 1 | "off disables entirely (everything stays eager)" |
| TS-4 | METHOD A4: listing budget | section "Configuration" table | 2026-12-13 | 1 | "listing_max_tokens: 4000" |
| TS-5 | MEASUREMENTS M2: documented | section "Configuration" table | 2026-12-13 | 1 | "off disables entirely (everything stays eager)" |
| TS-6 | METHOD A4: bridge names | section "How it works" | 2026-12-13 | 1 | "tool_search(queries, limit?)" |
| TS-7 | METHOD A4: bridge names | section "How it works" | 2026-12-13 | 1 | "tool_describe(names)" |
| TS-8 | METHOD A4: bridge names | section "How it works" | 2026-12-13 | 1 | "tool_call(calls)" |
| TS-9 | MEASUREMENTS M2: cost framing | section "Trade-offs that don't go away" | 2026-12-13 | 1 | "Tool Search trades a fixed per-turn token cost (the three bridge tool schemas plus the catalog listing) and at least one extra round trip on cold tools (describe → call) for the savings on the deferred schemas." |

### Hermes: Skills System

Page: <https://hermesagent.com/docs/user-guide/features/skills> (redirects from the nousresearch domain).

| ID | Used for | Source | Accessed | Found | Quote |
|----|----------|--------|----------|-------|-------|
| SK-1 | METHOD A3 context: where skills live | section "Skills System" | 2026-12-13 | 1 | "All skills live in `~/.hermes/skills/` — the primary directory and source of truth." |

## M2 source rows (Hermes v0.22.6, read-only)

Paths are relative to the Hermes v0.22.6 source tree. Each row is marked **measured** (confirmed in the Hermes log) or **inferred** (read from source).

| ID | Used for | File | Function or symbol | Mark | What it establishes |
|----|----------|------|--------------------|------|---------------------|
| M2-1 | METHOD A4, MEASUREMENTS M2 | `model_tools.py` | `get_tool_definitions(...)` | inferred | Last step calls `tools.tool_search.assemble_tool_defs(...)` unless `enabled == "off"` |
| M2-2 | METHOD A4 | `tools/tool_search.py` | `assemble_tool_defs` | inferred | Builds the bridge-tool list with the catalog listing |
| M2-3 | METHOD A4 | `tools/tool_search.py` | `classify_tools` | inferred | Sorts tools into deferrable vs kept |
| M2-4 | METHOD A4 | `tools/tool_search.py` | `is_deferrable_tool_name` | inferred | MCP toolsets and plugin tools are deferrable; core tools are not |
| M2-5 | METHOD A4 | `tools/tool_search.py` | `should_activate` | inferred | Any deferrable tool activates; `auto` behaves as `on` |
| M2-6 | METHOD A4 | `tools/tool_search.py` | `listing_token_budget` | inferred | The listing budget |
| M2-7 | METHOD A4 | `agent/agent_init.py` | `agent.tools = agent_tool_surface(...)` | inferred | Both routes assemble through the same builder |
| M2-8 | MEASUREMENTS M2 | `agent.log` (M3 runs) | log line | measured | "tool_search activated (tier 1): 4 core/visible tools kept, 132 deferred (~30711 tokens), listing full (budget ~4000 tokens)" |

## Commands

Each statement in this project about a Hermes command was run; the command and its first lines are quoted here. `<profile>` and `<session>` are scrubbed stand-ins.

- `hermes --version` → `Hermes Agent v0.22.6 (2026.9.24) · stable`
- `hermes profile list` → a table with columns Profile, Model, Gateway, Alias, Distribution (invented stub output; see `tools/mcp-stack/tests/fixtures/fake-hermes.d/profiles.txt`)
- `hermes -p <profile> mcp list` → a table with columns Name, Transport, Tools, Status; rows show `✓ enabled` / `✗ disabled` (invented stub output; see `tools/mcp-stack/tests/fixtures/fake-hermes.d/alpha.list.txt`)
- `hermes -p <profile> mcp test <server>` → `✓ Connected (NNNms)` and `✓ Tools discovered: N` (see `data/m1_hermes_mcp_test.txt` for the real measured examples: context7 1212ms / 2 tools; codegraph 2729ms / 42 tools; local-knowledge-base 947ms / 5 tools; GitHub server 3907ms / 46 tools over HTTP)
- `mcpsize.py --stdio "CMD ARGS"` → a per-tool table: tool, name, desc, schema, total, words, ~tokens, plus a TOTAL row and the estimator line
- `mcpmatrix.py --profiles P1,P2` → a matrix of profiles by servers (`on`, `off` or `-`), then findings each starting `FINDING <kind>:`, ending `RESULT: OK` (see `tools/mcp-stack/example/matrix-output.txt` for the invented example output)
- `python3 -I -B tools/mcp-stack/mcpmatrix.py --hermes tools/mcp-stack/tests/fixtures/fake-hermes --profiles alpha,beta,gamma` → prints the invented matrix and ends `RESULT: OK`
