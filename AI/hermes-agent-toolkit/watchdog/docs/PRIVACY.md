# Privacy: what the repository reads, writes and sends

**Abstract.** The linked repository (commit 8d47ca7) reads Hermes log files, each watched profile's configuration file for its model name, the task board's database and an env file, and it writes small state files and a log into its own state folder. It sends two kinds of messages out of the machine: one tiny test request to the model provider, and Telegram messages that can contain profile names, model names and task titles. This page, which only describes it, collects nothing.

As of 2026-12-14, from reading the code and README at commit 8d47ca7. Nothing here was observed on a live install. Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

## 1. What the repository reads

| What | Why | Source |
|------|-----|--------|
| `agent.log` and `errors.log` of each watched profile (the default profile's under the Hermes home folder, the others under each profile's own folder) | To count requests and match failure lines. Hermes documents the layout [docs: DOC13, DOC16]. The file tree in Hermes's configuration page labels `errors.log` and `gateway.log` as having secrets auto-redacted [docs: DOC29]; this page did not search for the same statement about `agent.log`, so it makes no claim either way | [observed] (provider_watchdog.py, lines 193-197 and 394-414) |
| The first 30 lines of each watched profile's `config.yaml` | To learn the profile's configured model name for the test request | [observed] (provider_watchdog.py, lines 101-132) |
| The Hermes env file, whole (by default), or the file named by a variable | To read two values: the provider key and the Telegram bot token. The whole file is loaded into memory as key and value pairs; only two names are used | [observed] (provider_watchdog.py, lines 188-190 and 215-227) |
| The task board's database, read with a query for running tasks and their latest run | The second script uses it to find workers that look silent. The database is the Hermes task board's file [docs: DOC25] | [observed] (child_worker_watchdog.py, lines 61-62 and 115-154) |
| Worker logs for those tasks | To see whether a worker made a model request after it started | [observed] (child_worker_watchdog.py, lines 64-65 and 156-175) |
| The process table, for one process id at a time | To see whether a worker's process is still alive and looks like a Hermes worker | [observed] (child_worker_watchdog.py, lines 185-199) |

The repository reads logs that Hermes writes in the machine's local time [docs: DOC15]. It does not read message content on purpose, but a log line that it matches can contain whatever Hermes logged.

## 2. What the repository writes

All of it goes into the state folder, except the short-lived files in section 3.

- The main script's default state folder is under the Hermes home folder [observed] (provider_watchdog.py, lines 183-185). A variable moves it. The second script's default is a folder next to the script [observed] (child_worker_watchdog.py, lines 47-49), which the repository's ignore file excludes from version control [observed] (.gitignore).
- Files, main script: a burn snapshot, the latest detection result, the latest test-request result, the last test response body, the last body of a failed response (captured whole, with the key scrubbed), silence and restart records, a notification history, and one log file [observed] (README.md, lines 157-161; provider_watchdog.py, lines 243-258 and 360-375).
- Files, second script: a last-run record, a notification history and one log file [observed] (child_worker_watchdog.py, lines 81-105 and 344-349).
- The log files only grow; neither script trims or rotates them [observed] (provider_watchdog.py, lines 250-258; child_worker_watchdog.py, lines 97-105).
- A failed response body from the provider is stored as received, apart from the key. If a provider puts something personal in an error body, it ends up in a state file.

The state folder holds operational records of your own failures. The repository says never to archive it [observed] (README.md, line 157).

## 3. Where the secrets live

- **At rest:** in the env file, which this page and the repository both treat as the only place for the provider key and the bot token. The repository's own notes say the values are read at run time and never persisted anywhere [observed] (README.md, lines 187-188).
- **In use:** a secret is written into a temporary curl configuration file, created with owner-only permissions in the system's temporary folder, used once and deleted straight away. The key and the token are meant never to appear on a command line, in a log, in a state file or on screen [observed] (provider_watchdog.py, lines 274-310 and 545-566; child_worker_watchdog.py, lines 226-245). If a run is killed between writing and deleting, the file can remain; this page did not test it.
- **Scrubbing:** captured response text has the key replaced by asterisks before it is stored or printed [observed] (provider_watchdog.py, lines 261-266 and 311-312). The suite has a test named for secrets never leaking into logs, state or output, and it passes [observed] (command: `python3 -B tests/run_tests.py`, output in row OBS3 of [GROUNDS.md](GROUNDS.md)).
- **Names, not values:** the code may log the name of a missing key, never its value [observed] (provider_watchdog.py, lines 538-544).
- **Your part:** keep the env file readable by its owner only, and do not paste its contents anywhere. The suggestion in [ADOPTION.md](ADOPTION.md) section 9, a separate env file with only the two values, limits what the watchdog can read.

## 4. What leaves the machine

- **To the model provider:** one chat request with a one-token limit and the prompt `ping`, and only when failures have piled up [observed] (provider_watchdog.py, lines 290-300 and 779-785). The default address is on NVIDIA's API host; a variable changes it [observed] (provider_watchdog.py, line 53). The request carries your provider key.
- **To Telegram:** messages sent through the Telegram Bot API to the one chat id the operator sets [observed] (provider_watchdog.py, lines 545-556). What they can contain:
  - names of the watched profiles and of the gateway unit [observed] (provider_watchdog.py, lines 585-610);
  - the configured model's name, in the "model rotation needed" messages [observed] (provider_watchdog.py, lines 661-666 and 726-731);
  - a request and token rate line on every message [observed] (provider_watchdog.py, lines 447-449);
  - from the second script: a task's id, its title, the assignee, the process id and the reasons for the alarm [observed] (child_worker_watchdog.py, lines 328-339). A task title can carry private words. Telegram, a third party, sees them.
- **Nowhere else.** The scripts contain no other outbound address. The optional cron-pause switch runs a local Hermes command and sends nothing [observed] (provider_watchdog.py, lines 692-697).

## 5. What this page collects

Nothing. It is static text and a set of local checks. The check scripts under `scripts/` import no networking module and open no connection [observed] (command: a search of `scripts/` for networking and subprocess calls found none). They read the files in this folder and print to the terminal. No analytics, no cookies, no remote fonts or images.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.
