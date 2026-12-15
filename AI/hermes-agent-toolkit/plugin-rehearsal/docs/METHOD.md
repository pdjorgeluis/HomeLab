# The eight steps of one setup

**Abstract.** This page describes eight optional steps that one setup follows when it tries a Hermes plugin on a throwaway clone of a profile before installing it into a profile in daily use. Each step says what the setup does, why a person might want it, the alternative, how to try it with commands that are shown and not run, and that there is no evidence it helps. A short paragraph on plugins that need their own server is marked out of scope, and a second paragraph says how far the steps stretch. Nothing here has been measured.

This page is a proposal, not a definitive way to try a plugin. No measurement shows that rehearsing a plugin on a clone makes adopting it safer.

As of 2026-12-14, checked against Hermes v0.22.6.
Tested on Hermes v0.22.6 only, accessed 2026-12-14; other versions are untested.

Words used here are those of [ADOPTION.md](ADOPTION.md): a **profile** is a separate Hermes home directory [docs: DOC26], a **clone** is a profile made from another with the clone options [help: HLP2], the **source profile** is the one that is cloned, the **live profile** is the one in daily use, and the **operator** is the person who owns the profiles and decides. An **agent** is an AI assistant that may be reading this page for the operator.

## How to read the commands

- Every command in a block below is **unrun**: this page did not run it, and the only Hermes commands run to write these pages were `--help` and `--version` commands. The commands are shown so that a reader can see what each step would involve.
- Names in angle brackets, such as `<clone-name>`, are placeholders. They are written so that they cannot match a real profile. Replace them with your own.
- Each Hermes command carries a tag that points to the help text it was read from. The exact help text is quoted in [GROUNDS.md](GROUNDS.md).
- An agent reading this page runs nothing here. The operator decides, and the operator runs any command, in particular the one that deletes a profile.

## Step 1. Write down what must not change

**What the setup does.** Before anything else, it records a checksum of the live profile's configuration file and persona file, and lists the plugin folders of the default profile and of the source profile. At the end it records the same again and compares [convention]. The profiles page names the two files, `config.yaml` and `SOUL.md`, among those a clone copies [docs: DOC28]. The default profile keeps plugins in `~/.hermes/plugins/` [docs: DOC20], and a named profile has its own `plugins/` folder [docs: DOC19].

**Why a person might want it.** It gives a reader something to compare at the end, so that a change to a file nobody meant to touch shows up as a different checksum instead of going unnoticed. It checks the setup's own work; it does not prevent a change.

**The alternative.** Copy the files aside with ordinary tools and compare them by eye or with a difference tool; keep the live files under version control; or skip the record and trust the steps that follow [convention].

**How to try it (unrun, ordinary system commands).**

```
sha256sum <live-configuration-file> <live-persona-file>
ls <default-plugins-folder> <source-plugins-folder>
```

**Evidence.** No evidence it helps. The setup used it; no one measured whether an unnoticed change was ever prevented.

## Step 2. Create a clone with no messaging channels

**What the setup does.** It creates the throwaway profile as a clone of the source profile, leaves the messaging channels behind, and skips the wrapper command that a new profile would otherwise get [convention]. The help text of the create command lists the clone options: one that copies "config.yaml, .env, SOUL.md, and skills from active profile (messaging bot tokens/allowlists are left behind; see --clone-channels)", one that names the source, and one that skips the wrapper script [help: HLP2]. The profiles page says every clone copies the source "without its messaging channels: bot tokens and allowlists" [docs: DOC32].

A reader should know what a clone does carry over. The same page says that provider and tool API keys are copied [docs: DOC33], that the plugins folder is copied with its install records [docs: DOC29], and that sessions and other state start empty [docs: DOC31]. So this step leaves the messaging channels behind and does not leave keys behind. The profiles page also names a flag, `--no-credentials`, described as one that "copies no keys, logins or model" [docs: DOC34]. The `hermes profile create --help` text printed by the installed v0.22.6 does not list that flag [help: HLP2]. That is a statement about that help text only; check the help of your own version.

**Why a person might want it.** A clone starts with the same configuration, skills and plugins as the source [docs: DOC28] [docs: DOC29], so a trial begins from a known state. Leaving the messaging channels behind means the clone does not hold the source's bot tokens [docs: DOC32].

**The alternative.** Create a blank profile without the clone options. The profiles page says that it "gets the current agent's API keys (bot tokens and allowlists left out) and model" [docs: DOC47]. Or use a second user account or a second machine [convention].

**How to try it (unrun).** The profile name must be lowercase and alphanumeric [help: HLP2].

```
hermes profile create <clone-name> --clone-from <source-name> --no-alias
```

The command line above is read from [help: HLP2]. Replace the two placeholders with your own names, and write the clone's name down: step 8 needs it.

**Evidence.** No evidence it helps. A clone is a copy; this page did not measure whether a trial in a copy tells a reader anything about adopting the plugin elsewhere.

## Step 3. Change only the clone's configuration

**What the setup does.** When the trial needs a configuration change, it edits the clone's own configuration file only, and checks the context of each line it changes, because a list item such as a toolset name can appear in several blocks of the same file [observed]. Each profile has its own configuration file, with the model, provider and toolsets [docs: DOC41].

A reader should know one hazard that this step does not remove. The plugins page says that "a config.yaml that is not valid YAML, is not a mapping, or has a non-list plugins.enabled/plugins.disabled or non-string memory.provider fails dependency preparation for all homes" [docs: DOC17], and that the set of plugins to prepare is "the union over the default home and every agent under profiles/" [docs: DOC16]. A clone's file is therefore read when the whole install prepares dependencies, and a mistake in it can reach the live profile.

**Why a person might want it.** Keeping the edit to one profile means the live profile's own file is not opened for writing during the trial.

**The alternative.** Change no configuration at all. Installing and enabling the plugin may be all that a trial needs [convention].

**How to try it (unrun, ordinary system commands).** Keep a copy of the clone's file before you edit it, and compare the copy with the file afterwards.

```
cp <clone-configuration-file> <clone-configuration-file-before>
diff <clone-configuration-file-before> <clone-configuration-file>
```

**Evidence.** No evidence it helps. The observation about repeated list items is from one setup and was not reproduced.

## Step 4. Install per profile, pinned to a commit

**What the setup does.** It installs the plugin into the clone only, names the exact 40-character commit, switches the plugin on in the same command, and gives the dependency answer on the command line. A catalog name resolves against the live catalog, so for a catalog plugin it records the commit from the installed plugin's metadata instead of trusting the name [observed].

What the sources say. An install records its source and revision "in the current agent" [docs: DOC4], and a profile's plugins live in its own `plugins/` folder [docs: DOC19]. A pinned install takes a full commit and not a tag, a branch or a short hash [docs: DOC3] [help: HLP5]. A bare catalog name is fetched from a catalog that is refreshed from the network "at most every six hours" [docs: DOC22], so this page infers, without testing it, that the commit a name resolves to can differ from day to day. The installer writes where a plugin came from into `.install-metadata.json` [docs: DOC14], outside the plugin's own folder [docs: DOC23], and installing a catalog entry with a `--ref` records the commit you actually checked out [docs: DOC25]. The enabling and dependency answers are options of the install command: `--enable` and `--yes-deps` [help: HLP5]. The docs add that a declined or non-interactive dependency install can leave a plugin installed but disabled [docs: DOC13].

Two limits. First, giving the dependency answer on the command line means nobody reads the dependency list at that moment; the help text says the option "Answer the Python dependency consent question yourself" [help: HLP5]. Second, plugin Python dependencies "live in the shared environment" [docs: DOC30] and the environment is prepared from the plugins enabled in every profile [docs: DOC15] [docs: DOC16]. This page infers, without testing it, that installing into a clone can change what the live profile runs on.

**Why a person might want it.** A pinned commit means the code that was read is the code that was installed [docs: DOC3]. Installing into the clone only means the live profile's own plugin folder is not written to [docs: DOC19].

**The alternative.** Install without enabling, read the installed files, then enable [docs: DOC10] [help: HLP5]. Or leave out the dependency answer and answer the question yourself [help: HLP5]. Or install straight into the live profile and remove it later [docs: DOC11].

**How to try it (unrun).** The `-p` flag points one command at one profile [docs: DOC40]. The options are those of [help: HLP5].

```
hermes -p <clone-name> plugins install <owner/repo> --ref <40-character-commit> --enable --yes-deps
```

For a plugin that is not in the catalog, an `owner/repo` source is an unreviewed source [docs: DOC24].

**Evidence.** No evidence it helps. Whether the plugin behaves the same in the live profile after a trial in a clone was not measured.

## Step 5. If the install scanner blocks a plugin, read first

**What the setup does.** When the scan reports a finding, it does not pass the force option as a first reaction. It gets the pinned commit into a scratch folder with plain Git, reads the part of the plugin that would run (the plugin's own start-up code, any script an agent would run, any network or process-starting call), and asks the operator before it goes further [convention].

What the sources say. Hermes runs a static scan before a plugin is activated [docs: DOC5]. For a caution finding, you confirm or pass the force option [docs: DOC6]. For a dangerous finding the docs say the force option does not override [docs: DOC7]. So the habit of reading first matters mostly for the caution case. A reviewed catalog entry is "not a code audit" [docs: DOC8], and the capability gates are "not isolation" [docs: DOC9]. The scan is a static check; reading the code is a separate act.

One wording difference is worth reading on your own version. The help text of the install command describes the `--force` option as "Reinstall over an existing plugin (from the same source, your untracked files are kept)" [help: HLP5], while the plugins page lists the same option as a way to accept a caution finding [docs: DOC6].

**Why a person might want it.** The scan is a static check [docs: DOC5]; a reader who has read the start-up code and the scripts can say what the plugin does from their own reading before any decision is taken.

**The alternative.** Accept the scan's verdict and decide on it alone. Install switched off and read the installed files [docs: DOC10]. Or skip the plugin.

**How to try it (unrun, plain Git; nothing in the folder is run).**

```
git clone <repository-url> <scratch-folder>
git -C <scratch-folder> checkout <40-character-commit>
```

Read the files in the scratch folder as text. Do not run anything in it. When you are done, remove the folder.

**Evidence.** No evidence it helps. Reading code finds only what the reader knows to look for.

## Step 6. Compare fairly, and keep the trial small

**What the setup does.** For a trial that compares the plugin with no plugin, it uses the same model on both arms, the same written task, and one explicit line in the task that no questions can be answered, and it runs one-shot sessions from a file [convention]. It keeps the trial to one tiny task and two arms; when asked for a shorter test, it cuts an arm instead of adding arms [convention].

The help text of the chat command describes the options used: a query file that reads the single query from a file "instead of the command line", the quiet option for "programmatic use", and a model option [help: HLP11]. The one-shot behaviour is described as: "answer the query and exit" [help: HLP11].

**Why a person might want it.** With the model, the task and the no-questions line fixed, a difference between the two arms has fewer other places to come from. This is a reason a person might try it, not a result.

**The alternative.** Use the plugin interactively for a while and judge it by use. Or do not compare, and read the plugin's own description. A larger trial with more tasks answers more, and costs more.

**How to try it (unrun).** Run once per arm, with each arm's own profile name.

```
hermes -p <arm-profile-name> chat --query-file <task-file> -Q -m <model-name>
```

[help: HLP11] gives the options. Which profile each arm should run in is left to the reader; [PITFALLS.md](PITFALLS.md) item 5 records one setup's surprise about where such sessions are stored.

**Evidence.** No evidence it helps. A task this tiny cannot show that a plugin helps or does not; see [PITFALLS.md](PITFALLS.md) item 4. This page declares no winner and describes no trial result.

## Step 7. Measure from a session export

**What the setup does.** It exports each session to a file and reads the figures from the file: input, output and cache tokens, the count of calls to the model, the count of tool calls, and the tool calls in order. It searches the first user message to confirm that any text it expected to be injected at the start really is there. For each session it counts the calls that load a skill, because zero means the skill was never used, whatever its text says [convention]. This page did not run an export and does not state which field of an export holds which figure.

The sessions page describes what an export holds: "one JSON object per line with full session metadata and every stored message" [docs: DOC43]. It also says: "Treat a backup as holding everything the session ever contained." [docs: DOC44] The help text of the export command lists the formats and the selection options [help: HLP10].

**Why a person might want it.** A count read from a file can be checked again; a count remembered from the screen cannot.

**The alternative.** Read the session in a readable format [help: HLP10], or read the final answer only.

**How to try it (unrun).**

```
hermes -p <arm-profile-name> sessions export <export-file> --session-id <session-id>
```

The options come from [help: HLP10]. An export may contain everything the session held, so keep it private; [PRIVACY.md](PRIVACY.md) says more.

**Evidence.** No evidence it helps. Whether any count read this way would change a decision was not measured.

## Step 8. Clean up, then check again

**What the setup does.** At the end it deletes the throwaway profile, removes the scratch folders, records the checksums and plugin listings again and compares them with those of step 1, and confirms that the gateway's process identifier did not change [convention].

What the sources say. The profiles page says that deleting a profile "stops the gateway, removes the systemd/launchd service, removes the command alias, and deletes all agent data", and that you are asked to type the profile's name to confirm [docs: DOC35]. The default profile cannot be deleted [docs: DOC36]. The help text of the delete command has an option that skips the confirmation [help: HLP3]; this page does not show it.

**Why a person might want it.** A clone holds copies of keys [docs: DOC33], so a person who does not want that copy to stay on disk may want to delete it. A final comparison shows whether the files from step 1 changed.

**The alternative.** Keep the clone for later and accept the cost; or export or copy it somewhere else first; or delete nothing and leave the cleanup for another day [convention].

**How to try it (unrun).** First, confirm that the name you are about to type is the clone's name from step 2, not the source profile's name and not a name from memory. Compare it with the name you wrote down.

DESTRUCTIVE: the next command deletes a profile and all of its data. The operator runs it, never an agent reading this page.

```
hermes profile delete <clone-name>
```

After the command, record the checksums and plugin listings again with the commands of step 1, and confirm the gateway's process identifier with an ordinary system tool [convention]. This page did not run the command, and it is not shown with the confirmation-skipping option.

**Evidence.** No evidence it helps. The setup did all of this; a clean final comparison does not prove that nothing else changed.

## A plugin that needs its own server (OUT OF SCOPE for this page)

This paragraph is OUT OF SCOPE; it gives no steps. In one setup, a plugin that needs its own server or a large download was installed by Hermes without the server being started, and the setup started the server itself, from a pinned commit in a scratch folder, bound to the local machine only, with the vendor's telemetry switched off, after reading the package's install scripts, download addresses and outbound hosts, after checking disk and memory, and with its process identifier written first in a cleanup record. It proved that the plugin's tools really ran from the session export and not from the model's own list. Where it left the server running, it did so only with a written record of the process identifier, the sizes and the commands to undo it, because a scratch folder may be pruned after a day idle. This is a single observation from one setup, not reproduced [observed]. The whole documentation set was not searched for a statement about who starts such a server, and this page makes no claim about it.

## How far the steps stretch

By extension, the same steps might apply to a change to a toolset, a skill or a workflow instead of a plugin, and no further. The page makes no claim about any of them [convention].
