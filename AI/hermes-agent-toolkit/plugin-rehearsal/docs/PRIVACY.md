# Privacy: what a clone copies, what the steps write, and what to keep private

**Abstract.** This page says what a clone of a Hermes profile copies and what it leaves behind, what the eight steps of this page write and where, what a session export may contain, and what to keep private. A clone copies the source profile's environment file, which holds keys [docs: DOC28] [docs: DOC33], so a clone is one more place where keys exist until it is deleted. A session export can hold everything a session contained [docs: DOC44], so keep exports private. This page collects nothing.

As of 2026-12-14, from the official pages and help text listed in [GROUNDS.md](GROUNDS.md). Hermes v0.22.6 is the version read.
Tested on Hermes v0.22.6 only, accessed 2026-12-14; other versions are untested.

Words used here are those of [ADOPTION.md](ADOPTION.md). No command was run to write this page except `--help` and `--version` commands, so every statement below about what a command writes or sends is read from the help text or an official page and was not observed.

## 1. What a clone copies, and what it does not

- **The clone option.** The help text of the create command says that the clone option copies "config.yaml, .env, SOUL.md, and skills from active profile (messaging bot tokens/allowlists are left behind; see --clone-channels)" [help: HLP2]. The profiles page lists the same files and adds two memory files [docs: DOC28].
- **Keys are copied.** The profiles page says: "Provider and tool API keys, the model block, memory settings, skills and SOUL.md are copied as before." [docs: DOC33] The environment file is among the copied files [docs: DOC28].
- **Plugins are copied.** "Installed plugins travel too: plugins/ (catalog, Git and hand-installed plugins, plus their install records) is copied" [docs: DOC29].
- **Messaging channels are left behind.** Every clone copies the source "without its messaging channels: bot tokens and allowlists" [docs: DOC32].
- **History starts empty.** "Sessions, state.db, cron jobs and everything else start empty." [docs: DOC31]
- **The larger clone option is not used.** The help text describes another option as a "Full copy of active profile (all state, excluding per-profile history and messaging channels)" [help: HLP2]. The steps of [METHOD.md](METHOD.md) do not use it.
- **An option that copies channels is not used.** The help text says that the option which also copies the source's messaging channels can make two profiles hold one bot token, which collide [help: HLP2]. The steps do not use it.

## 2. What the steps write, and where

This page ran none of these steps. The list comes from the documents of this page and the sources named.

- **A clone folder.** A new profile is a directory under `~/.hermes/profiles/` [docs: DOC48]. Everything the clone holds is in it: the copied configuration, the copied environment file and keys, the copied plugins, and the clone's own sessions and state. The profiles page says that removing a profile with its delete command removes all of its data [docs: DOC35].
- **A plugin folder and install record.** An install writes the plugin's files into the profile's `plugins/` folder [docs: DOC19] and records the source and revision [docs: DOC14]. The installer writes that record outside the plugin's own tree [docs: DOC23]. Plugin Python dependencies live in the shared environment [docs: DOC30]; this page infers, without testing it, that they are not removed when the clone is deleted.
- **Checksums and listings.** Step 1 of [METHOD.md](METHOD.md) writes checksums and directory listings wherever the reader puts them. A checksum is not a secret, but the file names and folder names in a listing can be personal. Treat the notes as private [convention].
- **A scratch folder of the plugin's source.** Step 5 puts a copy of a plugin's repository in a folder of the reader's choice. Remove it at the end [convention].
- **Session history.** A profile has its own sessions and its own state database [docs: DOC48]. Which profile stored the sessions of a trial was not what one setup expected; see [PITFALLS.md](PITFALLS.md) item 5.
- **Session exports.** Step 7 writes an export to the path the reader gives. For the readable formats, the sessions page says that the default folder is "~/.hermes/session-exports" [docs: DOC46].

## 3. What a session export may contain

- **Everything stored.** The sessions page says: "Exported files contain one JSON object per line with full session metadata and every stored message" [docs: DOC43]. It adds: "Treat a backup as holding everything the session ever contained." [docs: DOC44] In practice that can mean the task text, the model's answers and the output of tools, including any text a tool read from your files [convention].
- **Redaction.** The help text of the export command has an option to "Redact secrets (API keys, tokens, credentials) from exported content" [help: HLP10]. The sessions page says to share a conversation by exporting a display format "with --redact" [docs: DOC45]. Redaction looks for secret-shaped strings; this page does not claim that it removes everything private, such as names, paths and file contents.
- **Options that send an export away.** The help text describes an option that uploads a trace export "to your Hugging Face traces dataset" and one that makes that dataset public, and an option that skips the forced redaction for trace exports [help: HLP10]. This page does not use any of them. A reader who does not want a session to leave the machine does not use them either.
- **Keep exports private.** Do not paste an export, or part of one, into a public place before reading it in full. Store it where only the operator can read it, and delete it when it is no longer needed [convention].

## 4. The output of the version command

`hermes --version` prints a first line with the version and further lines that hold local paths [help: HLP1]. Quote the first line only, and do not paste the rest into a public place. The further lines were left out of [GROUNDS.md](GROUNDS.md) for that reason.

## 5. What leaves the machine

This page itself sends nothing, and the scripts of this page, which only check the documents, have no code that opens a network connection [convention]. The commands the documents show may reach the network or a model provider; this page did not run them and did not observe any traffic. In particular an install fetches code from the catalog, Git URL or owner/repo that the reader names [help: HLP4], and a chat session is a model session for whatever provider the profile is set up with [convention].

## 6. Secrets

A clone's environment file holds copies of the source's keys [docs: DOC33]. Do not print, commit, paste or share that file or any file in the clone's folder. This page's check script includes a privacy scan of the page's own folder. It looks for secret-shaped text, email addresses, private network addresses and home-folder paths, and it reads an optional private word list from the file named by the `PR_TERMS_FILE` variable. This page ships no such list. The scan prints the file and line of a finding and never the matched text [convention].

## 7. What this page collects

Nothing. It has no analytics, no telemetry and no accounts. The documents quote official pages and help text only; they contain no content from any real profile, session or plugin.
