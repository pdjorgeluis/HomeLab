# Grounds

**Abstract.** This page lists the sources behind every statement that the other documents make about Hermes or about the linked repository: quotes from the official Hermes documentation with page and access date, the exact `--help` text of every Hermes command the documents name, and the facts read from the public snapshot at commit 8d47ca7, including the one test run. A source proves what it says. It does not prove that the statement holds on your install.

As of 2026-12-14, checked against Hermes v0.22.6. Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

## How to read this page

- **Accessed** is the date the page was read: 2026-12-14.
- **Quote** is text that exists on the page, copied word for word with the page's markup removed. Where the page's text breaks across lines the quote is joined into one line. Two pieces of one page joined by `...` are two separate stretches of text, each copied word for word.
- The documentation addresses used here, `https://hermes-agent.nousresearch.com/docs/...`, were answered with the page text served from `https://hermesagent.com/docs/...` on the access date. The quotes were checked against the text of that answer.
- Tags in the other documents point here: `[docs: ID]` to a row of the first table, `[help: ID]` to a row of the second, `[observed]` to the third table or to the file and line named beside it, and `[convention]` for a general practice that no Hermes page is cited for (for example, what a system manager's command prints).
- To check a quote yourself, open the page and use the browser's find for the quote. A quote can be split across lines or by markup; if the whole is not found, search its first words, then its last words.
- Documentation can describe a build newer or older than yours. Row HLP3 and row DOC27 show one such difference.

## Hermes documentation quotes

| ID | Used for | Source | Accessed | Quote |
|----|----------|--------|----------|-------|
| DOC1 | ADOPTION 5, 6, row 4; INCIDENT 4: what fallback does | Fallback Providers page, section "Primary Model Fallback": <https://hermes-agent.nousresearch.com/docs/user-guide/features/fallback-providers> | 2026-12-14 | "When your main LLM provider encounters errors — rate limits, server overload, auth failures, connection drops — Hermes can automatically switch to a backup provider:model pair mid-session without losing your conversation." |
| DOC2 | ADOPTION 5, 6; INCIDENT 4: a 429 triggers fallback | Fallback Providers page, section "When Fallback Triggers": <https://hermes-agent.nousresearch.com/docs/user-guide/features/fallback-providers> | 2026-12-14 | "Rate limits (HTTP 429) — after exhausting retry attempts" |
| DOC3 | INCIDENT 4: benching of a rate-limited primary | Fallback Providers page, section "Configuration": <https://hermes-agent.nousresearch.com/docs/user-guide/features/fallback-providers> | 2026-12-14 | "When a rate-limit response names its reset time, the primary is benched until exactly then (a provider that says nothing gets the exponential 60 s → 4 h backoff)." |
| DOC4 | ADOPTION 6: fallback is per turn | Fallback Providers page, section "Summary", table row "Main agent model": <https://hermes-agent.nousresearch.com/docs/user-guide/features/fallback-providers> | 2026-12-14 | "per-turn failover on errors (primary restored each turn)" |
| DOC5 | ADOPTION 6; INCIDENT 4: keys for one provider are a separate feature | Credential Pools page, opening paragraph: <https://hermes-agent.nousresearch.com/docs/user-guide/features/credential-pools> | 2026-12-14 | "Credential pools let you register multiple API keys or OAuth tokens for the same provider." |
| DOC6 | INCIDENT timeline: three retries before fallback | Configuration page, section on `agent.api_max_retries`: <https://hermes-agent.nousresearch.com/docs/user-guide/configuration> | 2026-12-14 | "how many times Hermes retries a provider API call on transient errors (rate limits, connection drops, 5xx) before fallback-provider switching engages. The default is 3 — four attempts total." |
| DOC7 | ARMING 3: Hermes prefers its own restart command | Messaging Gateway page, section "Direct systemctl restart / stop exits cleanly": <https://hermes-agent.nousresearch.com/docs/user-guide/messaging> | 2026-12-14 | "Prefer hermes gateway restart when in-flight agent turns matter: it asks the gateway to drain first ... and waits for the replacement, while a raw systemctl restart stops the current process on systemd's schedule." |
| DOC8 | ARMING 3: the drain setting and the cases it covers | Configuration page, agent settings, comment above `restart_drain_timeout`: <https://hermes-agent.nousresearch.com/docs/user-guide/configuration> | 2026-12-14 | "When the gateway stops or restarts (SIGTERM ... is how many seconds it lets in-flight chat turns keep running before it interrupts them" |
| DOC9 | ARMING 3, 6: the documented default | Messaging Gateway page, paragraph on a forced relaunch under launchd (macOS); the sentence itself is general: <https://hermes-agent.nousresearch.com/docs/user-guide/messaging> | 2026-12-14 | "the gateway interrupts in-flight chat turns after agent.restart_drain_timeout (default 0 — immediately; the user is told and the turn resumes on their next message)" |
| DOC10 | ARMING 3: interrupted sessions are flagged | Messaging Gateway page, section on restart-interrupted sessions: <https://hermes-agent.nousresearch.com/docs/user-guide/messaging> | 2026-12-14 | "When the gateway shuts down with an in-flight tool call or generation, the affected sessions are flagged as" |
| DOC11 | ARMING 3: kanban workers survive a unit restart | Kanban page, section "Workers and systemd cgroups": <https://hermes-agent.nousresearch.com/docs/user-guide/features/kanban> | 2026-12-14 | "Workers are fire-and-forget processes that outlive the dispatcher tick ... and survives that unit's exit or restart." |
| DOC12 | ARMING 3: delegated child sessions are retired | Kanban page, section "Kanban vs. delegate_task": <https://hermes-agent.nousresearch.com/docs/user-guide/features/kanban> | 2026-12-14 | "If the gateway goes down mid-child, the child is retired, never resumed." |
| DOC13 | ADOPTION 3; PRIVACY 1: where the logs are | CLI Commands reference, section `hermes logs`: <https://hermes-agent.nousresearch.com/docs/reference/cli-commands> | 2026-12-14 | "View, tail, and filter Hermes log files. All logs are stored in ~/.hermes/logs/ (or ... /logs/ for non-default agents)." |
| DOC14 | ADOPTION 3: rotated copies exist | CLI Commands reference, section `hermes logs`, "Log rotation": <https://hermes-agent.nousresearch.com/docs/reference/cli-commands> | 2026-12-14 | "Old logs are rotated automatically — look for" |
| DOC15 | ADOPTION 3; PRIVACY 1: log stamps are local time | Configuration page, section on timezone: <https://hermes-agent.nousresearch.com/docs/user-guide/configuration> | 2026-12-14 | "every line in ~/.hermes/logs/ is stamped in the machine's local time, which is what hermes logs --since compares against." |
| DOC16 | ADOPTION 3; PRIVACY 1: logs sit under each agent's own home | Running Many Gateways at Once page, table of per-agent resources, row "Logs": <https://hermes-agent.nousresearch.com/docs/user-guide/multi-profile-gateways> | 2026-12-14 | "agent.log / errors.log / gateway.log under the agent's own home" |
| DOC17 | ADOPTION 3: a user service and lingering | Messaging Gateway page, section "Headless VMs: user service + linger avoids root prompts": <https://hermes-agent.nousresearch.com/docs/user-guide/messaging> | 2026-12-14 | "a user service with lingering enabled gives you the same start-at-boot behavior with zero root involvement" |
| DOC18 | ADOPTION 3; ARMING 2; INCIDENT: one gateway for every agent | Multiplexing Gateway Internals page, section "Multiplexing Gateway": <https://hermes-agent.nousresearch.com/docs/developer-guide/multiplexing-gateway> | 2026-12-14 | "One gateway process can serve every agent in the install. ... The mode is on by default" |
| DOC19 | INCIDENT 5: rate-limited exits are requeued without counting | Kanban page, section on worker exit codes: <https://hermes-agent.nousresearch.com/docs/user-guide/features/kanban> | 2026-12-14 | "the dispatcher records that run as rate_limited and requeues the task without counting a failure, so a quota window is never booked as a protocol violation" |
| DOC20 | INCIDENT 5: a cooldown after a quota-wall requeue | Kanban page, section "Respawn guard": <https://hermes-agent.nousresearch.com/docs/user-guide/features/kanban> | 2026-12-14 | "Two cooldowns hold a card without ever counting against it: ... after a quota-wall requeue and infrastructure_cooldown after the host refused to place the worker ... window (default 300 s)." |
| DOC21 | INCIDENT 5: the respawn guard | Kanban page, section "Respawn guard": <https://hermes-agent.nousresearch.com/docs/user-guide/features/kanban> | 2026-12-14 | "The dispatcher refuses to re-spawn a ready or review task when its latest ended run recorded a quota/auth/429 error" |
| DOC22 | ADOPTION 6: a scheduled script with no model call | Script-Only Cron Jobs page, diagram caption and following paragraph: <https://hermes-agent.nousresearch.com/docs/guides/cron-script-only> | 2026-12-14 | "No LLM call. Zero tokens, zero agent loop, zero model spend. Script is the job. The script decides whether to alert." |
| DOC23 | ADOPTION table row 3: reading one configuration value | CLI Commands reference, section `hermes config get`: <https://hermes-agent.nousresearch.com/docs/reference/cli-commands> | 2026-12-14 | "Print a single config value by dotted key" |
| DOC24 | README: what the task board is | Kanban page, opening paragraph: <https://hermes-agent.nousresearch.com/docs/user-guide/features/kanban> | 2026-12-14 | "Hermes Kanban is a durable task board, shared across all your Hermes agents, that lets multiple named agents collaborate on work without fragile in-process subagent swarms." |
| DOC25 | README, PRIVACY 1: where the task board is stored | Kanban page, opening paragraph: <https://hermes-agent.nousresearch.com/docs/user-guide/features/kanban> | 2026-12-14 | "Every task is a row in ~/.hermes/kanban.db" |
| DOC26 | README: what the gateway is | Messaging Gateway page, opening paragraph: <https://hermes-agent.nousresearch.com/docs/user-guide/messaging> | 2026-12-14 | "The gateway is a single background process that connects to all your configured platforms, handles sessions, runs cron jobs, and delivers voice messages." |
| DOC27 | ADOPTION 10: the docs describe a `check` action | Fallback Providers page, section "Checking the chain", the sentence about `hermes fallback check`: <https://hermes-agent.nousresearch.com/docs/user-guide/features/fallback-providers> | 2026-12-14 | "reports whether each entry would work if the fallback switch reached it, without starting an agent session" |
| DOC28 | ARMING 3: interrupted sessions resume | Messaging Gateway page, section on restart-interrupted sessions: <https://hermes-agent.nousresearch.com/docs/user-guide/messaging> | 2026-12-14 | "On the next startup, the gateway schedules an auto-resume for each one" |
| DOC29 | PRIVACY 1: two logs are labelled secret-redacted | Configuration page, file tree at the top of the page: <https://hermes-agent.nousresearch.com/docs/user-guide/configuration> | 2026-12-14 | "Logs (errors.log, gateway.log — secrets auto-redacted)" |

## Hermes help text

Each block is the text printed by the command named, on Hermes v0.22.6, on 2026-12-14. Only `--help` and `--version` were run. No command that lists, creates, changes or deletes anything was run, and none of the commands in the decision table of [ADOPTION.md](ADOPTION.md) was run.

### HLP1: `hermes --version`

First line as printed (the following lines hold local paths and are left out).

```
Hermes Agent v0.22.6+1.g2323c4b.dirty (2026.9.24) · stable · local 2323c4b86e2e
```

### HLP2: `hermes --help`

The first lines, then the entries for the commands used on this page, then the `-p` example. A line of three dots marks where lines between them are left out; every other line is as printed.

```
usage: hermes [-h] [--version] [-z PROMPT] [--usage-file PATH] [-m MODEL]
              [--provider PROVIDER] [--reasoning LEVEL] [-t TOOLSETS]
              [--resume SESSION] [--no-restore-cwd] [--in DIR]
              [--continue [SESSION_NAME]] [--worktree] [--accept-hooks]
              [--skills SKILLS] [--yolo] [--pass-session-id] [--checkpoints]
              [--ignore-user-config] [--ignore-rules] [--safe-mode] [--tui]
              [--native] [--cli] [--dev]
              <command> ...

...
    fallback            Manage fallback providers (tried when the primary
                        model fails)
...
    gateway             Messaging gateway management
...
    status              Show status of all components
...
    pause               Emergency stop: pause cron/kanban dispatch and new
                        gateway turns
...
    config              View and edit configuration
...
    profile             Manage profiles — multiple isolated Hermes instances
...
    logs                View and filter Hermes log files
...
    hermes -p <profile> <cmd>     Run any command against a named profile's
                                  home (also --profile) — e.g. hermes -p coder gateway stop
```

### HLP3: `hermes fallback --help`

Whole output.

```
usage: hermes fallback [-h] {list,ls,add,remove,rm,clear} ...

Manage the fallback provider chain. Fallback providers are tried in order when
the primary model fails with rate-limit, overload, or connection errors. See:
https://hermes-agent.nousresearch.com/docs/user-guide/features/fallback-
providers

positional arguments:
  {list,ls,add,remove,rm,clear}
    list (ls)           Show the current fallback chain (default when no
                        subcommand)
    add                 Pick a provider + model (same picker as `hermes
                        model`) and append to the chain
    remove (rm)         Pick an entry to delete from the chain
    clear               Remove all fallback entries

options:
  -h, --help            show this help message and exit
```

### HLP4: `hermes fallback list --help`

Whole output.

```
usage: hermes fallback list [-h]

options:
  -h, --help  show this help message and exit
```

### HLP5: `hermes gateway list --help`

Whole output.

```
usage: hermes gateway list [-h]

options:
  -h, --help  show this help message and exit
```

### HLP6: `hermes gateway restart --help`

Whole output.

```
usage: hermes gateway restart [-h] [--system] [--all] [--force] [-y]
                              [--detach]

options:
  -h, --help            show this help message and exit
  --system              Target the Linux system-level gateway service
  --all                 Kill ALL gateway processes across all profiles before
                        restarting
  --force               Start a separate gateway for this profile even when
                        the default multiplexer already serves it (not
                        recommended: two pollers on one bot token, port
                        conflicts)
  -y, --yes, --interrupt
                        restart without asking even while sessions are live
                        (turns, cron jobs, background delegations): they are
                        interrupted. Without it the command names the live
                        work and asks y/N (refuses when there is no terminal).
                        --interrupt is the same flag
  --detach              Without an installed service, start the replacement in
                        the background (as `gateway ensure` does) instead of
                        in this terminal; used by apps that run the restart as
                        a short-lived client
```

### HLP7: `hermes logs --help`

The first 26 lines as printed.

```
usage: hermes logs [-h] [-n LINES] [-f] [--level LEVEL] [--session ID]
                   [--since TIME] [--component NAME]
                   [log_name]

View, tail, and filter agent.log / errors.log / gateway.log / gui.log / desktop.log / update.log / desktop-update-handoff.log

positional arguments:
  log_name           Log to view: agent (default), errors, gateway, gui,
                     desktop, update, handoff, or 'list' to show available
                     files

options:
  -h, --help         show this help message and exit
  -n, --lines LINES  Number of lines to show (default: 50)
  -f, --follow       Follow the log in real time (like tail -f)
  --level LEVEL      Minimum log level to show (DEBUG, INFO, WARNING, ERROR)
  --session ID       Filter lines containing this session ID substring
  --since TIME       Show lines since TIME ago (e.g. 1h, 30m, 2d)
  --component NAME   Filter by component: gateway, agent, tools, cli, cron,
                     gui

Examples:
    hermes logs                    Show last 50 lines of agent.log
    hermes logs -f                 Follow agent.log in real time
    hermes logs errors             Show last 50 lines of errors.log
    hermes logs gateway -n 100     Show last 100 lines of gateway.log
```

### HLP8: `hermes config get --help`

Whole output.

```
usage: hermes config get [-h] [--json] [--raw] [key]

positional arguments:
  key         Configuration key (e.g., model)

options:
  -h, --help  show this help message and exit
  --json      Print value as JSON
  --raw       Print credential values unmasked (default masks
              api_key/token/secret-shaped values)
```

### HLP9: `hermes pause --help`

Whole output.

```
usage: hermes pause [-h] [--reason REASON]

Engage the global emergency stop. Halts NEW work only — cron dispatch, kanban
dispatch, and new gateway turns — until `hermes resume`. Interactive CLI, TUI
and Desktop turns are gateway turns, so they are held too: each gets "Hermes
is paused" with the reason. Turns already running finish; in-flight work is
never killed.

options:
  -h, --help       show this help message and exit
  --reason REASON  Optional reason stored in the sentinel and shown to users
```

### HLP10: `hermes config --help`

Whole output.

```
usage: hermes config [-h]
                     {show,edit,get,set,unset,path,env-path,check,migrate} ...

Manage Hermes Agent configuration

positional arguments:
  {show,edit,get,set,unset,path,env-path,check,migrate}
    show                Show current configuration
    edit                Open config file in editor
    get                 Print a resolved configuration value
    set                 Set a configuration value
    unset               Remove a configuration value
    path                Print config file path
    env-path            Print .env file path
    check               Check for missing/outdated config
    migrate             Update config with new options

options:
  -h, --help            show this help message and exit
```

## Facts read from the public snapshot

The snapshot is a read-only clone of the repository at commit 8d47ca7, read on 2026-12-14. Line numbers are those of the files at that commit. Where a row says "read in full", the whole file was read.

| ID | Fact | Source and how checked | Accessed |
|----|------|------------------------|----------|
| OBS1 | The snapshot is commit 8d47ca7. It tracks sixteen files: `.gitignore`, `INSTALL.md`, `README.md`, `child_worker_watchdog.py`, `child_worker_watchdog.sh`, `provider-failure-watchdog-plan.md`, `provider_watchdog.py`, `provider_watchdog.sh`, `selftest_notify.py`, `watchdog-fix-spec-2026-10-18.md`, `tests/run_tests.py`, `tests/test_child_worker_watchdog.py`, `tests/test_provider_watchdog.py` and three log files under `tests/fixtures/` | The clone's current commit and its list of tracked files, printed by `git rev-parse --short HEAD` and `git ls-files`; the working tree had no changes (`git status --short` printed nothing) | 2026-12-14 |
| OBS2 | The history has six commits: one on 2026-10-16, four on 2026-10-19 and one on 2026-12-14. Two author names appear: the maintainer's handle on two commits and an earlier author name on four. The 2026-12-14 commit says in its message that the history is not rewritten | `git log --format='%h %ad' --date=short` and a count of `git log --format=%an`; `git show --stat 8d47ca7` for the message. The names themselves are not reproduced here | 2026-12-14 |
| OBS3 | The test suite passes. Run on 2026-12-14 from a copy of the clone (commit checked as 8d47ca7, no changes), with `HOME` set to an empty temporary folder that was still empty afterwards, using Python 3.14.9 and the command `python3 -B tests/run_tests.py`. The runner exited with status 0. Printed line: `Ran 66 tests in 13.213s`, then `OK`. Sixty-six result lines ended in `ok`. That is the basis of the statement `66 tests pass at commit 8d47ca7` | The output was saved to a file and read: the line `Ran 66 tests in 13.213s`, the line `OK`, a count of result lines ending in `ok`, and a listing of the empty home folder | 2026-12-14 |
| OBS4 | The repository's stated requirements: Linux with a systemd user session, `python3` (stated as 3.8 or newer, standard library only) and `curl`, a Hermes log layout of "this machine's age", one multiplexed gateway unit for all profiles, an env file with the provider key and the Telegram bot token, and a bot able to message the operator's chat | README.md, lines 175-189 (read in full) | 2026-12-14 |
| OBS5 | The timer runs every two minutes and the service is a one-shot unit | INSTALL.md, lines 97-136; README.md, line 70 | 2026-12-14 |
| OBS6 | Dry run is the default: any value of `DRY_RUN` other than exactly `0` is a dry run, and the unit file shipped in INSTALL.md sets it to `1` | provider_watchdog.py, lines 211-212; INSTALL.md, lines 105-109 | 2026-12-14 |
| OBS7 | When armed, the main script restarts one gateway unit through the user-level system manager | provider_watchdog.py, lines 611-622 (the call is at line 621) | 2026-12-14 |
| OBS8 | Three phrases can trigger a decision and seven are only recorded; detection counts recent trigger lines per profile and across profiles | provider_watchdog.py, lines 64-80 and 466-507 | 2026-12-14 |
| OBS9 | The test request is one chat completion with a one-token limit and the prompt `ping`, sent from a fresh `curl` process with a 15-second limit; the model is resolved from the environment, then from the profiles' configured model, then from an optional second-model variable, then from a constant; success means any probed model answered | provider_watchdog.py, lines 135-161, 274-326 and 329-381 | 2026-12-14 |
| OBS10 | The decision tree: probe works, restart (or skip with a rotation message); probe fails, silence mode with a five-minute quiet window and five-minute test spacing; two good tests in a row, one restart round | provider_watchdog.py, lines 639-747 and 752-785 | 2026-12-14 |
| OBS11 | Messages go straight to the Telegram Bot API, not through Hermes; repeats are limited by a five-minute window per message key and a ten-minute floor per restart-intent class | provider_watchdog.py, lines 46-47 and 512-572 | 2026-12-14 |
| OBS12 | State: the default state folder, the file names written, and the unbounded log file | provider_watchdog.py, lines 183-185, 231-258 and 360-375; README.md, lines 157-161 | 2026-12-14 |
| OBS13 | Secrets: default env-file path, the two default variable names, and the reader that loads the whole file into memory | provider_watchdog.py, lines 55-56, 188-190 and 215-227 | 2026-12-14 |
| OBS14 | The second script: 90-second first-request limit, 120-second heartbeat limit, a read of the task board database and worker logs, a process check, and a Telegram message. It has a `DRY_RUN` reader that nothing calls, and no restart path (a search of the file for `systemctl` finds one comment line). The README says it runs from a timer every two minutes; INSTALL.md does not mention it | child_worker_watchdog.py, lines 15, 34-35, 58-65, 115-199 and 254-350; README.md, lines 201-204; INSTALL.md (read in full) | 2026-12-14 |
| OBS15 | Live-mode safeguards: a thirty-minute cooldown per profile, a cap of two rounds an hour, one silence cycle an hour; cooldowns and rounds are recorded only in live mode | provider_watchdog.py, lines 40-47 and 577-604; README.md, lines 137-148 | 2026-12-14 |
| OBS16 | The repository's documents disagree in places: README.md section 1.2 lists seven phrases as triggers where the code lets three trigger; INSTALL.md line 49 expects 26 tests and line 210 expects 66 | README.md, lines 92-110; provider_watchdog.py, lines 64-80; INSTALL.md, lines 49 and 210 | 2026-12-14 |
| OBS17 | No document in the repository reports a measurement of the watchdog's benefit. The README rests the design on manual tests by the operator, written as prose, and calls a process restart the proven cure for a sustained throttle state | A search of README.md, INSTALL.md and the two design documents for words such as benefit, measured, saved and reduced found none used for a result; README.md lines 126 and 280-281 state the premise | 2026-12-14 |
| OBS18 | The optional cron-pause switch is off by default and runs one local Hermes command; the README warns that the command pauses per job and not globally | provider_watchdog.py, lines 692-697; README.md, lines 146-148 | 2026-12-14 |

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.
