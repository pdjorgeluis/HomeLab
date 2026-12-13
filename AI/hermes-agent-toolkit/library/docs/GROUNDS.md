# Grounds

**Abstract.** This page lists every outside claim the project relies on, with the page it comes from, the date the page was read (2026-12-13) and a sentence quoted from it, and every statement about a Hermes command with the command that was run and its first lines. 56 quotes were checked against their pages by a script, and all 56 were found. What the pages establish is what their authors wrote; none of them measures this project. Where a needed statement could not be quoted, the row says "paraphrase" and names the page section instead, and one claim (whether the stock `llm-wiki` skill ships with Hermes) could not be settled and is reported as such.

As of 2026-12-13, checked against Hermes v0.22.6. Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

## How to read this page

- **Accessed** is the date the page was read: 2026-12-13 (UTC). **Found** is how many times the quote was found on the page by the check below on that date.
- **Quote** is a sentence that exists on the page, copied with the page's markup removed. Where the page's text breaks across lines, the quote is joined into one line. In the tables, the characters `<` and `>` inside a quote are written as `&lt;` and `&gt;` so that they display.
- The idea file is a public gist. Its address below is the page; the check read the same text from its raw address, `https://gist.githubusercontent.com/karpathy/442a6bf555914893e9891c11519de94f/raw/llm-wiki.md`, with the markdown emphasis marks (`*`) removed, because they are not part of what a reader sees.
- The Hermes documentation addresses used here, `https://hermes-agent.nousresearch.com/docs/...`, redirect to `https://hermesagent.com/docs/...`. A plain command-line download of the Hermes documentation was, in an earlier project of this toolkit, answered with a bot-check page (HTTP 403, "Vercel Security Checkpoint"), and the pages here were first read with a browser-capable fetch tool. When the checks below were run, a download that sends a browser-like `User-Agent` header was answered with the pages (HTTP 200 after the redirect). That may not hold for you; if you get a bot-check page, every count will be 0, and the right way to check is to open the page in a browser and use find (Ctrl+F) for the quote, or for its first few words and then its last few words, because a quote can be split by markup.
- A row proves what the source says. It does not prove the claim is true of your setup, and it does not prove this project's method works. For that, see [ADOPTION.md](ADOPTION.md) C7.

## How to check a quote yourself

```bash
curl -sL -A "Mozilla/5.0" "<URL>" | python3 -I -B -c 'import sys,re,html
t=re.sub(r"<(script|style)[^>]*>.*?</\1>"," ",sys.stdin.read(),flags=re.S|re.I)
t=html.unescape(re.sub(r"<[^>]*>","",t)).translate({0x2018:39,0x2019:39,0x201c:34,0x201d:34})
f=lambda s:" ".join(s.split())
print(f(t).count(f(sys.argv[1])))' "<quote>"
```

The pipeline removes the markup, turns HTML entities into characters, makes typographic apostrophes and quotation marks plain, collapses all whitespace, and counts the quote. It prints 1 or more when the quote is on the page and 0 when it is not. For the idea file, use its raw address and add `.replace("*","")` after `sys.stdin.read()`. A control, run on 2026-12-13 with the same function on the hooks page: a sentence that is not on the page -> 0.

The check script that produced the "Found" column kept each page in a file, fetched once, and ran exactly this normalisation on the page and on each quote. The pages change; a 0 or a failed find later means the page changed, not necessarily that the row was wrong.

## Outside pages
### The idea file

Page: <https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f>.

| ID | Used for | Source | Accessed | Found | Quote |
|----|----------|--------|----------|-------|-------|
| K1 | ADOPTION C4: what retrieval over raw documents does | section "The core idea" | 2026-12-13 | 1 | "This works, but the LLM is rediscovering knowledge from scratch on every question." |
| K2 | METHOD A1, ADOPTION C3: compile once, keep current | section "The core idea" | 2026-12-13 | 1 | "The knowledge is compiled once and then kept current, not re-derived on every query." |
| K3 | METHOD A1: raw sources are immutable | section "Architecture" | 2026-12-13 | 1 | "These are immutable — the LLM reads from them but never modifies them." |
| K4 | METHOD A1: the schema file | section "Architecture" | 2026-12-13 | 1 | "This is the key configuration file — it's what makes the LLM a disciplined wiki maintainer rather than a generic chatbot." |
| K5 | OPERATIONS B1: ingest one source at a time | section "Operations" (Ingest) | 2026-12-13 | 1 | "Personally I prefer to ingest sources one at a time and stay involved" |
| K6 | ADOPTION C2: how far the index goes | section "Indexing and logging" | 2026-12-13 | 1 | "This works surprisingly well at moderate scale (~100 sources, ~hundreds of pages) and avoids the need for embedding-based RAG infrastructure." |
| K7 | METHOD A1: the log | section "Indexing and logging" | 2026-12-13 | 1 | "It's an append-only record of what happened and when" |
| K8 | OPERATIONS B2: filing a good answer back | section "Operations" (Query) | 2026-12-13 | 1 | "good answers can be filed back into the wiki as new pages." |
| K9 | ADOPTION C2: why an agent keeps it | section "Why this works" | 2026-12-13 | 1 | "Humans abandon wikis because the maintenance burden grows faster than the value." |
| K10 | ADOPTION C2: how many pages one source touches | section "Operations" (Ingest) | 2026-12-13 | 1 | "A single source might touch 10-15 wiki pages." |
| K11 | ADOPTION C2, C4: search as the wiki grows | section "Optional: CLI tools" | 2026-12-13 | 1 | "at small scale the index file is enough, but as the wiki grows you want proper search." |
| K12 | ADOPTION C2: the pattern is modular | section "Note" | 2026-12-13 | 1 | "Everything mentioned above is optional and modular — pick what's useful, ignore what isn't." |

### Hermes: shell hooks

Page: <https://hermes-agent.nousresearch.com/docs/user-guide/features/hooks>.

| ID | Used for | Source | Accessed | Found | Quote |
|----|----------|--------|----------|-------|-------|
| HK1 | SERVER: hooks are declared in config.yaml | section "Shell Hooks" | 2026-12-13 | 1 | "Declare shell-script hooks in your agent's config.yaml and Hermes will run them as subprocesses whenever the corresponding plugin-hook event fires" |
| HK2 | SERVER: what pre_llm_call does with returned context | section "pre_llm_call" | 2026-12-13 | 1 | "Fires once per turn, before the tool-calling loop begins. All valid callback returns are aggregated in plugin order and injected into the current turn's user message." |
| HK3 | SERVER: the payload carries event fields under extra | section "Shell Hooks", JSON wire protocol | 2026-12-13 | 1 | "The extra dict carries all event-specific kwargs (user_message, conversation_history, child_role, duration_ms, …)." |
| HK4 | SERVER: the shape a script prints to inject context | section "Shell Hooks", JSON wire protocol | 2026-12-13 | 1 | "{"context": "Today is Friday, 2026-04-17"}" |
| HK5 | SERVER: the per-entry timeout | section "Shell Hooks", configuration | 2026-12-13 | 1 | "Optional; default 60, capped at 300" |
| HK6 | SERVER: the command is not run through a shell | section "Shell Hooks", configuration | 2026-12-13 | 1 | "runs via shlex.split, shell=False" |
| HK7 | SERVER: the consent model | section "Shell Hooks", Consent model | 2026-12-13 | 1 | "Each unique (event, command) pair prompts the user for approval the first time Hermes sees it, then persists the decision to ~/.hermes/shell-hooks-allowlist.json." |
| HK8 | SERVER: hook errors do not crash the agent | section "Hooks" overview | 2026-12-13 | 1 | "Hook callback errors are isolated and logged rather than crashing the agent." |
| HK9 | SERVER: tool fields are null for pre_llm_call | section "Shell Hooks", JSON wire protocol | 2026-12-13 | 1 | "tool_name and tool_input are null for non-tool events (pre_llm_call, subagent_stop, session lifecycle)." |
| HK10 | SERVER: user_message can be a list | section "pre_llm_call" | 2026-12-13 | 1 | "A multimodal turn (image or other attachment) is the list of content parts, exactly as sent" |
| HK11 | SERVER: the first-turn flag is a documented field | section "pre_llm_call" | 2026-12-13 | 1 | "user_message: str, conversation_history: list, is_first_turn: bool" |
| HK12 | SERVER: consent follows the command text, not the script | section "Shell Hooks", Consent model | 2026-12-13 | 1 | "The allowlist keys on the exact command string, not the script's hash, so editing the script on disk does not invalidate consent." |
| HK13 | SERVER: failures of a shell hook are fail-open by default | section "Shell Hooks", JSON wire protocol | 2026-12-13 | 1 | "Except for pre_tool_call exit code 2 described below, malformed JSON, ordinary non-zero exit codes, and timeouts fail open by default: they log a warning but do not abort the agent loop." |
| HK14 | SERVER: empty output from a shell hook is accepted | section "Shell Hooks", JSON wire protocol | 2026-12-13 | 1 | "Silent no-op — any empty / non-matching output is fine:" |
| HK15 | SERVER: the default is fail-open | section "Shell Hooks", Fail-open vs fail-closed | 2026-12-13 | 1 | "By default shell hooks fail open: a spawn error, timeout, or unparseable stdout logs a warning and the action proceeds." |
| HK16 | SERVER: `pre_llm_call` fires once per user turn, not once per model call | section "pre_llm_call" | 2026-12-13 | 1 | "Fires once per run_conversation() call (i.e. once per user turn), not once per API call within the tool loop." |
| HK17 | SERVER: injected context goes into the user message, not the system prompt | section "pre_llm_call" | 2026-12-13 | 1 | "Where context is injected: Always the user message, never the system prompt. This preserves the prompt cache — the system prompt stays identical across turns, so cached tokens are reused." |
| HK18 | SERVER: the injected context may be stored with the turn | section "pre_llm_call" | 2026-12-13 | 1 | "For replay and prompt-cache stability, Hermes may persist the exact API-bound message, including plugin-injected context, in the row's api_content sidecar." |
| HK19 | SERVER: what `hermes hooks doctor` checks | section "The hermes hooks CLI" | 2026-12-13 | 1 | "For every configured hook: check exec bit, allowlist status, mtime drift, JSON output validity, and rough execution time" |
| HK20 | SERVER: only a foreground chat asks for consent | section "Shell Hooks", Consent model | 2026-12-13 | 1 | "Only a foreground hermes chat (or hermes rl) ever asks." |
| HK21 | SERVER: a shell hook runs with the user's credentials | section "Shell Hooks", Security | 2026-12-13 | 1 | "Shell hooks run with your full user credentials — same trust boundary as a cron entry or a shell alias." |
| HK22 | SERVER: when a removed or changed hook takes effect on a gateway | section "Shell Hooks", Consent model | 2026-12-13 | 1 | "A change to an agent's allowlist or hooks: block (an approval, hermes hooks revoke, an edit) also takes effect within about 30 seconds without any session opening" |

### Hermes: MCP servers

Page: <https://hermes-agent.nousresearch.com/docs/user-guide/features/mcp>.

| ID | Used for | Source | Accessed | Found | Quote |
|----|----------|--------|----------|-------|-------|
| MC1 | SERVER: MCP support is part of the install | section "Quick start" | 2026-12-13 | 1 | "MCP support ships with the standard install — no extra step needed." |
| MC2 | SERVER: how an HTTP server is described | section "HTTP servers" | 2026-12-13 | 1 | "HTTP MCP servers are remote endpoints Hermes connects to directly." |
| MC3 | SERVER: the shape of an HTTP entry | section "HTTP servers" | 2026-12-13 | 1 | "remote_api: url: "https://mcp.example.com/mcp"" |
| MC4 | SERVER: tool names are prefixed | section "Tool naming" | 2026-12-13 | 1 | "Hermes prefixes MCP tools so they do not collide with built-in names:" |
| MC5 | SERVER: exposing fewer tools | section "Filtering tools" | 2026-12-13 | 1 | "Only those MCP server tools are registered." |

### Hermes: skills and the stock llm-wiki skill

Page: <https://hermes-agent.nousresearch.com/docs/user-guide/skills/optional/research/research-llm-wiki>.

| ID | Used for | Source | Accessed | Found | Quote |
|----|----------|--------|----------|-------|-------|
| SK1 | METHOD, ADOPTION C4: how the stock skill is listed | page header, "Skill metadata" | 2026-12-13 | 1 | "Optional — install with hermes skills install official/research/llm-wiki" |
| SK2 | TARGETS: what the stock skill is | page header | 2026-12-13 | 1 | "Karpathy's LLM Wiki: build/query interlinked markdown KB." |
| SK3 | METHOD A1: the orientation ritual | section "Resuming an Existing Wiki" | 2026-12-13 | 1 | "When the user has an existing wiki, always orient yourself before doing anything:" |
| SK4 | METHOD A2: the stock lint is a list of steps for the agent | section "Core Operations", Lint | 2026-12-13 | 1 | "Source drift: For each file in raw/ with a sha256: frontmatter, recompute the hash and flag mismatches." |
| SK5 | METHOD A2, OPERATIONS B1: the stock ingest conversation can be skipped | section "Core Operations", Ingest | 2026-12-13 | 1 | "(Skip this in automated/cron contexts — proceed directly.)" |
| SK6 | OPERATIONS B1: the stock skill asks before a large ingest | section "Pitfalls" | 2026-12-13 | 1 | "Ask before mass-updating — if an ingest would touch 10+ existing pages, confirm the scope with the user first." |
| SK7 | METHOD A2, OPERATIONS B1: the stock skill describes batch ingest | section "Working with the Wiki" | 2026-12-13 | 1 | "When ingesting multiple sources at once, batch the updates:" |
| SK9 | ADOPTION C6: where the stock skill looks for the wiki | section "Wiki Location" | 2026-12-13 | 1 | "Set via WIKI_PATH environment variable" |

### Hermes: skills in general

Page: <https://hermes-agent.nousresearch.com/docs/user-guide/features/skills>.

| ID | Used for | Source | Accessed | Found | Quote |
|----|----------|--------|----------|-------|-------|
| SK8 | TARGETS: where skills live | opening section | 2026-12-13 | 1 | "All skills live in ~/.hermes/skills/ — the primary directory and source of truth." |
| SK10 | ADOPTION C4: the bundled-skill catalog | section "Starting with a blank slate" | 2026-12-13 | 1 | "By default every agent is seeded with the bundled skill catalog, and each hermes update adds any newly bundled skills." |

### Hermes: memory

Page: <https://hermes-agent.nousresearch.com/docs/user-guide/features/memory>.

| ID | Used for | Source | Accessed | Found | Quote |
|----|----------|--------|----------|-------|-------|
| ME1 | ADOPTION C4: what built-in memory is | opening section | 2026-12-13 | 1 | "Hermes Agent has bounded, curated memory that persists across sessions." |
| ME2 | ADOPTION C4: the size of the agent's notes | section "How It Works" | 2026-12-13 | 1 | "2,200 chars (~800 tokens)" |
| ME3 | ADOPTION C4: memory does not compact itself | section "How It Works" | 2026-12-13 | 1 | "Memory does not auto-compact: when a write would exceed the limit, the memory tool returns an error instead of silently dropping entries." |
| ME4 | ADOPTION C4: the size of the user profile | section "How It Works" | 2026-12-13 | 1 | "1,375 chars (~500 tokens)" |

### Install locations (TARGETS)

| ID | Used for | Source | Accessed | Found | Quote |
|----|----------|--------|----------|-------|-------|
| T2 | TARGETS, Claude Code: personal skills | &lt;https://code.claude.com/docs/en/skills&gt;, section on creating a skill | 2026-12-13 | 2 | "Personal skills are available across all your projects." |
| T3 | TARGETS, Codex: the home instruction file | &lt;https://learn.chatgpt.com/docs/agent-configuration/agents-md&gt;, section "Global scope" | 2026-12-13 | 1 | "In your Codex home directory (defaults to ~/.codex, unless you set CODEX_HOME), Codex reads AGENTS.override.md if it exists. Otherwise, Codex reads AGENTS.md." |
| T4 | TARGETS, OpenCode: the global instruction file | &lt;https://opencode.ai/docs/instructions/&gt;, section on placing AGENTS.md | 2026-12-13 | 1 | "OpenCode loads the global file followed by every AGENTS.md from the current workspace directory toward the home directory." |

## Paraphrase rows

These rows rest on statements that could not be quoted as one sentence, so they are marked paraphrase and point to the page section.

| ID | Used for | Source | Accessed | What the pages say (paraphrase) |
|----|----------|--------|----------|---------------------------------|
| PP1 | ADOPTION C4 and C7, METHOD, TARGETS: does the stock `llm-wiki` skill ship with Hermes? **Not settled** | The skill's page (SK1, SK2), the skills page (SK10), and the commands V4b and V5 | 2026-12-13 | The Hermes documentation lists `llm-wiki` under *optional* skills, with an install command and version 2.2.0 (SK1). Its skills page says every agent is "seeded with the bundled skill catalog" (SK10). On the installation used for this project, `hermes skills list` shows `llm-wiki` with Source `builtin` and Status `enabled` (V4b), and `hermes skills inspect llm-wiki` previews version 2.1.0 from the official catalog (V5). These do not agree on whether the skill is bundled or optional, nor on the version. The project therefore says: check with `hermes skills list` |
| PP2 | METHOD A1, A2 table: what the stock skill already has, and what it does not state | The skill's page, the full `SKILL.md` it reproduces | 2026-12-13 | The "already has" rows paraphrase sections of that page: the three layers; the orientation reads (SK3); frontmatter; raw frontmatter with a body-only hash; a tag taxonomy; page thresholds; an update policy; a lint list that includes source drift (SK4); ingest with a takeaways conversation that may be skipped in automated runs (SK5) and batch ingest (SK7). The "not stated" rows are negative claims, so they were checked by counting words on the page (lower-case, whole page text): "untrusted": 0, "_meta/audit": 0, "audit lane": 0, "tangent": 0, "mirror": 0, "authoritative": 0, "live home": 0, "record zone": 0. A count of 0 means the word is not on the page; the rows say "not stated", not "not done" |
| PP3 | SERVER: an HTTP MCP server on 127.0.0.1 uses the same `url:` form | The MCP page, section "HTTP servers" (MC2, MC3) | 2026-12-13 | The page describes HTTP servers as remote endpoints and shows a `url:` entry; it does not say that an address on the same machine is handled differently, and no page was found that says it is not. In an isolated Hermes home, `hermes mcp test` connected to the server through such an entry (V27). Not tried in a live chat session |
| PP4 | OPERATIONS B3, SERVER: Hermes's handling of a failing shell hook | The hooks page (HK8) | 2026-12-13 | The page says hook callback errors are isolated and logged (HK8). It was not read as promising that a shell hook that exits non-zero or prints nothing is silently skipped; the project's hook is written to print nothing and exit 0 in every failure case, so it does not depend on that |

## Commands

Each statement in the documents about a Hermes command, or about a read-only command listed for the decision table, was checked by running it on 2026-12-13, on the installation described by V1. Below, each command is shown with its exit status and its first lines (or, where the output is a table or a long help text, only the lines that carry the point). Paths under the home folder are shown as `~`. `DIR` stands for a folder; the commands marked with it were run on `tools/library/example/library`. Commands that change something were not run against the real setup: `hermes mcp add`, `hermes mcp remove`, `hermes hooks revoke`, `hermes skills install` (only its `--help`) and every `systemctl` verb. Where the documents mention one of these, they say so. `hermes mcp list`, `hermes mcp test`, `hermes hooks list`, `hermes hooks doctor` and `hermes hooks test` were run, but only in an isolated Hermes home (V25 to V31: the variable `HERMES_HOME` pointed at a scratch folder holding a one-entry configuration, and the checksum of the real configuration file was the same before and after).

**V1.** ADOPTION C5b: Hermes version.

```text
$ hermes --version
(exit 0)
Hermes Agent v0.22.6+1.g2323c4b.dirty (2026.9.24) · stable · local 2323c4b86e2e
```

**V2.** ADOPTION C5b, TARGETS: skills subcommands.

```text
$ hermes skills --help
(exit 0)
usage: hermes skills [-h]
                     {trust,untrust,browse,search,install,inspect,list,check,update,audit,uninstall,reset,list-modified,diff,opt-out,opt-in,repair-official,publish,snapshot,tap,config} ...

```

**V3.** SERVER, ADOPTION C5b: MCP subcommands (add, remove, list, test).

```text
$ hermes mcp --help
(exit 0)
usage: hermes mcp [-h]
                  {add,remove,rm,list,ls,test,configure,config,login,reauth,picker,catalog,install} ...

Manage MCP server connections. MCP servers provide additional tools via the
```

**V4.** ADOPTION C5b: the installed skills table, and the stock skill's row.

```text
$ hermes skills list
(exit 0)
                                Installed Skills
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━┓
┃ Name                          ┃ Category     ┃ Source   ┃ Trust    ┃ Status  ┃
```

**V4b.** ADOPTION C4, C7: the stock skill's row in that table.

```text
$ hermes skills list | grep llm-wiki
(exit 0)
│ llm-wiki                      │ research     │ builtin  │ builtin  │ enabled │
```

**V5.** ADOPTION C5b, C7: a preview of the stock skill.

```text
$ hermes skills inspect llm-wiki
(exit 0)
Resolving 'llm-wiki'...
Resolved to: official/research/llm-wiki (official catalog)

╭────────────────────────────── Skill: llm-wiki ───────────────────────────────╮
│ Name: llm-wiki                                                               │
│ Description: Karpathy's LLM Wiki: build/query interlinked markdown KB.       │
│ Source: official                                                             │
│ Trust: official                                                              │
│ Identifier: official/research/llm-wiki                                       │
│ Tags: wiki, knowledge-base, research, notes, markdown, rag-alternative       │
╰──────────────────────────────────────────────────────────────────────────────╯
╭────────────────────────────── SKILL.md Preview ──────────────────────────────╮
│ ---                                                                          │
│ name: llm-wiki                                                               │
│ description: "Karpathy's LLM Wiki: build/query interlinked markdown KB."     │
│ version: 2.1.0                                                               │
│ author: Hermes Agent                                                         │
│ license: MIT                                                                 │
```

**V6.** ADOPTION C5b: configured MCP servers (only the heading is shown).

```text
$ hermes mcp list
(exit 0)

  MCP Servers:
```

**V7.** ADOPTION C5b: configured shell hooks (only the heading is shown).

```text
$ hermes hooks list
(exit 0)
Configured shell hooks (1 total):
```

**V8.** SERVER: hook subcommands (list, test, revoke, doctor).

```text
$ hermes hooks --help
(exit 0)
usage: hermes hooks [-h] {list,ls,test,revoke,remove,rm,doctor} ...

Inspect shell-script hooks declared in ~/.hermes/config.yaml, test them
against synthetic payloads, and manage the first-use consent allowlist at
~/.hermes/shell-hooks-allowlist.json.

positional arguments:
  {list,ls,test,revoke,remove,rm,doctor}
    list (ls)           List configured hooks with matcher, timeout, and
                        consent status
    test                Fire every hook matching <event> against a synthetic
                        payload
```

**V9.** ADOPTION C6: the skills install command exists.

```text
$ hermes skills install --help
(exit 0)
usage: hermes skills install [-h] [--category CATEGORY] [--name NAME]
                             [--force] [--yes]
                             identifier
```

**V10.** SERVER: the mcp add command and its --url flag.

```text
$ hermes mcp add --help
(exit 0)
usage: hermes mcp add [-h] [--url URL] [--command MCP_COMMAND] [--args ...]
                      [--auth {oauth,header}] [--preset PRESET]
                      [--connect-timeout CONNECT_TIMEOUT] [--env [ENV ...]]
```

**V11.** SERVER: the mcp test command.

```text
$ hermes mcp test --help
(exit 0)
usage: hermes mcp test [-h] name

positional arguments:
```

**V13.** ADOPTION C5b, INSTALL: the Python version.

```text
$ python3 --version
(exit 0)
Python 3.14.9
```

**V14.** ADOPTION C5b: is the optional server's package importable.

```text
$ python3 -I -c 'import mcp'; echo "exit=$?"
(exit 0)
exit=0
```

**V15.** ADOPTION C5b: curl exists.

```text
$ command -v curl >/dev/null && echo 'curl: found' || echo 'curl: missing'
(exit 0)
curl: found
```

**V16.** ADOPTION C5b: systemctl exists.

```text
$ command -v systemctl >/dev/null && echo 'systemctl: found' || echo 'systemctl: missing'
(exit 0)
systemctl: found
```

**V17.** ADOPTION C5b: count markdown files (run on the example library).

```text
$ find DIR -type f -name '*.md' | wc -l
(exit 0)
19
```

**V18.** ADOPTION C5b: words in them.

```text
$ find DIR -type f -name '*.md' -exec cat {} + | wc -w
(exit 0)
1040
```

**V19.** ADOPTION C5b: git exists.

```text
$ git --version
(exit 0)
git version 2.56.0
```

**V20.** ADOPTION C5b: is a folder under git (DIR is inside this project's own repository, so the answer is true).

```text
$ git -C DIR rev-parse --is-inside-work-tree
(exit 0)
true
```

**V21.** ADOPTION C5b: recent changes (counts the commits of this project's own repository, since DIR is inside it).

```text
$ git -C DIR log --since='90 days ago' --oneline | wc -l
(exit 0)
12
```

**V22.** SERVER, ADOPTION C7: the versions of mcp and starlette the server was run with (this is the interpreter that ran the smoke test and the by-hand run).

```text
$ python3 -I -B -c 'import importlib.metadata as m; print("mcp", m.version("mcp")); print("starlette", m.version("starlette"))'
(exit 0)
mcp 2.3.0
starlette 1.9.0
```

**V23.** SERVER: the example unit's syntax, checked on a copy that was never installed.

```text
$ systemd-analyze --user verify library-server.service   (on a scratch copy; see SERVER.md)
(exit 0)
$ systemd-analyze --user verify library-server.service
[exit 0]
unit files with 'library' in the name, before/after: 1 (nothing was installed)
```

**V24.** SERVER: the live smoke test of the server (127.0.0.1, example library).

```text
$ bash scripts/smoke-server.sh
(exit 0)
listening: LISTEN 0      2048       127.0.0.1:8799       0.0.0.0:*
port 8799 listeners after stop: 0
hook (server down): [] rc=0
SMOKE PASSED
```

**V25.** SERVER: the documented hook entry, tried in an ISOLATED Hermes home (a scratch folder named by HERMES_HOME; the real configuration was not touched, its checksum was compared before and after). The server runs on port 8797 and the hook reads `LIBRARY_SERVER_PORT` from the environment.

```text
$ hermes hooks list / hermes hooks test pre_llm_call --payload-file payload.json   (with HERMES_HOME set to a scratch folder holding the SERVER.md hook entry)
(exit 0)
payload file: {"user_message": "when to plant garlic"}
$ HERMES_HOME=<scratch> hermes hooks list
Configured shell hooks (1 total):

  [pre_llm_call]
    - ~/Work/library-build/library/tools/library/libserver/session-inject.sh (timeout=10s, ✗ not allowlisted)

[exit 0]
$ HERMES_HOME=<scratch> hermes hooks test pre_llm_call --payload-file payload.json   (server up)
Firing 1 hook(s) for event 'pre_llm_call':

  → ~/Work/library-build/library/tools/library/libserver/session-inject.sh
      exit=0  elapsed=0.129s
      stdout: {"context": "Relevant library pages: [[when-to-plant-garlic]] (a rule-of-thumb answer), [[companion-planting]] (traditional pairings). Read them for context."}
      parsed (Hermes wire shape): {"context": "Relevant library pages: [[when-to-plant-garlic]] (a rule-of-thumb answer), [[companion-planting]] (traditional pairings). Read them for context."}

[exit 0]
$ (same, server stopped)
Firing 1 hook(s) for event 'pre_llm_call':

  → ~/Work/library-build/library/tools/library/libserver/session-inject.sh
      exit=0  elapsed=0.127s
      parsed: <none — hook contributed nothing to the dispatcher>

[exit 0]
real config.yaml checksum identical before and after
```

**V26.** SERVER: what Hermes hands a `pre_llm_call` shell hook on standard input (a synthetic payload from `hermes hooks test`, not a real turn); a scratch wrapper recorded it in an isolated Hermes home.

```text
$ hermes hooks test pre_llm_call   (with HERMES_HOME set to a scratch folder; the hook is a wrapper that records its standard input and then runs session-inject.sh)
(exit 0)
--- test with no payload file
Firing 1 hook(s) for event 'pre_llm_call':

  → <scratch>/wrap.sh
      exit=0  elapsed=0.13s
      parsed: <none — hook contributed nothing to the dispatcher>

--- stdin the hook received (no payload file):
{"hook_event_name": "pre_llm_call", "tool_name": null, "tool_input": null, "session_id": "test-session", "cwd": "~/Work/library-build/library", "profile": "custom", "extra": {"user_message": "What is the weather?", "conversation_history": [], "is_first_turn": true, "model": "gpt-4", "platform": "cli"}}
--- test with payload file
Firing 1 hook(s) for event 'pre_llm_call':

  → <scratch>/wrap.sh
      exit=0  elapsed=0.126s
      stdout: {"context": "Relevant library pages: [[when-to-plant-garlic]] (a rule-of-thumb answer), [[companion-planting]] (traditional pairings). Read them for context."}
      parsed (Hermes wire shape): {"context": "Relevant library pages: [[when-to-plant-garlic]] (a rule-of-thumb answer), [[companion-planting]] (traditional pairings). Read them for context."}

--- stdin the hook received (with payload file):
{"hook_event_name": "pre_llm_call", "tool_name": null, "tool_input": null, "session_id": "test-session", "cwd": "~/Work/library-build/library", "profile": "custom", "extra": {"user_message": "when to plant garlic", "conversation_history": [], "is_first_turn": true, "model": "gpt-4", "platform": "cli"}}
```

**V27.** SERVER: the documented MCP entry, tried in an ISOLATED Hermes home (same method). `hermes mcp test` connected to the server and discovered its tools.

```text
$ hermes mcp list / hermes mcp test library   (with HERMES_HOME set to a scratch folder holding the SERVER.md MCP entry, port 8797)
(exit 0)
$ HERMES_HOME=<scratch> hermes mcp list

  MCP Servers:

  Name             Transport                      Tools        Status
  ──────────────── ────────────────────────────── ──────────── ──────────
  library          http://127.0.0.1:8797/mcp      all          ✓ enabled

[exit 0]
$ HERMES_HOME=<scratch> hermes mcp test library

  Testing 'library'...
  Transport: HTTP → http://127.0.0.1:8797/mcp
  Auth: none
  ✓ Connected (865ms)
  ✓ Tools discovered: 5

    library_search                       Search compiled library pages by keyword. Returns page ...
    library_read                         Read a compiled library page by name (for example 'comp...
    library_index                        Return the library's index.md catalog of compiled pages...
    library_log                          Return the last N entries of the library's log.md.
    library_query                        Ask the library a question. Extracts from the best-matc...

[exit 0]
real config.yaml checksum identical before and after
```

**V28.** SERVER, "Should you use the hook?": what `hermes hooks list` and `hermes hooks doctor` show for the hook entry before it was approved, in an ISOLATED Hermes home (`HERMES_HOME` pointing at a scratch folder holding only the SERVER.md hook entry; the checksums of the real configuration files were the same before and after).

```text
$ HERMES_HOME=<scratch> hermes hooks list
(exit 0)
Configured shell hooks (1 total):

  [pre_llm_call]
    - ~/Work/library-build/library/tools/library/libserver/session-inject.sh (timeout=10s, ✗ not allowlisted)

$ HERMES_HOME=<scratch> hermes hooks doctor
Checking 1 configured shell hook(s)...

  [pre_llm_call] ~/Work/library-build/library/tools/library/libserver/session-inject.sh
      ✓ script exists and is executable
      ✗ not allowlisted — hook will NOT fire at runtime (run with --accept-hooks once, or confirm at the TTY prompt)
      ℹ skipped JSON smoke test — not allowlisted yet. Approve the hook first (via TTY prompt or --accept-hooks), then re-run `hermes hooks doctor`.

1 issue(s) found.  Fix before relying on these hooks.
```

**V29.** SERVER: `hermes hooks test pre_llm_call` against the server with its log on (`LIBRARY_SERVER_LOG`), counting the lines that begin `suggest ` in the log before and after each run. The payload file held `{"user_message": "when to plant garlic"}`. Without a payload file the test sends its own message ("What is the weather?", V26), which fired the script but matched nothing: Hermes reports that exactly as it reports a script that never ran.

```text
suggest lines before: 105
$ HERMES_HOME=<scratch> hermes hooks test pre_llm_call
Firing 1 hook(s) for event 'pre_llm_call':
  → ~/Work/library-build/library/tools/library/libserver/session-inject.sh
      exit=0  elapsed=0.149s
      parsed: <none — hook contributed nothing to the dispatcher>
suggest lines after the test with no payload file: 106
$ HERMES_HOME=<scratch> hermes hooks test pre_llm_call --payload-file payload.json
      exit=0  elapsed=0.144s
      stdout: {"context": "Relevant library pages: [[when-to-plant-garlic]] (a rule-of-thumb answer), [[companion-planting]] (traditional pairings). Read them for context."}
      parsed (Hermes wire shape): {"context": "Relevant library pages: [[when-to-plant-garlic]] (a rule-of-thumb answer), [[companion-planting]] (traditional pairings). Read them for context."}
suggest lines after the test with the payload file: 107
the log's newest lines: suggest query='What is the weather?'
                        suggest query='when to plant garlic'
```

**V30.** SERVER, "Does it really fire?": the silent failure. A copy of an earlier version of the script (the one before commit `b05de76` of this project, which read `is_first_turn` and `user_message` at the top level of the payload) was set up as the hook in a second isolated home, and `hermes hooks test` was run with the same payload file as V29. Afterwards `hermes hooks doctor` was run on the current script, in the first home.

```text
suggest lines before: 107
$ HERMES_HOME=<scratch2> hermes hooks test pre_llm_call --payload-file payload.json
Firing 1 hook(s) for event 'pre_llm_call':
  → <scratch>/old-flat-hook.sh
      exit=0  elapsed=0.139s
      parsed: <none — hook contributed nothing to the dispatcher>
suggest lines after: 107            (no new line: the old script never asked the server)
$ HERMES_HOME=<scratch> hermes hooks doctor      (the current script)
  [pre_llm_call] ~/Work/library-build/library/tools/library/libserver/session-inject.sh
      ✓ script exists and is executable
      ✓ allowlisted (approved 2026-12-13T16:46:15.927362Z)
      ✓ script unchanged since approval
      ✓ ran clean with empty stdout (exit=0, 0.154s) — hook is observer-only
All shell hooks look healthy.
```

The approval in the last block carries a time that matches the `--accept-hooks` attempt described under "What is not grounded" (an inference from the time; no other command that approves was run in that home). Note that `doctor` calls the hook script itself, so it too adds a `suggest` line (the count went from 107 to 108 afterwards).

**V31.** SERVER, "How to turn it off": the same isolated home with the hook entry removed from `config.yaml`.

```text
$ HERMES_HOME=<scratch3> hermes hooks list
(exit 0)
No shell hooks or outbound webhooks configured in ~/.hermes/config.yaml.
$ HERMES_HOME=<scratch3> hermes hooks test pre_llm_call --payload-file payload.json
No shell hooks configured for event: pre_llm_call
suggest lines before and after: 108 and 108
```

(The first line names `~/.hermes/config.yaml`, which is Hermes's wording; it read the scratch home's file, as the empty result and the unchanged checksum of the real file show.)

**V32.** SERVER, "Does it help?": the counting script (the `awk` program in SERVER.md) tried on a log from four invented sessions, with a second server on a scratch port (8742) with its own `LIBRARY_SERVER_LOG`, the real hook script, and a real MCP client (`mcp.client.Client`). Session 1: a hint, then `library_read`. Session 2: a hint, nothing read. Session 3: a hint, then `library_query`. Session 4: no match, so no hint, then `library_search` and `library_read`.

```text
$ cat trial.log
server start port=8742
suggest query='when to plant garlic'
tool=read page_name='when-to-plant-garlic'
suggest query='how often to water the beds'
suggest query='composting bins'
tool=query question='how do the compost bins work'
suggest query='quantum chromodynamics'
tool=search query='garlic' max_results=5
tool=read page_name='companion-planting'
$ grep -c '^suggest ' trial.log
4
$ awk -f count.awk trial.log
suggest calls: 4; followed by a read or query before the next suggest: 3; not followed: 1
```

The truth for these sessions was three hints shown and two followed; the script counts session 4's read as a follow-up. The log has no timestamps or session identifiers, and records a `suggest` line whether or not anything matched.

**V33.** SERVER, "What it costs": timings of the hook script on 2026-12-13 on one machine (Linux 7.2.15, four cores, Python 3.14.9, Hermes v0.22.6), example library (ten pages), server on port 8741 with the log on. A Python script started each command 30 times and timed it with `time.perf_counter()` (the command is `bash session-inject.sh` with a payload on standard input, or `curl`). The same script, run again, will give different figures.

```text
A. curl /suggest, matching query:                    n=30 median=0.011s min=0.010s max=0.012s
B. whole script, first turn, matching:               n=30 median=0.083s min=0.078s max=0.110s
C. whole script, NOT the first turn:                 n=30 median=0.043s min=0.041s max=0.062s
D. whole script, first turn, no match:               n=30 median=0.081s min=0.075s max=0.100s
E. whole script, server not listening:               n=30 median=0.078s min=0.076s max=0.098s
F. whole script, garbage payload:                    n=30 median=0.046s min=0.042s max=0.054s
hung server (accepts, never answers), default wait:  n=3 times=[3.06, 3.06, 3.08] stdout empty rc 0
hung server, LIBRARY_HOOK_TIMEOUT=1:                 n=3 times=[1.06, 1.06, 1.06] stdout empty rc 0
$ time (for i in $(seq 20); do echo '{"extra":{"is_first_turn":true,"user_message":"when to plant garlic"}}' | bash session-inject.sh >/dev/null; done)
real 0m2.165s
$ (the same with "is_first_turn":false)
real 0m1.297s
```

**V34.** SERVER, "What it costs" and "Where it fires when it should not": the size of the injected line, false matches and the 500-character cut, same setup as V33.

```text
injected size, six queries (words, characters, pages named):
  'when to plant garlic': 14 words, 144 chars, 2 pages
  'composting bins': 22 words, 152 chars, 2 pages
  'how often to water the beds': 16 words, 143 chars, 2 pages
  'crop rotation and companion planting for raised beds': 14 words, 147 chars, 2 pages
  'garden': 16 words, 129 chars, 2 pages
  'seed library tool shed willow lane': 15 words, 117 chars, 2 pages
first messages unrelated to gardening:
  'Please empty the compost folder and rotate the logs before the release'
     -> Relevant library pages: [[composting]] (three bins and how to run them), [[tool-shed]] (shared tools). Read them for context.
  'Build the water tank dashboard: fix the schedule of the tool timeout'
     -> Relevant library pages: [[watering-schedule]] (taps and the rota), [[tool-shed]] (shared tools). Read them for context.
  'Refactor the seed handling in the random number tool; the plot of the chart is wrong'
     -> Relevant library pages: [[tool-shed]] (shared tools), [[seed-library]] (the seed swap drawer). Read them for context.
the 500-character cut (a filler of nonsense words, which alone matched nothing):
  keyword as the 3rd word (message 507 characters)        -> fires
  keyword at character 495 (message 507 characters)       -> fires
  keyword after character 520 (message 527 characters)   -> nothing
```

## What is not grounded

- **That a compiled library helps.** No page quoted here measures it; the idea file describes a method and does not report a study. See [ADOPTION.md](ADOPTION.md) C7.
- **The project's own behaviour** (what the tools do, what lint finds, what the server returns) is grounded in the project's tests and in the real runs shown in [OPERATIONS.md](OPERATIONS.md), [SERVER.md](SERVER.md) and [INSTALL.md](INSTALL.md), not in an outside source.
- **A live Hermes chat session consuming the server or the hook.** The configuration shapes are from the pages above; they were tried only in an isolated scratch Hermes home (V25 to V31), never added to a real configuration. A real turn was attempted in that home, against a stand-in model endpoint on 127.0.0.1, so that the hook would run in a real turn rather than a synthetic one; each attempt (`hermes chat -Q -q`, then `hermes chat --cli --accept-hooks -Q -q` and `hermes --accept-hooks -z`) ended with `Gateway could not start: the gateway exited with status 0 before it could serve`, with the note that the host's one gateway already serves its agents. I did not start or stop a gateway, so no real turn ran, and whether Hermes added the hint to a model request was not observed.
- **Whether the session-start hook helps an agent.** No source and no measurement here shows it. The figures in V33 and V34 describe the script's cost on one machine on one day, not any effect on an agent.
- **How a provider bills the hint on later turns,** and whether an agent gives a hint in the user's message more weight than text in a page. SERVER.md says the second is an inference.
- **Large libraries.** The timings and injected sizes were taken against the ten-page example library.
- **How Hermes behaves when two skills carry the same `name:` line** (the `-alt` case).
- **The rule of thumb of about 1.3 tokens per English word** in ADOPTION C2 has no source here. It is labelled a rule of thumb, and token counts differ by model.
- **The sizes and times in ADOPTION C2** (minutes per source, tokens per session) are illustrations, not measurements.
- **The systemd unit**: only its syntax was checked (V23). Nothing outside the project says it works.
- **Platforms other than Linux, and tools other than Hermes.** The Claude Code, Codex and OpenCode rows (T2 to T4) back install locations only.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.
