# request-budget

A short method for spending fewer model requests and tokens on an AI-agent task, three installable skills that teach it to your assistant, and a small tool that measures your own logs. Built with the Python standard library only.

**Abstract.** Every turn of an agent sends the whole conversation to the model again, so the cheapest task is the one that finishes in few turns, with small tool output and a stable conversation. This project states nine habits that cut round-trips (the core skill), adds a section for Claude subscription plans and a section for free tiers that cap requests, and ships `reqcount.py`, which reads an agent log and prints per-session counts so you can check that a habit helped. The tool measures; it never judges whether a result is good.

Tested on Hermes only; other targets follow vendors' documented conventions and are untested. See [docs/TARGETS.md](docs/TARGETS.md) for exactly what that means.

## The method: nine habits

Plain words, in order of how much they usually save. [docs/WORKFLOW.md](docs/WORKFLOW.md) gives the reason for each.

1. **Count round-trips, not tool calls.** One assistant turn is at least one request to the model, and each request re-sends the whole conversation. Aim for many actions in few turns.
2. **Put a loop into one script.** Thirty items, one script, one call. Not thirty turns.
3. **Batch independent calls in one turn.** Run calls one after another only when a later call needs an earlier call's answer.
4. **Read a long page once.** Take the page text in one read instead of scroll-and-snapshot cycles. After an action, look once.
5. **Keep tool output small.** Output stays in the conversation and is re-sent every turn. Use quiet flags and filters.
6. **Use plain text tools for text.** `curl` or a text fetch for an API reply or a text page.
7. **At a 429 or a "retrying" notice, stop.** Pause non-essential calls, tell the person the retry is waiting it out, and never invent progress.
8. **Measure before you claim a saving.** Run the tool on the log; record only the numbers it printed.
9. **Load the sibling skill for your situation.** One for Claude subscription plans, one for free tiers with caps.

### Two situations that need more

- **On a Claude Pro or Max plan** (skill `request-budget-claude`): the model caches the start of each request. Choose model and effort before you start, because changing them mid-conversation makes the next turn read everything again at full price. The cache lasts an hour on a subscription, so summarize before a long break, start a new session per task, send bulky output to a subagent, and keep always-loaded context short. Every rule links to an Anthropic page; see Grounds in [docs/WORKFLOW.md](docs/WORKFLOW.md).
- **On a free tier that caps speed or messages** (skill `request-budget-capped-tier`): a cap counts requests, not tokens. A 429 means stop and wait; retrying into a full window restarts the wait. Timeouts and 5xx errors with no 429 are a service fault, not a rate limit, so read the log before naming the cause. Keep requests small and save work to disk as you go.

The three skills are plain files. Hermes's documented conditions for showing or hiding a skill are operating system, toolsets and tools; none is by provider or model (see Grounds). So each skill's description says when to load it, and you or your assistant decide.

## The measuring tool

`tools/request-budget/reqcount.py` reads a Hermes `agent.log` (or a copy of it), groups the model-call lines into sessions, and prints per session: calls, input, output and total tokens, median latency, the share of input served from cache, calls that report a `write` amount, and calls whose input grew far beyond the first call's. It reads only the file you name, writes nothing and makes no network connection.

### What a log line looks like

In a Hermes `agent.log`, each model call is one line. Before the words `API call #N:` the line carries a date and time, a level, the session id in square brackets and the name of the part of Hermes that wrote it. An invented example (every value is made up):

```text
2026-03-05 09:12:44,512 INFO [demo-7] agent.example_loop: API call #2: model=model-x provider=prov-y in=2400 out=60 total=2460 latency=1.8s cache=2000/2400 (83%) write=0 id=abc123
```

The tool does not need that first part to look any particular way. It finds `API call #N:` anywhere in a line, reads the `key=value` fields after it, and ignores the text before it. Lines without `API call #` are ignored and not counted as skipped.

A real log interleaves the lines of several sessions: one session's calls are mixed in with another's. The tool separates them by the bracketed id:

- The **session key** is the text inside the first square-bracket pair before `API call #` on the line (`demo-7` above). A line with no bracketed id gets the single key `(none)`.
- Calls are grouped by key, so interleaving does not matter. Within one key, a call numbered `#1` starts a new session, so an id that is reused later in the log gives a second session. Sessions are numbered in the order of their first call line.
- The **cache field** is `cache=R/I`, where R is the input served from cache and I is the input. It may be followed by ` (pct%)` and may be wrapped in square brackets, so `cache=2000/2400 (83%)` and `[cache=2000/2400 (83%)]` both read. A call with no cache field is still counted; it is left out of the cache share and shown as `calls_without_cache`.

Try it on the two synthetic examples. The first has only call lines, with no prefix and bracketed cache fields (the older shape):

```bash
python3 -I -B tools/request-budget/reqcount.py examples/reqcount-sessions.log
```

```text
SESSION 1: calls=3 input=900 output=350 total=1250 median_latency=2.0s cache_read_share=0.0889 write_calls=1 large_input_calls=1 calls_without_cache=0 skipped=0
SESSION 2: calls=2 input=400 output=200 total=600 median_latency=2.0s cache_read_share=0.1000 write_calls=1 large_input_calls=0 calls_without_cache=1 skipped=0
RESULT: OK
```

The second has five interleaved call lines from two session ids, plus one unrelated line that the tool ignores:

```bash
python3 -I -B tools/request-budget/reqcount.py examples/real-format.log
```

```text
SESSION 1: calls=3 input=3400 output=30 total=3430 median_latency=1.5s cache_read_share=0.7917 write_calls=3 large_input_calls=0 calls_without_cache=1 skipped=0
SESSION 2: calls=2 input=1100 output=45 total=1145 median_latency=2.5s cache_read_share=0.6667 write_calls=2 large_input_calls=0 calls_without_cache=1 skipped=0
RESULT: OK
```

To measure your own log, see "Measuring a Hermes log" in [docs/WORKFLOW.md](docs/WORKFLOW.md): save the output of `hermes logs` to a file and point the tool at it.

## Install

You do not have to install anything to use the method or the tool: read the habits above and run the tool from this folder. To give your assistant the skills:

```bash
python3 install.py --target hermes --dry-run   # preview, writes nothing
python3 install.py --target hermes             # install the three skills
```

Each skill goes into its own folder (`request-budget`, `request-budget-claude`, `request-budget-capped-tier`). If a skill of that name already exists and differs, the installer prints a notice and installs that skill as `<name>-alt` instead, and records the name in its manifest. Details, options and undo: [docs/INSTALL.md](docs/INSTALL.md). If an AI agent is installing for you, send it to [docs/AGENT-INSTALL.md](docs/AGENT-INSTALL.md). Privacy: [docs/PRIVACY.md](docs/PRIVACY.md).

Run every check with:

```bash
bash scripts/check.sh
```

It ends with `ALL CHECKS PASSED` on success. The tests are hermetic: no network, and `HOME` and the `XDG_*` variables point at temporary folders, so your real home directory is not used.

## Repository layout

```text
install.py                          installer (target, prefix, dry run, uninstall)
tools/request-budget/reqcount.py    the measuring tool
tools/request-budget/skills/        the three skills, one folder each, each with a SKILL.md
    request-budget/                 core, provider-neutral
    request-budget-claude/          Claude subscription plans
    request-budget-capped-tier/     free tiers with request caps
tools/request-budget/tests/         unit tests and one bad fixture per parser rule
examples/reqcount-sessions.log      synthetic worked-example log (call lines only)
examples/real-format.log            synthetic log in the real Hermes line shape, two interleaved sessions
scripts/check.sh                    runs every check
scripts/privacy-scan.py             privacy gate; terms file kept outside the repository
docs/                               INSTALL, AGENT-INSTALL, WORKFLOW, PRIVACY, TARGETS
README.md  LICENSE  NOTICE.md  CHANGELOG.md  AGENTS.md
```

## Licence and credits

MIT. See `LICENSE`. The method is restated from first principles; no text from another project's documents or skills is included. See [NOTICE.md](NOTICE.md) for what is and is not borrowed. Contributors and agents changing this repository: see [AGENTS.md](AGENTS.md).
