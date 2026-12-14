# Arming: what it allows, what it costs, when not to

**Abstract.** The linked repository ships in a dry run: it detects, tests and reports, but it never restarts anything. Arming is one setting that lets its main script restart the Hermes gateway on its own. A gateway restart interrupts chat turns that are running, can reach every profile at once, and cannot clear a limit that the provider's server holds, so arm only after a dry-run week in which you read every message and judged it right.

As of 2026-12-14, checked against Hermes v0.22.6 and the repository at commit 8d47ca7. Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

Arming is a rung of the ladder in [ADOPTION.md](ADOPTION.md) section 8, the last one. This page does not repeat the repository's arming or removal commands. It links them.

## 1. What the dry run is

- The setting is named `DRY_RUN`. Any value other than exactly `0` means dry run, so a typo keeps the safe state [observed] (provider_watchdog.py, lines 211-212).
- The unit file that the repository's INSTALL.md tells an agent to write sets it to `1` [observed] (INSTALL.md, lines 105-109).
- In a dry run the main script still counts requests, matches failure lines, sends its test request when failures pile up, and sends Telegram messages. No restart command ever runs. Where it would restart, the message begins with a dry-run marker and says what it would have done [observed] (provider_watchdog.py, lines 577-610).
- A dry run records no restart rounds, so the thirty-minute cooldown and the hourly cap never fire during it [observed] (provider_watchdog.py, lines 577-583 and 590-604). You cannot rehearse those two safeguards in the dry-run week. They are tested only by the repository's test suite.
- The second script, which watches kanban workers, has a `DRY_RUN` setting too, but nothing in the file reads it. That script has no restart path at all [observed] (child_worker_watchdog.py, lines 58-59 and 254-350). Arming concerns the main script only.

## 2. What arming allows

When armed, the main script may run a user-level restart of one gateway unit, by name, through the system manager [observed] (provider_watchdog.py, lines 200-208 and 611-622). The repository names one unit for every profile, because it assumes a single multiplexed gateway [observed] (provider_watchdog.py, lines 200-208), a mode in which one gateway process serves every agent in the install [docs: DOC18]. So one restart reaches every profile at once.

It acts in two situations [observed] (provider_watchdog.py, lines 650-669 and 733-740):

1. The test request works while the agents keep failing. The script concludes that the running processes are stuck and restarts the unit.
2. After a provider-side silence, two test requests in a row work. The script restarts the unit once for all profiles and lifts its silence.

It does not restart when the test request worked only on a model other than the profile's configured default. It sends a message asking for a model change instead [observed] (provider_watchdog.py, lines 639-667 and 720-732).

Its own safeguards in live mode [observed] (provider_watchdog.py, lines 40-47 and 577-604; README.md, lines 137-148):

- One restart round per profile per thirty minutes.
- More than two rounds in an hour: it stops acting and sends a "manual attention needed" message.
- One silence cycle per hour.
- A message before and a message after each restart.

An optional switch, off by default, makes the script ask Hermes to pause its cron jobs during silence. The repository's README says that pause is per job and not global, and advises against turning the switch on unless the jobs are named [observed] (README.md, lines 146-148; provider_watchdog.py, lines 692-697).

## 3. What a gateway restart costs

Everything in this section is what the documentation or the help text says. None of it was run on a live install for this page.

- **Chat turns that are running are interrupted, by default at once.** Hermes documents a setting for how many seconds a stopping or restarting gateway lets in-flight chat turns keep running before it interrupts them [docs: DOC8], and its documented default is to interrupt at once [docs: DOC9]. The cases listed for that setting include SIGTERM [docs: DOC8], the termination signal that a system manager normally sends on a restart [convention], so a restart by the system manager very likely falls under it. This page did not test that.
- **The sessions are flagged and can resume.** Hermes flags the sessions that were affected [docs: DOC10] and schedules an automatic resume for each one at the next start [docs: DOC28]. A person still sees a gap in the conversation.
- **Delegated child sessions are lost.** Hermes documents that a child session of a task is retired, never resumed, if the gateway goes down while it runs [docs: DOC12].
- **Kanban workers are documented to survive.** Hermes documents that a worker started by the dispatcher is launched in its own transient scope and survives its unit's exit or restart [docs: DOC11]. That holds when the scope can be created. This page did not check your install.
- **The documentation prefers another way to restart.** Hermes documents that `hermes gateway restart` asks the gateway to drain first, whereas a raw restart by the system manager stops the current process on the system manager's schedule [docs: DOC7]. The repository restarts through the system manager directly [observed] (provider_watchdog.py, line 621). The help text of `hermes gateway restart` says that, without its yes flag, the command names the live work and asks, and that with the flag the live turns, cron jobs and background delegations are interrupted [help: HLP6]. The repository's call cannot ask anyone.
- **A restart does not clear a limit held by the provider's server.** In the one observed incident the wall outlasted a reboot ([INCIDENT.md](INCIDENT.md), observed in one setup).

If you arm, the documented setting that lets running turns finish before a restart is the one in [docs: DOC8]. This page does not recommend a value.

## 4. The dry-run week

The repository calls a dry-run week the rollback test [observed] (README.md, lines 276-277). Use it as follows.

1. Run the repository's self-test message once, so you know the Telegram path works before you rely on it [observed] (INSTALL.md, lines 166-175).
2. For a week, read every message the watchdog sends. For each one, write down three things: was it true, would a restart have helped, and what did you do.
3. Compare each message with Hermes's own record. `hermes logs errors --since 1d` shows the error log for the last day [help: HLP7]. A message with no matching failures is a false alarm.
4. Count the messages per day. A watchdog that sends many is a cost you pay every day.
5. Look for these in particular:
   - A "would restart" message while the agents were fine. The README itself names a risk of a false trigger when two profiles each show one failure [observed] (README.md, line 109). Whether the code still has that risk is not something this page tested.
   - A "model rotation needed" message. It means a restart would not have helped.
   - A silence message. It means the test request failed, which points at the provider, not at your processes.
   - A "manual attention" message. In a dry run it cannot appear for lack of recorded rounds (section 1), so its absence proves nothing.
6. Read the repository's removal steps in INSTALL.md, lines 195-206, and know where they are before you arm.

## 5. Arming and turning it off

The repository's arming step and its removal runbook are in its INSTALL.md, in the sections "Arming live mode (OPERATOR ONLY)" and "Rollback runbook": <https://github.com/pdjorgeluis/hermes-provider-watchdog/blob/8d47ca7/INSTALL.md>. They are not copied here.

In words: arming changes one line in the watchdog's own unit file from the dry-run value to `0` and asks the unit manager to reload [observed] (INSTALL.md, lines 187-193). Turning it off means putting that line back and reloading, or removing the timer with the removal runbook. Each run of the script is a fresh process started by the timer, and the unit is a one-shot unit [observed] (INSTALL.md, lines 105-106), so a changed setting applies from the next run. That last point is an inference from the unit's type, not something this page tested.

A restart that has already happened cannot be undone.

## 6. Do not arm if

- You have not run a dry-run week and read every message in it.
- Your failures are limits that the provider's server holds, keyed to a key or to a model. A restart then returns you to the same wall ([INCIDENT.md](INCIDENT.md), observed in one setup).
- You cannot afford to interrupt running chat turns. The documented default is to interrupt at once [docs: DOC9].
- Your gateway serves profiles that other people depend on, and nobody has agreed to restarts.
- Nobody reads the Telegram chat. A "manual attention" message that no one reads is a watchdog that has given up silently.
- Your gateway is not the single unit the repository names, and you have not edited its code to match.
- You have no way to be told when the restart count reaches the hourly cap.
- You turned on the optional cron-pause switch without naming the jobs it would pause.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.
