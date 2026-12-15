# Hermes Agent Toolkit: start here

**Abstract.** The toolkit is eleven separate pages, each a proposal for running agents on Hermes, and none requires another. They are not equally documented: eight have a fit guide and ask "Should you adopt this? Maybe not", one keeps its guidance in a workflow document, and two have no fit guide. The whole toolkit was written from one setup and tested on Hermes only, and a page claims a measured result only where section 5 says so.

As of 2026-12-14, written against Hermes v0.22.6.

## 1. What this is

Eleven pages, each in its own folder. Eight are self-contained projects with an installer; `watchdog`, `skill-craft` and `plugin-rehearsal` are documentation pages with no installer and no skills. Every one is a proposal, never a requirement. Most share these conventions (the exceptions are under the map):

- Python standard library only, apart from the optional third-party `mcp` client where noted.
- An `install.py` with `--dry-run` and `--uninstall` that prints a manifest of the files it wrote.
- No silent edit to files of yours. `delegation`, `library`, `mcp-stack`, `it-team` and `code-team` state in their install documents that the installer never edits a configuration or an existing skill (`mcp-stack` also: services and hooks); `change-protocol` states that it never edits an existing instruction file; `request-budget` does not overwrite a differing skill unless you pass `--yes`, and then keeps a backup.
- A privacy scan for contributors, and the one-line sentence in section 8.

The [index](README.md) lists the pages with their status. This page is the guide.

## 2. The map

| Page | Problem it answers | What you get | Fit guide to read | Needs |
|------|--------------------|--------------|-------------------|-------|
| [metis-momus](metis-momus/README.md) | A vague request, or a drafted spec that may be incomplete, before work starts | Two tools, `metis.py` and `momus.py`. Skills: 0 beside the snapshot folder; the snapshot holds 2 `SKILL.md` files, one per tool | None: its README says what it is for | Python 3.11 or newer; a model backend (Momus has a limited offline mode) |
| [change-protocol](change-protocol/README.md) | Changing an agent's setup without losing track of what you did | `chgcheck.py`, templates, a worked example. Skills: 1 | None: its README says what it is for; the [method](change-protocol/docs/WORKFLOW.md) is in a separate document | Python 3.10 or newer; `git` |
| [request-budget](request-budget/README.md) | Spending fewer model requests and tokens on an agent task | `reqcount.py`, nine habits. Skills: 3 | Guidance sits in [WORKFLOW](request-budget/docs/WORKFLOW.md); no "Maybe not" section | Python 3.10 or newer; a Hermes `agent.log` to measure |
| [delegation](delegation/README.md) | How agents hand work to each other on cards | `cardcheck.py`, card and gate templates. Skills: 3 | [ADOPTION](delegation/docs/ADOPTION.md) | Python 3.10 or newer; Hermes's task board |
| [library](library/README.md) | Keeping a compiled markdown knowledge base that agents maintain | `ingest.py`, `lint.py`, `init.py`, an optional read-only server. Skills: 3 | [ADOPTION](library/docs/ADOPTION.md) | Python 3.10 or newer; the optional server needs `mcp` and `curl` |
| [mcp-stack](mcp-stack/README.md) | Choosing, provisioning, auditing and costing MCP servers per profile | `mcpmatrix.py`, `mcpsize.py`. Skills: 2 | [ADOPTION](mcp-stack/docs/ADOPTION.md) | Python 3.10 or newer; Hermes; `mcpsize.py` needs `mcp` |
| [it-team](it-team/README.md) | Running a small IT operations team of agent profiles over a self-hosted lab, with a human who approves | `plancheck.py`, templates, role charters, a worked example. Skills: 13 | [ADOPTION](it-team/docs/ADOPTION.md) | Python 3.10 or newer; `git`; for the roles, Hermes profiles and the task board |
| [code-team](code-team/README.md) | Running software work through one orchestrator and three workers (scout, builder, verifier) with a human who ratifies | `codecheck.py` for four record kinds, templates, role charters, a worked example. Skills: 9 | [ADOPTION](code-team/docs/ADOPTION.md) | Python 3.10 or newer; `git`; for the roles, Hermes profiles and the task board |
| [watchdog](watchdog/README.md) | Deciding whether to run an existing public watchdog repository that watches for failing model requests, and what arming it costs | A fit guide, a read-only decision table, an arming guide, the lessons of one rate-wall incident, a documentation checker. Skills: 0. No installer; no code copied from the repository | [ADOPTION](watchdog/docs/ADOPTION.md) | Python 3.10 or newer for its checks; to run the linked repository: Linux with a systemd user session, `curl` and a Telegram bot |
| [skill-craft](skill-craft/README.md) | Keeping a folder of Hermes skills tidy, as a proposal that sends you to the official guidance first | Five small habits from one setup and `skillcheck.py`, a read-only checker for shape problems in a folder of skills. Skills: 0. No installer. No measured benefit | [ADOPTION](skill-craft/docs/ADOPTION.md) | Python 3.10 or newer for the checker |
| [plugin-rehearsal](plugin-rehearsal/README.md) | Trying a Hermes plugin on a throwaway clone of a profile before installing it into a live one, as a proposal that sends you to the official guidance first | Documents only: a fit guide, a read-only decision table, eight optional steps and single observations from one setup. Skills: 0. No installer, no tool. No measured benefit | [ADOPTION](plugin-rehearsal/docs/ADOPTION.md) | Python 3.10 or newer for its checks; Hermes |

Differences from the shared conventions. `change-protocol` and `metis-momus` also install their tools, not only skills, and neither has an `-alt` name fallback (the other six do). `metis-momus` sends the text you submit to the model backend you configure ([README, Your data](metis-momus/README.md)).

## 3. Which page first

| If an adopter says | Read first |
|--------------------|------------|
| "I change my agent's setup and lose track of what changed" | [change-protocol](change-protocol/README.md) |
| "My plans start from vague requests" | [metis-momus](metis-momus/README.md) |
| "My agent uses too many requests or tokens" | [request-budget](request-budget/README.md) |
| "My agents pass work to each other and it gets lost" | [delegation](delegation/docs/ADOPTION.md) |
| "I keep re-asking the same questions about a pile of sources" | [library](library/docs/ADOPTION.md) |
| "Every profile has different MCP servers and I cannot say why" | [mcp-stack](mcp-stack/docs/ADOPTION.md) |
| "Agents may change my servers, network or storage, and I want gates" | [it-team](it-team/docs/ADOPTION.md) |
| "My agents write code and I want an independent check before anything ships" | [code-team](code-team/docs/ADOPTION.md) |
| "My models hit rate limits and I wonder whether a watchdog would help" | [watchdog](watchdog/docs/ADOPTION.md) |
| "My skill folder has grown and I want to know whether names or files are off" | [skill-craft](skill-craft/docs/ADOPTION.md) |
| "I want to try a plugin without disturbing my live profile" | [plugin-rehearsal](plugin-rehearsal/docs/ADOPTION.md) |

Each of the eight fit guides can end in "do not adopt". That is a normal outcome.

## 4. How the pages relate

Only relations that a page states in its own text are listed here.

- `metis-momus` is a snapshot of a standalone project, refreshed when the maintainer asks ([README, Snapshot and upstream](metis-momus/README.md)).
- `change-protocol` adapts its installer, privacy scanner and documentation shape from that standalone project ([NOTICE](change-protocol/NOTICE.md)).
- `request-budget` adapts its tool, installer, scanner and documentation shape from `change-protocol` ([NOTICE](request-budget/NOTICE.md)).
- `delegation` adapts its installer, privacy scanner, check script and documentation shape from `change-protocol` and `request-budget` ([NOTICE](delegation/NOTICE.md)).
- `library` and `mcp-stack` adapt the same four parts from `change-protocol`, `request-budget` and `delegation` ([library NOTICE](library/NOTICE.md), [mcp-stack NOTICE](mcp-stack/NOTICE.md)).
- `it-team` names the other five as related pages ([README, Documentation](it-team/README.md)). Its method names `metis-momus` as one way to get an independent plan review, and its fit guide names `change-protocol` and `delegation` as alternatives ([METHOD](it-team/docs/METHOD.md), [ADOPTION](it-team/docs/ADOPTION.md)).

- `code-team` adapts its installer, privacy scanner and check script in layout and convention from earlier projects of this toolkit, without naming which ([NOTICE](code-team/NOTICE.md)). It names `delegation`, `it-team`, `metis-momus`, `change-protocol` and `request-budget` as related pages, linked or named only ([README](code-team/README.md)).
- `watchdog` adapts its check script and privacy scanner in layout and convention from earlier projects of this toolkit, without naming which ([NOTICE](watchdog/NOTICE.md)). It links to one separate public repository and copies no code from it ([README](watchdog/README.md)).
- `skill-craft` adapts its check script, document checker and privacy scanner in layout and convention from the `watchdog` page and earlier projects of this toolkit ([NOTICE](skill-craft/NOTICE.md)). It sends the reader to the official Hermes and Agent Skills pages first ([README](skill-craft/README.md)).
- `plugin-rehearsal` adapts its check script, document checker and privacy scanner in layout and convention from the `skill-craft` and `watchdog` pages ([NOTICE](plugin-rehearsal/NOTICE.md)). It sends the reader to the official Hermes plugin and profile pages first ([README](plugin-rehearsal/README.md)).

These are credits for borrowed layout and conventions. No page lists another as a requirement.

**Suggested reading order (a suggestion, not a rule).** Following the credits above, a page that reuses another's conventions comes after it: `change-protocol`, `request-budget`, `delegation`, then `library` and `mcp-stack`, then `it-team` and `code-team`. `watchdog` can be read at any time: its linked repository is separate. `skill-craft` follows `watchdog`, whose check scripts it adapts, and `plugin-rehearsal` follows `skill-craft`. `metis-momus` stands alone; read it whenever its problem is yours.

## 5. What they share, and what they do not prove

- **One setup.** The index says the pages come from a working setup, with its personal details removed ([index](README.md)). Nothing here shows they suit yours.
- **One Hermes version.** They were written against Hermes v0.22.6.
- **Tested on Hermes only.** Other targets are unverified.
- **Shape checks, not truth checks.** The checkers (`chgcheck.py`, `cardcheck.py`, `plancheck.py`; `watchdog`'s `doccheck.py` checks only the form of its documents and their tags; `skill-craft`'s `skillcheck.py` checks only the shape of skill folders) read the form of a file and never judge whether a command is safe or a plan is sound.
- **No measured benefit, except where a page measures something.** What each page itself measures:

| Page | What it measures, by its own text |
|------|-----------------------------------|
| `mcp-stack` | Tool-list sizes of MCP servers, how Hermes presents MCP tools, and first-call input tokens, on one machine ([measurements](mcp-stack/docs/MEASUREMENTS.md)). Its fit guide says these are cost figures only, and nothing measures a benefit |
| `library` | Timings and sizes of its optional session-start hook, on one machine, one day, against a ten-page example; no measurement that the hook or the library helps ([ADOPTION](library/docs/ADOPTION.md)) |
| `request-budget` | Nothing of its own. It ships a tool that counts requests and tokens in a log you supply, and its eighth habit says to measure before claiming a saving |
| `delegation`, `it-team`, `code-team`, `watchdog`, `skill-craft`, `plugin-rehearsal` | Nothing. Each says plainly that it has no measured benefit |
| `change-protocol`, `metis-momus` | Nothing. Neither page reports a measurement |

- **Vendor commands not run on your version.** `it-team` says its product commands come from vendor documentation and were not run against your versions ([README](it-team/README.md)). `delegation`, `library` and `mcp-stack` list in their GROUNDS documents each Hermes command with the command that was run.

## 6. How to adopt one page without touching the others

1. Read the page's fit guide (the map names it). Stop here if the answer is "do not adopt".
2. From the page's folder, preview: `python3 install.py --target hermes --dry-run`. It writes nothing.
3. Install: `python3 install.py --target hermes`. If a skill of the same name already exists and differs, the installer of six pages leaves yours alone and installs ours under `<name>-alt`. `watchdog`, `skill-craft` and `plugin-rehearsal` have no installer: nothing is installed, and their checks are the only thing to run.
4. Verify with the page's own check: `bash scripts/check.sh`.
5. Undo with `python3 install.py --target hermes --uninstall`. It removes the files its manifest lists; the page's `docs/INSTALL.md` says what happens to a file you edited.

For `metis-momus`, the installer is inside the snapshot folder ([README, Quick start](metis-momus/README.md)), and its check is `run-checks.sh`.

## 7. Ask your own agent

Paste this to an agent that may read files and run shell commands but must change nothing. Replace `PAGE` with a page folder name.

> 1. Read the fit document named for PAGE in OVERVIEW.md: `docs/ADOPTION.md` for `delegation`, `library`, `mcp-stack`, `it-team`, `code-team`, `watchdog`, `skill-craft` and `plugin-rehearsal`; `docs/WORKFLOW.md` for `request-budget`; the README for `change-protocol` and `metis-momus`.
> 2. In the folder of PAGE, run `bash scripts/check.sh`. Do not run `install.py` without `--dry-run`.
> 3. Report one of: adopt, take the minimal first step, or skip. Give reasons from the fit document, and list anything you could not check.

The check writes only to a temporary scratch area and uses a throwaway home folder. For `library`, the check also starts a short-lived server on a local loopback port when `mcp` is installed, and skips that step otherwise. `metis-momus` has no `scripts/check.sh` at the top; its `run-checks.sh` was not run for this page.

A real run of step 2 in a copy of this tree, for `change-protocol`, printed this as its last line, and a status check of the tree afterwards showed no changed file:

```
ALL CHECKS PASSED
```

The same step was also run for `request-budget`, `delegation`, `library`, `mcp-stack`, `it-team`, `code-team`, `watchdog`, `skill-craft` and `plugin-rehearsal`; each ended with the same line.

## 8. Tested on, date, and links

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

As of 2026-12-14, written against Hermes v0.22.6.

Links: the [toolkit index](README.md) and the [repository root](../../README.md).
