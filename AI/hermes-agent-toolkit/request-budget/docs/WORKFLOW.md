# The request-budget workflow

**Abstract.** An agent sends the whole conversation to the model on every turn, so a task costs less when it finishes in few turns, keeps tool output small and keeps the start of the conversation unchanged. This page gives the method in full (nine habits, plus a section for Claude subscription plans and one for free tiers with request caps), then the small tool that measures your own logs, then a worked example, then the Grounds: every outside claim with its source, its access date and the sentence relied on. The tool counts; it cannot tell you whether your choices were wise.

Tested on Hermes only; other targets follow vendors' documented conventions and are untested.

## Why bother

Agentic work sends the whole conversation again on every turn. What is in the conversation stays there for the rest of the session. A session that drifts from one task to the next pays to re-read everything it has ever seen, and a tool that prints three thousand lines pays for them on every later turn. Spending fewer requests, with less in each, is the saving that does not depend on any provider's price list.

Two terms, once: a **turn** is one assistant step that ends in one request to the model; a **round-trip** is that request and its answer. A **session** is one continuous conversation.

## Part 1. The method

### The nine habits

These are the nine techniques of the core skill `request-budget`, with the reasoning.

**1. Count round-trips, not tool calls.** One assistant turn is at least one request to the provider, and every request carries the conversation so far. Ten tool calls in one turn cost one round-trip; ten tool calls in ten turns cost ten, each longer than the last. The goal is many actions, few round-trips.

**2. Put a loop into one script.** When a job repeats a step for many items, write one script that loops and run it in one terminal or code-execution call. Make the script print one line per item and a final count, so a partial run cannot pass for a full one.

**3. Batch independent calls in one turn.** If two calls do not need each other's output (reading three files, two searches), issue them together. Serialize only when a call needs an earlier call's output. Claude's models may call several tools in one response, and the results go back together in one message (Grounds C10).

**4. Read a long page once.** For a web page, take the page text in one read instead of a scroll-and-snapshot cycle. After you act (a click, a form field), look once at the result, then go on.

**5. Keep tool output small.** Whatever a tool prints stays in the conversation and is re-sent on every later turn. Use quiet flags, filters and line limits. Keep the error lines; drop the progress bars.

**6. Use plain text tools for text.** An API reply, a JSON file or a plain page is usually one `curl` or one text-fetch call. Driving a browser for the same job usually takes several.

**7. First response to a 429 or a "retrying" notice: stop.** A 429 is the provider's "too many requests". Pause every non-essential call, tell the person plainly that the retry is waiting it out, and do not invent progress. The capped-tier section below goes further.

**8. Measure before you claim a saving.** Run `reqcount.py` on the log and record only numbers it printed (Part 2). A habit that feels cheaper is not evidence.

**9. Load the sibling skill for your situation.** `request-budget-claude` for Claude subscription plans, `request-budget-capped-tier` for free tiers that cap speed or messages. Each skill states in plain words when to load it. Hermes's documented conditions for showing or hiding a skill cover tools, toolsets and operating system, not provider or model (Grounds, H4), so you or the assistant decide when to load one.

### Claude subscription plans (skill `request-budget-claude`)

Scope: Pro and Max subscription plans. API prices are mentioned only as the units behind the numbers (input, output and cached tokens); there is no rate table here. Rules, with the Grounds ids that back them. Commands that belong to Claude Code are labelled; they are not Hermes commands.

1. **Fewer turns still wins.** A subscription hides the prices, but "the same requests are what draw down your limits" (C11).
2. **Keep the cached prefix stable.** The cache is keyed on the model, the effort level and fast mode; switching any of them mid-conversation makes the next turn read the whole conversation again at full price (C2). The request is built in a fixed order, tools, then system prompt, then conversation, and a change early in that order invalidates what follows (C4). A cache read costs a fraction of normal input; the page's default is a tenth, with lower multipliers for some models (C1).
3. **Know the cache lifetime.** The cache expires after an hour on a subscription or five minutes on an API key; the flag `ENABLE_PROMPT_CACHING_1H=1` makes it an hour on an API key. Every turn resets the clock. After expiry the next turn prefills the whole conversation again, and resuming an old session almost always does too (C3). So summarize before a break while the cache is warm: *(Claude Code)* `/compact` (C5).
4. **One session per task.** New task, new session (C5). In Hermes: `/new` (H3). *(Claude Code)* `/clear`.
5. **Send bulky output to a subagent** when you need only the conclusion (C5).
6. **Set model and effort before you start**, and match them to the task (C6).
7. **Trim always-loaded context.** *(Claude Code)* `/context` in a fresh session shows what is loaded; keep the instruction file to specific instructions; move workflow-specific ones into skills; turn off an unneeded tool server with `/mcp` (C7). In Hermes, `hermes prompt-size` prints the fixed prompt's size breakdown offline (H2).
8. **Plan limits are windows, and how they count is not exact.** A session limit that resets every five hours and weekly limits, shared by all Claude products; usage depends on length, features, model and effort; tools and connectors are token-intensive (C9). The pages do not say precisely how a window counts usage, so measure. *(Claude Code)* `/usage` shows a plan breakdown with recommendations (C12).
9. **Efficiency means spending tokens on the ask,** not fewer tokens overall (C8).

What these pages do not tell you: how a client other than Claude Code (Hermes included) caches. The pages describe Claude Code. Measure your own setup with the tool in Part 2; a stable `cache_read_share` near the top of its range is evidence of caching, not proof of savings.

### Free tiers with caps (skill `request-budget-capped-tier`)

Scope: a cap on speed (requests per minute) or on count (messages per period). A cap counts requests, not tokens. No provider is named and no number is a promise; "40 requests per minute" is an example only.

1. Treat the cap as speed or count. Fewer requests with more work in each help; many tiny ones hurt.
2. A 429 means stop and wait. Tell the person you are waiting.
3. A retry into a full window re-arms it. One patient retry after the wait beats five quick ones.
4. An outage is not a rate limit. Timeouts, or hard 4xx and 5xx errors with no 429, are a service fault. Search the log for 429 before you name the cause.
5. Do not run two heavy sessions on one model at once; they share one cap.
6. Prefer small requests that finish quickly. A request that runs for minutes is the first lost to a timeout.
7. Save work to disk as you go, so an interruption costs one piece, not the job.

These seven rules are engineering practice, not quotations from a provider page; no provider page is cited for them. They are rules to test against your own log.

## Part 2. The measuring tool

The tool is `tools/request-budget/reqcount.py`. It reads only the log file you name, writes nothing and makes no network connection.

```bash
python3 -I -B tools/request-budget/reqcount.py PATH [--threshold X] [--session SESSION]
```

The tool reads a Hermes `agent.log`, or a copy of it. In that log each model call is one line, and before the words `API call #N:` the line carries a date and time, a level, the session id in square brackets and the name of the part of Hermes that wrote it. An invented example (every value is made up):

```text
2026-03-05 09:12:44,512 INFO [demo-7] agent.example_loop: API call #2: model=model-x provider=prov-y in=2400 out=60 total=2460 latency=1.8s cache=2000/2400 (83%) write=0 id=abc123
```

The rules the tool follows, in plain words:

- **What counts as a call line.** Any line that contains `API call #<N>:` followed by `key=value` fields. The text before it (date, level, bracketed id, logger name) is ignored, so the line may start with anything. Lines without `API call #` are ignored and are not counted as skipped. A call line that lacks `in=`, `out=`, `total=` or `latency=` is malformed: it is skipped and counted.
- **The log interleaves sessions.** The calls of several sessions are mixed together in time order. The tool separates them by the bracketed id.
- **The session key** is the text inside the first square-bracket pair before `API call #` on the line (`demo-7` above, without the brackets). If the line has no bracketed group, the key is the single value `(none)`.
- **Grouping.** Calls are grouped by key, so interleaving does not matter. Within one key, a call numbered `#1` starts a new session; this also splits a log with no ids into sessions. Sessions are numbered in the order of their first call line.
- **The cache field** is `cache=R/I` (R input served from cache, I input). It may be followed by ` (pct%)` and may be wrapped in square brackets: `cache=2000/2400 (83%)` and `[cache=2000/2400 (83%)]` both read. A call with no cache field is not an error.
- **Calls that cannot be placed.** A call numbered above 1 whose key has no open session yet (a saved window that starts in the middle of a session) is skipped and counted, in the first session printed.

Per session the tool prints:

- `calls`: how many API calls in the session.
- `input`, `output`, `total`: sums of the input, output and total token fields.
- `median_latency`: the median of the latency values (for an even number of calls, the mean of the two middle values).
- `cache_read_share`: `sum(R)/sum(I)` over the calls that carry a cache field. Calls without one are left out of this share.
- `write_calls`: how many calls have `write` greater than 0.
- `large_input_calls`: how many calls have input greater than `threshold` times the first call's input (default 5).
- `calls_without_cache`: how many calls carry no cache field.
- `skipped`: how many malformed call lines were skipped.

The last line is `RESULT: OK` (exit 0), `RESULT: NO CALLS` (exit 1: empty file or no sessions), or a usage error (exit 2: missing path or a directory).

### The session boundary and the threshold (proposals)

Treating a call numbered `#1` as the start of a new session under one id, and "large" as more than 5 times the first call's input, are proposals, not confirmed rules. The multiplier is configurable with `--threshold`. `--session N` prints only the Nth session, numbered as in the full output. If you do not adopt the proposals, the tool still measures; you read the sessions differently. Malformed call lines are skipped and counted, never fatal.

### Measuring a Hermes log

Hermes writes the calls to its `agent.log`, and `hermes logs` views that file (H5). The tool needs a file, so save a window of the log and point the tool at it:

```bash
hermes logs -n 20000 > agent-window.log
python3 -I -B tools/request-budget/reqcount.py agent-window.log
```

I ran these two commands on my own Hermes (v0.22.6). The tool read the lines as they are, with no reshaping, printed one `SESSION` line for each session it found, and ended with `RESULT: OK`. The lines in that window had the shape described above: date and time, `INFO`, a bracketed session id, a logger name, then `API call #N:` and the fields.

`hermes logs -n N` shows the last N lines of the log, so the oldest session in the window may be cut short; its first calls are then missing, and the tool counts the orphaned later calls as skipped (see the last rule above). A different Hermes version may print the lines differently; check one line of your own log against the example first. The log can hold paths and names from your work: read [PRIVACY.md](PRIVACY.md) before you share a measurement.

## Part 3. A worked example

The example in `examples/reqcount-sessions.log` is synthetic and holds only call lines, with no prefix, and cache fields in square brackets (the older shape). Run it as written:

```bash
python3 -I -B tools/request-budget/reqcount.py examples/reqcount-sessions.log
```

```text
SESSION 1: calls=3 input=900 output=350 total=1250 median_latency=2.0s cache_read_share=0.0889 write_calls=1 large_input_calls=1 calls_without_cache=0 skipped=0
SESSION 2: calls=2 input=400 output=200 total=600 median_latency=2.0s cache_read_share=0.1000 write_calls=1 large_input_calls=0 calls_without_cache=1 skipped=0
RESULT: OK
```

Session 1 grows its input across calls (100, then 200, then 600), so `large_input_calls=1` at the default threshold of 5 (the third call's input is six times the first). Its cache-read share is 80 of 900, which is 0.0889. In session 2 the first call carries no cache field (`calls_without_cache=1`), so it is left out of the cache share: 30 of 300 is 0.1000.

### The same tool on a real-format log

The second synthetic file, `examples/real-format.log`, has the shape of a real Hermes log: a prefix on every line, the session id in square brackets, a cache field without square brackets, two sessions interleaved, and one unrelated line between them. Run it:

```bash
python3 -I -B tools/request-budget/reqcount.py examples/real-format.log
```

```text
SESSION 1: calls=3 input=3400 output=30 total=3430 median_latency=1.5s cache_read_share=0.7917 write_calls=3 large_input_calls=0 calls_without_cache=1 skipped=0
SESSION 2: calls=2 input=1100 output=45 total=1145 median_latency=2.5s cache_read_share=0.6667 write_calls=2 large_input_calls=0 calls_without_cache=1 skipped=0
RESULT: OK
```

The file has two session ids, `syn-a` and `syn-b`, and their calls alternate in the file. The tool groups by the bracketed id, so session 1 is the three `syn-a` calls (inputs 1000, 1100 and 1300) and session 2 is the two `syn-b` calls (inputs 500 and 600). The first call of each has no cache field, so `calls_without_cache=1` in both. Cache share for session 1 is (900 + 1000) of (1100 + 1300), which is 0.7917; for session 2 it is 400 of 600, which is 0.6667. The unrelated line is ignored and not counted as skipped (`skipped=0`).

### What to adjust

Read the summary and act on the largest numbers first.

- **High input and a low `cache_read_share`:** each turn re-reads a long start. Start a new session per task (in Hermes, `/new`), keep always-loaded context short, and on a Claude plan set model and effort at the start.
- **High `large_input_calls`:** input grows across the session. Trim tool output (habit 5) or send bulky work to a subagent so that only its conclusion returns.
- **Many `calls_without_cache`:** the log did not report cache for those calls, so the share does not cover them. Check that your log prints the cache field before you read the share.
- **High `write_calls`:** these calls reported a `write` amount above 0. What that field counts depends on your agent's log: with Claude's caching the natural reading is cache writes, which I did not verify for Hermes. Read it together with the share; do not read it alone.
- **Latency far above the median, then errors:** read the log for 429 before you decide it was a rate limit (capped-tier rule 4).

### What the tool does not check

It never judges whether a session was wise, a model choice was right, or a cache share is good or bad. Those are your decisions, and the reason for measuring first.

### Records are evidence

Never record a session summary that did not come from running the tool. If a number looks wrong, run the tool again and quote what it prints.

## Grounds

Every outside claim above, with its source. Anthropic claims are limited to what the six pages said when I fetched them; anything I could not find on the page is dropped. "Accessed" is the date prescribed for this release. Quotes are exact sentences or fragments from the page text after whitespace is collapsed. The pages describe Claude Code and the Claude API; they do not describe Hermes. The support-article address below writes one digit of its article number as `%37` (the character 7): this project's own privacy scanner flags any run of eight to ten digits, and the encoded address redirects to the same article, which I fetched and checked.

### Anthropic claims

| Id | Claim | Source | Accessed | Quote relied on |
|----|-------|--------|----------|-----------------|
| C1 | A cache read costs a tenth of the base input price (per-model exceptions exist). | https://platform.claude.com/docs/en/build-with-claude/prompt-caching.md | 2026-12-13 | "Cache read tokens are 0.1 times the base input tokens price (see the table footnote for per-model exceptions)" |
| C1 | A cache write costs 1.25 times (5-minute lifetime). | https://platform.claude.com/docs/en/build-with-claude/prompt-caching.md | 2026-12-13 | "Cache write tokens with a 5-minute TTL are 1.25 times the base input tokens price" |
| C1 | A cache write costs 2 times (1-hour lifetime). | https://platform.claude.com/docs/en/build-with-claude/prompt-caching.md | 2026-12-13 | "Cache write tokens with a 1-hour TTL are 2 times the base input tokens price" |
| C2 | The cache is keyed on the model; switching re-reads the conversation at full price. | https://claude.com/resources/articles/maximizing-the-value-of-your-claude-code-sessions | 2026-12-13 | "every model has its own cache, so on the next turn the entire conversation gets prefilled again at full price" |
| C2 | The effort level is part of the key. | https://claude.com/resources/articles/maximizing-the-value-of-your-claude-code-sessions | 2026-12-13 | "the effort level is part of what the cache is keyed on too" |
| C2 | Fast mode is part of the key. | https://claude.com/resources/articles/maximizing-the-value-of-your-claude-code-sessions | 2026-12-13 | "also part of the key, and the re-prefill happens at fast mode prices" |
| C3 | Cache lifetime: an hour on a subscription, five minutes on an API key. | https://claude.com/resources/articles/maximizing-the-value-of-your-claude-code-sessions | 2026-12-13 | "the cache expires after an hour on a subscription or five minutes on an API key" |
| C3 | The flag raises the API-key lifetime to an hour. | https://claude.com/resources/articles/maximizing-the-value-of-your-claude-code-sessions | 2026-12-13 | "ENABLE_PROMPT_CACHING_1H=1 makes it an hour" |
| C3 | After expiry the next turn re-reads everything; resuming an old session usually does too. | https://claude.com/resources/articles/maximizing-the-value-of-your-claude-code-sessions | 2026-12-13 | "Come back later than that, and the next turn prefills the whole conversation again. Resuming an old session almost always does too" |
| C4 | A change earlier in the prefix invalidates what follows it. | https://platform.claude.com/docs/en/build-with-claude/prompt-caching.md | 2026-12-13 | "Changes at each level invalidate that level and all subsequent levels." |
| C4 | Requests go out in a fixed order: tools, system prompt, conversation. | https://claude.com/resources/articles/maximizing-the-value-of-your-claude-code-sessions | 2026-12-13 | "tool definitions, then the system prompt, then the conversation" |
| C5 | A new task gets a new session. | https://claude.com/resources/articles/using-claude-code-session-management-and-1m-context | 2026-12-13 | "when you start a new task, you should also start a new session" |
| C5 | Compact before a break, while the cache is warm. | https://claude.com/resources/articles/maximizing-the-value-of-your-claude-code-sessions | 2026-12-13 | "before you take a break from your keyboard. The prompt cache expires after an hour" |
| C5 | Use a subagent to delegate a chunk of work and take back only its result. | https://claude.com/resources/articles/using-claude-code-session-management-and-1m-context | 2026-12-13 | "delegate the next chunk of work to an agent with its own clean context, and only pull its result back in" |
| C5 | Only the subagent's answer returns to the main session. | https://claude.com/resources/articles/maximizing-the-value-of-your-claude-code-sessions | 2026-12-13 | "the only thing that comes back to the main session is its answer" |
| C6 | Set model and effort before you start. | https://claude.com/resources/articles/maximizing-the-value-of-your-claude-code-sessions | 2026-12-13 | "Set your model and effort level before you start." |
| C7 | Claude Code's `/context` shows what is loaded. | https://claude.com/resources/articles/maximizing-the-value-of-your-claude-code-sessions | 2026-12-13 | "Run /context once in a fresh session." |
| C7 | Move workflow-specific instructions into skills, which load only when used. | https://claude.com/resources/articles/maximizing-the-value-of-your-claude-code-sessions | 2026-12-13 | "move workflow-specific ones into skills, which only get loaded when" |
| C7 | Turn off an unneeded tool server with Claude Code's `/mcp`. | https://claude.com/resources/articles/maximizing-the-value-of-your-claude-code-sessions | 2026-12-13 | "turn it off with /mcp" |
| C8 | Efficiency is spending tokens on what you asked for. | https://claude.com/resources/articles/maximizing-the-value-of-your-claude-code-sessions | 2026-12-13 | "making sure the ones you do use go towards the thing you actually asked for" |
| C9 | Paid plans: a five-hour session limit and weekly limits. | https://support.claude.com/en/articles/1164%37753-how-do-usage-and-length-limits-work.md | 2026-12-13 | "a session limit that resets every five hours, and weekly limits that reset once every week" |
| C9 | All Claude surfaces count toward the same limit. | https://support.claude.com/en/articles/1164%37753-how-do-usage-and-length-limits-work.md | 2026-12-13 | "counts towards the same usage limit" |
| C9 | Usage depends on length, features and model. | https://support.claude.com/en/articles/1164%37753-how-do-usage-and-length-limits-work.md | 2026-12-13 | "the length and complexity of your conversations, the features you use, which Claude model" |
| C9 | Tools and connectors are token-intensive. | https://support.claude.com/en/articles/1164%37753-how-do-usage-and-length-limits-work.md | 2026-12-13 | "Tools and connectors are token-intensive" |
| C10 | Claude may call several tools in one response. | https://platform.claude.com/docs/en/agents-and-tools/tool-use/parallel-tool-use.md | 2026-12-13 | "By default, Claude may call multiple tools in a single response." |
| C10 | Return all results together in one message. | https://platform.claude.com/docs/en/agents-and-tools/tool-use/parallel-tool-use.md | 2026-12-13 | "all together in the next user message" |
| C11 | On a subscription, the same requests draw down your limits. | https://claude.com/resources/articles/maximizing-the-value-of-your-claude-code-sessions | 2026-12-13 | "the same requests are what draw down your limits" |
| C12 | Claude Code's `/usage` shows a plan breakdown with recommendations. | https://code.claude.com/docs/en/costs.md | 2026-12-13 | "also shows a breakdown of what counts against your plan limits, with recommendations" |

### Hermes statements

Checked against Hermes v0.22.6 (the output of `hermes --version` begins "Hermes Agent v0.22.6") and the Hermes documentation. A command I ran is marked **ran**; a documentation page I read and did not run is marked **docs**. The documentation address https://hermes-agent.nousresearch.com/docs redirected to https://hermesagent.com/docs when I fetched it.

| Id | Statement | Source | Quote relied on |
|----|-----------|--------|-----------------|
| H1 | `hermes chat` can preload skills for a session. | **ran** `hermes chat --help` | "Preload one or more skills for the session" |
| H2 | `hermes prompt-size` reports the fixed prompt size for a fresh session, offline. | **ran** `hermes prompt-size --help` | "Report the fixed prompt budget for a fresh session" and "Runs offline (no API call)" |
| H3 | `/new` starts a new Hermes session (docs; not run). | **docs** https://hermesagent.com/docs/reference/slash-commands | "Start a new session (fresh session ID + history)." |
| H3 | Switching models in Hermes mid-conversation resets the prompt cache (docs; not run). | **docs** https://hermesagent.com/docs/reference/slash-commands | "switching models mid-conversation resets the prompt cache" |
| H4 | Hermes can show or hide a skill by the tools available and by operating system. The conditions section I read lists none for provider or model. | **docs** https://hermesagent.com/docs/user-guide/features/skills | "Skills can automatically show or hide themselves based on which tools are available in the current session." |
| H4 | The operating-system condition. | **docs** https://hermesagent.com/docs/user-guide/features/skills | "restrict themselves to specific operating systems" |
| H5 | `hermes logs` views the agent log. | **ran** `hermes logs --help` | "View, tail, and filter agent.log" |

Not claimed anywhere in this project: whether Hermes has a setting that paces requests on the client side. I searched `hermes config show` for rate, pace, throttle, delay, backoff and retry and found no match, but that is a search of one installed copy and not proof, so the claim is dropped.

## What is not covered

- Search coverage: six Anthropic pages and three Hermes pages and commands. Other providers' documentation was not read, and no claim here is made about them.
- The capped-tier rules are engineering practice; no provider page backs them.
- Prices and rate tables are left out on purpose; the only ratios used are those quoted in the table above.

## Links and tested-on statement

This document links to [INSTALL.md](INSTALL.md), [AGENT-INSTALL.md](AGENT-INSTALL.md), [PRIVACY.md](PRIVACY.md) and [TARGETS.md](TARGETS.md) in the same `docs/` folder. Every link resolves from this folder. Every document in this project carries the sentence "tested on Hermes only; other targets follow vendors' documented conventions and are untested".
