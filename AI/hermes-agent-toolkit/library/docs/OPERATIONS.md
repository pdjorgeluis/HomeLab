# Operations (Part B)

**Abstract.** This page says how a library is run day to day: the recommended ingest gate (one source at a time, discussed with the human before any page changes), the four tools (ingest, lint, scaffold, and a read-only query command line) with real output, the example library, the query ritual, and what the optional search server and session-start hook add and risk. The gate is a rule in a skill and in the schema, not something a tool enforces. The server and hook are the least-tested parts of the project; read their risks before you switch either on.

As of 2026-12-13, checked against Hermes v0.22.6. Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

Everything here is a proposal with changeable defaults. Paths in the output below are shortened to `<lib>` and `<toolkit>`; the commands were run on 2026-12-13 against the example library or a scratch library, and nothing outside a scratch folder was written. For the method behind the tools see [METHOD.md](METHOD.md); to decide whether to run any of it see [ADOPTION.md](ADOPTION.md).

All tools are standard-library Python, run as `python3 -I -B` (isolated, and without writing bytecode into the tree). The library root has no default: pass `--root DIR` or set `LIBRARY_ROOT`; with neither, a tool exits 2 and names both.

## B1. The ingest gate

**The recommended default:** ingest one source at a time. Read it, tell the human its takeaways, wait for their answer, and only then write or change pages. No unsupervised batch ingest, even when asked to add a whole folder at once; offer to take the files one by one.

Why this default: the idea file prefers it ("I prefer to ingest sources one at a time and stay involved", GROUNDS K5), the human is the one who knows what matters in the domain, and a wrong page written from a wrong reading of a source is cheaper to stop than to find later. The stock skill allows other cadences (GROUNDS SK5, SK7), though it too asks the user to confirm before an ingest touches ten or more existing pages (GROUNDS SK6), and so may you.

**Where to change it.** The gate is text in two places: section 7 of the library's `SCHEMA.md` and the "ingest gate" paragraph of the `library-curate` skill. Edit both together if you want another cadence (a batch with a summary at the end, say, or unattended ingest of one trusted feed). **The tool itself does not enforce a conversation:** `ingest.py` files a raw copy and nothing more, so a keeper that ignores the skill can still ingest unsupervised. The gate depends on the keeper following it.

## B2. The tools, the example library and the query ritual

### The ingest tool

```bash
python3 -I -B tools/library/ingest.py FILE --kind KIND --source SOURCE [--deliverable PATH] [--date YYYY-MM-DD] [--supersedes RAWPATH] [--dry-run] [--root DIR]
python3 -I -B tools/library/ingest.py --self-test
```

It hashes the body of FILE (the bytes after the closing `---` fence, leading blank lines stripped; a file with no frontmatter is hashed whole), puts a small frontmatter block in front (`source`, `deliverable` when passed, `ingested`, `sha256`, `supersedes` when passed) and writes `raw/<kind>/YYYY-MM-DD-slug.md`. The kinds default to `articles`, `papers`, `reports`, `assets`; they are a constant at the top of the script, so change them there. It writes only under `raw/`. Exit 0: ingested, unchanged or dry run. Exit 2: refused or a usage error. Exit 1: unexpected.

A real run on a scratch library (a new file, the same file again, then a changed body under the same name):

```text
$ python3 -I -B tools/library/ingest.py rota.md --kind reports --source "a note from the keeper" --date 2026-12-13 --dry-run --root <lib>
dry-run: target=<lib>/raw/reports/2026-12-13-rota.md sha256=186ad1fc...cb81 action=ingest
[exit 0]
$ python3 -I -B tools/library/ingest.py rota.md --kind reports --source "a note from the keeper" --date 2026-12-13 --root <lib>
ingested: <lib>/raw/reports/2026-12-13-rota.md sha256=186ad1fc...cb81
[exit 0]
$ python3 -I -B tools/library/ingest.py rota.md --kind reports ... (same file again)
unchanged: <lib>/raw/reports/2026-12-13-rota.md
[exit 0]
$ python3 -I -B tools/library/ingest.py rota.md --kind reports ... (the body was changed)
refused: target exists with different content (raw is immutable; there is no overwrite path)
  target: <lib>/raw/reports/2026-12-13-rota.md
  ...
to publish a revision, ingest again with a new --date or file name and pass --supersedes <lib>/raw/reports/2026-12-13-rota.md
[exit 2]
```

(The two hashes are shortened with `...`; the tool prints all 64 characters.) The landed file starts with its frontmatter (`source`, `ingested`, `sha256`) and then the body unchanged. `--self-test` runs four cases in a sandbox (a file with frontmatter, a file without, a repeat, a changed body) and ends `SELF-TEST: 4/4 PASS`.

### The lint tool

```bash
python3 -I -B tools/library/lint.py [--root DIR] [--fix]
```

Output has a fixed shape: `AUTO-FIXED: <n> (...)`, then `WOULD FIX:` (only when something fixable was found and `--fix` was not given), then `REPORT ONLY:` with one line `  <check>: <path> (<detail>)` per finding, then `RESULT: OK` (exit 0) or `RESULT: FAIL - <n> report-only item(s)` (exit 1). Exit 2: usage error, an unreadable root, or a missing `SCHEMA.md` or tag-taxonomy section.

The eight report-only checks are `orphan`, `broken-link`, `contradiction`, `staleness`, `tag`, `page-size`, `sha256-drift` and `log-rotation`; what each looks for is in [METHOD.md](METHOD.md) A2 (iii). Three defects are fixable: a page with frontmatter but without `created` or `updated`, a page missing from `index.md`, and a log line whose action is `clarify` (it becomes `query`). **They are changed only with `--fix`;** without it they are listed under `WOULD FIX:` and count toward `FAIL`.

```text
$ python3 -I -B tools/library/lint.py --root tools/library/example/library
AUTO-FIXED: 0
REPORT ONLY: none
RESULT: OK
$ python3 -I -B tools/library/lint.py --root tools/library/tests/fixtures/orphan
AUTO-FIXED: 0
REPORT ONLY:
  orphan: concepts/delta.md (no inbound links)
RESULT: FAIL - 1 report-only item(s)
```

With a new page that has no `created`, `updated` or index entry (a copy of the example library was used):

```text
$ python3 -I -B tools/library/lint.py --root <copy>
AUTO-FIXED: 0
WOULD FIX:
  frontmatter: concepts/bees.md (missing created; would add created: 2026-12-13)
  frontmatter: concepts/bees.md (missing updated; would add updated: 2026-12-13)
  index-entry: concepts/bees.md (not listed in index.md; would add under ## Concepts)
REPORT ONLY:
  orphan: concepts/bees.md (no inbound links)
RESULT: FAIL - 4 report-only item(s)
$ python3 -I -B tools/library/lint.py --root <copy> --fix
AUTO-FIXED: 3 (frontmatter x2, index-entry x1)
REPORT ONLY:
  orphan: concepts/bees.md (no inbound links)
RESULT: FAIL - 1 report-only item(s)
```

(The summary counts the `WOULD FIX` lines and the report-only lines together, which is why it says 4 for one orphan and three fixable lines.) The tool never judges whether a page is true, only whether the library follows its own rules.

The thresholds are constants near the top of `lint.py` (`STALE_DAYS = 90`, `MAX_PAGE_LINES = 200`, `MAX_LOG_ENTRIES = 500`) and are changeable defaults.

### The scaffold

```bash
python3 -I -B tools/library/init.py DIR [--force]
```

Creates a new, empty library from `tools/library/templates/`: `SCHEMA.md`, `README.md`, `index.md`, `log.md`, the folders `entities/ concepts/ comparisons/ queries/ raw/ _meta/audit/` and `_meta/tangent-ledger.md`. It runs `git init` there when git exists and DIR is not already inside a repository, and says which it did; it makes no commit. It refuses (exit 2) a non-empty DIR unless `--force`, and with `--force` never overwrites an existing file. A fresh scaffold passes lint: ends `RESULT: OK`.

The templates `page-entity.md`, `page-concept.md`, `raw-frontmatter.md` and `audit-note.md` are not copied: they are shapes to copy from by hand. Edit `SCHEMA.md` in the new library first: write the domain, replace the tag list.

### The example library

`tools/library/example/library/` is an invented library about a fictional community garden: ten compiled pages, three raw files with correct hashes, an index, a log, a tag taxonomy and one open audit note. It passes lint. Use it to see what a small, healthy library looks like, and as the thing the search tools below are run against. It contains nothing real.

### The query ritual

How an agent answers a question from a library (the `library-ask` skill is this ritual):

1. **Orientation reads:** `SCHEMA.md`, `index.md`, the last entries of `log.md`.
2. **Search:** choose pages from the index; for a larger library search the compiled pages by keyword.
3. **Read** the pages themselves, following links.
4. **Answer from the compiled pages**, citing each claim with the `[[page-name]]` it came from; separate what the pages state from what you infer.
5. **Trace to raw** when a claim is surprising, decisive, contested or low-confidence: open the raw file in the page's `sources:`.
6. **Log the query** in the authoritative copy as `## [YYYY-MM-DD] query | short question`. On a read-only mirror, log nothing and say so.

The idea file adds that a good answer can be filed back as a page of its own ("good answers can be filed back into the wiki as new pages", GROUNDS K8). Here that is the keeper's work under the ingest gate, not something the asking agent does on its own.

Without a server, the command line `tools/library/libserver/cli.py` performs the search and read steps. It is read-only and never looks in `raw/`:

```text
$ python3 -I -B tools/library/libserver/cli.py search compost --root tools/library/example/library
[ {"name": "composting", "title": "Composting", "type": "concept", "score": 20.1}, ... ]   (five results, shown here on one line)
$ python3 -I -B tools/library/libserver/cli.py read composting --root tools/library/example/library
# Composting
The garden keeps three bins: one filling, one resting, one ready. ...
$ python3 -I -B tools/library/libserver/cli.py query when to plant garlic --root tools/library/example/library
Question: when to plant garlic

From [[when-to-plant-garlic]]:
...
```

The other commands are `index`, `log [N]` and `inject MESSAGE` (the context the hook would add). Exit 0: done; 1: the request could not be answered (for example, a page that does not exist); 2: usage error. The search is keyword scoring: words from the query are matched against titles, tags and bodies of compiled pages and weighted (title most). It is not meaning-based, so a page that says "composting" is not found by "decomposing", and **`query` extracts paragraphs and cites them; it does not reason.** The reasoning is the agent's job.

## B3. The optional server and hook

Two optional parts sit on top of the command line. Neither is needed to run a library, neither is installed by the installer, and they are the least-tested parts of the project (see [ADOPTION.md](ADOPTION.md) C7).

**The server** (`tools/library/libserver/server.py`) offers the same read-only operations to any agent that speaks the Model Context Protocol (MCP) over HTTP. It exposes five tools: `library_search`, `library_read`, `library_index`, `library_log` and `library_query`; plus two plain HTTP routes, `/health` and `/suggest?q=`. It binds to 127.0.0.1 only (not changeable by a setting), on port 8731 unless `LIBRARY_SERVER_PORT` says otherwise. It writes nothing into the library; it logs to the error stream, or to a file named by `LIBRARY_SERVER_LOG` (and refuses a path inside the library). It needs one third-party package, `mcp` (which brings `starlette`), imported only by this file; without it the server will not start and everything else works.

**The hook** (`tools/library/libserver/session-inject.sh`) is a shell script for Hermes's `pre_llm_call` event. On the first turn of a session it takes the user's message, asks the local server's `/suggest` route which compiled pages match, and prints `{"context": "..."}`, which Hermes adds to that turn's user message. The context is page names and one-line index summaries, for example:

```text
{"context": "Relevant library pages: [[when-to-plant-garlic]] (a rule-of-thumb answer), [[companion-planting]] (traditional pairings). Read them for context."}
```

**It fails open:** when the server is down, slow (3 seconds by default), has nothing that matches, or the payload is not what the script expects, it prints nothing and exits 0, and the turn proceeds without it. It needs `bash`, `curl` and `python3`.

**Whether to use the hook** is its own decision: it is optional, the last rung of the ladder ([ADOPTION.md](ADOPTION.md) C6, step 6), and this project has no measurement that it helps. [SERVER.md](SERVER.md), section "Should you use the hook?", sets out what it costs (timings from one machine on one day), where it fires when it should not, how to check that it really fires, a trial for measuring whether it helps, a decision table and how to turn it off.

How to run them, the Hermes configuration snippets (an MCP server entry; a `hooks:` entry for `pre_llm_call`), a systemd user unit shown as text, and what was and was not tested are in [SERVER.md](SERVER.md). The installer never changes Hermes's configuration, creates a service or installs the hook.

**The risks, in plain words** (the full list is in [SERVER.md](SERVER.md)):

- The hook injects **page names and one-line summaries of compiled pages only**, never raw text and never page bodies. But the summaries come from `index.md`, which is text an agent wrote.
- **Compiled pages are still text an agent will read.** A page that was poisoned (written from a hostile source, or edited by someone who should not have) can steer an agent that reads it. The server makes reading easier; it does not make the text safer.
- **The server is read-only by design (five tools) but anything that can reach the port can read the library.** It listens on loopback, so only processes on the same machine can reach it, and every one of them can. It has no login.
- The injected context is added to **every first turn** that matches; it costs tokens and can mislead if the summaries are stale.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.
