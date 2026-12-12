---
name: request-budget-claude
description: Use when on a Claude Pro or Max plan. Saves usage.
---

# request-budget-claude

Guidance for sessions that run on a Claude subscription plan (Pro or Max). It adds to the core skill `request-budget`; load that one too.

## When to Use

Load me when the session runs on a Claude subscription plan and you want to make the plan's limits last. Nothing gates this skill on provider or model: Hermes cannot switch a skill on by provider, so the assistant or the person decides to load it. If you are not on a Claude plan, leave me out.

Every rule below is backed by a page of Anthropic's documentation; the quotes and links are in `docs/WORKFLOW.md` under Grounds, with the ids (C1, C2 ...) shown here. Commands that belong to Claude Code are marked *(Claude Code)*; they are not Hermes commands.

## Procedure

1. **Fewer turns still wins.** Each turn re-sends the whole conversation. A subscription hides the price, but the same requests are what draw down your limits (C11). So the core skill's rule holds: do many things per turn, finish in few turns.
2. **Keep the cached prefix stable.** Claude caches the start of each request and reads it back cheaply on the next turn (a cache read costs about a tenth of normal input at the page's default rate, C1). The cache is keyed on the model, the effort level and fast mode; change any of them mid-conversation and the whole conversation is read again at full price (C2). The request is built in a fixed order, tools first, then the system prompt, then the conversation, and a change early in that order invalidates everything after it (C4). So choose the model and the effort level before you start (C6), and do not add or remove tools or rewrite always-loaded instructions in the middle of a session.
3. **Know the cache lifetime, and compact before a break.** Anthropic's session guide says the cache expires after an hour on a subscription (five minutes on an API key, or an hour if you set `ENABLE_PROMPT_CACHING_1H=1`). Every turn resets the clock. Come back later and the next turn reads the whole conversation again; resuming an old session almost always does too (C3). Before you step away, summarize while the cache is still warm: *(Claude Code)* `/compact` (C5). How a given Hermes setup caches is not documented in those pages; measure it (rule 8).
4. **One session per task.** A new task gets a new session (C5). In Hermes, `/new` starts a new session (Hermes docs). *(Claude Code)* `/clear` does the same. The exception is a follow-up that really needs what the last task loaded; the guide's example is writing the documentation for a feature you just built.
5. **Send bulky output to a subagent.** When the next step will produce a lot of output and you need only its conclusion (a code search, a verification run, a long read), give it to a subagent. It works in its own context and only its answer returns (C5).
6. **Match effort and model to the task.** Use the smaller model and lower effort for routine work, the larger model and higher effort for hard or unclear work, and set both at the start (C6). The reason is rule 2: switching later costs the whole conversation.
7. **Trim always-loaded context.** What is loaded before you type anything is re-sent on every turn. *(Claude Code)* `/context` in a fresh session shows what is loaded; keep the instruction file to specific instructions; move workflow-specific ones into skills, which load only when used; turn off a tool server you do not need with `/mcp` (C7). Tools and connectors are token-intensive (C9). In Hermes, `hermes prompt-size` prints the size of the fixed prompt for a fresh session (it runs offline).
8. **Know the plan limits, then measure.** Paid plans have a session limit that resets every five hours and weekly limits; Claude on the web, Claude Code and Claude Desktop all count toward the same limit; usage depends on conversation length and complexity, features, model and effort (C9). How a window counts usage is not documented precisely, so run `reqcount.py` on the log and compare sessions rather than guess. *(Claude Code)* `/usage` shows a plan usage breakdown with recommendations (C12).
9. **Spend tokens on the ask.** Efficient does not mean fewer tokens overall; it means the tokens you spend go toward what you asked for (C8). Do not shrink a session so far that it loses the information the task needs.

## Pitfalls

- Switching model or effort "just for this step" in a long conversation. The next turn pays to read everything again.
- Leaving a session idle for over an hour and then continuing it. The first turn back is the expensive one.
- Treating the Anthropic pages as a description of every setup. They describe Claude Code on a subscription or an API key; another client may cache differently.
- Quoting a saving you did not measure.

## Verification

Run `python3 -I -B tools/request-budget/reqcount.py PATH` on the Hermes agent log (or a saved window of it) before and after a change of habit. The log interleaves several sessions; the tool separates them by the bracketed session id on each call line. Read `cache_read_share` (how much input was served from cache) and `large_input_calls` (how many calls sent far more input than the first). Say what the tool printed.
