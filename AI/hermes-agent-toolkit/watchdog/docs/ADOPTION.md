# Adoption fit: should you run this watchdog?

**Abstract.** This page helps you, or your own agent, judge whether to run the public provider watchdog described in the [README](../README.md) (snapshot commit 8d47ca7) before anything is installed. It says what the repository assumes and costs, who should not adopt it, what to do instead, and how to climb in small steps with an undo for each. It ends with a read-only yes/no table whose answers come from commands that only read, and it claims no measured benefit, because the repository has none.

As of 2026-12-14, checked against Hermes v0.22.6. Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

Nothing on this page asks you to install, create or change anything. If you read it and decide against adopting, that is a good outcome, not a failure.

## How to use this page (steps for an agent)

1. Read sections 1 to 6.
2. Run the rows of the table at the end of the page, only the ones you need. Each row uses a command that reads. If you are not sure a command only reads, do not run it; ask the operator.
3. Write down the answer to each row with its evidence. An unknown answer counts as "toward no", and you say so.
4. Apply the rule and the override rule that follow the table.
5. Report to the operator: the outcome first, then one line per row, then what is unknown.
6. Do not install anything, create any profile, change any configuration, or edit any file on the strength of this page. The operator decides what happens next.

## 1. The repository in one minute

A timer runs the main script every two minutes [observed] (INSTALL.md, lines 123-136). Each run does five things in order [observed] (provider_watchdog.py, lines 1-10 and 752-785):

1. It counts model requests in the agent logs of the watched profiles over the last ten minutes, to give a requests-per-minute figure.
2. It looks in each watched profile's logs for failure lines. Three phrases can trigger a decision; seven more are only recorded as evidence [observed] (provider_watchdog.py, lines 64-80). The repository's README, in its section 1.2, lists a different and older set of seven phrases as triggers, which the code at the same commit does not follow [observed] (README.md, lines 92-110).
3. If a trigger holds, it sends one test request with a one-token limit to the provider, using a fresh `curl` process [observed] (provider_watchdog.py, lines 274-326).
4. If the test request works while the agents fail, it concludes that the running Hermes processes are stuck while the provider is fine, and, when armed, it restarts the gateway unit. In a dry run it only sends a message saying that it would. If the only model that answered is not the profile's configured default, it skips the restart and sends a message asking for a model change instead [observed] (provider_watchdog.py, lines 577-669).
5. If the test request fails, it concludes the provider is the problem. It enters its own silence mode: it stops testing for five minutes, then tests every five minutes, and sends a message. Two successful tests in a row end the silence and trigger one restart round (a message only, in a dry run) [observed] (provider_watchdog.py, lines 672-747). The silence is the watchdog's own; it does not pause any Hermes work unless an optional switch, off by default, is set [observed] (provider_watchdog.py, lines 692-697).

Every message goes to one Telegram chat through the Telegram Bot API, directly and not through Hermes [observed] (provider_watchdog.py, lines 512-572).

A second script watches the Hermes task board for workers that never really started working. It only sends messages [observed] (child_worker_watchdog.py, lines 254-350).

## 2. What this page does not prove

- It does not prove the watchdog works on your Hermes. This page read the code and ran the repository's own tests in a scratch copy: 66 tests pass at commit 8d47ca7. It did not install the watchdog or run it against a real install.
- It does not prove any benefit. The repository reports none measured, and neither does this page.
- A quote from the Hermes documentation proves what the documentation says on 2026-12-14. It does not prove that the quoted behaviour holds on your version.
- Every figure in [INCIDENT.md](INCIDENT.md) was observed in one setup on one day. It is not a vendor fact and not a general rule.

## 3. What the repository assumes

- **A provider you can test with a key.** The test request is an OpenAI-style chat request with a bearer key read from an env file; the default address is on NVIDIA's API host, and a variable can change it [observed] (provider_watchdog.py, lines 53-56 and 274-300). A provider you reach by a subscription login, with no key to put in an env file, cannot be tested this way (inference from the code, not tried).
- **Hermes logs in a known layout.** The script reads `agent.log` and `errors.log` for the default profile under the Hermes home folder, and under a profile's own folder for the others [observed] (provider_watchdog.py, lines 193-197). Hermes documents that layout [docs: DOC13, DOC16]. The script reads those two files only, not the rotated copies that Hermes documents [docs: DOC14] [observed] (provider_watchdog.py, lines 394-414).
- **Local-time log stamps.** The script reads each stamp as local time [observed] (provider_watchdog.py, lines 386-391), and Hermes documents that its log lines are stamped in the machine's local time [docs: DOC15].
- **One gateway unit for every profile.** The script restarts one fixed unit name for every profile [observed] (provider_watchdog.py, lines 200-208), which fits a multiplexed gateway [docs: DOC18]. If your gateway runs another way, the repository tells you to edit a function in its code [observed] (README.md, lines 183-186).
- **A systemd user session.** The repository's units are user units [observed] (INSTALL.md, lines 97-136). Hermes documents lingering for a user service that must outlive a login [docs: DOC17].
- **A Telegram bot and two secrets** in one env file: the provider key and the bot token [observed] (README.md, lines 187-189).
- **Plain-text failure phrases.** Detection matches the exact wording of Hermes log lines. If a later Hermes changes that wording, detection would stop matching, and the tests would not notice, because they use invented log files [observed] (provider_watchdog.py, lines 64-80; tests/fixtures). This is an inference about the future, not an observed failure.

## 4. What it costs

- **A timer every two minutes**, each run reading the logs of every watched profile [observed] (INSTALL.md, lines 123-136). The README states about 1.6 seconds of CPU for a healthy run [observed] (README.md, line 31). This page did not measure it.
- **One tiny request to the provider, only when failures have piled up** [observed] (README.md, lines 112-113; provider_watchdog.py, lines 779-785). On a metered provider that is a small cost; on a rate-limited one it is one more request into a wall. Silence mode exists to limit that.
- **A Telegram bot to keep.** A bot token, a chat id that the operator supplies, and a bot that is allowed to message that chat [observed] (README.md, line 189). Messages are limited by dedup windows so a long failure does not flood the chat [observed] (provider_watchdog.py, lines 46-47 and 512-540).
- **An env file with two secrets.** By default it is the Hermes env file; a variable can point elsewhere [observed] (provider_watchdog.py, lines 188-190). Section 9 suggests a separate file.
- **Upkeep as Hermes changes.** The watchdog depends on log wording, log paths, a unit name and the database layout of the task board. When Hermes changes any of them, you update the watchdog's configuration or code.
- **Your attention.** Every message needs a person who knows what "would restart" means. [ARMING.md](ARMING.md) says what to watch.

## 5. Should you adopt this? Maybe not.

Lean toward not adopting if any of these is true:

- Your provider has no per-key or per-model rate limits that you have ever hit. There is then nothing for the detector to find.
- You reach your provider by a subscription login and cannot test it with a key (see section 3).
- You run one profile and one gateway. The repository's multi-profile trigger then has little to add over reading the logs yourself.
- You do not use Telegram and do not want a bot to keep.
- You would rather rely on Hermes's own fallback. A configured fallback chain is tried when the main model fails with a rate limit or similar error [docs: DOC1, DOC2], and the chain can be read with `hermes fallback list` [help: HLP4].
- You will not read the messages. An unread alert is cost without benefit.
- Your gateway is not one user unit named as the repository expects, and you do not want to edit code.

## 6. Alternatives

Each is cheaper to start with, and none needs a second program on your machine.

- **Do nothing.** You learn of a failure when the agents stop answering. In the one observed incident, the operator's own count was about 60 wasted retries an hour for about six hours ([INCIDENT.md](INCIDENT.md)).
- **Configure Hermes's stock fallback.** Hermes can switch to a backup provider and model mid-session when the main model fails [docs: DOC1]. The switch lasts for a turn and the primary is tried again on the next turn [docs: DOC4]. The command is `hermes fallback --help` for the list of actions [help: HLP3]. In the one incident the maintainer concluded that a second model is the cheapest mitigation, not a second key (observed in one setup); the documentation describes same-provider key pools separately [docs: DOC5].
- **Rotate models by hand.** `hermes config --help` lists a `set` action for configuration values [help: HLP10]. In the one incident the operator moved each profile to a model that still answered, and that was the fix of record (observed in one setup).
- **Pause new work during a wall.** `hermes pause --help` describes a global pause of cron dispatch, kanban dispatch and new gateway turns, and says in-flight work is never killed [help: HLP9]. It addresses a retry loop that keeps spawning workers, not a wall.
- **A script on a schedule that reads the logs and messages you.** Hermes documents cron jobs that run a script with no model call and deliver its output [docs: DOC22]. A plain system timer does the same without Hermes [convention]. Either one detects and reports; neither restarts anything.

## 7. The minimal first step

Nothing here touches your Hermes install.

1. Read the repository's README and INSTALL.md at commit 8d47ca7: <https://github.com/pdjorgeluis/hermes-provider-watchdog/tree/8d47ca7>.
2. Copy or clone it into a scratch folder, and run its tests with an empty home folder, so no test can reach your real files:

```
HOME=<an empty folder> python3 -B tests/run_tests.py
```

   This page saw `Ran 66 tests` followed by `OK` [observed] (command; row OBS3 in [GROUNDS.md](GROUNDS.md)). If your run prints anything else, do not go on.
3. Read what the detector would say about your own logs, without installing a timer. The last row of the table at the end of this page gives the command, and the repository documents it [observed] (README.md, lines 163-170). Point its state folder at a scratch folder, because its default state folder is inside the Hermes home folder [observed] (provider_watchdog.py, lines 183-185).

Stop here if the output shows nothing worth catching.

## 8. The ladder

Each rung changes something small. Climb one rung, live with it, and only then consider the next.

| Rung | What changes | Undo | What could break |
|------|--------------|------|------------------|
| 0. Read | Nothing | Nothing to undo | Nothing |
| 1. Run the tests in a scratch copy | Files in the scratch folder | Delete the scratch folder | Nothing outside it |
| 2. Run the read-only detector once | A state file and a log in the scratch folder you named; the Hermes logs are read | Delete the scratch folder | A wrong state folder would put files in the Hermes home folder |
| 3. Install the timer in dry run, following the repository's INSTALL.md | Two user unit files, a timer that fires every two minutes, a state folder, and test messages to your Telegram chat | The repository's removal runbook in INSTALL.md, lines 195-206 | Message noise; one extra request when failures pile up. No restart can run while the dry-run default holds [observed] (provider_watchdog.py, lines 211-212 and 605-610) |
| 4. A dry-run week | Nothing new; you read the messages and compare them with what really happened | Remove the timer as in rung 3 | Wasted attention if the messages are noise |
| 5. Arm | One line in the unit file lets the script restart the gateway | Put the line back and reload the unit manager | A restart interrupts running work; see [ARMING.md](ARMING.md) |

Rung 5 is described only in [ARMING.md](ARMING.md), after the dry-run week. This page does not repeat the repository's arming commands.

## 9. How to adopt without touching existing profiles

The watchdog is built to sit beside Hermes, not inside it [observed] (README.md, lines 29-33). To keep it that way:

- It reads each profile's `config.yaml` to learn the configured model, and writes nothing to it [observed] (provider_watchdog.py, lines 101-132; every file it writes goes to the state folder, apart from the short-lived temporary curl files described in [PRIVACY.md](PRIVACY.md)). You do not need to change any profile.
- It reads the Hermes env file by default. Point it at a separate env file that holds only the two values it needs, using the variable the code documents [observed] (provider_watchdog.py, lines 188-190). Then the Hermes env file is never opened by the watchdog. This is a suggestion from this page [convention], not a repository instruction.
- Use a Telegram bot created for the watchdog, so the alerts do not share the bot your gateway uses [convention].
- Name only the profiles you want watched, in the unit's environment line. Adding or removing a profile later is an edit to that line and a reload of the unit manager, with no Hermes restart [observed] (README.md, lines 219-236).
- Run the watchdog under its own user unit, so that removing it leaves Hermes as it was [observed] (INSTALL.md, lines 195-206).

## 10. Honest limits

- **No measured benefit.** The repository has none, and this page has none.
- **One setup.** The incident account comes from one setup on one day. Your provider, models and limits may differ.
- **A snapshot.** This page describes commit 8d47ca7 only. Later changes to the repository are not covered, and the repository's history was not rewritten, so older files remain visible in it.
- **It cannot clear a limit the provider holds.** A restart of your gateway does not change what the provider's server decides. The incident shows this ([INCIDENT.md](INCIDENT.md)).
- **A restart interrupts running work.** What Hermes documents about it is in [ARMING.md](ARMING.md).
- **Documentation can run ahead of or behind your Hermes.** The documentation read on 2026-12-14 describes `hermes fallback check` [docs: DOC27], but the help text of Hermes v0.22.6 lists only list, add, remove and clear [help: HLP3]. Check your own version before trusting a page, this one included.
- **The repository's documents disagree in small ways.** One example is the suite size in INSTALL.md, line 49 against line 210 [observed]. Trust the code and the tests over the prose.

## Decision table

These rows use commands that only read. Run only the ones you need. None of them changes Hermes, the system manager or any file you care about. Hermes commands here are grounded by their help text and were not run by this page.

| Row | Question | Read-only command | How to read the answer |
|-----|----------|-------------------|------------------------|
| 1 | Which Hermes version is installed? | `hermes --version` [help: HLP1] | Note it. This page read v0.22.6. A version far from that one means more to verify before you trust any statement here. |
| 2 | How many profiles are there, and what is each one's gateway status? | `hermes gateway list` [help: HLP5] | One profile: toward no. Several profiles on one shared gateway: toward yes. |
| 3 | Which model does each profile use? | `hermes -p <profile> config get model.default` [help: HLP2, HLP8] [docs: DOC23] | The same model in every profile is the single point of failure seen in the incident. That points first to a second model, then to the watchdog. |
| 4 | Is a fallback chain configured? | `hermes fallback list` [help: HLP4] | An empty chain: set one first, which costs less than adopting. A chain present: stock behaviour already covers many failures [docs: DOC1]. |
| 5 | Do rate-limit failures reach the error log? | `hermes logs errors --since 7d -n 200` [help: HLP7] | Look for the phrases listed in the repository's README, lines 97-103. None in a week: toward no. |
| 6 | Is the gateway an active user service with the name the repository expects? | `systemctl --user is-active hermes-gateway.service` [convention] | It prints `active` if so. Any other output: the code's unit name would need an edit; toward no. |
| 7 | Is a watchdog timer already present? | `systemctl --user is-active hermes-watchdog.timer` [convention] | `active`: do not install a second one; read the first one's log instead. Otherwise: nothing to note. |
| 8 | What has the gateway journal said lately? | `journalctl --user -u hermes-gateway.service --no-pager -n 20` [convention] | Read for repeated failures around the times the agents misbehaved. |
| 9 | What would the detector say about your logs today? | `WATCHDOG_STATE_DIR=<scratch folder> WATCHDOG_COMMAND=detect <clone>/provider_watchdog.sh` [observed] (README.md, lines 163-170) | It reads the logs of the profiles you name in `WATCHDOG_PROFILES` and writes only into the scratch folder. It prints one line giving a trigger flag, a reason and per-profile counts. A reason of none: toward no. |

**The rule.** Count the rows that point toward no. If row 5 shows no rate-limit failures in a week, or row 2 shows one profile, or row 6 shows a different answer, do not adopt; stay with the alternatives in section 6. If row 4 shows no fallback chain, set one before anything else. If none of those holds, take the minimal first step in section 7, and no more, until the operator says otherwise.

**The override.** The operator's decision outranks every row, in either direction. An agent that runs this table reports its answers and waits; it never installs anything because of a row.
