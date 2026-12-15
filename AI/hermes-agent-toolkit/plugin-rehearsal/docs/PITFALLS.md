# Single observations from one setup

**Abstract.** This page lists eight things that one setup saw while trying a Hermes plugin on a throwaway clone of a profile. Each is a single observation, labelled as such, not reproduced, and not a rule. Each item says what a reader could check alone, with commands that are shown and not run. Where the installed help text or an official page says something nearby, it is quoted. No item shows that rehearsing a plugin helps.

This page is a proposal, not a definitive way to try a plugin. No measurement shows that rehearsing a plugin on a clone makes adopting it safer.

As of 2026-12-14, checked against Hermes v0.22.6.
Tested on Hermes v0.22.6 only, accessed 2026-12-14; other versions are untested.

Every item below is labelled `[observed]`: one setup, not reproduced, and not checkable from outside because no log or transcript of that setup is published. The sentences about what an official page or a help text says carry their own tags. The commands are shown unrun, and an agent reading this page runs none of them; the operator decides. Words used here are those of [ADOPTION.md](ADOPTION.md).

## 1. A toolset option can only narrow what the configuration allows

**Observed [observed], one setup, not reproduced.** In one setup, asking a session for a toolset with the toolset option did not add tools that the profile's configuration did not already allow; the option only narrowed the set.

**What the help text says.** The chat command's help text describes the option as "Comma-separated toolsets to enable" [help: HLP11]. That text does not say whether the option widens or narrows.

**What a reader could check alone.** Run two one-shot sessions in a throwaway profile, one with the option naming a toolset that the profile's configuration does not enable and one without it, then read the tool calls of each session in an export. Unrun:

```
hermes -p <throwaway-profile-name> chat --query-file <task-file> -Q -t <toolset-name>
hermes -p <throwaway-profile-name> sessions export <export-file> --session-id <session-id>
```

The options are those of [help: HLP11] and [help: HLP10]. This page ran neither.

## 2. The option that ignores the user configuration also needed a model option

**Observed [observed], one setup, not reproduced.** In one setup, a session started with the option that ignores the user's configuration file also needed the model option to be given.

**What the help text says.** The help text of the chat command describes the first option as "Ignore ~/.hermes/config.yaml and fall back to built-in defaults (credentials in .env are still loaded)" [help: HLP11]. The installed text does not say that a model must also be named. This item is therefore not in the help text, and a reader should not read it as documented.

**What a reader could check alone.** Run one tiny one-shot session in a throwaway profile with the option and without the model option, and read the message that comes back. Unrun:

```
hermes -p <throwaway-profile-name> chat --ignore-user-config --query-file <task-file> -Q
```

The options are those of [help: HLP11].

## 3. One-shot sessions cannot answer questions

**Observed [observed], one setup, not reproduced.** In one setup, a skill written for brainstorming, which opens by asking the user questions, stalled in a one-shot session, because nobody could answer.

**What the help text says.** The one-shot option is described as "answer the query and exit" [help: HLP11], and the quiet option as a "Quiet mode for programmatic use" [help: HLP11]. Neither line says what happens to a skill that asks a question.

**What a reader could check alone.** Read the exported session for a question that was asked and never answered. A trial can also state in its task text, on one explicit line, that no questions can be answered, which is what the setup did in [METHOD.md](METHOD.md) step 6 [convention].

## 4. A task this tiny does not exercise subagents, plans or worktrees

**Observed [observed], one setup, not reproduced.** In one setup, the tiny task of a two-arm trial never called for subagents, written plans or separate working copies, so a comparison could not say anything about plugin features that depend on them. The setup therefore declared no winner.

**What the help text says.** The chat command's help text lists an option for an isolated working copy: "Run in an isolated git worktree (for parallel agents on the same repo)" [help: HLP11]. Whether a given task uses it is a matter of the task.

**What a reader could check alone.** Count the tool calls of each session in an export, in order, and note whether any of them starts a subagent, writes a plan or creates a working copy. If none does, the trial did not exercise those features, and a reader may decide that the trial can declare no winner [convention].

## 5. Test sessions landed in the source profile's history

**Observed [observed], one setup, not reproduced.** In one setup, the sessions of a trial that was meant to run in a clone appeared in the history of the source profile. This page does not know why, and does not claim that it happens on any other install.

**What the sources say.** The profiles page says that a clone's "Sessions, state.db, cron jobs and everything else start empty." [docs: DOC31] That describes the clone at creation, not where later sessions are stored.

**What a reader could check alone.** List the sessions in each profile after a trial, without changing anything. The help text of the export command has an option that lists matching sessions and nothing else: "List matching sessions without changing anything" [help: HLP10]. Unrun, with placeholders:

```
hermes -p <source-name> sessions export --dry-run --newer-than 1d
hermes -p <clone-name> sessions export --dry-run --newer-than 1d
```

The options are those of [help: HLP10]; the `-p` flag is described in [docs: DOC40].

## 6. Deleting a profile printed a message about the gateway, and a shared gateway stayed up

**Observed [observed], one setup, not reproduced.** In one setup, deleting the clone printed a message about stopping the profile's gateway, while a gateway shared with other profiles stayed up.

**What the sources say.** The profiles page says that deleting a profile "stops the gateway, removes the systemd/launchd service, removes the command alias, and deletes all agent data." [docs: DOC35] The words of the message in the observed setup are not quoted here, because no transcript of it is published.

**What a reader could check alone.** Note the gateway's process identifier before the deletion and again after it, with an ordinary system tool such as `ps` [convention]. The listing of profiles and their gateway status is `hermes gateway list` [help: HLP9], shown unrun. A reader should verify whether a gateway is still up whatever the message says, because the observation is that the message and the state differed.

## 7. After deleting a folder that a shell stood in, calls failed until given a working directory

**Observed [observed], one setup, not reproduced.** In one setup, a shell session's current folder was inside a folder that a cleanup step deleted. Every later terminal call from that shell failed with a change-directory error until a working directory was passed explicitly.

**What a reader could check alone.** Before any deletion, print the current folder with `pwd` [convention] and make sure that it is not inside a scratch folder or inside the clone's home. This page ran nothing to test it.

## 8. A plugin installed in a clone, and what a shared gateway's log showed

**Observed [observed], one setup, not reproduced.** In one setup, a plugin was installed in a clone only. A gateway shared with other profiles still logged a scan of the clone's plugin folder.

**What the sources say.** One passage of the plugins page speaks of "the plugin's own agent (the agent whose plugin manager loaded it)" [docs: DOC18]. That sentence is from a part of the page about injecting messages; it does not promise that a shared gateway never reads another profile's plugin folder. The page also says that the enabled set used to prepare dependencies is "the union over the default home and every agent under profiles/" [docs: DOC16]. This page read no log, and the log lines of the observed setup are not published.

**What a reader could check alone.** Rather than trust the design, compare before and after. Take the checksums and the plugin-folder listings of step 1 in [METHOD.md](METHOD.md) before the trial and again after it, for the source profile and the default profile, and compare them [convention].
