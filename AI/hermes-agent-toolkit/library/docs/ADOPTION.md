# Adoption fit (Part C)

**Abstract.** This page lets you, or your own agents, judge whether keeping a compiled markdown library is worth it for your setup before anything is installed. It states what the proposal assumes and what it costs, when it helps and when it does not, how it compares with four alternatives, and then gives a decision table (eight yes/no questions, three outcomes, an override rule), a list of read-only commands that answer the questions, a report format and three invented worked judgments. A ladder of six steps says what each increment changes, how to undo it and what could break. Read this page alone: it is written so that nothing else is needed to say "adopt fully", "minimal first step" or "do not adopt", with reasons.

As of 2026-12-13, checked against Hermes v0.22.6. Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

Nothing on this page asks you to install, create or change anything. The library is a proposal, never a requirement, and every name, number, tag, kind and threshold in it is a default that you may change. If you decide against adopting it, that is a good outcome of reading this page, not a failure.

## The proposal in one minute

(For an agent that has read nothing else.)

- **What it is.** A folder of markdown, the *library*, that an agent (the *keeper*) compiles and maintains from raw sources. Sources are filed once and never edited. Pages say what the sources add up to and are kept current. A schema file tells every session how the folder works. An index and a log make it navigable. This is the pattern of Hermes's stock `llm-wiki` skill and of the idea file it comes from; the project layers rules and tools on top (GROUNDS K2, SK1).
- **What the project adds.** Six rules (one live home for every fact; an immutable, hash-stamped, untrusted raw layer; conventions a lint tool can check; an audit lane for the human's corrections; a tangent ledger; an update policy for contradictions) and a recommendation about which copy is authoritative: [METHOD.md](METHOD.md).
- **The tools.** `ingest.py` (files a source into `raw/`), `lint.py` (eight checks, three fixable defects), `init.py` (scaffolds an empty library), `cli.py` (read-only keyword search and read), and, optional, a read-only MCP server and a session-start hook: [OPERATIONS.md](OPERATIONS.md), [SERVER.md](SERVER.md).
- **The skills.** Three plain-text skills: `library-curate` (the keeper's procedure), `library-ask` (the query ritual), `library-fit` (this page's decision table, read-only).
- **The recommended default that costs the most:** each source is discussed with the human before any page changes. It is a default, and changeable.

The details are in the other pages. You do not need them to judge fit.

## How to use this page (steps for an agent)

1. Read C1 to C4 (about five minutes). References such as "GROUNDS K2" or "METHOD.md A3" are citations to other pages, with the point restated here; you do not need to open them to judge fit.
2. Run the read-only commands in C5b, only the ones you need. They change nothing. If you are not sure a command is read-only, do not run it; ask.
3. Fill the decision table in C5a: yes, no, or unknown, each with its evidence. Unknown counts as no, and you say so.
4. Count the yes answers and apply the rule, including the override: do not adopt, minimal first step, or full.
5. Report in the format of C5c: recommendation first, then the table, the reasons, the unknowns and the first step if there is one.
6. Do not install, scaffold or create anything. The human decides what happens next.

## C1. What the proposal assumes

| # | Assumption | Why it is needed | How to check | If it is false |
|---|------------|------------------|--------------|----------------|
| 1 | A body of sources that grows | Compiling pays when many sources feed few pages; with a handful of sources, reading them each time is cheaper | Count the files, of any format (C5b) | Little to compile; pushes toward do not adopt (question 1) |
| 2 | A keeper with time for the ingest conversation | Each source is discussed with the human before pages change (the default); an unkept library goes stale | Ask the human | Do not adopt (the override on question 4): stale pages that look authoritative are worse than none. One keeper is also a single point of failure; `SCHEMA.md` and `log.md` are the hand-over notes |
| 3 | Plain files on one machine, in git | The authoritative copy is files and is git-tracked; the tools read and write files | `git --version`, `python3 --version` | The tools do not apply. Do not adopt (the override on question 5). A folder that is not yet under git does not count against you: `init.py` runs `git init` in the new library, so only a missing git program does |
| 4 | Text sources | `ingest.py` files a text file as it is; turning a PDF or a web page into text is the keeper's job, and no converter is provided | Ask what format the sources are in | A precondition, not a veto: add a conversion step of your own first (a PDF with a text layer, a saved web page) and count its cost in C2. Scanned or image-only sources, and tables or clause numbers that do not survive conversion, may decide the matter. Whether you also keep the original file is your choice: `ingest.py` has an optional `--deliverable` field that records where the original is |
| 5 | An agent runtime that loads skills and reads and writes files | The three skills are text for an agent to follow; they enforce nothing | `hermes skills list` | The documents and tools still work; the skills would need copying by hand (TARGETS.md) |
| 6 | A human who wants to read and correct what the agents know | The audit lane and the dated corrections depend on a person | Ask | Much of the structure has no purpose (question 3) |
| 7 | Knowledge that stays true for weeks or months | Compiled pages go stale when facts change daily; lint's staleness check is crude | Ask | Pushes toward retrieval over the raw sources (C4; question 7) |
| 8 | English text, if you use the search tools | The keyword search uses an English stop-word list and an English suffix stemmer | Look at the sources | Skip the server; the rest is language-neutral but untested on other languages |

How this table relates to the decision table: C5a counts these assumptions as questions. A cell above that says "pushes toward" only lowers the count; only the override in C5a forces "do not adopt" (question 4 no, question 5 no, or questions 1 and 2 both no).

Smaller assumptions: Python 3.10 or newer (`python3 --version`; the project was developed and run on 3.14, older versions are untested); a Unix-like system (everything was run on Linux only); for the optional server the third-party package `mcp`, plus `curl` for the hook and `systemd` for the example unit.

## C2. What it costs

These costs are reasoned from how the method works. They are not measurements of any setup, and the sizes are illustrations.

| Cost | Where it comes from | Illustrative size | How to watch it |
|------|--------------------|-------------------|-----------------|
| **Ingest discipline** | Each source is read, discussed with the human, compiled into pages, indexed and logged. One source can touch many pages: the idea file says "A single source might touch 10-15 wiki pages" (GROUNDS K10) | A source with a short conversation and a handful of page edits is a session of its own. Ten sources are ten sessions | Count sessions per source for the first ten |
| **Getting sources into text, and a backlog** | `ingest.py` files text. PDFs, scans and web pages have to be converted first, by you; sources already collected have to be ingested one by one, and any old notes have to be treated as sources or set aside (no migration tool is provided) | 60 sources at ten minutes of the human's time each is ten hours (an illustration of the arithmetic, not a measurement), before any conversion work | Count the sources waiting (C5b); try the conversion on three of them first |
| **The keeper's time** | Someone has to hold the conversation, review what changed, and handle contested pages and corrections | Minutes to a quarter of an hour per source for the human, if the pages are small; more when contested | Ask the human after a month whether it was worth their time |
| **Upkeep** | Pages go stale, tags sprawl, pages outgrow 200 lines, the log passes 500 entries, corrections arrive. The idea file's own reason for LLM keepers is that "Humans abandon wikis because the maintenance burden grows faster than the value" (GROUNDS K9): the cost is moved to the agent, not removed | A lint run per session; a split or an archive now and then | `lint.py` output over time: does the finding count fall or grow? |
| **Lint** | `lint.py` runs in a fraction of a second on the example library; the cost is in acting on what it finds | One or two findings per ingest at first | `RESULT:` line at the end of every session |
| **Tokens to read pages** | Every session begins by reading the schema, the index and the log tail. The index grows with the library | A fresh schema is about 1,050 words; the example library's schema, index and log together are about 240 words; a 100-page index is about 1,000 to 1,500 words. At roughly 1.3 tokens per English word (a rule of thumb, not a measurement of any model) that is a few thousand tokens per session before any real work. The idea file says the index works "at moderate scale (~100 sources, ~hundreds of pages)" (GROUNDS K6) and that beyond it "you want proper search" (GROUNDS K11) | `find DIR -type f -name '*.md' -exec cat {} + \| wc -w` on the schema, index and log |
| **Skills in context** | The three skills are loaded when relevant; each is a page or two of text | Roughly 700 to 1,250 words per skill (`wc -w` gave 720, 1,047 and 1,229) | `wc -w` on the skill files |
| **Optional server and hook** | One more process; the hook adds a line to first turns that match | Negligible in compute: on one machine, on one day, the hook script took about 0.08 s on a first turn and added 14 to 22 words (SERVER.md, "What it costs"). The cost that matters is indirect: an agent that follows the hint reads a whole page, which stays in the conversation | `hermes hooks list`, `hermes mcp list`; for the hook, the trial in SERVER.md, "Should you use the hook?" |
| **Being wrong with confidence** | A library nobody keeps becomes a tidy, out-of-date source that agents trust | Not sized | The `updated` dates; lint `staleness`; the open audit notes |

Outside advice agrees with the direction of this table: a reader who wants the least overhead should start with the smallest thing that works. The idea file itself says its pattern is "optional and modular — pick what's useful, ignore what isn't" (GROUNDS K12). C6 is built on that.

## C3. When it helps and when it does not

| Situation | Helps? | Why |
|-----------|--------|-----|
| A growing pile of papers, reports or findings that agents are asked about again and again | Yes | Knowledge is compiled once and kept current instead of re-derived on every question (GROUNDS K2) |
| Several sessions or agents need the same synthesized picture | Yes | The pages are a shared, readable state; the index and log tell a new session where things stand |
| The human wants to inspect and correct what the agents know | Yes | Plain files in git, dated correction notes, pages marked `contested: true` that you can search for |
| Sources disagree and the disagreement matters | Yes | Both positions are recorded with dates and the page is marked `contested: true` until resolved; nothing is silently overwritten |
| A wrong remembered fact would be costly | Yes | Provenance (raw files, hashes, `sources:`) lets a claim be traced and checked |
| A few notes, one person, no recurring questions | No | A notes folder does the job with no upkeep |
| Facts that change daily | No | Pages are stale by the time they are written; query the live source instead |
| A huge corpus with no time for ingest conversations | No | Retrieval over the raw documents needs no keeper (C4) |
| Verbatim passages, exact numbers, quotations | Weak | Pages summarise; you trace back to the raw file by hand. Retrieval over raw text finds passages directly |
| Small standing facts about the user or the environment | No | Hermes's built-in memory is made for that (C4) |
| Nobody will keep it | No | An unkept library goes stale and still looks authoritative |
| Non-English sources | Weak | The search is English-oriented; the method is not, but it is untested |

A good test: take the last ten questions your agents had to answer from documents. How many needed several sources put together, and were asked before? If most were one-off lookups in one document, the answer is probably "do not adopt".

## C4. Alternatives, and when each is better

An honest comparison. Each option below is a reasonable choice, and for some setups the better one.

| Option | Better when | Weaker when | Costs |
|--------|-------------|-------------|-------|
| **A plain notes folder** (markdown files, no schema, no tools) | A few dozen notes, one person, nothing contradicting anything | Notes pile up, disagree, and nobody knows which is current or where a claim came from | Almost nothing; you lose provenance and consistency checks |
| **Retrieval over the raw documents** (an index of the documents, often with embeddings, queried at question time) | A large or fast-changing corpus; you need exact passages, quotes or numbers; nobody has time to compile; questions are mostly "where does it say X" | Questions that need many documents put together every time: the idea file says retrieval means "the LLM is rediscovering knowledge from scratch on every question" (GROUNDS K1). That is one author's claim, not a measurement | Index infrastructure and re-reading on every question; no accumulated synthesis |
| **Hermes built-in memory** | A small set of standing facts about the user, the environment and conventions, always present at session start | A body of sources. Hermes's memory is bounded: its page gives 2,200 characters for the agent's notes and 1,375 for the user profile, and says it "does not auto-compact" (GROUNDS ME1 to ME4) | Nothing to install; a hard size limit by design |
| **The stock `llm-wiki` skill alone** | You want the pattern with the least extra; you will keep the wiki yourself and do not need a tool to check it | You want the same checks every time without a model reading the whole wiki, or the audit lane, the untrusted-raw rule or a scaffold. The stock skill describes its lint as steps for the agent to carry out (GROUNDS SK4) | Free, and this project's step 1 is exactly this |

How they combine: they are not exclusive. Built-in memory plus a library is a natural pair: memory holds who the user is, the library holds what the sources say. The idea file itself suggests adding a search tool to a wiki as it grows (GROUNDS K11), and nothing stops a retrieval index from covering the raw layer while the pages are compiled. The project's own search is keyword scoring, not embeddings and not a model; if you need meaning-based search, add one on top.

What the project adds over the stock skill, honestly: most of the conventions are already in the stock skill (METHOD.md has the table). The additions are the rules in A2 (the one-live-home rule, the untrusted raw layer, the audit lane, the tangent ledger, the tiering recommendation), the recommended conversation gate, and four programs (ingest, lint, scaffold, search). Whether those are worth having over the stock skill is exactly what the decision table is for. Whether the stock skill ships with Hermes is not settled by what could be read: the Hermes documentation lists it as an *optional* skill (GROUNDS SK1), while the Hermes installation used for this project lists it as built in (GROUNDS V4b); GROUNDS PP1 records that this could not be settled. Check yours with `hermes skills list`.

## C5. The decision table and the read-only inspection list

### C5a. The table: eight yes/no questions

Answer each question yes or no from what you can observe. If you cannot observe it, ask the human; if you still cannot, write "unknown", which counts as no. A yes favours adopting.

Three notes on answering. (1) If the human described the situation but did not answer a question in so many words, you may infer an answer; mark it "asked (inferred)" and list the question that would confirm it under Unknowns. (2) If you have no way to reach the human, write "unknown" and say that you could not ask. (3) Question 3 is yes if the human will read and correct what the agent proposes, for example by reviewing each source's pages; it does not require them to edit files themselves. Question 8 is yes only if you can state in one sentence what the simpler thing got wrong (for example "notes contradict each other and nobody knows which is current"); a vague dislike is unknown.

| # | Question | Observe or ask |
|---|----------|----------------|
| 1 | Is there a body of source material (articles, papers, reports, findings) that keeps growing: a dozen or more items within a few months? | Count the files where they live (C5b); or ask |
| 2 | Do the same topics come up again across sessions or agents, so that re-reading the sources each time is wasted effort? | Ask |
| 3 | Does a human want to read, correct and audit what the agents know? | Ask |
| 4 | Is there a keeper (a person, or an agent the human trusts) who will hold the ingest conversation for each source? | Ask |
| 5 | Can the agents read and write plain files on one machine that has git? | `git --version`, `python3 --version`; or ask |
| 6 | Would a wrong remembered fact cost something real, so that provenance and lint are worth their upkeep? | Ask |
| 7 | Is most of the knowledge stable for weeks or months, rather than changing daily? | Ask; for a folder already under git, count recent changes (C5b) |
| 8 | Is a simpler thing (a notes folder, built-in memory, retrieval over the raw files, or the stock `llm-wiki` skill alone) already failing in a way you can name? | `hermes skills list`; ask |

**Recommendation.** Count the yes answers.

| Yes answers | Recommendation | What it means |
|-------------|----------------|---------------|
| 0 to 3 | **Do not adopt** | The upkeep will cost more than it returns. A notes folder or the built-in memory is the better start. You can still copy one template or read METHOD.md; nothing requires the rest |
| 4 to 6 | **Minimal first step** | Ladder step 1, optionally step 2: scaffold a library, use the stock `llm-wiki` skill with this project's schema, optionally add the ingest tool and the gate. Answer the table again after about ten sources or a month |
| 7 or 8 | **Full** | A fair fit. Still add it one ladder step at a time (C6), not all at once |

**Override.** The answer is "do not adopt", whatever the count, if question 4 is no (nobody to keep it), if question 5 is no (the tools need files and git), or if questions 1 and 2 are both no (nothing to compile and nothing recurring).

These thresholds are defaults. A person may weigh the questions differently (for instance, treating question 6 as decisive). If so, use theirs and say that you did.

### C5b. The read-only inspection list

Each command below only reads. Run the ones you need. None of them creates, installs, edits, moves or deletes anything. Each was run on 2026-12-13 while writing this page; the command and its first lines are in GROUNDS, section "Commands". Replace `DIR` with the folder under study. They read your real setup, so what they print can contain names and paths: keep their output in your report to what the answer needs.

| Command | What it shows | Helps answer |
|---------|---------------|--------------|
| `find DIR -type f -name '*.md' \| wc -l` | How many markdown files DIR holds | 1, 8 |
| `find DIR -type f \| wc -l` | How many files of any kind DIR holds (use this for PDFs and saved pages, which the line above does not count) | 1 |
| `find DIR -type f -name '*.md' -exec cat {} + \| wc -w` | Their size in words (a rough reading cost) | 1, C2 |
| `git --version` | Whether git exists | 5 |
| `git -C DIR rev-parse --is-inside-work-tree` | Whether DIR is under git (`true`), or an error such as "not a git repository" (that means "not yet", not "no": the scaffold creates its own repository; question 5 is no only when the `git` program is missing) | 5 |
| `git -C DIR log --since='90 days ago' --oneline \| wc -l` | How many commits touched the repository lately. This measures how active the folder is, not how fast the subject changes; for question 7 you still have to ask | 7 |
| `python3 --version` | Python version for the tools | 5 |
| `hermes --version` | Hermes version | (context) |
| `hermes skills list` | Which skills exist: whether `llm-wiki` is there, and whether a `library-*` name is taken | 8 |
| `hermes skills inspect llm-wiki` | A preview of the stock skill, without installing it (it may read the skill catalog over the network) | 8 |
| `hermes mcp --help` | Whether this Hermes manages MCP servers (matters for step 5 only) | step 5 |
| `hermes mcp list` | The MCP servers already configured | step 5 |
| `hermes hooks list` | The shell hooks already configured (matters for step 6 only) | step 6 |
| `python3 -I -c 'import mcp'` | Exit status 0 means the server's one third-party package is importable | step 5 |
| `command -v curl`, `command -v systemctl` | Whether the hook's tool and the example unit's tool exist | steps 5, 6 |

In the table above, `\|` is how a markdown table shows a pipe: type a plain `|` in the shell. `hermes skills inspect` may read the skill catalog over the network; if network reads are not allowed, skip it. `find ... -exec cat` reads the contents of the files, locally, and prints only a count.

What you cannot observe, you ask. Questions to put to the human, in plain words:

- Question 2: "Which questions do your agents get again and again, and how do they find the answer today?"
- Question 3: "Do you want to open these files yourself and say 'this is wrong'?"
- Question 4: "Who would read each new source with the agent and say what matters, and how many minutes a week is that?"
- Question 6: "If an agent repeated a wrong fact for a month, what would it cost you?"
- Question 7: "How often does the thing these sources describe change?"
- Question 8: "What did you try, and what exactly went wrong?"

### C5c. The report to write

1. **Recommendation:** `do not adopt`, `minimal first step` or `full`, as the first line.
2. **The table:** each question, yes / no / unknown, and the evidence (the command, or "asked").
3. **The count** and the rule that produced the recommendation, including any override.
4. **Reasons:** two or three sentences naming the questions that decided it.
5. **Unknowns:** what you could not observe, and the one question to ask for each.
6. **If not "do not adopt":** the first step, what it changes, how to undo it, what could break (C6), and any precondition from C1 that is not yet met (for example a source format that needs converting first).
7. **One honest sentence:** this is a heuristic; nothing here measures the benefit; the project was tested on Hermes only.

### C5d. Three worked judgments (invented setups)

**Setup A.** One developer with one agent and a folder of six project notes. Nobody has time to go through each note with the agent. Answers: 1 no (six files), 2 no, 3 yes, 4 no, 5 yes, 6 no, 7 yes, 8 no. Count: 3 yes, and question 4 is no. **Do not adopt**, by count and by override. Reasons: little to compile, nothing recurring, nobody to keep it. Keep the notes in the folder and put the few standing facts in the built-in memory.

**Setup B.** Two people use one agent for market research. There are 35 reports, about five new a month; the same questions recur; one of them will spend ten minutes per report with the agent; git and Python are present; the findings hold for months; a wrong figure is an annoyance, not a loss. They keep their notes in a plain folder and cannot yet say what is wrong with it. Answers: 1 yes, 2 yes, 3 yes, 4 yes, 5 yes, 6 no, 7 yes, 8 unknown (a vague dislike; counts as no). Count: 6 yes, no override. **Minimal first step.** Reasons: the sources, the recurrence and the keeper are there, but nothing yet shows that a simpler tool is failing. Do ladder step 1 with the stock skill, add step 2 if they want the hash stamp and the refusal to overwrite, and answer question 8 again after a month.

**Setup C.** A research group with three agents, about 300 papers and reports, a weekly session in which the human audits changes, a keeper agent, git, and findings that go into published work. The sources are stable for months. A notes folder and retrieval over the raw files have both given contradictory answers they could not trace. Answers: 1 to 8 all yes. Count: 8. **Full**, one step at a time (C6). Reasons: every assumption holds and the failure of the simpler options is named. Do not install everything on the first day; the server and hook come last, if at all, and only after reading SERVER.md's risks.

## C6. The ladder: a minimal first step and the increments

Each step says what it changes, how to undo it and what could break. All numbers (such as "about ten sources") are defaults. After every step you may stop; a step is only worth keeping if it earned its cost.

| Step | What it adds | What it changes | How to undo | What could break |
|------|--------------|-----------------|-------------|------------------|
| **0. Assess** | Nothing; you read this page and fill the table (or load the `library-fit` skill) | Nothing | Nothing to undo | Nothing |
| **1. Scaffold, schema, stock skill** (the **minimal first step**) | A new library folder from `init.py`, an edited `SCHEMA.md` (domain, tags), and the stock `llm-wiki` skill pointed at that folder (the stock skill reads its location from the `WIKI_PATH` variable, GROUNDS SK9). Decide which copy is authoritative (METHOD.md A3) | One new folder, and a `git init` inside it unless it is already in a repository. Nothing else: no Hermes setting is edited by the project. (`WIKI_PATH` is a setting you choose to make) | Delete the folder you created (check first that nothing you care about is in it) | `init.py` refuses a non-empty folder; the stock skill may create folders the schema does not list (such as `raw/transcripts/`), which lint tolerates because it checks every `raw/<kind>/`; the stock skill's raw frontmatter says `source_url` where this project's says `source` |
| **2. The ingest tool and the gate** | `ingest.py` for filing sources; the conversation gate as a written rule in `SCHEMA.md` section 7 | New files under `raw/`; nothing else | In a trial library, delete the files; in a real one, `git revert` the commit that added them | The tool files text only; a different body under a name that exists is refused, not overwritten (by design); the gate is only followed if the keeper follows it |
| **3. Lint** | `lint.py` run at the end of each session | Nothing, unless you pass `--fix`, which can add `created` and `updated`, add index entries and rewrite `clarify` to `query` in the log | Stop running it; revert `--fix` edits with git | Early runs fail on orphans and index gaps until the library has links; a schema without a "Tag taxonomy" section makes it exit 2; two conventions (two outbound links, `updated` bumped) are not checked |
| **4. The three skills** | `library-curate`, `library-ask`, `library-fit`, installed with `python3 install.py --target hermes` (see [INSTALL.md](INSTALL.md)) | Three skill folders and one manifest file under your skills location. It never edits `config.yaml`, never creates a service and never installs the hook | `python3 install.py --target hermes --uninstall` | A skill of the same name that differs makes the installer install ours as `<name>-alt` and leave yours alone; the skills are advice, not enforcement |
| **5. The read-only server** | The five-tool MCP server on 127.0.0.1, and an `mcp_servers` entry in your Hermes configuration (by hand, SERVER.md) | A running process; one entry in `config.yaml` that you add | Remove the entry and stop the server | `mcp` missing or a different version; the port taken; anything local can read the library; a poisoned page can steer an agent. Least-tested part (C7) |
| **6. The session-start hook** (optional, and the last rung: start without it) | `session-inject.sh` as a `pre_llm_call` hook entry in your Hermes configuration (by hand, SERVER.md). It adds one line of page names and one-line summaries to the first message of a session; it gives no access and does not make an agent read. Turn it on only after step 5 is in use and you see agents under-using the library. The costs, a check that it fires, a trial and a decision table are in SERVER.md, "Should you use the hook?". No measurement shows that it helps | One entry in `config.yaml` of each profile you choose, one consent record in Hermes's allowlist | Delete the entry (nothing else changes); revoke the consent | A script that runs on every first turn; it can fire on a first message that has nothing to do with the library; it fails without a sound if its settings are wrong (hence the check in SERVER.md); injected hints can be stale; the script can be edited after you approved it. Least-tested part (C7) |

**Minimal and full, in terms of the ladder.** Both start with step 1. "Minimal first step" means: do step 1, optionally step 2, then stop and answer the table again. "Full" means: plan to go through steps 1 to 4 over time, and consider steps 5 and 6 only for a specific reason (they carry the most risk and the least testing); you still do one step at a time and re-answer the table along the way.

If `hermes skills list` shows no `llm-wiki` when you reach step 1, Hermes's page for the skill gives an install command (GROUNDS SK1; that command was not run here). The stock skill is helpful but not required: the three skills of this project (step 4) and `SCHEMA.md` carry the method without it.

Two rules apply to every step. First, add one step at a time and run real work through it before the next. Second, after about ten sources, fill the decision table again with what you have seen: if the answers moved toward "do not adopt", step back.

## C7. Honest limits

- **Tested on Hermes only.** Other targets follow the vendors' documented conventions and are untested; see [TARGETS.md](TARGETS.md). The tools have unit tests that run without a network and without your home folder; the example library passes lint; the server passed a live smoke test on 127.0.0.1 with `mcp` 2.3.0 and `starlette` 1.9.0. Nobody has run a library of hundreds of pages through these tools in public: the example has ten.
- **No measured benefit.** This page contains no measurement that a compiled library improves results in any setup. The method comes from its maintainer's own use and from the idea file, which is an idea and not a study; the cost reasoning in C2 follows from how the method works. You are encouraged to measure: time per ingest, findings per lint run, questions answered correctly with and without.
- **The server and the hook are the least-tested parts.** They depend on the third-party packages `mcp` and `starlette`, on `curl` and, for the example unit, on `systemd` on Linux. No real Hermes chat session has used either of them here. In an isolated scratch Hermes home, `hermes mcp test` connected to the server and listed its five tools, and `hermes hooks test` ran the hook and parsed its output (GROUNDS V25 to V27); the unit was syntax-checked but never started (SERVER.md).
- **The hook's benefit is unmeasured.** The timings and sizes in SERVER.md ("Should you use the hook?") are from one machine on one day, against a ten-page example library; no measurement says that the hint makes an agent use the library better, and none was run in a real chat turn. SERVER.md gives a trial you can run and a decision table; its recommendation is to start without the hook.
- **Search is keyword scoring.** It weighs words from the query against titles, tags and bodies of compiled pages. It is not embeddings and not a language model: a page that says "composting" is not found by "decomposing". It searches compiled pages only, never `raw/`.
- **`library_query` extracts and cites; it does not reason.** It returns matching paragraphs with `[[wikilinks]]`. Any reasoning is the asking agent's.
- **Lint checks form, not truth.** It cannot tell that a page is wrong. It does not check the two-outbound-links rule or whether `updated` was bumped, and it does not flag a page with no frontmatter at all.
- **High-stakes use is on you.** A compiled page is a summary written by an agent. If a wrong answer would be costly (a failed audit, a wrong figure in published work), the library does not make it safe by itself: keep quotations and clause or page numbers in the pages, trace important claims to the raw file, and have a person sign off. The skills ask the keeper to name each claim's source and to trace important claims to raw, and the ingest gate puts a human in the loop; the rest is advice here, enforced by nothing, and lint cannot tell that a page is wrong or that a rule changed after the page was written.
- **The gate is a habit, not a lock.** Nothing stops an agent from ingesting without the conversation, or from editing a raw file. Hash drift is reported by lint after the fact.
- **Raw text is untrusted, but the tools do not sanitise it.** The project tells the keeper to treat sources as evidence; it does not scan them for hostile instructions.
- **The numbers are defaults.** 90 days, 200 lines, 500 entries, two sources, the 0-3 / 4-6 / 7-8 thresholds, "about ten sources", port 8731, a 3-second hook wait. Change any of them.
- **The decision table is a heuristic.** It weights every question equally. A person may reasonably weigh them differently.
- **The stock skill moves, and its status is unsettled.** The Hermes documentation shows `llm-wiki` at version 2.2.0 as an optional skill (GROUNDS SK1); the installation used here lists it as built in (GROUNDS V4b) and previews version 2.1.0 (GROUNDS V5). Whether it ships with Hermes could not be confirmed (GROUNDS PP1). Check yours with `hermes skills list` before relying on a detail.
- **Currency.** Written against Hermes v0.22.6 on 2026-12-13. Hermes changes; check the pages in [GROUNDS.md](GROUNDS.md) before you rely on a detail.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.
