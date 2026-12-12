---
name: request-budget-capped-tier
description: Use when a free tier caps speed or messages. Avoids 429s.
---

# request-budget-capped-tier

Guidance for a tier that caps how fast you may send requests, or how many messages you may send in a period, as many free tiers do. It adds to the core skill `request-budget`; load that one too.

## When to Use

Load me when the tier you are on limits requests per minute or messages per period, or when you have just seen a 429 or a "retrying" notice. Nothing gates this skill on provider or model; the assistant or the person decides to load it. If the tier has no such cap, leave me out.

## Procedure

1. **Read the cap as a cap on speed or count, not on tokens.** A limit such as "40 requests per minute" (an example only; your tier's number may differ) counts requests, not how big they are. Fewer requests with more work in each help; many tiny requests hurt.
2. **A 429 means stop and wait.** It is the provider saying "too many requests". Stop sending, wait for the window to clear, then continue. Say plainly to the person that you are waiting.
3. **Do not retry into a full window.** Each retry sent while the window is still full counts against it and starts the wait again. One patient retry after the wait beats five quick ones.
4. **Tell a rate limit from an outage before you name the cause.** Timeouts, or hard 4xx and 5xx errors with no 429, are not a rate limit. They are a service or network fault. Read the log for a 429 first. Name "rate limit" only when a 429 is there, and say "service fault" when it is not.
5. **Do not run two heavy sessions on one model at once.** They share one cap. Finish one, then start the next.
6. **Prefer small requests that finish quickly.** A request that runs for minutes ties up the window and is the first thing lost to a timeout. Break big jobs into pieces that each complete on their own.
7. **Save work to disk as you go.** After each piece, write the result to a file. An interruption (a 429 that does not clear, a timeout, a closed terminal) then costs one piece, not the whole job.

## Pitfalls

- Reporting progress while a call is waiting out a retry. Say "waiting", not "working".
- Calling every failure a rate limit. Check for a 429 first (rule 4).
- Starting a second session "to get around" the cap. It shares the cap and makes the wait longer.
- Retrying in a tight loop. Use one wait, then one retry.

## Verification

Search the log for 429 before you state a cause: for example `grep -c 429 PATH` (replace `PATH` with your log file). Then run `python3 -I -B tools/request-budget/reqcount.py PATH` to see calls and median latency per session. PATH is a Hermes agent log or a saved window of it; the tool separates the interleaved sessions by the bracketed session id on each call line. Only the 429 lines prove a rate limit; slow calls followed by an error with no 429 point to a service fault.
