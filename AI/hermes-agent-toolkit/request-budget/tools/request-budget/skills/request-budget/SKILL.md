---
name: request-budget
description: Use when a task needs many tool calls. Cuts round-trips.
---

# request-budget

Spend few round-trips to the model on a task that needs many tool actions. This is the provider-neutral core. Two siblings add guidance for particular situations; see technique 9.

## When to Use

Load me when a task will take many tool actions (reading many files, checking many items, scraping, long research, a loop over a list) and you want few round-trips to the model. Nothing gates this skill on provider or model; the assistant or the person decides to load it.

Skip me for a one-step question. Measuring and batching cost more than they save when there is nothing to batch.

## Procedure

Nine techniques, in order of how much they usually save.

1. **Count round-trips, not tool calls.** One assistant turn is at least one request to the provider, and every request sends the whole conversation again. The aim is many tool actions with few round-trips: the fewer turns it takes to finish, the fewer times the conversation is re-sent.
2. **Put a loop into one script.** If a job repeats the same step for 30 items, write one script that does all 30 and run it in a single terminal or code-execution call. Do not spend one turn per item.
3. **Batch independent calls in one turn.** When two or more calls do not need each other's output (reading three files, running two searches), issue them together in the same turn. Run calls one after another only when a later call needs the answer of an earlier one.
4. **Read a long page once.** To read a web page, take its text in one read instead of scroll, snapshot, scroll, snapshot. After you click or type, look once at the result, then act; do not look again "to be sure".
5. **Keep tool output small.** Whatever a tool prints stays in the conversation for the rest of the session and is re-sent on every later turn. Use quiet flags, filters and line limits (`grep -c`, `head`, `--quiet`, a narrower query) so you pull in what you need and no more.
6. **Use plain text tools for text.** For an API reply, a JSON file or a page of plain text, `curl` or a text fetch is usually one call. A browser session for the same job usually takes several.
7. **When you meet a 429 or a "retrying" notice, stop and say so.** A 429 is the provider's "too many requests". Stop every non-essential call, tell the person plainly that the retry is waiting it out, and wait. Do not invent progress and do not fire more calls to "make it faster".
8. **Measure before you claim a saving.** Run `reqcount.py` (in this project's `tools/request-budget/` folder) on the agent's log: `python3 -I -B tools/request-budget/reqcount.py PATH`. Record only numbers it printed. If you did not measure, say "not measured". The tool reads a Hermes `agent.log` as it is (save a window with `hermes logs -n 20000 > agent-window.log` and pass that file as PATH). Each call line has a date, a level, a bracketed session id and a logger name before `API call #N:`, for example `2026-03-05 09:12:44,512 INFO [demo-7] agent.example_loop: API call #2: model=model-x provider=prov-y in=2400 out=60 total=2460 latency=1.8s cache=2000/2400 (83%) write=0 id=abc123` (invented values). The log interleaves several sessions; the tool separates them by the bracketed id (the first bracketed text before `API call #`; `(none)` if there is none), and a call numbered `#1` starts a new session under one id.
9. **Load the sibling for your situation.** On a Claude subscription plan, also load `request-budget-claude`. On a free tier that caps requests per minute or messages per period, also load `request-budget-capped-tier`. If the installer had to rename a skill because the name was taken, the sibling's name ends in `-alt`.

## Pitfalls

- Batching a call that needs an earlier call's output. Look at what each call needs before you put it in the batch.
- A script that hides failure. Make the script print one line per item and a final count, so a silent partial run cannot pass as a full one.
- Trimming output so far that you cannot tell what happened. Keep the error lines.
- Quoting a saving you did not measure.

## Verification

After the task, check the log with `reqcount.py` as in technique 8. Compare sessions: calls per session, input per session, and the share of input served from cache. The cache field may be `cache=R/I (pct%)` with or without square brackets; a call with no cache field is counted but left out of `cache_read_share`. State what the tool printed and nothing else. The tool counts; it does not judge whether a number is good.
