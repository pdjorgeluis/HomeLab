# library

**Should you adopt this?** Maybe not, and this folder is built so you, or your own agents, can find out before you install anything. It is a way to keep a compiled markdown knowledge base that agents maintain: sources are filed once and never edited, and an agent writes and keeps current the pages that say what the sources add up to. It helps when a growing pile of papers, reports or findings is asked about again and again, when a human wants to read and correct what the agents know, and when someone will keep it; it costs an ingest conversation per source, upkeep and reading time, so it does not help for a few notes, for facts that change daily, or when nobody will keep it. Read [docs/ADOPTION.md](docs/ADOPTION.md): it holds the assumptions, the costs, how it compares with a notes folder, retrieval over raw documents, Hermes's built-in memory and the stock `llm-wiki` skill, an eight-question decision table and a read-only command list, and it ends in one of three answers: do not adopt, a minimal first step, or full.

**Everything here is a proposal, never a requirement.** Every name, number, tag, kind and threshold in it (the folder names, the tag list, 90 days, 200 lines, 500 entries, two sources, the port, the wait times) is a default that you may change. The recommended ingest gate, one source at a time with its takeaways discussed with the human first, is a default too, and the one that costs the most.

**Abstract.** A library is a folder of markdown with three layers: raw sources (immutable, dated, hash-stamped, untrusted until compiled), compiled pages (what is true now, one live home for every fact) and a schema (the rules, including a tag list and thresholds that a lint tool checks). It builds on Hermes's stock `llm-wiki` skill and adds six rules, a recommended conversation gate, and standard-library tools: an ingest tool, a lint tool, a scaffold and a read-only keyword search. An optional read-only MCP server and a session-start hook are included and are the least-tested parts. This folder ships the documents, three installable skills, templates, a fictional example library, tests and an installer.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested. See [docs/TARGETS.md](docs/TARGETS.md) for exactly what that means.

As of 2026-12-13, written against Hermes v0.22.6.

## Not a replacement for the stock skill

Hermes has a skill, `llm-wiki`, for exactly this pattern (the idea file it follows is [Karpathy's gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f); the skill's page is [here](https://hermes-agent.nousresearch.com/docs/user-guide/skills/optional/research/research-llm-wiki)). This project layers on it: it names it, restates it in a few lines ([docs/METHOD.md](docs/METHOD.md) A1) and ships only the additions. If the stock skill alone is enough for you, use that; [docs/ADOPTION.md](docs/ADOPTION.md) C4 says when it is.

## The idea in one picture

```text
raw/<kind>/      sources, dated YYYY-MM-DD-slug.md, never edited, sha256 over the body, untrusted until compiled
entities/ concepts/ comparisons/ queries/     compiled pages: what is true now, linked, tagged, indexed
SCHEMA.md        the rules (and the tag list lint reads)        index.md   one line per page        log.md   one entry per action
_meta/audit/     the human's corrections, dated, worked through first      _meta/tangent-ledger.md   curiosities, parked
```

## The three skills

Plain files that teach an agent one role each. Each says in plain words when to load it; none claims to be switched on by provider or model.

| Skill | Load it when | What it covers |
|-------|--------------|----------------|
| `library-curate` | You keep a library: ingest a source, write pages, lint, handle a correction | The orientation ritual; the ingest gate; page rules and thresholds; contradictions; the audit lane; the tangent ledger; tiering; log discipline |
| `library-ask` | Someone asks a question a library may answer | The query ritual: orient, search, read, answer from compiled pages with `[[wikilink]]` citations, trace to raw, log the query |
| `library-fit` | Someone asks whether a library suits their setup | A read-only assessment: eight questions, a read-only command list, a recommendation with reasons. It changes nothing |

## The optional server and hook

A small read-only server (five MCP tools, plus `/health` and `/suggest`) and a shell hook for Hermes's `pre_llm_call` event that adds the names and one-line summaries of matching pages to a session's first turn. They bind to 127.0.0.1 only, write nothing into the library and fail open. They depend on the third-party package `mcp`, on `curl` and, for the example unit, on `systemd`. They are not installed by the installer. **Read the risks first:** anything on the same machine that can reach the port can read the library, and a poisoned page can steer an agent that reads it. See [docs/SERVER.md](docs/SERVER.md).

## Try it without installing

```bash
python3 -I -B tools/library/lint.py --root tools/library/example/library
```

```text
AUTO-FIXED: 0
REPORT ONLY: none
RESULT: OK
```

Scaffold your own empty library (a new folder; the tool refuses a non-empty one) and check it:

```bash
python3 -I -B tools/library/init.py /tmp/my-library
python3 -I -B tools/library/lint.py --root /tmp/my-library
```

Search the example from the command line, read-only:

```bash
python3 -I -B tools/library/libserver/cli.py query "when to plant garlic" --root tools/library/example/library
```

Each fixture under `tools/library/tests/fixtures/` makes exactly one lint check fire, for example `orphan`:

```bash
python3 -I -B tools/library/lint.py --root tools/library/tests/fixtures/orphan
```

```text
AUTO-FIXED: 0
REPORT ONLY:
  orphan: concepts/delta.md (no inbound links)
RESULT: FAIL - 1 report-only item(s)
```

(exit status 1). The library root has no default: pass `--root DIR` or set `LIBRARY_ROOT`.

## Install

You do not have to install anything to read the documents, scaffold a library or run the tools. To give your agents the three skills:

```bash
python3 install.py --target hermes --dry-run   # preview, writes nothing
python3 install.py --target hermes             # install the three skills
```

Each skill goes into its own folder. If a skill of that name already exists and differs, the installer leaves it alone, prints a notice and installs ours as `<name>-alt`. It only adds skills: it never edits a configuration, creates a service or installs the hook, and `--uninstall` removes what it installed. Details, options and undo: [docs/INSTALL.md](docs/INSTALL.md). If an AI agent is installing for you, send it to [docs/AGENT-INSTALL.md](docs/AGENT-INSTALL.md). Privacy: [docs/PRIVACY.md](docs/PRIVACY.md).

Run every check with:

```bash
bash scripts/check.sh
```

It ends with `ALL CHECKS PASSED` on success. The tests are hermetic: no network, and `HOME` and the `XDG_*` variables point at temporary folders, so your real home folder is not used. Without the `mcp` package the server tests are skipped with a message.

## Where to read next

| Page | Part | Read it to |
|------|------|------------|
| [docs/ADOPTION.md](docs/ADOPTION.md) | C | Decide whether to adopt, and what first step to take |
| [docs/METHOD.md](docs/METHOD.md) | A | Learn the method: the layers and the six rules this project adds |
| [docs/OPERATIONS.md](docs/OPERATIONS.md) | B | Run it: the ingest gate, the tools, the query ritual, what the server and hook add |
| [docs/SERVER.md](docs/SERVER.md) |  | Run the optional server and hook: snippets, an example unit, whether to use the hook, the risks |
| [docs/GROUNDS.md](docs/GROUNDS.md) |  | See every outside claim with its source, and every Hermes command with the command that was run |
| [docs/INSTALL.md](docs/INSTALL.md), [docs/AGENT-INSTALL.md](docs/AGENT-INSTALL.md) |  | Install, for a person and for an agent |
| [docs/TARGETS.md](docs/TARGETS.md), [docs/PRIVACY.md](docs/PRIVACY.md) |  | See what was tested and what the project reads and writes |

## Repository layout

```text
install.py                          installer (target, prefix, dry run, uninstall); skills only
tools/library/ingest.py             files a source into raw/ with a body-only sha256
tools/library/lint.py               eight checks and three fixable defects, read from the library's own schema
tools/library/init.py               scaffolds a new empty library
tools/library/libserver/            read-only core, command line, optional MCP server, session-start hook
tools/library/skills/               the three skills, one folder each, each with a SKILL.md
tools/library/templates/            schema, README, index, log, page and note templates
tools/library/example/library/      an invented library (a community garden) that passes lint
tools/library/tests/                unit tests and one fixture per lint check
scripts/check.sh                    runs every check
scripts/privacy-scan.py             privacy gate; the word list is kept outside the project
docs/                               ADOPTION, METHOD, OPERATIONS, SERVER, GROUNDS, INSTALL, AGENT-INSTALL, TARGETS, PRIVACY
README.md  LICENSE  NOTICE.md  CHANGELOG.md  AGENTS.md
```

## Licence and credits

MIT. See `LICENSE`. The method is restated from first principles; no text from another project's documents or skills is included. See [NOTICE.md](NOTICE.md) for what is and is not borrowed. Contributors and agents changing this repository: see [AGENTS.md](AGENTS.md).
