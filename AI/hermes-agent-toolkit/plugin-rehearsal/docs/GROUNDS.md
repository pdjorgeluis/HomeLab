# Grounds

**Abstract.** This page lists the sources behind every statement that the other documents make about Hermes: word-for-word quotes from four official pages with their address and access date, the exact `--help` and `--version` text of the Hermes commands the documents name, the single observations that come from one setup and cannot be checked from outside, and a table that says, step by step, whether each part of the documents rests on an official page, on help text, on a convention or on an observation. A source proves what it says on the day it was read. It does not prove that the statement holds on your install, and it does not show that rehearsing a plugin helps.

As of 2026-12-14. Hermes v0.22.6 is the version whose help text was printed here.
Tested on Hermes v0.22.6 only, accessed 2026-12-14; other versions are untested.

## How to read this page

- **Accessed** is the date the page was read: 2026-12-14 for every row.
- **Quote** is text that exists on the page, copied word for word with the page's markup removed and runs of spaces and line breaks folded into single spaces. A quote is one unbroken run of words from one place on the page. No two pieces were joined, and nothing inside a quote was changed. A quote may be a fragment of a longer sentence.
- Each quote was cut from the saved text of the page by a script, from a chosen first phrase to a chosen last phrase, so that no word was retyped.
- **The addresses.** The four pages below are the official Hermes pages. When each was loaded in a browser on 2026-12-14, the address ended at the same path on the host `hermesagent.com`, and the quotes are from that final page. Where a first fetch by a text-extraction tool differed from the browser copy in a few sentences, the browser copy was used. Pages change; read them yourself.
- Tags in the other documents point here: `[docs: ID]` to a row of the first table, `[help: ID]` to a block of the help section, `[observed]` to the observations table, and `[convention]` for a choice made by this page or by one setup, for which no official page is cited.
- To check a quote yourself, open the page and use the browser's find on the first words of the quote. If markup splits the quote, search its first words, then its last words.
- A documentation page can describe a build newer or older than yours. Check your own version before you trust a page, this one included.
- **Help text.** Each help block below is the text printed by the command named, on Hermes v0.22.6, on 2026-12-14, with the output not attached to a terminal (lines wrap at 80 columns; a wider terminal wraps them elsewhere). Each block equals the printed text exactly, except where its own note says otherwise. Only `--help` and `--version` were run. No command that lists, creates, changes, installs, enables, exports or deletes anything was run.
- This page names no absence of anything in the documentation. The four pages listed below were read; the whole documentation set was not searched, so nothing here says that a feature, a rule or a command does not exist. The statements that something is not in a help text are labelled as statements about that text on that version, and are in the notes after the help blocks.

## Official documentation quotes

- Hermes plugins page: <https://hermes-agent.nousresearch.com/docs/user-guide/features/plugins>
- Hermes plugin catalog page: <https://hermes-agent.nousresearch.com/docs/user-guide/features/plugin-catalog>
- Hermes profiles page (titled "Agents: Running Multiple Agents"): <https://hermes-agent.nousresearch.com/docs/user-guide/profiles>
- Hermes sessions page: <https://hermes-agent.nousresearch.com/docs/user-guide/sessions>

The profiles page calls a profile an agent. This page uses the word of the commands, profile, except inside quotes.

| ID | Used in | Source | Accessed | Quote (word for word, from the official page) |
|----|---------|--------|----------|-----------------------------------------------|
| DOC1 | ADOPTION | Hermes plugins page, "Plugins are opt-in (with a few exceptions)" | 2026-12-14 | "General plugins and user-installed backends are disabled by default — discovery finds them (so they show up in hermes plugins and /plugins), but nothing with hooks or tools loads until you add the plugin's name to plugins.enabled in ~/.hermes/config.yaml." |
| DOC2 | ADOPTION | Hermes plugins page, "Plugins are opt-in (with a few exceptions)" | 2026-12-14 | "This stops third-party code from running without your explicit consent." |
| DOC3 | ADOPTION, METHOD | Hermes plugins page, "Plugins are opt-in (with a few exceptions)", after the three ways to flip state | 2026-12-14 | "For a reproducible install, pin a full immutable commit (tags, branches, and abbreviated SHAs are not accepted):" |
| DOC4 | METHOD | Hermes plugins page, same section | 2026-12-14 | "Hermes checks out the commit detached, verifies that HEAD exactly matches the requested SHA, and records the canonical source, installed revision, and pin status in the current agent." |
| DOC5 | ADOPTION, METHOD | Hermes plugins page, "Install-time security scanning" | 2026-12-14 | "Every hermes plugins install and hermes plugins update runs a static security scan over the plugin tree before it is activated" |
| DOC6 | ADOPTION, METHOD | Hermes plugins page, "Install-time security scanning", verdict table, row caution | 2026-12-14 | "Findings are shown; you confirm Install anyway? [y/N] (or pass --force)" |
| DOC7 | ADOPTION, METHOD | Hermes plugins page, "Install-time security scanning", verdict table, row dangerous | 2026-12-14 | "Blocked. --force does not override" |
| DOC8 | ADOPTION, METHOD | Hermes plugins page, "Cataloged ≠ audited" | 2026-12-14 | "A catalog entry means the entry's metadata and declared capabilities were reviewed at admission — it is not a code audit. Installing still goes through the normal consent flow (plugins install disabled by default, enabling is an explicit step, and tool-override rights require a separate grant). Review a plugin's source before enabling it." |
| DOC9 | ADOPTION, METHOD | Hermes plugins page, "Not a sandbox" (under the capability consent text) | 2026-12-14 | "Capabilities are a consent and audit layer, not isolation. Plugins run as regular in-process Python: a malicious plugin can ignore every gate here." |
| DOC10 | ADOPTION, METHOD | Hermes plugins page, "Managing plugins", the line for --no-enable | 2026-12-14 | "install but leave disabled (no prompt)" |
| DOC11 | ADOPTION, METHOD | Hermes plugins page, "Managing plugins", the line for plugins remove | 2026-12-14 | "uninstall; also drops it from plugins.enabled/disabled/entries" |
| DOC12 | ADOPTION | Hermes plugins page, the section that follows "Managing plugins" | 2026-12-14 | "hermes plugins check-updates leaves plugin files unchanged." |
| DOC13 | METHOD | Hermes plugins page, "Dependency preparation and preservation" | 2026-12-14 | "A declined or non-interactive dependency install can leave the plugin installed but disabled." |
| DOC14 | METHOD, PRIVACY | Hermes plugins page, the section that follows "Managing plugins" | 2026-12-14 | "Hermes records Git install source and revision in .install-metadata.json." |
| DOC15 | ADOPTION, METHOD | Hermes plugins page, "Dependency preparation and preservation" | 2026-12-14 | "PM prepares Python dependencies with core and the enabled plugin set before publishing the new environment and configuration." |
| DOC16 | ADOPTION, METHOD, PITFALLS | Hermes plugins page, "Dependency preparation and preservation" | 2026-12-14 | "The enabled set is the union over the default home and every agent under profiles/, read from each config.yaml (plugins.enabled, plugins.disabled, memory.provider)." |
| DOC17 | ADOPTION, METHOD | Hermes plugins page, "Dependency preparation and preservation" | 2026-12-14 | "a config.yaml that is not valid YAML, is not a mapping, or has a non-list plugins.enabled/plugins.disabled or non-string memory.provider fails dependency preparation for all homes" |
| DOC18 | PITFALLS | Hermes plugins page, "Injecting messages" (a passage about a plugin's own agent) | 2026-12-14 | "The session is created in the plugin's own agent (the agent whose plugin manager loaded it)" |
| DOC19 | ADOPTION, METHOD, PRIVACY | Hermes plugins page, "Running plugins out of process (plugins.isolation)" | 2026-12-14 | "installed under its own plugins/ folder or the root ~/.hermes/plugins/" |
| DOC20 | README, ADOPTION, METHOD | Hermes plugins page, "Quick overview" | 2026-12-14 | "Drop a directory into ~/.hermes/plugins/ with a plugin.yaml and Python code:" |
| DOC21 | ADOPTION | Hermes plugin catalog page, "Trust model", note "Catalog review is a point-in-time review" | 2026-12-14 | "A catalog entry means the pinned commit was looked at by a human, capability declarations were checked, and the repo met the submission bar. It is not a security audit, and it says nothing about other commits in the same repository." |
| DOC22 | METHOD | Hermes plugin catalog page, "Live refresh" | 2026-12-14 | "search/install/update fetch it at most every six hours and cache it under ~/.hermes/cache/" |
| DOC23 | METHOD, PRIVACY | Hermes plugin catalog page, "Updating a catalog install" | 2026-12-14 | "recorded by the installer in ~/.hermes/plugins/.install-metadata.json, outside the plugin's own tree" |
| DOC24 | ADOPTION, METHOD | Hermes plugin catalog page, "Custom git URLs are different" | 2026-12-14 | "No review — you get whatever is at the branch tip, not a reviewed pin." |
| DOC25 | METHOD | Hermes plugin catalog page, "Updating a catalog install" | 2026-12-14 | "Installing a catalog entry with --ref <sha> records the SHA you actually checked out" |
| DOC26 | README, ADOPTION, METHOD | Hermes profiles page, "What are agents?" | 2026-12-14 | "An agent is a separate Hermes home directory." |
| DOC27 | README | Hermes profiles page, "Agents, running agents, and bots" | 2026-12-14 | "Agents were called profiles before, which is why the CLI manages them with hermes profile." |
| DOC28 | ADOPTION, METHOD, PRIVACY | Hermes profiles page, "Clone config only (--clone)" | 2026-12-14 | "Copies your current agent's config.yaml, .env, SOUL.md, skills, and the curated memory files memories/MEMORY.md and memories/USER.md into the new agent" |
| DOC29 | ADOPTION, METHOD, PRIVACY | Hermes profiles page, "Clone config only (--clone)" | 2026-12-14 | "Installed plugins travel too: plugins/ (catalog, Git and hand-installed plugins, plus their install records) is copied" |
| DOC30 | README, ADOPTION, METHOD, PRIVACY | Hermes profiles page, "Clone config only (--clone)" | 2026-12-14 | "Plugin Python dependencies live in the shared environment and are not reinstalled." |
| DOC31 | ADOPTION, METHOD, PITFALLS, PRIVACY | Hermes profiles page, "Clone config only (--clone)" | 2026-12-14 | "Sessions, state.db, cron jobs and everything else start empty." |
| DOC32 | METHOD, PRIVACY | Hermes profiles page, "Messaging channels are never cloned (--clone-channels to opt in)" | 2026-12-14 | "copies the source without its messaging channels: bot tokens and allowlists" |
| DOC33 | ADOPTION, METHOD, PRIVACY | Hermes profiles page, "Messaging channels are never cloned (--clone-channels to opt in)" | 2026-12-14 | "Provider and tool API keys, the model block, memory settings, skills and SOUL.md are copied as before." |
| DOC34 | ADOPTION, METHOD | Hermes profiles page, "Blank agent" | 2026-12-14 | "--no-credentials copies no keys, logins or model; run mybot setup afterwards." |
| DOC35 | ADOPTION, METHOD, PITFALLS, PRIVACY | Hermes profiles page, "Deleting an agent" | 2026-12-14 | "This stops the gateway, removes the systemd/launchd service, removes the command alias, and deletes all agent data. You'll be asked to type the agent name to confirm." |
| DOC36 | METHOD | Hermes profiles page, "Deleting an agent" | 2026-12-14 | "You cannot delete the default agent (~/.hermes)." |
| DOC37 | ADOPTION | Hermes profiles page, "Agents vs workspaces vs sandboxing" | 2026-12-14 | "A sandbox is what limits filesystem access. Agents are not sandboxes." |
| DOC38 | README, ADOPTION | Hermes profiles page, "Agents vs workspaces vs sandboxing" | 2026-12-14 | "On the default local terminal backend, the agent still has the same filesystem access as your user account." |
| DOC39 | README, ADOPTION | Hermes profiles page, "How it works" | 2026-12-14 | "The tradeoff is that host agents share normal user-level CLI state by default." |
| DOC40 | METHOD, PITFALLS | Hermes profiles page, "Command aliases" | 2026-12-14 | "The alias works with every hermes subcommand — it's just hermes -p <name> under the hood." |
| DOC41 | METHOD | Hermes profiles page, "Configuring agents" | 2026-12-14 | "config.yaml — model, provider, toolsets, all settings" |
| DOC43 | METHOD, PRIVACY | Hermes sessions page, "Export Sessions" | 2026-12-14 | "Exported files contain one JSON object per line with full session metadata and every stored message" |
| DOC44 | METHOD, PRIVACY | Hermes sessions page, "Export Sessions" | 2026-12-14 | "Treat a backup as holding everything the session ever contained." |
| DOC45 | PRIVACY | Hermes sessions page, "Export Sessions" | 2026-12-14 | "To share a conversation, export a display format (--format md or html, which holds only the history the session shows) with --redact." |
| DOC46 | PRIVACY | Hermes sessions page, "Export Sessions" (the Markdown subsection) | 2026-12-14 | "Markdown/QMD exports write one file per session into a directory (default: ~/.hermes/session-exports)." |
| DOC47 | METHOD | Hermes profiles page, "Blank agent" | 2026-12-14 | "It gets the current agent's API keys (bot tokens and allowlists left out) and model" |
| DOC48 | PRIVACY | Hermes profiles page, "What are agents?" | 2026-12-14 | "Each agent gets its own directory containing its own config.yaml, .env, SOUL.md, memories, sessions, skills, cron jobs, and state database. Hermes recognises a directory under ~/.hermes/profiles/ as an agent only when it carries one of those identity files" |

## Hermes help text

Each block is the text printed by the command named. Blocks are headed by the command; a block here is a capture of help text and not a command to run.

### HLP1: `hermes --version`

First line as printed. The following lines hold local paths and are left out. The build string carries a suffix after the version number (`+1.g2323c4b.dirty`); this page calls the install v0.22.6 and does not interpret the suffix.

```
Hermes Agent v0.22.6+1.g2323c4b.dirty (2026.9.24) · stable · local 2323c4b86e2e
```

### HLP2: `hermes profile create --help`

```
usage: hermes profile create [-h] [--clone] [--clone-all]
                             [--clone-from SOURCE] [--clone-channels]
                             [--sync-imports] [--no-alias] [--no-skills]
                             [--description DESCRIPTION]
                             profile_name

positional arguments:
  profile_name          Profile name (lowercase, alphanumeric)

options:
  -h, --help            show this help message and exit
  --clone               Copy config.yaml, .env, SOUL.md, and skills from
                        active profile (messaging bot tokens/allowlists are
                        left behind; see --clone-channels)
  --clone-all           Full copy of active profile (all state, excluding per-
                        profile history and messaging channels)
  --clone-from SOURCE   Source profile to clone from; implies --clone unless
                        --clone-all is set
  --clone-channels      Also copy the source's messaging channels (bot tokens,
                        allowlists, platform sections). Two profiles holding
                        one bot token collide; refused when the source is
                        served by a live multiplexed gateway.
  --sync-imports        With --clone/--clone-from: also carry over the `hermes
                        import-agent` sync manifest so the new profile stays
                        registered against the same Claude Code / Codex trees
                        (`hermes -p <name> import-agent --sync`). Never syncs
                        config from the source profile.
  --no-alias            Skip wrapper script creation
  --no-skills           Create an empty profile with no bundled skills (opts
                        out of `hermes update` skill sync)
  --description DESCRIPTION
                        One- or two-sentence description of what this profile
                        is good at. Used by the kanban decomposer to route
                        tasks based on role instead of profile name alone.
                        Skip and add later via `hermes profile describe`.
```

### HLP3: `hermes profile delete --help`

```
usage: hermes profile delete [-h] [-y] profile_name

positional arguments:
  profile_name  Profile to delete

options:
  -h, --help    show this help message and exit
  -y, --yes     Skip confirmation prompt
```

### HLP4: `hermes plugins --help`

```
usage: hermes plugins [-h]
                      {install,search,browse,validate,update,adopt,trust-update-url,check-updates,check,remove,rm,uninstall,list,ls,enable,disable,capabilities,doctor,pack,show,info} ...

Install, update, remove, list, or validate native Hermes plugins and portable
Agent Plugins v1 packages. Portable packages install disabled.

positional arguments:
  {install,search,browse,validate,update,adopt,trust-update-url,check-updates,check,remove,rm,uninstall,list,ls,enable,disable,capabilities,doctor,pack,show,info}
    install             Install a plugin from the curated catalog, a Git URL,
                        or owner/repo
    search              Search the curated Hermes plugin catalog
    browse              List every curated plugin catalog entry
    validate            Validate a plugin directory for catalog admission (CI
                        gate)
    update              Update an installed plugin, or with no name every
                        plugin that has an update
    adopt               Adopt a self-cloned plugin dir into provenance
                        tracking
    trust-update-url    Confirm a changed plugin update_url into the saved tag
    check-updates (check)
                        Check whether installed plugins have updates (read-
                        only)
    remove (rm, uninstall)
                        Remove an installed plugin
    list (ls)           List installed plugins
    enable              Enable a disabled plugin
    disable             Disable a plugin without removing it
    capabilities        Show declared vs granted capabilities per plugin
    doctor              Validate a plugin with the real runtime contracts
    pack                Declarative, shareable plugin sets (hermes-pack.yaml)
    show (info)         Show details for a single plugin (including
                        emits/listens)

options:
  -h, --help            show this help message and exit
```

### HLP5: `hermes plugins install --help`

```
usage: hermes plugins install [-h] [--force] [--ref COMMIT_SHA]
                              [--allow-removed] [--no-deps | --yes-deps]
                              [--enable | --no-enable]
                              identifier

positional arguments:
  identifier        Bare plugin catalog entry name (see `hermes plugins
                    search`), Git URL, or owner/repo shorthand (e.g.
                    anpicasso/hermes-plugin-chrome-profiles)

options:
  -h, --help        show this help message and exit
  --force, -f       Reinstall over an existing plugin (from the same source,
                    your untracked files are kept)
  --ref COMMIT_SHA  Install exactly one immutable 40-character Git commit SHA
  --allow-removed   DANGEROUS: bypass the catalog removed-plugin blocklist
                    check
  --no-deps         Download without dependency consent and leave disabled;
                    cannot replace an active plugin
  --yes-deps        Answer the Python dependency consent question yourself, so
                    non-interactive installs (SSH automation, CI, Docker
                    entrypoints) finish in one run instead of being refused
  --enable          Auto-enable the plugin after install (skip confirmation
                    prompt)
  --no-enable       Install disabled (skip confirmation prompt); enable later
                    with `hermes plugins enable <name>`
```

### HLP6: `hermes plugins list --help`

```
usage: hermes plugins list [-h] [--enabled] [--user] [--no-bundled] [--plain]
                           [--json]

options:
  -h, --help    show this help message and exit
  --enabled     Show only enabled plugins
  --user        Show only user-installed plugins (including git plugins)
  --no-bundled  Hide bundled plugins
  --plain       Print compact plain-text output instead of a Rich table
  --json        Print machine-readable JSON
```

### HLP7: `hermes plugins check-updates --help`

```
usage: hermes plugins check-updates [-h] [--json]

Standard, read-only update check for every installed plugin: saved-tag
update_url feeds (with mismatch protection), git ls-remote for git installs,
and a stateless PyPI probe for pip entry-point plugins. NEVER mutates anything
— apply with `hermes plugins update <name>`.

options:
  -h, --help  show this help message and exit
  --json      Print machine-readable JSON (the receipt-section shape)
```

### HLP8: `hermes plugins remove --help`

```
usage: hermes plugins remove [-h] name

positional arguments:
  name        Plugin directory name to remove

options:
  -h, --help  show this help message and exit
```

### HLP9: `hermes gateway --help`

```
usage: hermes gateway [-h] [--accept-hooks]
                      {run,ensure,start,stop,restart,status,install,uninstall,list,setup,migrate-legacy,migrate,enroll} ...

Manage the messaging gateway (Telegram, Discord, WhatsApp, Weixin, and more)

positional arguments:
  {run,ensure,start,stop,restart,status,install,uninstall,list,setup,migrate-legacy,migrate,enroll}
    run                 Run gateway in foreground (recommended for WSL and
                        Docker)
    ensure              Ensure a local runtime without installing or replacing
                        a service
    start               Start the installed systemd/launchd background service
    stop                Stop gateway service
    restart             Restart gateway service
    status              Show gateway status
    install             Install gateway as a systemd/launchd background
                        service
    uninstall           Uninstall gateway service
    list                List all profiles and their gateway status
    setup               Configure messaging platforms
    migrate-legacy      Remove legacy hermes.service units from pre-rename
                        installs
    migrate             Converge every per-profile gateway onto the ONE host
                        gateway
    enroll              Enroll this gateway with a relay connector (writes
                        relay auth creds to .env)

options:
  -h, --help            show this help message and exit
  --accept-hooks        Auto-approve unseen shell hooks without a TTY prompt
                        (equivalent to HERMES_ACCEPT_HOOKS=1 /
                        hooks_auto_accept: true).
```

### HLP10: `hermes sessions export --help`

```
usage: hermes sessions export [-h] [--format {jsonl,md,qmd,html,trace}]
                              [--upload] [--public] [--no-redact]
                              [--only {user-prompts}]
                              [--session-id SESSION_ID] [--older-than AGE]
                              [--newer-than AGE] [--before TIME]
                              [--after TIME] [--source SOURCE] [--title TITLE]
                              [--end-reason END_REASON] [--cwd CWD]
                              [--min-messages MIN_MESSAGES]
                              [--max-messages MAX_MESSAGES] [--model MODEL]
                              [--provider PROVIDER] [--user USER]
                              [--chat-id CHAT_ID] [--chat-type CHAT_TYPE]
                              [--branch BRANCH] [--min-tokens MIN_TOKENS]
                              [--max-tokens MAX_TOKENS] [--min-cost MIN_COST]
                              [--max-cost MAX_COST]
                              [--min-tool-calls MIN_TOOL_CALLS]
                              [--max-tool-calls MAX_TOOL_CALLS] [--dry-run]
                              [--yes] [--redact] [--lineage {single,logical}]
                              [--delete-after-verified] [--force]
                              [OUTPUT]

positional arguments:
  OUTPUT                Where to write. jsonl/html/trace: a file path, or a
                        directory (existing, or ending in /) to write a
                        default-named file into; - for stdout (jsonl/trace
                        only; jsonl requires OUTPUT). md/qmd: a directory, one
                        file per session (default: <hermes home>/session-
                        exports)

options:
  -h, --help            show this help message and exit
  --format {jsonl,md,qmd,html,trace}
                        Export format (default: jsonl). 'trace' emits Claude
                        Code JSONL for the Hugging Face Agent Trace Viewer
  --upload              trace only: upload to your Hugging Face traces dataset
                        instead of writing a local file (needs HF_TOKEN)
  --public              trace --upload only: create/update a public dataset
                        instead of private
  --no-redact           trace only: skip the forced secret redaction; only use
                        after manual review
  --only {user-prompts}
                        Export only a filtered view (user-prompts: one prompt
                        record per line for jsonl, headed sections for md)
  --session-id SESSION_ID
                        Session ID or unique prefix to export
  --older-than AGE      Only export sessions older than AGE (duration like
                        '5h'/'2d', bare number of days, or an ISO timestamp).
                        Filtered exports include pinned and archived sessions,
                        so they back up everything a matching prune could
                        delete
  --newer-than AGE      Only match sessions active within the last AGE (e.g.
                        '5h', '2d') or after an ISO timestamp
  --before TIME         Only match sessions started before TIME (duration ago
                        like '5h', or ISO timestamp like '2026-07-05 14:30')
  --after TIME          Only match sessions started at/after TIME (duration
                        ago like '5h', or ISO timestamp)
  --source SOURCE       Only match sessions from this source
  --title TITLE         Only match sessions whose title contains this
                        substring
  --end-reason END_REASON
                        Only match sessions with this end reason
  --cwd CWD             Only match sessions whose working directory is under
                        this path
  --min-messages MIN_MESSAGES
                        Only match sessions with >= N messages
  --max-messages MAX_MESSAGES
                        Only match sessions with <= N messages
  --model MODEL         Only match sessions whose model name contains this
                        substring (e.g. 'sonnet', 'gpt-5', 'hermes')
  --provider PROVIDER   Only match sessions billed through this provider (e.g.
                        openrouter, anthropic, nous)
  --user USER           Only match sessions from this user ID
  --chat-id CHAT_ID     Only match sessions from this chat/channel ID
  --chat-type CHAT_TYPE
                        Only match sessions with this chat type (e.g. dm,
                        group)
  --branch BRANCH       Only match sessions whose git branch contains this
                        substring
  --min-tokens MIN_TOKENS
                        Only match sessions with >= N total tokens
                        (input+output)
  --max-tokens MAX_TOKENS
                        Only match sessions with <= N total tokens
                        (input+output)
  --min-cost MIN_COST   Only match sessions costing >= N USD (actual or
                        estimated)
  --max-cost MAX_COST   Only match sessions costing <= N USD (actual or
                        estimated)
  --min-tool-calls MIN_TOOL_CALLS
                        Only match sessions with >= N tool calls
  --max-tool-calls MAX_TOOL_CALLS
                        Only match sessions with <= N tool calls
  --dry-run             List matching sessions without changing anything
  --yes, -y             Skip confirmation
  --redact              Redact secrets (API keys, tokens, credentials) from
                        exported content
  --lineage {single,logical}
                        md/qmd only: export one row or its compression lineage
  --delete-after-verified
                        md/qmd only: after verified single-session export,
                        delete that session (needs --yes)
  --force               md/qmd only: overwrite an existing export file
```

### HLP11: `hermes chat --help`

This block was printed with the default Hermes home selected. Printed from a named profile, the line for the option that ignores the user's configuration file names that profile's own configuration path instead of `~/.hermes/config.yaml`; every other line is identical.

```
usage: hermes chat [-h] [-q QUERY | --query-file PATH] [--oneshot]
                   [--image IMAGE] [-m MODEL] [-t TOOLSETS]
                   [--reasoning LEVEL] [-s SKILLS] [--provider PROVIDER]
                   [--base-url URL] [--api-key KEY] [-v] [-Q]
                   [--format {text,stream-json}] [--resume SESSION_ID]
                   [--no-restore-cwd] [--in DIR] [--continue [SESSION_NAME]]
                   [--create-if-missing] [--worktree] [--accept-hooks]
                   [--checkpoints] [--max-turns N] [--run-budget SECONDS]
                   [--yolo] [--pass-session-id] [--ignore-user-config]
                   [--ignore-rules] [--safe-mode] [--source SOURCE] [--tui]
                   [--native] [--cli] [--dev]

Start an interactive chat session with Hermes Agent

options:
  -h, --help            show this help message and exit
  -q, --query QUERY     Query to run. On a real TTY the prompt seeds an
                        interactive session (submitted literally as the first
                        turn); combined with --oneshot or -Q, or on a non-TTY,
                        it answers and exits.
  --query-file PATH     Read the single query from a file instead of the
                        command line ('-' reads stdin). Safe for arbitrary
                        text: nothing is shell-interpreted, so quotes, $(...),
                        and backticks are preserved verbatim. Mutually
                        exclusive with -q.
  --oneshot             With -q/--query-file: answer the query and exit
                        (legacy single-query behavior) instead of seeding an
                        interactive session. Implied on non-TTY stdio and by
                        -Q/--quiet.
  --image IMAGE         Optional local image path to attach to a single query
  -m, --model MODEL     Model to use (e.g., anthropic/claude-sonnet-4)
  -t, --toolsets TOOLSETS
                        Comma-separated toolsets to enable
  --reasoning LEVEL     Reasoning effort for this session: none, minimal, low,
                        medium, high, xhigh, max, or ultra. Overrides
                        agent.reasoning_effort for this run only (same levels
                        as the /reasoning slash command).
  -s, --skills SKILLS   Preload one or more skills for the session (repeat
                        flag or comma-separate)
  --provider PROVIDER   Inference provider (default: auto). Built-in or a
                        user-defined name from `providers:` in config.yaml.
  --base-url URL        OpenAI-compatible endpoint for --provider custom (e.g.
                        http://127.0.0.1:8000/v1).
  --api-key KEY         API key for this launch only; not persisted.
  -v, --verbose         Verbose output
  -Q, --quiet           Quiet mode for programmatic use: suppress banner,
                        spinner, and tool previews. Only output the final
                        response and session info.
  --format {text,stream-json}
                        Output format for single-query mode (-q). 'text'
                        prints the final response as plain text (default).
                        'stream-json' emits newline-delimited JSON events
                        (JSONL), implies --quiet, and cannot be combined with
                        --tui.
  --resume, -r SESSION_ID
                        Resume a previous session by ID (shown on exit), or
                        'latest' for the most recent session
  --no-restore-cwd      Don't cd into a resumed session's recorded working
                        directory.
  --in DIR              Change into DIR before starting or resuming (scopes '
                        --resume latest' / -c lookups to DIR's workspace).
  --continue, -c [SESSION_NAME]
                        Resume a session by name, or the most recent if no
                        name given
  --create-if-missing   With -c/--continue <name>: if no session matches the
                        name, create a new session with that title and proceed
                        (instead of failing with a not-found error).
                        Programmatic callers that want 'send to this named
                        thread, making it if needed'.
  --worktree, -w        Run in an isolated git worktree (for parallel agents
                        on the same repo)
  --accept-hooks        Auto-approve any unseen shell hooks declared in
                        config.yaml without a TTY prompt (see also
                        HERMES_ACCEPT_HOOKS env var and hooks_auto_accept: in
                        config.yaml).
  --checkpoints         Enable filesystem checkpoints before destructive file
                        operations (use /rollback to restore)
  --max-turns N         Maximum tool-calling iterations per conversation turn
                        (default: 500, or agent.max_turns in config)
  --run-budget SECONDS  Optional wall-clock budget in seconds for each
                        conversation run. At 80% elapsed the agent gets a one-
                        time wrap-up notice, and implicit provider stale
                        timeouts are capped to the remaining budget so one
                        hung call can't consume the run. Unset = off. Also
                        configurable as agent.run_budget_seconds in
                        config.yaml. Intended for one-shot/eval invocations
                        with a hard ceiling.
  --yolo                Bypass all dangerous command approval prompts (use at
                        your own risk)
  --pass-session-id     Include the session ID in the agent's system prompt
  --ignore-user-config  Ignore ~/.hermes/config.yaml and fall back to built-in
                        defaults (credentials in .env are still loaded).
                        Useful for isolated CI runs, reproduction, and third-
                        party integrations.
  --ignore-rules        Skip auto-injection of AGENTS.md, SOUL.md,
                        .cursorrules, memory, and preloaded skills. Combine
                        with --ignore-user-config for a fully isolated run.
  --safe-mode           Troubleshooting mode: disable ALL customizations —
                        user config, AGENTS.md/memory injection, plugins, and
                        MCP servers (implies --ignore-user-config and
                        --ignore-rules). Use to isolate whether a problem
                        comes from your setup or from Hermes itself.
  --source SOURCE       Session source tag for filtering (default: cli). Use
                        'tool' for third-party integrations that should not
                        appear in user session lists.
  --tui                 Launch the modern TUI instead of the classic REPL
  --native, --tui-native
                        Use native terminal scrollback and disable mouse
                        tracking
  --cli                 Force the classic prompt_toolkit REPL (overrides
                        display.interface=tui)
  --dev                 With --tui: run TypeScript sources via tsx (skip dist
                        build)
```


Facts read from these blocks, and nothing wider:

- The options that the `profile create` block lists are `-h`, `--clone`, `--clone-all`, `--clone-from`, `--clone-channels`, `--sync-imports`, `--no-alias`, `--no-skills` and `--description`. None is named `--no-credentials` or `--isolated-auth`. This is a statement about this help text on this version. It is not a statement about the rest of the Hermes documentation or about any other version.
- The `profile delete` block lists one option that skips the confirmation prompt. No document of this page shows that option.
- The `plugins install` block describes `--force` as "Reinstall over an existing plugin (from the same source, your untracked files are kept)". The plugins page words the same option differently (row DOC6). Both are quoted so that the reader sees both.
- The `chat` block describes the option that ignores the user's configuration file and does not state that a model must also be named. This is a statement about this help text only; the observation that a model was needed is row OBS2.
- The `plugins` block lists `list`, `check-updates`, `enable`, `disable` and `remove` among its subcommands, and describes `check-updates` as read-only.

## Facts from one setup (observed)

These rows are the maintainer's account of one setup. No log, file or transcript from that setup is published, so none of them can be checked from outside. Each is one observation, not a rule, not reproduced, and this page offers no evidence that acting on any of them helps.

| ID | What one setup observed | Used for |
|----|-------------------------|----------|
| OBS1 | A toolset option given to a session did not add tools that the profile's configuration did not allow; it only narrowed the set. | PITFALLS 1 |
| OBS2 | A session started with the option that ignores the user's configuration file also needed the model option to be given. | PITFALLS 2 |
| OBS3 | A skill written for brainstorming, which opens by asking questions, stalled in a one-shot session because nobody could answer. | PITFALLS 3 |
| OBS4 | The tiny task of a two-arm trial did not exercise subagents, written plans or separate working copies, so no winner was declared. | PITFALLS 4 |
| OBS5 | The sessions of a trial meant for a clone appeared in the history of the source profile. | PITFALLS 5 |
| OBS6 | Deleting a clone printed a message about stopping the profile's gateway, while a gateway shared with other profiles stayed up. | PITFALLS 6 |
| OBS7 | After a cleanup step deleted a folder that a shell stood in, every later terminal call from that shell failed with a change-directory error until a working directory was passed. | PITFALLS 7 |
| OBS8 | A plugin installed in a clone only was still logged by a gateway shared with other profiles as a scan of the clone's plugin folder. | PITFALLS 8 |
| OBS9 | A list item such as a toolset name can appear in several blocks of one configuration file, so each changed line needs its context checked. | METHOD step 3 |
| OBS10 | A catalog name resolves against the live catalog, so for a catalog plugin the commit was recorded from the installed plugin's metadata instead of from the name. | METHOD step 4 |
| OBS11 | A plugin that needs its own server or a large download was installed by Hermes without the server being started; the setup ran the server itself under the habits listed in the out-of-scope paragraph, and a scratch folder may be pruned after a day idle. | METHOD, out-of-scope paragraph |

## Rule-by-rule grounding

Each row names a part of the documents and says what it rests on: **docs** (a quote from an official page), **help** (the text printed by a command), **convention** (a choice of this page or of one setup) or **observed** (one setup, not reproduced). Where a statement is an inference from two sources, the document says so and the row says so.

| Part of the documents | Rests on | Rows | Note |
|-----------------------|----------|------|------|
| ADOPTION 1, the official guidance | docs, help | DOC1, DOC2, DOC3, DOC5, DOC6, DOC7, DOC8, DOC9, DOC10, DOC11, DOC21, DOC24, DOC26, DOC29; HLP2, HLP5 | Every statement is a quote or a close paraphrase tagged with its row. |
| ADOPTION 3 to 5, who might want it, who should not, alternatives | convention, docs | DOC8, DOC9, DOC10, DOC11, DOC21, DOC26 | The reasons are conventions of this page; the facts they lean on are tagged. |
| ADOPTION 6, costs | convention, docs, help | DOC28, DOC29, DOC31, DOC33, DOC34, DOC35; HLP2 | The drift note compares a flag named on the profiles page with the installed help text. |
| ADOPTION 7, the minimal first step | convention, docs | DOC19, DOC20, DOC28 | The checksum tool and the directory listing are ordinary system commands. |
| ADOPTION 8, limits | docs, help | DOC15, DOC16, DOC17, DOC30, DOC33, DOC37, DOC38, DOC39; HLP2 | The statement about the shared environment is an inference from DOC15, DOC16 and DOC30, labelled as such, and was not tested. |
| ADOPTION, decision table rows 1 to 4 | help, docs | HLP1; HLP4, HLP6; HLP4, HLP7, DOC12; HLP9 | Each command is shown unrun. None was run. |
| ADOPTION, decision table rows 5 to 7 | convention | none | Ordinary system tools for a checksum, free disk and free memory. |
| METHOD step 1, write down what must not change | convention, docs | DOC19, DOC20, DOC28 | The checksum and the listing are ordinary commands. |
| METHOD step 2, create a clone | help, docs, convention | HLP2; DOC28, DOC29, DOC31, DOC32, DOC33, DOC34, DOC47 | The command line is read from the help text, unrun. |
| METHOD step 3, change only the clone's configuration | docs, observed, convention | DOC16, DOC17, DOC41; OBS9 | The repeated list item is one setup's observation. |
| METHOD step 4, install per profile, pinned | docs, help, observed | DOC3, DOC4, DOC10, DOC11, DOC13, DOC14, DOC15, DOC16, DOC19, DOC22, DOC23, DOC24, DOC25, DOC30, DOC40; HLP5; OBS10 | The statement about a shared environment and the one about a changing catalog name are inferences, labelled as such. |
| METHOD step 5, read first when the scanner blocks | docs, help, convention | DOC5, DOC6, DOC7, DOC8, DOC9, DOC10; HLP5 | The help text and the plugins page word the force option differently; METHOD says so. |
| METHOD step 6, compare fairly, keep the trial small | help, convention | HLP11 | The choices of arms, model and task are conventions. |
| METHOD step 7, measure from a session export | docs, help, convention | DOC43, DOC44; HLP10 | The figures read from an export were not checked against a real export. |
| METHOD step 8, clean up and check again | docs, help, convention | DOC33, DOC35, DOC36; HLP3 | The delete command is shown once, in a marked block, unrun. |
| METHOD, a plugin that needs its own server (out of scope) | observed | OBS11 | No documentation statement is cited. |
| METHOD, how far the steps stretch | convention | none | A statement about the scope of this page. |
| PITFALLS 1 to 8 | observed, help, docs | OBS1 to OBS8; HLP9, HLP10, HLP11; DOC16, DOC18, DOC31, DOC35, DOC40 | Each item is a single observation from one setup. The tags on the nearby help text and pages say only what those say. |
| PRIVACY 1, what a clone copies | help, docs | HLP2; DOC28, DOC29, DOC31, DOC32, DOC33 | Read from the help text and the profiles page. |
| PRIVACY 2, what the steps write | docs, convention | DOC14, DOC19, DOC23, DOC30, DOC35, DOC46, DOC48 | The list is read from pages, not from running any step. |
| PRIVACY 3, what an export may contain | docs, help | DOC43, DOC44, DOC45; HLP10 | Redaction looks for secret-shaped text and is not claimed to remove everything private. |
| PRIVACY 4 to 7 | help, convention | HLP1, HLP4, HLP5 | Nothing was observed on the network. |
