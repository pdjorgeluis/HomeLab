# Adoption fit (Part C)

What an adopter's agents need to judge whether and how to adopt this proposal. Read this page alone: nothing else is needed to say "adopt fully", "minimal first step" or "do not adopt", with reasons.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

As of 2026-12-13, checked against Hermes v0.22.6.

Nothing on this page asks you to install, create or change anything. mcp-stack is a proposal, never a requirement, and every name, number, threshold and default in it is changeable. If you decide against adopting it, that is a good outcome of reading this page, not a failure.

## How to use this page (steps for an agent)

1. Read C1 to C4 (about five minutes). References such as "GROUNDS MCP-1" or "METHOD.md A4" are citations to other pages, with the point restated here; you do not need to open them to judge fit.
2. Run the read-only commands in C5b, only the ones you need. They change nothing. If you are not sure a command is read-only, do not run it; ask.
3. Fill the decision table in C5a: yes, no, or unknown, each with its evidence. Unknown counts as no, and you say so.
4. Count the yes answers and apply the rule, including the override: do not adopt, minimal first step, or adopt fully.
5. Report in the format of C5c: recommendation first, then the table, the reasons, the unknowns and the first step if there is one.
6. Do not install, scaffold or create anything. The human decides what happens next.

## C1. What the proposal assumes

| # | Assumption | Why it is needed | How to check | If it is false |
|---|------------|------------------|--------------|----------------|
| 1 | You run Hermes | Every command, tool and measurement here is Hermes | `hermes --version` | The documents still describe the idea, but none of the checks apply |
| 2 | More than one profile | Per-profile provisioning only matters when profiles differ | `hermes profile list` | One profile: provision once; the matrix is still useful |
| 3 | A body of MCP servers under consideration | Nothing to choose between if there are no servers | `hermes mcp list` | Little to provision; pushes toward do not adopt |
| 4 | The same topics come up again across sessions or agents | Provisioning pays when a decision is re-made, not once | Ask | One-off setup; minimal first step at most |
| 5 | A human will read and correct what is proposed | The provisioning table and audit need a person to say yes or no | Ask | Much of the structure has no purpose (question 3) |
| 6 | A wrong tool choice would cost something real | Tool surface size and mis-pick are the real costs | Ask | Pushes toward leaving the defaults alone |
| 7 | Knowledge of which server does what is stable for weeks or months | A table that changes daily is not worth keeping | Ask | Pushes toward fewer servers, provisioned narrowly |
| 8 | A simpler thing is already failing in a way you can name | Adopt to fix a named problem, not out of principle | `hermes skills list`; ask | Do not adopt |

How this table relates to the decision table: C5a counts these assumptions as questions. A cell above that says "pushes toward" only lowers the count; only the override in C5a forces "do not adopt".

Smaller assumptions: Python 3.10 or newer for the tools; a Unix-like system (everything was run on Linux only).

## C2. What it costs (from the measurements)

These figures come from M1, M2 and M3, measured on Hermes v0.22.6 on 2026-12-13. Token figures are estimates (`ceil(characters / 4)`), not tokenizer counts; the estimate is printed next to every figure.

### M1 — size of each server's tool list

Characters counted as the JSON of each tool (`{"name","description","inputSchema"}` compact). Source: `data/m1_tools.json`, MCP client `mcp` 2.3.0.

| Server | Tools | Characters | Words | Est. tokens | Kind |
|---|---:|---:|---:|---:|---|
| context7 | 2 | 5,548 | 462 | ~1,387 | measured |
| grep_app | 2 | 1,643 | 74 | ~411 | measured |
| codegraph | 42 | 42,193 | 2,685 | ~10,549 | measured |
| lsp | 13 | 6,029 | 102 | ~1,508 | measured |
| exa | 4 | 6,747 | 274 | ~1,687 | measured |
| GitHub server | 46 | 49,905 | 1,155 | ~12,477 | measured |
| local read-only knowledge-base server | 5 | 1,329 | 61 | ~333 | measured |
| **Total** | **114** | **113,394** | **4,753** | **~28,349** | measured |

The local read-only knowledge-base server's figures were re-counted independently and came out identical. All names and counts are facts about public software, dated and versioned (GROUNDS).

### M2 — how Hermes presents MCP tools

By default Hermes does NOT send MCP schemas in full. The documented Tool Search feature (`tools.tool_search.enabled: auto`, `on` or `off`; `auto` currently behaves as `on`) replaces every MCP tool by three bridge tools — `tool_search`, `tool_describe`, `tool_call` — with a catalog listing in the bridge description; a tool's full schema is fetched only when the model asks ([GROUNDS TS-1, TS-2](GROUNDS.md)). `off` restores all schemas in full on every request ([GROUNDS TS-5](GROUNDS.md)). The listing budget is `listing_max_tokens: 4000` ([GROUNDS TS-4](GROUNDS.md)). Both the Claude subscription route and the plain chat-completions route use the same builder (source files and functions, measured/inferred: `model_tools.py` `get_tool_definitions`, `tools/tool_search.py` `assemble_tool_defs`, `classify_tools`, `is_deferrable_tool_name`, `should_activate`, `listing_token_budget`; source, v0.22.6). The Hermes log confirms it on every session: "tool_search activated (tier 1): N core/visible tools kept, M deferred (~K tokens), listing full (budget ~4000 tokens)" ([GROUNDS M2-1](GROUNDS.md)). Whether the Hermes documentation describes this feature: documented ([GROUNDS TS-2](GROUNDS.md)).

**Docs versus behaviour.** The Hermes documentation describes Tool Search as opt-in, with `enabled: auto` as the documented default ([GROUNDS TS-1, TS-2](GROUNDS.md)). On the measured installation it was nonetheless ACTIVE with no `tool_search` key in any config examined: the Hermes log printed "tool_search activated (tier 1)" on every run, and the source function `should_activate` returns true for `auto` whenever any deferrable tool exists ([GROUNDS M2-5, M2-8](GROUNDS.md)). This project cannot tell whether the documentation or the behaviour will change. To see what your own installation does, run `grep 'tool_search activated' ~/.hermes/logs/agent.log | tail -3`.

### M3 — first-call input tokens of one one-shot prompt

Same model, same prompt, cold cache on the first run of each; five runs. Source: `data/m3_probe.json`, `data/m3_run*_usage.json`. `in=` is the first-call input token count from the usage file.

| Run | Servers actually in the tool list | Deferrable | in= | cache read | cache write |
|---|---|---|---:|---:|---:|
| 1 | all servers | 132 (~30,711 in full) | 12,113 | 0 | 11,748 |
| 2 | context7 only | 6 (~1,530 in full) | 7,596 | 0 | 7,231 |
| 3 | GitHub server only | 50 (~13,248 in full) | 9,043 | 0 | 8,678 |
| 4 | repeat of run 1 | 132 | 12,113 | 11,748 | 0 |
| 5 | all servers + terminal | 133 (~31,088 in full) | 13,074 | 0 | 12,709 |

Reading: with deferral on, going from 6 to 132 deferrable tools added about 4,500 first-call input tokens (12,113 − 7,596 = 4,517) — not the ~29,000 that sending them in full would add (~30,711 − ~1,530 = ~29,181). The cost is the catalog listing (capped near 4,000 tokens), then one `tool_describe` round when a tool is used.

What was NOT obtained: a true no-MCP baseline, because `-t <non-MCP toolsets>` does NOT exclude MCP servers — naming a server restricts MCP to that server. The per-session cost of the unused part was NOT isolated.

### Honest conclusion

With the default setting, the context cost of an extra server is modest and grows slowly: about 4,500 tokens for 126 more deferred tools. The stronger reasons to provision per profile are (1) the size of the tool surface — what a model can reach and may mis-pick, (2) key exposure — a remote server receives what is sent to it, and (3) startup cost of local servers — npx processes started per session (measured connect times 1.0–2.7 s in `hermes mcp test`). Turning `tool_search` off would make the full-schema numbers the real per-request cost (~30,000 tokens for all 114 tools).

The recipe to measure your own setup: run `hermes -p P mcp test` for connect times, note the log line "tool_search activated (tier 1): ...", and read the first-call `in=` from the usage file for one prompt with and without a server.

## C3. When per-profile provisioning helps and when it does not

| Situation | Helps? | Why |
|-----------|--------|-----|
| Several profiles with different work (code, review, ops, docs) | Yes | Each profile gets only the servers it needs; the matrix shows the drift |
| One agent, one profile | No | Per-profile provisioning has nothing to provision between; one list is fine |
| A big server (codegraph: 42 tools) used by one profile | Yes | Filter it to an allowlist for the profiles that need it, off elsewhere |
| A remote server that needs a key | Yes | The key goes to that server; give it only to profiles that need it |
| A local server nobody starts | Yes | `enabled: false` keeps the entry, removes the startup cost |
| Servers added and never reviewed | No value yet | Audit first (B1); provisioning without an audit is guesswork |

## C4. Alternatives, and when each is better

An honest comparison. Each option below is a reasonable choice, and for some setups the better one.

| Option | Better when | Weaker when | Costs |
|--------|-------------|-------------|-------|
| A skill that calls a CLI tool | The job is one command, already on the machine | The job needs many calls, state, or a live service | Almost nothing; no MCP surface at all |
| Built-in toolsets (Hermes's own tools) | The job is file, search, terminal, memory work | The job is outside Hermes's built-ins | Nothing to provision |
| A plugin | You want a native Hermes tool maintained with Hermes | You want an external service's exact tool set | Plugin upkeep; not measured here |
| One shared list for everyone | One profile, or all profiles do the same work | Profiles differ; one profile's tools leak into another's context | The full surface in every session; mis-pick risk |

How they combine: they are not exclusive. Built-in toolsets plus a carefully provisioned MCP list is a natural pair.

What mcp-stack adds over doing nothing: the audit tool, the size tool, the two skills, the measured cost figures, and the decision table. Whether those are worth having is exactly what the decision table is for.

## C5. The decision table and the read-only inspection list

### C5a. The table: eight yes/no questions

Answer each question yes or no from what you can observe. If you cannot observe it, ask the human; if you still cannot, write "unknown", which counts as no. A yes favours adopting.

| # | Question | Observe or ask |
|---|----------|----------------|
| 1 | Do you run more than one Hermes profile? | `hermes profile list` |
| 2 | Is there more than one MCP server under consideration? | `hermes mcp list` |
| 3 | Do profiles do different work, so they need different servers? | Ask; look at the matrix (B1) |
| 4 | Would a wrong tool choice cost something real (mis-pick, key exposure)? | Ask |
| 5 | Is there a human who will read and correct the provisioning table? | Ask |
| 6 | Do servers change slowly enough that a table stays true for weeks? | Ask; count recent config changes |
| 7 | Is at least one server big enough that its full schema matters (hundreds of tools, or tens of thousands of characters)? | `mcpsize.py` on each server; compare with M1 |
| 8 | Is a simpler thing (one list, built-in toolsets only, a skill-plus-CLI) already failing in a way you can name? | Ask; `hermes skills list` |

**Recommendation.** Count the yes answers.

| Yes answers | Recommendation | What it means |
|-------------|----------------|---------------|
| 0 to 3 | Do not adopt | The upkeep will cost more than it returns. One list, or built-ins only, is the better start |
| 4 to 6 | Minimal first step | Ladder step 1 (audit), optionally step 2 (write the provisioning table). Answer the table again after a month or ten servers |
| 7 or 8 | Adopt fully | A fair fit. Still add it one ladder step at a time (C6), not all at once |

**Override.** The answer is "do not adopt", whatever the count, if question 1 is no (one profile: nothing to provision between), if question 5 is no (nobody to keep the table), or if questions 3 and 8 are both no (all profiles the same, and nothing failing).

These thresholds are defaults. A person may weigh the questions differently; if so, use theirs and say that you did.

### C5b. The read-only inspection list

| Command | What it shows | Helps answer |
|---------|---------------|--------------|
| `hermes --version` | Hermes version | context |
| `hermes profile list` | The profiles on this machine | 1 |
| `hermes -p P mcp list` | The servers of profile P, on or off | 2, 3 |
| `python3 -I -B tools/mcp-stack/mcpmatrix.py --profiles P1,P2` | The matrix and findings (audit tool) | 3 |
| `python3 -I -B tools/mcp-stack/mcpsize.py --stdio "CMD ARGS"` | One server's tool-list size (needs `mcp`) | 7 |
| `hermes skills list` | Which skills exist | 8 |
| `hermes mcp test <server>` | Whether a server connects and reports tools | 7 (context) |

Each command was run while writing this page; the command and its first lines are in GROUNDS, section "Commands". None of them creates, installs, edits, moves or deletes anything.

### C5c. The report to write

1. **Recommendation:** `do not adopt`, `minimal first step` or `adopt fully`, as the first line.
2. **The table:** each question, yes / no / unknown, and the evidence (the command, or "asked").
3. **The count** and the rule that produced the recommendation, including any override.
4. **Reasons:** two or three sentences naming the questions that decided it.
5. **Unknowns:** what you could not observe, and the one question to ask for each.
6. **If not "do not adopt":** the first step, what it changes, how to undo it, what could break (C6), and any precondition from C1 that is not yet met.
7. **One honest sentence:** this is a heuristic; nothing here measures the benefit; the project was tested on Hermes only.

### C5d. Three worked judgments (invented setups)

**Setup A.** One agent, one profile, three MCP servers, all small. Answers: 1 no, 2 yes, 3 no, 4 no, 5 yes, 6 yes, 7 no, 8 no. Count: 3 yes, and question 1 is no. **Do not adopt**, by count and by override. Reasons: one profile, nothing recurring, no named failure. Keep one list.

**Setup B.** Three profiles (docs, code, review), six servers including codegraph (42 tools) and the GitHub server (46 tools). A wrong GitHub pick would expose a token. Answers: 1 yes, 2 yes, 3 yes, 4 yes, 5 yes, 6 yes, 7 yes, 8 unknown (no named failure; counts as no). Count: 7 yes, no override. **Adopt fully**, one step at a time (C6). Reasons: several profiles, different work, a big surface, a key-bearing server, and a keeper.

**Setup C.** One profile, one small server, no recurring questions, nothing failing. Answers: 1 no, 2 no, 3 no, 4 no, 5 yes, 6 yes, 7 no, 8 no. Count: 2 yes. **Do not adopt**. Reasons: little to provision and nothing to fix.

## C6. The ladder: a minimal first step and the increments

Each step says what it changes, how to undo it and what could break. All numbers are defaults. After every step you may stop; a step is only worth keeping if it earned its cost.

| Step | What it adds | What it changes | How to undo | What could break |
|------|--------------|-----------------|-------------|------------------|
| **0. Assess** | Nothing; you read this page and fill the table (or load `mcp-fit`) | Nothing | Nothing to undo | Nothing |
| **1. Audit (read-only)** | `mcpmatrix.py` over your profiles; the matrix and findings | Nothing on disk; you now know what is on where | Nothing to undo | None (read-only) |
| **2. Write the provisioning table** | A table, one row per profile, one column per server, each cell `on`/`off` plus a reason (template: `tools/mcp-stack/templates/provisioning-table.md`) | A written decision; nothing in Hermes config yet | Delete the table | A reason written badly ages poorly; review it |
| **3. Switch off what a profile never uses** | Set `enabled: false` for those cells; start a new session (or `/reload mcp`) | Fewer tools in those profiles' sessions | Set `enabled` back | A profile suddenly lacks a tool it needed; re-enable |
| **4. Filter big servers to allowlists** | `tools.include` (or `tools.exclude` for large surfaces) for the big servers | Only named tools reach the agent | Restore the full list | A tool you forgot is missing; add it |
| **5. Tokens to environment variables** | `${VAR}` references in the server entry; the token lives in `~/.hermes/.env`, not the config | No secret in the config file or the repo | Put the literal back (not recommended) | A rotated token breaks the server until updated |
| **6. Measure** | `mcpsize.py` per server; first-call `in=` from the usage file; connect times from `hermes mcp test` | You know your own cost, not ours | Nothing to undo | Your numbers differ from M1; use yours |

**Minimal and full, in terms of the ladder.** Both start with step 1. "Minimal first step" means: do step 1, optionally step 2, then stop and answer the table again. "Adopt fully" means: plan to go through steps 1 to 6 over time, one step at a time and re-answering the table along the way.

## C7. Honest limits

- **Tested on Hermes v0.22.6 only.** Other targets follow the vendors' documented conventions and are untested. Hermes changes; check GROUNDS before you rely on a detail.
- **Token figures are estimates.** `ceil(characters / 4)` is not a tokenizer count; your model's real count will differ.
- **No true no-MCP baseline.** `-t <non-MCP toolsets>` does NOT exclude MCP servers; naming a server restricts MCP to that server.
- **One machine.** Connect times 1.0–2.7 s and all token figures come from one machine on one day.
- **Effect on a live gateway session not tested.** A running gateway may keep a session's tool list until restart (B4).
- **The per-session cost of the unused part was NOT isolated.** M3 measures first-call input, not what an idle server costs across a whole session.
- **No measured benefit.** Nothing here measures that per-profile provisioning improves results in any setup. The method comes from first principles and the measurements are cost figures only.
- **The numbers are defaults.** 4,000 tokens, `auto`/`on`/`off`, the ladder steps, the 0–3 / 4–6 / 7–8 thresholds. Change any of them.
- **The decision table is a heuristic.** It weights every question equally. A person may reasonably weigh them differently.
