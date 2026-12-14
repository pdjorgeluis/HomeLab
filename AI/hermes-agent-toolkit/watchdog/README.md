# watchdog

A fit guide for one existing public repository: a provider watchdog for Hermes Agent. This page links to that repository, describes it in its own words, and adds what the repository lacks: a guide to whether you should run it, what arming it costs and risks, and what one real incident taught. It contains no code from the repository.

**Abstract.** The linked repository ([github.com/pdjorgeluis/hermes-provider-watchdog](https://github.com/pdjorgeluis/hermes-provider-watchdog), snapshot commit 8d47ca7) holds two small Python scripts that watch a Hermes install for failing model requests and tell an operator by Telegram message; in a second, opt-in mode the first script restarts the Hermes gateway. This page says what the scripts do, who should not run them, what arming costs, and what one night of a six-hour rate wall showed in one setup. It claims no measured benefit, and the repository has none measured.

As of 2026-12-14. The Hermes help text quoted here was printed by Hermes v0.22.6 (build string in [docs/GROUNDS.md](docs/GROUNDS.md)). Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

Words used here: the **operator** is the person who owns the machine and decides; an **adopter** is anyone, human or agent, deciding whether to run the repository; a **profile** is one isolated Hermes instance with its own configuration [help: HLP2]; the **gateway** is the Hermes background process that connects chat platforms to the agents [docs: DOC26]; a **provider** is the hosted-model service that answers the agents' requests. A **dry run** is a mode in which the watchdog detects and reports but does nothing else.

## Start here

If you are an agent or a person deciding whether to run the repository, read [docs/ADOPTION.md](docs/ADOPTION.md) first. It holds the section "Should you adopt this? Maybe not", a list of alternatives, a minimal first step, a ladder with an undo step for every rung, and, at its end, a read-only decision table. Nothing on this page asks you to install, create, change or restart anything.

## What the linked repository is

The repository describes itself as a provider failover watchdog for Hermes Agent [observed] (README.md, lines 3-6). The table says what each piece does, in this page's words, at commit 8d47ca7.

| Piece | What it does | Source |
|-------|--------------|--------|
| `provider_watchdog.py`, with the shell wrapper `provider_watchdog.sh` | Run by a timer every two minutes. It counts model requests in each profile's agent logs, looks for failure lines, and, only when failures pile up, sends one tiny test request to the provider. If the test request works while the agents fail, it reports (dry run) or restarts the gateway (armed). If the test request fails, it goes quiet itself, tests rarely, and reports by Telegram. Every report carries a line with the recent request and token rate. | [observed] (provider_watchdog.py, lines 1-23 and 752-785; INSTALL.md, lines 123-136) |
| `child_worker_watchdog.py`, with `child_worker_watchdog.sh` | Reads the Hermes task board's database file and the matching worker logs. It flags a running worker whose process is gone, that made no model request within 90 seconds of its start, or whose heartbeat is stale, and sends a Telegram message. Nothing in the file restarts or stops anything. | [observed] (child_worker_watchdog.py, lines 34-35, 61-65, 185-199 and 324-350) |
| `selftest_notify.py` | Sends one test message to prove the Telegram path works. | [observed] (selftest_notify.py, lines 1-12) |
| `INSTALL.md` | An install procedure written for an agent to follow, in seven phases, with the commands to arm and to remove the watchdog. | [observed] (INSTALL.md, lines 1-206) |
| `tests/` | A test suite that uses three invented log files and, by the repository's own statement, no network. | [observed] (README.md, line 6; tests/fixtures) |
| Two design documents | A plan and a dated correction spec, kept in the repository. | [observed] (provider-failure-watchdog-plan.md; watchdog-fix-spec-2026-10-18.md) |

The README says the second script runs from a timer of its own every two minutes, but `INSTALL.md` never mentions it and ships no unit files for it [observed] (README.md, lines 201-204; INSTALL.md read in full). Adopting the second script means writing those units yourself.

The Hermes task board mentioned above is the board that Hermes calls Kanban, kept in a database file under the Hermes home folder [docs: DOC24, DOC25].

## What this page adds

- A fit guide: assumptions, costs, who should not adopt, alternatives, a minimal first step and a ladder ([docs/ADOPTION.md](docs/ADOPTION.md)).
- An honest account of arming: what the switch allows, what a gateway restart costs, how to use the dry-run week, and when not to arm ([docs/ARMING.md](docs/ARMING.md)).
- One incident, told from sanitized facts, with seven lessons phrased as questions you can ask of your own setup ([docs/INCIDENT.md](docs/INCIDENT.md)).
- The source of every Hermes statement: a quote from the official documentation, or the text printed by a `--help` command ([docs/GROUNDS.md](docs/GROUNDS.md)).
- What the repository reads, writes and keeps secret ([docs/PRIVACY.md](docs/PRIVACY.md)).

## The repository at commit 8d47ca7

- It has six commits: five from 2026-10-16 to 2026-10-19, and one clean-up commit on 2026-12-14 [observed] (git log of the clone). This page describes that snapshot only, never a later state.
- It is published under one handle. Its history still shows its original author name and earlier file contents, because the history was not rewritten.
- `66 tests pass at commit 8d47ca7`, run from a scratch copy of the clone with an empty home folder on 2026-12-14, using `python3 -B tests/run_tests.py` [observed] (command; output line quoted in [docs/GROUNDS.md](docs/GROUNDS.md), row OBS3). The suite size is stated as 66 in README.md (lines 6 and 12) and INSTALL.md (line 210), while INSTALL.md line 49 still says 26 [observed]; run the suite and read the number it prints.
- The repository's default target is a hosted OpenAI-compatible endpoint on NVIDIA's API host, with a key variable named for NVIDIA [observed] (provider_watchdog.py, lines 53 and 55). Other endpoints are possible through environment variables named in the same file.
- No document in the repository reports a measured benefit [observed] (README.md, INSTALL.md and both design documents read in full). Neither does this page.

## What the repository states it needs

All of these are the repository's own statements [observed] (README.md, lines 175-189):

- Linux with a systemd user session.
- `python3` (the README says 3.8 or newer, standard library only) and `curl`.
- Hermes log files in the layout the README describes.
- One multiplexed gateway unit that serves every profile, named by the repository.
- An env file with the provider key and a Telegram bot token as `KEY=VALUE` lines.
- A Telegram bot that can message the operator's chat.

## The documents

| Document | What it is for |
|----------|----------------|
| [docs/ADOPTION.md](docs/ADOPTION.md) | Should you run this? Assumptions, costs, alternatives, minimal first step, ladder, limits, and the decision table |
| [docs/ARMING.md](docs/ARMING.md) | What arming allows, what a restart costs, the dry-run week, how to turn it off, when not to arm |
| [docs/INCIDENT.md](docs/INCIDENT.md) | One night of a rate wall in one setup, and seven lessons |
| [docs/GROUNDS.md](docs/GROUNDS.md) | Quotes, help text and observed facts behind every statement |
| [docs/PRIVACY.md](docs/PRIVACY.md) | What the repository reads and writes, where its secrets live, what this page collects |
| [NOTICE.md](NOTICE.md) | Clean-room statement, names and trademarks |
| [CHANGELOG.md](CHANGELOG.md) | Releases of this page |

## What this page does not do

- It does not install, run or change anything, and it contains no part of the repository's code.
- It does not say the watchdog would have fixed the incident. It would not have: a restart cannot clear a limit that the provider's server holds ([docs/INCIDENT.md](docs/INCIDENT.md)).
- It does not state any provider's limits as fact.

## Checking this page

Run `bash scripts/check.sh` from this folder. It runs the page's own unit tests, then checks that every document carries the tested-on sentence on one line, that every relative link resolves, that every Hermes command written in a code span sits on a line with a source tag, and that no secret-shaped text, email address, private address or home path is present. The last line is `ALL CHECKS PASSED` when everything holds. The privacy scan reads an optional private word list from the file named by the `WD_TERMS_FILE` variable; the page ships no such list.

## Licence

MIT, see [LICENSE](LICENSE). For clean-room and trademark statements see [NOTICE.md](NOTICE.md).

Contributor and agent instructions: [AGENTS.md](AGENTS.md).

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.
