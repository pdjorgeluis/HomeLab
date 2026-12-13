# The optional server and hook

**Abstract.** This page covers the two optional parts of the project: a small read-only search server that speaks the Model Context Protocol (MCP) over HTTP on 127.0.0.1, and a shell hook that adds the names and one-line summaries of matching pages to the first turn of a Hermes session. It shows how to run them by hand, the Hermes configuration snippets (an MCP server entry and a `pre_llm_call` hook entry), an example systemd user unit, and the risks in plain words. A section, "Should you use the hook?", helps you decide whether to switch the hook on: what it does and does not do, what it costs (with numbers measured on one machine on one day), where it fires when it should not, a check that it really fires, a trial for finding out whether it helps (this project has no such measurement), a decision table and how to turn it off. The installer installs none of this. The server and the hook are the least-tested parts of the project: Hermes itself was shown to list both entries, to connect to the server and to run the hook, but only in an isolated scratch Hermes home and never in a real chat session, and the unit was syntax-checked but never started.

As of 2026-12-13, checked against Hermes v0.22.6. Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

Nothing on this page is needed to run a library. You can keep, lint and query a library with the command line alone ([OPERATIONS.md](OPERATIONS.md) B2). Add these parts only if you have a reason: the ladder in [ADOPTION.md](ADOPTION.md) C6 puts them last (steps 5 and 6), and they depend on more than the rest of the project does. Every number and name here (port 8731, the 3-second hook wait, the unit's file name) is a changeable default.

## What they add

| Part | What it adds | What it is not |
|------|--------------|----------------|
| Server | Five read-only tools (`library_search`, `library_read`, `library_index`, `library_log`, `library_query`) that any MCP client can call, plus `GET /health` and `GET /suggest?q=` | Not a search engine with meaning: keyword scoring over compiled pages. Never looks in `raw/`. It writes nothing into the library |
| Hook | On the first turn of a session, a line such as "Relevant library pages: [[page]] (summary)..." added to the user's message, so the agent starts with pointers | Not a retrieval of text: names and one-line summaries only. Not a guarantee the agent reads the page |

## What you need

- Python 3 and this folder. The command line (`cli.py`) needs nothing more.
- **For the server:** the third-party package `mcp`, which brings `starlette`. It is the one exception to "standard library only", and only `tools/library/libserver/server.py` imports it, and only when the server starts. Tested with `mcp` 2.3.0 and `starlette` 1.9.0, found by running, with the interpreter that ran the server, `importlib.metadata.version("mcp")` and `version("starlette")` (the output is in GROUNDS, section "Commands"). Other versions are untested. Without `mcp`, `server.py` prints a message naming it and exits 2, and the server tests skip with a message.
- **For the hook:** `bash`, `curl` and `python3`.
- **For the example unit only:** `systemd` on Linux (a user instance).

## Run the server by hand

```bash
LIBRARY_ROOT=/path/to/your/library LIBRARY_SERVER_PORT=8731 python3 -I -B tools/library/libserver/server.py
```

The root has no default: set `LIBRARY_ROOT` or pass `--root DIR`. The port is `LIBRARY_SERVER_PORT` (default 8731). The address is not a setting: it is 127.0.0.1, always. The MCP endpoint is `http://127.0.0.1:8731/mcp`. The server writes nothing into the library; with `LIBRARY_SERVER_LOG=/path/to/file.log` it appends a line per request to that file, and it refuses a path inside the library.

A real run against the example library, on port 8797, 2026-12-13:

```text
libserver: serving on http://127.0.0.1:8797/mcp  (health: /health, hook: /suggest?q=...)
$ curl -s http://127.0.0.1:8797/health
{"status":"ok","pages":10}
$ curl -s "http://127.0.0.1:8797/suggest?q=when%20to%20plant%20garlic"
{"context":"Relevant library pages: [[when-to-plant-garlic]] (a rule-of-thumb answer), [[companion-planting]] (traditional pairings). Read them for context."}
$ curl -s "http://127.0.0.1:8797/suggest?q=quantum%20chromodynamics"
{"context":""}
$ ss -ltn | grep ':8797 '
LISTEN ... 127.0.0.1:8797
```

`scripts/smoke-server.sh` does this and more (an MCP initialize and a `library_search` call over HTTP, the hook with the server up and down, a check that the example library is unchanged) and ends `SMOKE PASSED`; `scripts/check.sh` runs it only when `mcp` is importable and the port is free, and otherwise prints a `SKIPPED` message.

## Snippet 1: the MCP server entry (not installed by the installer)

Add the server to the Hermes configuration, by hand or with `hermes mcp add`. By hand, in `config.yaml`:

```yaml
mcp_servers:
  library:
    url: "http://127.0.0.1:8731/mcp"
```

MCP support ships with the standard Hermes install (GROUNDS MC1). The shape (a server name under `mcp_servers:`, with a `url:` for an HTTP server) follows the Hermes MCP page (GROUNDS MC2, MC3). That page describes HTTP servers as remote endpoints; an address on the same machine uses the same `url:` form, as far as the page says (GROUNDS PP3); in an isolated Hermes home it connected (GROUNDS V27). Hermes prefixes each tool with `mcp_<server_name>_`, so with the name `library` the tools appear as `mcp_library_library_search` and so on (GROUNDS MC4); to expose fewer, Hermes documents an include list, "Only those MCP server tools are registered" (GROUNDS MC5). To check the connection, `hermes mcp test library` is listed in `hermes mcp --help` (GROUNDS V3).

**Tested in part, not in a live session.** The entry was **not** added to a real Hermes configuration, and `hermes mcp add` was not run. It was tried in an isolated Hermes home: the variable `HERMES_HOME` pointed at a scratch folder holding a `config.yaml` with only this entry (port 8797), and the checksum of the real `config.yaml` was identical before and after. There, `hermes mcp list` showed the entry (`library  http://127.0.0.1:8797/mcp  all  ✓ enabled`), and `hermes mcp test library` printed `✓ Connected`, `✓ Tools discovered: 5` and the five tool names (GROUNDS V27). Not tested: a chat session that calls one of the tools. The server itself was also tested with the `mcp` package's own client, over HTTP. Undo: remove the entry (`hermes mcp remove` is listed in `hermes mcp --help`; not run) and stop the server.

## Snippet 2: the `pre_llm_call` hook entry (not installed by the installer)

```yaml
hooks:
  pre_llm_call:
    - command: "/path/to/library/tools/library/libserver/session-inject.sh"
      timeout: 10
```

What Hermes documents about this: shell hooks are declared under `hooks:` in `config.yaml` (GROUNDS HK1); `pre_llm_call` fires once per turn and its returned context is injected into the current turn's user message (GROUNDS HK2); the event's documented fields include `is_first_turn` and `user_message` (GROUNDS HK11); the script receives a JSON payload on standard input, with the event's fields, among them `user_message`, under `extra` (GROUNDS HK3, HK9); a script prints `{"context": "..."}` to inject text (GROUNDS HK4); `timeout` defaults to 60 seconds and is capped at 300 (GROUNDS HK5). The script reads the fields from `extra` and accepts a flat payload as well; a multimodal first message (a list of parts) is reduced to its text parts (GROUNDS HK10).

Whether to add it at all is a separate question, answered in "Should you use the hook?" below: it is optional, the project recommends starting without it, and it has not been shown to help.

Things to know before you add it:

- **The command is not run through a shell** (GROUNDS HK6), so you cannot put `LIBRARY_SERVER_PORT=9000` in front of it. The script uses port 8731 unless the variable is set in the environment of the process that runs Hermes.
- **Consent.** Hermes asks you to approve each new (event, command) pair the first time it sees it, and stores the decision in an allowlist file (GROUNDS HK7). Hermes also notes that the allowlist keys on the command text, not on the script's contents, so editing the script afterwards does not ask again (GROUNDS HK12). Anyone who can edit `session-inject.sh` can change what runs.
- **Check it** with `hermes hooks list` and `hermes hooks test pre_llm_call` (both listed in `hermes hooks --help`, GROUNDS V8). Both were run against this entry in an isolated Hermes home (see below).
- **Undo:** delete the entry; `hermes hooks revoke` removes the consent record (listed in the same help).

**Tested in part, not in a live session.** The entry was **not** added to a real Hermes configuration, so a real chat turn has never run this script here. It was tried in an isolated Hermes home (`HERMES_HOME` pointing at a scratch folder with only this entry; the real `config.yaml` checksum was identical before and after). There:

- `hermes hooks list` showed the entry with `timeout=10s` and `✗ not allowlisted`: Hermes had not yet been asked to approve it, which is the consent step above (GROUNDS V25).
- `hermes hooks test pre_llm_call` ran the script (exit 0, about 0.13 seconds). With the server up and a payload file `{"user_message": "when to plant garlic"}` merged in, the script printed the context line and Hermes reported it as `parsed (Hermes wire shape)`; with the server stopped, Hermes reported `hook contributed nothing to the dispatcher` (GROUNDS V25).
- A scratch wrapper that recorded standard input showed what Hermes hands a `pre_llm_call` hook: a JSON object with `hook_event_name`, `tool_name` (null), `tool_input` (null), `session_id`, `cwd`, `profile`, and the event's fields, including `user_message` and `is_first_turn`, under `extra`. This is a synthetic payload built by `hermes hooks test`, not a real turn, and it confirms that the script reads the fields where Hermes puts them (GROUNDS V26).

Not tested: a real chat turn, with consent given, in which Hermes injects the context into the model's request. The script was also fed payloads by hand. Real output, 2026-12-13, server up:

```text
$ echo '{"hook_event_name": "pre_llm_call", "tool_name": null, "session_id": "s1", "extra": {"is_first_turn": true, "user_message": "when to plant garlic"}}' | bash session-inject.sh
{"context": "Relevant library pages: [[when-to-plant-garlic]] (a rule-of-thumb answer), [[companion-planting]] (traditional pairings). Read them for context."}
rc=0
$ (same, with "is_first_turn": false)
rc=0            (nothing printed)
$ (server stopped)
rc=0            (nothing printed)
```

## Example systemd user unit (shown as text; never installed by anything here)

Save as `~/.config/systemd/user/library-server.service` if you want the server to run in the background. Replace every placeholder.

```ini
[Unit]
Description=Library read-only search server (127.0.0.1 only)

[Service]
Type=simple
Environment=LIBRARY_ROOT=/path/to/your/library
Environment=LIBRARY_SERVER_PORT=8731
ExecStart=/path/to/python3-that-has-mcp -I -B /path/to/library/tools/library/libserver/server.py
Restart=on-failure
RestartSec=5
NoNewPrivileges=yes

[Install]
WantedBy=default.target
```

**Untested except as stated.** What was run: the same unit with real paths, as a copy in a scratch folder, through `systemd-analyze --user verify library-server.service`, which exited 0 with no complaint; the unit file was never placed in a systemd folder, enabled or started, and the number of unit files with "library" in their name was the same before and after. What was not run: starting it, restart behaviour, start at login. To use it you would run `systemctl --user enable --now library-server.service` and check it with `systemctl --user status library-server.service`; those two commands were not run. Undo: `systemctl --user disable --now library-server.service`, then delete the file.

## Fail-open behaviour

The hook is built so that nothing it does can break a turn: it prints nothing and exits 0 when the server is down, does not answer within 3 seconds (`LIBRARY_HOOK_TIMEOUT`), finds nothing, or receives a payload it does not understand; it acts only on the first turn; and it reads at most the first 500 characters of the message. The server answers `/suggest` with an empty context when nothing matches. Hermes says hook errors are isolated and logged rather than crashing the agent (GROUNDS HK8); the script does not depend on that, because it exits 0 in every case (GROUNDS PP4). This protects the turn, not the content: see the risks.

## Should you use the hook?

**Short answer.** The hook is optional, and the project recommends starting without it. It gives an agent no access it did not already have: it adds one line to the first message of a session, which names pages and may or may not be followed. It costs a little time and a few tens of words each time it fires, and a larger indirect cost in what an agent then reads. **This project has no measurement that the hook helps.** Turn it on only after the server is in use and you can see agents under-using the library (the last rung of the ladder, [ADOPTION.md](ADOPTION.md) C6, step 6), and keep it only if a trial like the one below says it earns its place.

Every figure in this section marked "measured" is from one run, on one Linux machine (four cores, Python 3.14.9, Hermes v0.22.6), on 2026-12-13, against the ten-page example library with the server on a scratch port. Read them as orders of magnitude. The commands are given so that you can take your own, and your numbers will differ.

### What it does, and what it does not do

- **It nudges.** On the first turn of a session, the script asks the server which compiled pages match the first message. If any do, Hermes adds one line to that message, for example `Relevant library pages: [[when-to-plant-garlic]] (a rule-of-thumb answer), [[companion-planting]] (traditional pairings). Read them for context.` At most two pages are named (a constant in `core.py`). The line holds page names and the one-line summaries from `index.md`, for compiled pages only: never raw text, never a page body.
- **It does not give access.** Access is the server's five tools (or plain file reading). An agent that has the MCP entry can search and read the library whether or not the hook exists. The hook is a separate switch: neither needs the other.
- **It does not make the agent read anything.** "Read them for context" is text in a message. An agent still has to open the pages, and may not.
- **It acts once per session.** Hermes runs a `pre_llm_call` hook once per user turn, not once per model call inside a turn (GROUNDS HK16). The script exits at once on every turn after the first. It keeps no state and learns nothing.

### What it costs

| Kind of cost | What it is | Measured here (2026-12-13; GROUNDS V33, V34) |
|--------------|------------|-----------------------------|
| **Time, first turn, a match** | Starting `bash`, two `python3` and `curl`, plus the server's lookup | Whole script: median 0.083 s over 30 runs (fastest 0.078, slowest 0.110). `curl` alone against `/suggest`: 0.011 s. Most of the time is starting processes, not searching |
| **Time, first turn, no match** or **server not running** | The same, ending early | 0.081 s (no match) and 0.078 s (connection refused), median of 30 each |
| **Time, every later turn** | The script starts and exits | 0.043 s, median of 30 |
| **Time, worst case** | A server that accepts the connection and never answers: the script gives up after `LIBRARY_HOOK_TIMEOUT` seconds (default 3), prints nothing, exits 0 | 3.06 to 3.08 s over 3 runs; with the variable set to 1: 1.06 s. The `timeout: 10` in the Hermes entry is a second, outer limit (GROUNDS HK5) |
| **Tokens when it fires** | The injected line, added to the user's message (GROUNDS HK2) | 14 to 22 words (117 to 152 characters) for six different queries: roughly 20 to 30 tokens at the 1.3-tokens-per-word rule of thumb used elsewhere in these pages. Two pages at most, but nothing in the code caps the length of an index summary, so long summaries make a long hint |
| **Tokens on later turns** | Hermes puts the context into the user's message, never the system prompt, to keep the provider's prompt cache (GROUNDS HK17), and may store that exact message with the turn for replay (GROUNDS HK18) | Not measured. Expect the same few tens of tokens to ride along in the session's history; how a provider bills them was not checked |
| **Indirect cost: what the agent reads next** | An agent that follows the hint reads a whole page, which then sits in the conversation and is sent again on every later model call | **This is the real cost.** The example pages are 33 to 56 words each (six measured). A page at the 200-line limit that `lint.py` checks, at about 12 words a line, would be roughly 2,400 words, or about 3,100 tokens. That is arithmetic, not a measurement. Two such pages are hundreds of times the size of the hint they came from |

To take your own timings, run this from the folder holding the script, with the server up on your port (set `LIBRARY_SERVER_PORT` if it is not 8731). Divide by 20:

```bash
time (for i in $(seq 20); do echo '{"extra":{"is_first_turn":true,"user_message":"a question your library answers"}}' | bash session-inject.sh >/dev/null; done)
```

On this machine that loop took 2.17 s (0.108 s a run, loop overhead included) for a first turn and 1.30 s (0.065 s a run) with `is_first_turn` set to `false`.

### Where it fires when it should not

- **One shared word is enough.** The server ranks every compiled page by the words the message shares with the page's title, tags, body and index summary, after stemming and dropping common words. It keeps every page with a score above zero and names the best two: there is no minimum score. A library with a broad vocabulary matches almost anything.
- **Measured (GROUNDS V34), three first messages that have nothing to do with gardening** (the example library is about a community garden) each fired and named two pages: "Please empty the compost folder and rotate the logs before the release" (composting, tool shed); "Build the water tank dashboard: fix the schedule of the tool timeout" (watering schedule, tool shed); "Refactor the seed handling in the random number tool; the plot of the chart is wrong" (tool shed, seed library). The shared words were ordinary ones: *compost*, *schedule*, *tool*, *seed*, *plot*.
- **It fires most on long or templated first messages:** task cards handed to worker agents, pasted logs, a standard preamble. More words, more chances of a match, and a template makes the same words arrive in every session. The script cuts the message to its first 500 characters before asking the server, so the head of a template decides. Measured (GROUNDS V34): a keyword inside the first 500 characters fired; the same keyword after character 520 did not.
- **The hook is set per Hermes profile.** Shell hooks are declared in each agent's own `config.yaml` (GROUNDS HK1), so with several profiles you choose for each one. It is most useful on an agent that answers questions from the library, and least useful on an agent that only builds things and receives templated task cards: there, every hint is noise.

### What can go wrong with it

The risks are listed in full below ("Risks, in plain words"); three matter most for this decision.

- **Whoever can edit a compiled page or `index.md` can steer what an agent reads at session start.** The hint arrives inside the user's own message, not the system prompt (GROUNDS HK17), so an agent may give it the weight of something the user said (an inference; not tested). The server and the hook read compiled pages only, never `raw/`, but a compiled page is only as clean as the keeper's reading.
- **Anything that can reach the server's port can read the library.** The server listens on 127.0.0.1 only and has no login.
- **The script runs with your credentials on every session start of that profile** (GROUNDS HK21), and Hermes's consent follows the command text, not the script's contents (GROUNDS HK12). Keep the script where only you can write to it.

### Does it really fire? A check you can run

You need this check because the hook is built to fail without a sound. Hermes hands a shell hook its event fields under `extra` (GROUNDS HK3). A script that looks for them at the top level finds nothing, prints nothing and exits 0, and Hermes accepts that: it treats empty output as a no-op (GROUNDS HK14), and a hook that does fail is fail-open by default: such failures "log a warning but do not abort the agent loop" (GROUNDS HK13, HK15). A hook that is broken, a hook that never ran and a hook with nothing to say all look alike from the chat.

I ran the difference in an isolated Hermes home (GROUNDS V30). An earlier version of this script, which read the top level, was run by `hermes hooks test` with a first message that matches: Hermes reported `exit=0` and `hook contributed nothing to the dispatcher`, and the server's log gained no line. The current script, on the same message, printed its context and the log gained one `suggest` line. Only the log told them apart.

1. **Turn the server's log on.** Start the server with `LIBRARY_SERVER_LOG=/path/to/server.log`, a path outside the library (inside it, the server refuses to start). The server appends one line per event, with no timestamp and no session identifier:

   | Line | When |
   |------|------|
   | `server start port=8731` | the server starts |
   | `suggest query='...'` | every call to `/suggest`, matched or not; the text is the first 500 characters of the first message |
   | `tool=search query='...' max_results=5`, `tool=read page_name='...'`, `tool=index`, `tool=log last_n=10`, `tool=query question='...'` | each tool call |
   | `skip page <name>: ...` | a page that could not be read |

   The log therefore holds first messages. Keep it private (risk 5 below).
2. **Count the `suggest` lines.** `grep -c '^suggest ' /path/to/server.log`. Note the number.
3. **Start a fresh session** on the profile that has the hook, and send a first message.
4. **Count again.** One new `suggest` line per new session means the hook fired. `tail -n 1` shows what was sent. No new line means it did not fire; go to step 5.
5. **Ask Hermes.** `hermes hooks list` shows each entry with its timeout and its consent state, and `hermes hooks doctor` checks the executable bit, the consent, a change to the script since approval, and whether the output is valid JSON (GROUNDS HK19, V28). In the isolated home, before approval, they printed `✗ not allowlisted` and `hook will NOT fire at runtime`. Consent is a likely cause in a service: Hermes asks only in a foreground `hermes chat` (GROUNDS HK20), so an agent that runs anywhere else is never asked, and its hook has to be approved another way (the Hermes page lists three); until then `doctor` says the hook will not fire (GROUNDS V28). Other causes are a profile other than the one you meant, a server on another port than the script expects (the command is not run through a shell, so put the port in the environment of the Hermes process; GROUNDS HK6), and a server that is not running.
6. **Fire it by hand.** `hermes hooks test pre_llm_call --payload-file F`, where `F` holds `{"user_message": "a question your library answers"}`, runs the script against a synthetic payload (GROUNDS V29). The test and `hooks doctor` also run the script, so each adds a `suggest` line: do not count them as sessions.

A hook edit does not need a new consent when the command string is unchanged (GROUNDS HK12); `hermes hooks doctor` flags that the script changed since approval, so you can look.

**Not done: a real chat turn.** Hermes v0.22.6 sends every turn through the one gateway of the host, which here was already serving other agents; I did not start a second one or touch it. So no real turn was run, and whether Hermes injected the line into a model request was not observed. Steps 1 to 4 are how you find out on your own setup.

### Does it help? A trial you can run

Nothing in this project measures whether the hook helps an agent. Do not assume it does. This is a recipe for finding out on your setup; every number in it is a changeable default.

1. **Choose the agents and the period.** One profile that answers questions from the library, and, for comparison, the same profile without the hook (a period before, or a twin profile). As a default, run for a week or until about twenty sessions have started, whichever is first.
2. **Log.** Start the server with `LIBRARY_SERVER_LOG` (above) and keep one log per period.
3. **Count how often it fired:** `grep -c '^suggest ' server.log`. Count how many were followed by a read of the library, with the script below, which counts a `tool=read` or `tool=query` line before the next `suggest` line.
4. **Ask the human.** After each session, or at the end of the week: "Was the hint useful: yes, no, or I did not notice it?" and "Did the agent open a page it would not have opened without it?" Their answers are the measure that counts.
5. **Compare with the period without the hook:** library reads per session, the human's judgement of the answers, and, if your tooling reports it, tokens per session.
6. **Decide before you look.** For example: keep the hook if at least half the hints were followed and the human called most of them useful. That example is a default, not a finding.

```awk
/^suggest /            { if (open) unfollowed++; open = 1; total++; next }
/^tool=(read|query) /  { if (open) { followed++; open = 0 } }
END { if (open) unfollowed++
      printf "suggest calls: %d; followed by a read or query before the next suggest: %d; not followed: %d\n", total, followed, unfollowed }
```

Save it as `count.awk` and run `awk -f count.awk server.log`. I tried it on a log I produced from four invented sessions, using the real hook and a real MCP client (GROUNDS V32). Three sessions had a hint, and two of those were followed by a read; the fourth had no match, and its agent read a page anyway. The script printed `suggest calls: 4; followed ...: 3; not followed: 1`. It counts the fourth session as followed, so it **over-counts by one**. Two limits follow from the log's design: the server logs a `suggest` line even when nothing matched, so a shown hint cannot be told from an empty answer; and with no timestamps or session identifiers, reads from two agents running at once cannot be told apart. Run one agent at a time during the trial, or treat the count as an upper bound.

### The decision table

| Your situation | Use the hook? | Why |
|----------------|---------------|-----|
| The server is not set up or not in use yet | **No** | Do the earlier rungs first; the hint has nothing to point an agent at |
| Agents answer questions from the library and you see them answering without opening it | **Try it, on one profile, as a trial** | This is the case it was written for |
| The agent only builds things, or receives templated task cards | **No** | Matches on ordinary words; the hint is noise on every session |
| The agent's own instructions already start by reading the schema and index (as the `library-ask` skill does) | **Probably no** | It already looks at the index at session start; the hint adds a second pointer |
| The library has a few pages | **No** | Reading the index is cheap; there is little to point at |
| The library is large and its index is too long to read at session start | **Maybe** | A short pointer can help, but the server's search already does that on request |
| Other people use the machine | **Weigh the server, not the hook** | The server's port is readable by every local process whether or not the hook exists (risk 1) |
| You cannot set the server's log or count lines | **No** | You could not tell whether it works, and it fails without a sound |
| You have several profiles | **Decide for each one** | The entry is in each profile's own `config.yaml` |

### Recommendation

Optional. It is the last rung of the ladder: start without it. Turn it on only when all three hold: the server is in use; you have seen agents under-use the library (for example, an agent answers a library question and the log shows no `tool=read` or `tool=query` line); and you have set the log and can count. Begin with one profile and run the trial. Keep the hook only if the trial and the human say it earns its place; otherwise turn it off. The project has not shown that it will.

### How to turn it off

Delete its entry under `hooks:` in the profile's `config.yaml`. Nothing else changes: the server, the MCP entry, the library and its pages stay as they are, and the script file may stay where it is. Afterwards `hermes hooks list` should show no entry (GROUNDS V31), and the count of `suggest` lines should stop growing. Hermes documents that a change to the `hooks:` block takes effect within about 30 seconds on a running gateway (GROUNDS HK22); that timing was not tried here, so test with a session started after the edit. If you also want the consent record gone, `hermes hooks revoke` with the command string removes it (GROUNDS V8).

### What this section does not know

It does not know that the hook helps, or that it does not. It was not run in a real chat turn. The timings are from one machine, one day and a ten-page library: the lookup time on a library of hundreds of pages was not measured. The token sizes are words times a rule of thumb, and how any provider bills a repeated hint was not checked. Whether an agent gives the hint more weight because it sits in the user's message is an inference.

## Risks, in plain words

1. **Anything that can reach the port can read the library.** The server has no login. It listens on 127.0.0.1, so only programs on the same machine can reach it, but every program on that machine can, for every user. Whether a web page open in a browser on the same machine can reach it was not tested; treat any local process, a browser included, as a possible reader. Do not forward the port to another machine, and do not change the address; if you must share a library, put your own authenticated service in front, which this project does not provide.
2. **A poisoned compiled page can steer an agent.** The pages are text that an agent will read. If a page was written from a hostile source, or edited by someone who should not have, it may contain instructions aimed at whichever agent reads it. The server makes reading easier and does nothing to make the text safer. Raw files are never searched or returned, which removes the most exposed layer, but the pages compiled from them are only as clean as the keeper's reading.
3. **The hook puts keeper-written text into every matching first turn.** It injects page names and the one-line summaries from `index.md`: compiled pages only, never raw text, never page bodies. Those summaries are still text an agent wrote, they cost tokens, and a stale summary can mislead.
4. **`library_query` returns page text.** Its answer is paragraphs extracted from compiled pages, with `[[wikilink]]` citations. It does not reason; the agent that receives it does.
5. **The first message is sent to the local server.** The hook puts up to 500 characters of the first message into the address of a request to 127.0.0.1. If you switch on `LIBRARY_SERVER_LOG`, that log records the queries; keep it outside the library and out of any shared place.
6. **The hook is a script that runs on every first turn,** and Hermes's consent is tied to the command text (see above). Keep the script where only you can write to it.
7. **Third-party packages.** `mcp` and `starlette` are the only packages in the project that are not the standard library. Pin the versions you tested and update them on purpose.
8. **They are the least-tested parts.** See below.

## What was and was not tested

| Part | Tested, how | Not tested |
|------|-------------|------------|
| Library logic (search, read, index, log, query, suggest) | Unit tests (no network, no real home folder), `cli.py` runs, `SMOKE PASSED` | Large libraries; non-English text |
| Server | Unit tests with `mcp` 2.3.0; `scripts/smoke-server.sh`: an MCP initialize and a `library_search` call over HTTP, `/health`, `/suggest`, loopback-only socket, example library unchanged, port freed | A live Hermes session calling the tools; other `mcp` versions; many clients at once |
| Hook script | Unit tests (first turn, not first turn, empty message, empty context, server down, slow server, garbage payload, long message, loopback only); by hand, with the server up and down, the nested payload with fields under `extra` and a multimodal message. **No unit test covers the nested `extra` shape or the multimodal message**: those two were exercised by hand only | A live Hermes session running it; Windows or macOS |
| Hook: cost, noise, the "does it fire?" check | Timings, injected size, false matches, the 500-character cut, a hung server, `hermes hooks list`, `doctor` and `test`, and a counting recipe on a log from four invented sessions: all on one machine on 2026-12-13, against the ten-page example library, in an isolated Hermes home (GROUNDS V28 to V34) | A real chat turn; large libraries; whether the hook helps an agent (no measurement exists); how any provider bills the injected line |
| MCP entry, hook entry | Shapes checked against the Hermes pages (GROUNDS); both parse as YAML (checked with a YAML parser, which is not the same as Hermes accepting them); in an isolated Hermes home, `hermes mcp test` connected and listed five tools, and `hermes hooks test` ran the hook and parsed its output (GROUNDS V25 to V27) | Adding either to a real configuration; a real chat session using either; consent given through Hermes's prompt |
| Example unit | `systemd-analyze --user verify` on a copy | Enabling or starting it |
| Platform | Linux only | Anything else |

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.
