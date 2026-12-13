# Measurements

The three measurements of MCP context cost, with commands, results, controls and non-controls.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

As of 2026-12-13, measured on Hermes v0.22.6, MCP client `mcp` 2.3.0.

Token figures are estimates: `tokens ~ ceil(characters / 4)` — an estimate, not a tokenizer count. The estimator is printed next to every figure.

## Raw data files

Under `data/` (scrubbed before publication: the profile name was removed or replaced with `<profile>`, session ids with `<session>`, the provider plugin name with `<provider>`, home-directory paths were dropped, and the local read-only knowledge-base server's key and port were replaced with `local-knowledge-base` and `<port>`; sizes, counts and the names of public servers are as measured):

| File | What it holds |
|------|---------------|
| `m1_hermes_mcp_test.txt` | `hermes mcp test` output for each server (transport, connect time, tools discovered) |
| `m1_tools.json` | Per-server tool sizes: count, name/description/schema characters, words, `ceil(characters / 4)` estimate; server and tool level |
| `m2_source_reading.md` | How Hermes presents MCP tools (source files and functions, v0.22.6, read-only) |
| `m3_probe.json` | The M3 runs: commands, deferrable counts, `in=`, cache read/write |
| `m3_run1_usage.json` … `m3_run5_usage.json` | Per-run usage (`input_tokens`, `cache_read_tokens`, `cache_write_tokens`, …) |

`data/README.md` describes the scrubbing in full.

## M1 — size of each server's tool list

**Command.** `hermes mcp test <server>` for connect and tool count; `mcpsize.py` (or the equivalent client listing) for per-tool characters, with the MCP client `mcp` 2.3.0.

**Result (characters = JSON of each tool `{"name","description","inputSchema"}`, compact; estimator `ceil(characters / 4)`):**

| Server | Tools | Characters | Words | Est. tokens |
|---|---:|---:|---:|---:|
| context7 | 2 | 5,548 | 462 | ~1,387 |
| grep_app | 2 | 1,643 | 74 | ~411 |
| codegraph | 42 | 42,193 | 2,685 | ~10,549 |
| lsp | 13 | 6,029 | 102 | ~1,508 |
| exa | 4 | 6,747 | 274 | ~1,687 |
| GitHub server | 46 | 49,905 | 1,155 | ~12,477 |
| local read-only knowledge-base server | 5 | 1,329 | 61 | ~333 |
| **Total** | **114** | **113,394** | **4,753** | **~28,349** |

An independent re-count of the 5-tool server's names, descriptions and schemas produced identical figures. All names and counts are facts about public software, dated and versioned (the local server is named "a local read-only knowledge-base server" here and linked to the published library page; see GROUNDS).

**Controls.** One profile. Cold connect per server. Client mcp 2.3.0. Envelope not counted (Hermes adds an `mcp_<server>_` name prefix and wraps in an OpenAI/Anthropic envelope).

**Non-controls.** Connect times (1.0–2.7 s) are reported separately in M3 context; no per-session cost of the unused part was isolated.

## M2 — how Hermes presents MCP tools

**Command.** Hermes source read (v0.22.6, read-only); confirmed by the Hermes log in the M3 runs.

**Result.** By default Hermes does NOT send MCP schemas in full. The documented Tool Search feature (`tools.tool_search.enabled: auto`, `on` or `off`; `auto` currently behaves as `on`; a listing token budget of 4,000; a deferral threshold) replaces every MCP tool by three bridge tools — `tool_search`, `tool_describe`, `tool_call` — with a catalog listing in the bridge description; a tool's full schema is fetched only when the model asks. `off` restores all schemas in full on every request.

**Docs versus behaviour.** The Hermes documentation describes Tool Search as opt-in, with `enabled: auto` as the documented default ([GROUNDS TS-1, TS-2](GROUNDS.md)). On the measured installation it was nonetheless ACTIVE with no `tool_search` key in any config examined: the Hermes log printed "tool_search activated (tier 1)" on every run, and the source function `should_activate` returns true for `auto` whenever any deferrable tool exists ([GROUNDS M2-5, M2-8](GROUNDS.md)). This project cannot tell whether the documentation or the behaviour will change. To see what your own installation does, run `grep 'tool_search activated' ~/.hermes/logs/agent.log | tail -3`. The first lines of that check on the measured installation (session id removed): `2026-12-13 13:17:52,608 INFO tools.tool_search: tool_search activated (tier 1): 5 core/visible tools kept, 133 deferred (~31088 tokens), listing full (budget ~4000 tokens)` and `2026-12-13 13:19:41,650 INFO [session id removed] tools.tool_search: tool_search activated (tier 1): 18 core/visible tools kept, 148 deferred (~37418 tokens), listing full (budget ~4000 tokens)`. Your counts will differ.

Both the Claude subscription route and the plain chat-completions route use the same builder (measured/inferred: source files and functions — `model_tools.py` `get_tool_definitions`; `tools/tool_search.py` `assemble_tool_defs`, `classify_tools`, `is_deferrable_tool_name`, `should_activate`, `listing_token_budget`; `agent/agent_init.py` — source, v0.22.6).

The Hermes log confirms it on every session: "tool_search activated (tier 1): N core/visible tools kept, M deferred (~K tokens), listing full (budget ~4000 tokens)". In the M3 runs: "4 visible, 132 deferred (~30711 tok)" for the all-servers run; "4 visible, 6 deferred (~1530 tok)" for the context7-only run. So full MCP schemas were NOT sent; a ≈4,000-token-capped listing plus the bridge was.

Whether the Hermes documentation describes this feature: **documented**. The Hermes Tool Search page describes the bridge tools, the `enabled`/`on`/`off` setting, `listing_max_tokens: 4000`, and that `off` disables the feature entirely (everything stays eager). (GROUNDS gives each quote with URL, access date 2026-12-13 and a script check.)

**Controls.** Same model, same prompt, the profile configs examined contain no `tool_search` key so the default applies.

**Non-controls.** No measurement of the documentation route vs the chat-completions route separately; both use the same builder (inferred from source, marked inferred).

## M3 — first-call input tokens of one one-shot prompt

**Command.** `hermes -p <profile> -z 'Reply with exactly one word: ok' -t <toolsets> --usage-file m3_runN_usage.json`, five runs, same model, same prompt, cold cache on the first run of each. `<profile>` and session ids are scrubbed to `<profile>` and `<session>`.

**Result (`in=` = first-call input token count from the usage file; includes cache read+write):**

| Run | Command's `-t` | Servers actually in the tool list | Deferrable | in= | cache read | cache write |
|---|---|---|---|---:|---:|---:|
| 1 | `file` | all servers | 132 (~30,711 in full) | 12,113 | 0 | 11,748 |
| 2 | `file,context7` | context7 only | 6 (~1,530 in full) | 7,596 | 0 | 7,231 |
| 3 | `file,github` | GitHub server only | 50 (~13,248 in full) | 9,043 | 0 | 8,678 |
| 4 | `file` (repeat of run 1) | all servers | 132 | 12,113 | 11,748 | 0 |
| 5 | `file,terminal` | all servers + terminal | 133 (~31,088 in full) | 13,074 | 0 | 12,709 |

Each run also made one auxiliary `title_generation` call (379 in), not counted in `in=` above; the sixth run of the budget was not spent.

**Reading.** With deferral on, going from 6 to 132 deferrable tools added about 4,500 first-call input tokens (12,113 − 7,596 = 4,517) — not the ~29,000 that sending them in full would add (~30,711 − ~1,530 = ~29,181). The cost is the catalog listing (capped near 4,000 tokens), then one `tool_describe` round when a tool is used.

**What was NOT obtained.** A true no-MCP baseline, because `-t <non-MCP toolsets>` does NOT exclude MCP servers — naming a server restricts MCP to that server. Runs 1, 4 and 5 carried every MCP tool; only naming a server (context7, github) restricted MCP to that server.

**Also not isolated.** The per-session cost of the unused part was NOT isolated. M3 measures first-call input only.

**Recipe to measure your own.** Run `hermes -p P mcp test` for connect times, note the log line "tool_search activated (tier 1): …", and read the first-call `in=` from the usage file for one prompt with and without a server.

## What the measurements show and do not show

They show: the full-schema sizes of seven servers (M1); that Hermes defers MCP schemas by default and sends a ≈4,000-token-capped listing instead (M2); that with deferral on, adding 126 more deferred tools cost about 4,500 first-call tokens rather than ~29,000 (M3).

They do not show: a true no-MCP baseline (not obtained); the per-session cost of the unused part (not isolated); whether any server improves results (not measured); anything beyond Hermes v0.22.6 on one machine.
