# Should you adopt this? Maybe not

**Abstract.** This page helps you decide whether to use the plugin-rehearsal page: documents that describe one setup's habit of trying a Hermes plugin on a throwaway clone of a profile before installing it into a profile in daily use. It puts what the official pages already give you first, and says plainly that this page adds little to them. It then lists who might want a rehearsal, who should not, the alternatives, the costs, a minimal first step, the limits, and a decision table of commands that only read. No measurement shows that any of it helps, and for most plugins installing directly is a reasonable alternative.

This page is a proposal, not a definitive way to try a plugin. No measurement shows that rehearsing a plugin on a clone makes adopting it safer.

As of 2026-12-14, checked against Hermes v0.22.6.
Tested on Hermes v0.22.6 only, accessed 2026-12-14; other versions are untested.

This is a fit guide from one setup, tested on Hermes only. If you read it and decide against a rehearsal, that is a good outcome, not a failure. Nothing on this page asks you to install, create, change or delete anything.

Words used here. A **plugin** is a folder of code, with a manifest file, that adds tools or hooks to Hermes [docs: DOC20]. A **profile** is a separate Hermes home directory [docs: DOC26]. A **clone** is a new profile made from an existing one with the clone options of `hermes profile create` [help: HLP2]. The **source profile** is the one that is cloned; the **live profile** is the one in daily use. A **rehearsal** is this page's word for trying a plugin on a clone first [convention]. The **operator** is the person who owns the profiles and decides. An **agent** is an AI assistant that may be reading this page for the operator.

## How to use this page (steps for an agent)

1. Read sections 1 to 8.
2. The rows of the decision table at the end are commands that this page did not run. Run a row only if the operator has said you may. Otherwise list the rows for the operator and wait.
3. Write down the answer to each row that was run. An unknown answer counts as "toward installing directly", and you say so.
4. Apply the rule and the override that follow the table.
5. Report to the operator: the outcome first, then one line per row, then what is unknown.
6. Do not install, create, enable, delete or change anything on the strength of this page. The operator decides what happens next. The one command on these pages that deletes a profile is in [METHOD.md](METHOD.md), and the operator runs it, never an agent reading this page.

## 1. What the official guidance already gives you

Read these first. Each statement below rests on the page named in its tag, read on the access date 2026-12-14; the full quotes are in [GROUNDS.md](GROUNDS.md).

- **Plugins are off until enabled.** The plugins page says: "General plugins and user-installed backends are disabled by default — discovery finds them (so they show up in hermes plugins and /plugins), but nothing with hooks or tools loads until you add the plugin's name to plugins.enabled in ~/.hermes/config.yaml." [docs: DOC1] It gives the reason in one sentence: "This stops third-party code from running without your explicit consent." [docs: DOC2]
- **A pinned install.** "For a reproducible install, pin a full immutable commit (tags, branches, and abbreviated SHAs are not accepted):" [docs: DOC3] The help text of the install command names the same option: `--ref COMMIT_SHA`, "Install exactly one immutable 40-character Git commit SHA" [help: HLP5].
- **A scan before activation.** "Every hermes plugins install and hermes plugins update runs a static security scan over the plugin tree before it is activated" [docs: DOC5]. A finding of the kind named caution asks you to confirm ("Findings are shown; you confirm Install anyway? [y/N] (or pass --force)") [docs: DOC6], and a finding of the kind named dangerous is blocked ("Blocked. --force does not override") [docs: DOC7].
- **What the scan and the catalog are not.** On the plugin catalog: "A catalog entry means the pinned commit was looked at by a human, capability declarations were checked, and the repo met the submission bar. It is not a security audit, and it says nothing about other commits in the same repository." [docs: DOC21] And on the plugins page: "Capabilities are a consent and audit layer, not isolation. Plugins run as regular in-process Python: a malicious plugin can ignore every gate here." [docs: DOC9]
- **A custom source is unreviewed.** For a Git URL, the catalog page says: "No review — you get whatever is at the branch tip, not a reviewed pin." [docs: DOC24]
- **Installing without enabling, and removing.** The plugins page lists an install form that leaves the plugin switched off ("install but leave disabled (no prompt)") [docs: DOC10] and a remove form ("uninstall; also drops it from plugins.enabled/disabled/entries") [docs: DOC11].
- **A profile is a separate home.** "An agent is a separate Hermes home directory." [docs: DOC26] The page also says that a clone copies the plugins folder: "Installed plugins travel too: plugins/ (catalog, Git and hand-installed plugins, plus their install records) is copied" [docs: DOC29].
- **The help text.** `hermes plugins install --help` prints every install option, including `--ref`, `--enable`, `--no-enable`, `--yes-deps`, `--force` and `--allow-removed` [help: HLP5]. `hermes profile create --help` prints what each clone option copies [help: HLP2]. The exact text is quoted in [GROUNDS.md](GROUNDS.md).

**This page adds little to that.** It adds one thing only: an ordered list of eight optional steps that one setup follows when it tries a plugin on a clone first, written in [METHOD.md](METHOD.md), and a list of single observations in [PITFALLS.md](PITFALLS.md). Neither is measured, and neither is the only way to reach the same ends.

## 2. What this page is

- A set of documents. It has no tool, installer or skill for readers.
- It describes trying a plugin on a clone of a profile. It does not describe updating Hermes itself.
- It is not a Hermes feature, not an official procedure, and not affiliated with the Hermes project.
- Every step is one setup's choice, with an alternative named and with the words "no evidence it helps".

## 3. Who might want a rehearsal

Each reason is one that a person might hold. None is shown to hold in general, and each has an alternative.

- **A plugin that runs code or reaches the network.** The plugins page says that plugins "run as regular in-process Python" [docs: DOC9]. A person who wants to read what a plugin does before it touches a profile in daily use may prefer to do so away from that profile. Alternative: read the plugin's source first and install into the live profile, or install it switched off [docs: DOC10].
- **A profile you cannot afford to disturb.** If a profile serves people or holds work that cannot be repeated, a person may want any experiment to happen in a separate home directory [docs: DOC26]. Alternative: make a copy of the profile's files with ordinary tools and install directly [convention].
- **A plugin whose effect you want to see in a small test.** A person may want to run one small task with and without the plugin. Alternative: install it, use it for a day, and remove it [docs: DOC11].

## 4. Who should not

- **A plugin from the official catalog that you are happy to install and remove.** The catalog install is a reviewed commit [docs: DOC21], removal is one command [docs: DOC11], and a rehearsal adds cost to that.
- **A profile you can restore.** If a backup or a copy of the files exists and restoring is cheap, the reason to separate the experiment is weaker. Alternative: install directly [convention].
- **Anyone who expects a guarantee.** No measurement shows that a rehearsal prevents any harm, and sections 6 and 8 list what a clone does not separate.
- **Anyone who does not want one more thing to clean up.** See the costs below.

## 5. Alternatives

Each is cheaper to start with than a rehearsal.

- **Install directly and remove with the plugin remove command.** The docs list a remove form that also drops the plugin from the enabled and disabled lists [docs: DOC11], and the help text of that command takes one plugin name [help: HLP8].
- **Install switched off.** The install option that leaves the plugin disabled lets you read the installed files before anything loads [docs: DOC10] [help: HLP5]. This page did not run it.
- **Install pinned.** Name an exact commit with `--ref` so that what you read is what you install [docs: DOC3] [help: HLP5].
- **Read the plugin first.** A plugin's source is plain files. The plugins page says to review a plugin's source before enabling it [docs: DOC8].
- **Try on a second machine or a second user account.** This is an ordinary system choice and not a Hermes feature [convention]. It separates more than a clone does (see section 8), at the cost of setting up that account or machine.
- **Do nothing.** If you do not need the plugin, the cheapest trial is none.

## 6. Costs

- **Disk.** A clone copies the source profile's configuration, keys, persona file, skills and plugins [docs: DOC28] [docs: DOC29]. How much that is depends on your profile; the decision table asks for the free space.
- **A clone has its own history, and it holds keys.** The sessions and state of a clone start empty [docs: DOC31], but the copied environment file holds the source's provider and tool keys [docs: DOC33]. A clone is therefore one more place where keys exist, until it is deleted.
- **Time.** Each step of [METHOD.md](METHOD.md) takes time, and the small trial takes the longest. This page did not time any of it.
- **A cleanup to remember.** A clone, a scratch folder of the plugin's source and any session export all stay on disk until someone removes them. Deleting a profile removes all of its data [docs: DOC35].
- **Attention.** Checksums and listings have to be read by a person at the start and at the end.
- **Drift.** The figures here come from pages read on 2026-12-14, while Hermes v0.22.6 was installed. A page can describe a build newer or older than yours [convention]. Concretely, the profiles page names a clone option, `--no-credentials` [docs: DOC34], that the installed `hermes profile create --help` text did not list [help: HLP2].

## 7. A minimal first step

Nothing here touches your Hermes install, your profiles or your plugins.

1. Write down the checksum of two files of the live profile: its configuration file and its persona file. The profiles page names both: `config.yaml` and `SOUL.md` [docs: DOC28]. Use any checksum tool, for example `sha256sum <file>` [convention].
2. List your plugin folders: the default profile's plugin folder is `~/.hermes/plugins/` [docs: DOC20], and a named profile has its own `plugins/` folder [docs: DOC19]. A plain directory listing of each is enough [convention].
3. Stop there if nothing needs changing. The notes you made cost nothing to keep, and a later reader, including you, can compare them with the same files at any time.

## 8. Honest limits

- **No measurement.** Nothing here shows that a rehearsal helps. The eight steps come from one setup, and the account of it cannot be checked from outside.
- **A clone shares the machine.** "On the default local terminal backend, the agent still has the same filesystem access as your user account." [docs: DOC38] "A sandbox is what limits filesystem access. Agents are not sandboxes." [docs: DOC37] "The tradeoff is that host agents share normal user-level CLI state by default." [docs: DOC39]
- **A clone shares the Python environment.** "Plugin Python dependencies live in the shared environment and are not reinstalled." [docs: DOC30] Reading two more sentences together, "PM prepares Python dependencies with core and the enabled plugin set before publishing the new environment and configuration." [docs: DOC15] and "The enabled set is the union over the default home and every agent under profiles/" [docs: DOC16], this page infers, without testing it, that installing a plugin with its dependencies into a clone may change the environment that every profile of the install runs on. This is an inference and not a statement of the docs.
- **A clone copies keys, not messaging channels.** The help text says that the clone option copies "config.yaml, .env, SOUL.md, and skills from active profile (messaging bot tokens/allowlists are left behind; see --clone-channels)" [help: HLP2]. The profiles page adds that "Provider and tool API keys, the model block, memory settings, skills and SOUL.md are copied as before." [docs: DOC33] This page does not say what else a plugin can reach on the machine.
- **A broken file in one profile can reach all.** The plugins page says that "a config.yaml that is not valid YAML, is not a mapping, or has a non-list plugins.enabled/plugins.disabled or non-string memory.provider fails dependency preparation for all homes" [docs: DOC17].
- **One setup, one version.** Hermes v0.22.6 only. The steps were never run on another version and were not reproduced by anyone else.
- **Dates.** Pages were read on 2026-12-14. A page read later may say something else.

## Decision table

These rows collect facts and change nothing. This page did not run any of them; each is shown unrun, and its help text or convention is named in the tag. Run a row only if the operator allows it. This page did not observe whether any of these commands contacts the network.

| Row | Question | Command (unrun) | How to read the answer |
|-----|----------|-----------------|------------------------|
| 1 | Which Hermes version is installed? | `hermes --version` [help: HLP1] | Note it. This page read v0.22.6. A version far from that one means more to check before you trust any figure here. |
| 2 | Which plugins does the profile you would clone already hold? | `hermes plugins list` [help: HLP6] | The help text describes it as "List installed plugins" [help: HLP4]. Many plugins you cannot describe point toward looking first. An empty list, or plugins you know well, points toward installing directly [convention]. |
| 3 | Is any installed plugin already out of date? | `hermes plugins check-updates` [help: HLP7] | The help text calls it a "read-only update check" [help: HLP7]. The plugins page says it "leaves plugin files unchanged" [docs: DOC12]. It tells you the state before you add one more thing, and points neither way. |
| 4 | Which profiles exist, and is a gateway running for the live one? | `hermes gateway list` [help: HLP9] | The help text describes it as "List all profiles and their gateway status" [help: HLP9]. A running gateway means that people or services may notice a disturbance, which points toward a separate home directory; no gateway points toward installing directly [convention]. |
| 5 | What is the checksum of the two live files? | `sha256sum <file>` [convention] | Write both down. If you cannot name the two files, stop; nothing else on this page applies yet. |
| 6 | How much disk space is free? | `df -h ~` [convention] | Little space, next to a large profile folder, points toward installing directly, because a clone is a copy [docs: DOC28]. |
| 7 | How much memory is free? | `free -h` [convention] | Little memory points toward installing directly if the plugin needs a large download or its own server [convention]. |

**The rule.** The readings above are conventions of this page, not results of any measurement. Count the rows that point toward installing directly. If most do, install directly. If the plugin comes from the official catalog and you are happy to remove it again, install directly in any case. In every other case take the minimal first step in section 7 and no more until the operator says otherwise.

**The override.** The operator's decision outranks every row, in either direction. An agent that runs this table reports its answers and waits; it adopts nothing because of a row.
