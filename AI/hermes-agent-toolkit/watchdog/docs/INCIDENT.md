# One incident: a rate wall that no restart could clear

**Abstract.** In one setup, on one night, a hosted model answered every request with HTTP 429 (Too Many Requests) for about six hours, while another model on the same key answered normally. A watchdog in dry-run mode noticed within 42 seconds and said what it would do. Doing it would not have helped, because in this incident the limit was held by the provider's server and no restart on the operator's machine could clear it (the maintainer's conclusion, from this one incident). The seven lessons below are questions you can ask of your own setup. Every figure is one setup's observation, not a vendor fact and not a general rule.

As of 2026-12-14. The account is the maintainer's, with names and identifiers removed; this page has no log of its own to check it against. Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

## How to read this page

- **Observed in one setup** is written beside every figure. It means: seen once, by the operator, on one night. It does not mean the provider documents it.
- Nothing here states any provider's limits. The response carried no information about them (see the timeline).
- The account names the provider only as a free tier of an OpenAI-compatible hosted-model service. The linked repository's stated default target is NVIDIA's hosted endpoint [observed] (provider_watchdog.py, lines 53 and 55). The account does not say that the incident's service was that one.
- Times are local, as the operator recorded them. Two models appear as model A (the one that was walled) and model B (the one that kept answering).

## The setup (observed in one setup)

- One multiplexed Hermes gateway host with three profiles [docs: DOC18].
- All three profiles used the same default model, model A, from the same service and the same key.
- A watchdog at its shipped default, which is dry run: detect and notify only [observed] (INSTALL.md, lines 105-109).

## Timeline (observed in one setup)

**Early morning.** Model A began returning HTTP 429 to every request. Model B, on the same key and the same endpoint, kept answering HTTP 200 throughout. So the wall was scoped to one model, not to the key or the account. The response body was only `{"status":429,"title":"Too Many Requests"}`. The response headers carried no rate-limit information and no retry-after information, so the size of the limit and the time it would reset were unknown.

**Forty-two seconds after the first failure.** The watchdog declared a sustained failure, entered its silence mode and sent a message saying what it would do, which was to restart one profile's gateway. It did nothing else, because the dry-run default was on. This was the intended behaviour of the shipped default.

**For about six hours.** Every request of every profile failed. The task board's dispatcher kept spawning a replacement worker about every one to two minutes. Each replacement inherited model A from its profile and died about 60 seconds later with a rate-limit failure. One task alone saw roughly 50 such runs. In total, about 60 retries an hour for about six hours were spent against a wall that no restart could clear. The operator's own count, given separately, was about 65 watchdog probes plus about 50 worker spawns. This page does not reconcile the two counts.

**Two chat sessions were interrupted** mid-turn by full cascades of three retries each, every one ending in a 429. Hermes documents three retries per provider call before a fallback engages, by default [docs: DOC6]. The gateway kept the pending user message, so the conversation context was preserved. Nothing on disk was lost, because each task's artifacts had already been written to disk.

**Mid-morning.** The operator rebooted the machine. After the reboot the installation was still set to model A and still collected 429 lines in the first minutes. The 429 is decided on the server and keyed to the key and the model, so the machine's own state does not matter.

**Shortly after.** The operator changed the default model of every profile to model B, with one `hermes config set model ...` command per profile [help: HLP10]. The gateways then began clean and the first turn succeeded within minutes. This was a configuration workaround, not a recovery: model A was still returning 429 hours later.

**Five hours after the start.** A probe of model A and model B back to back gave model A 429 twice and model B 200 twice.

**What the watchdog would have done.** Its own recovery probe was written against model A, so even after the installation moved to model B the watchdog kept reporting failure. And had the watchdog been armed, its action, restarting the gateway, would not have cleared a server-side window. It would have restarted, probed model A again, seen 429 again and stayed in silence.

**Throughput note.** Model B ran at roughly 27 tokens per second, usable but slower than model A had been. One setup; do not generalise.

## The seven lessons

Each lesson says what happened, then gives a question for your own setup, then a read-only command where one exists. None of the commands changes anything. The Hermes commands are grounded by their help text and were not run by this page.

### 1. A wall can belong to one model, so a probe fixed on one model keeps failing after you move

Observed in one setup: model B answered 200 throughout while model A returned 429, and the watchdog's probe stayed on model A after the profiles moved.

The snapshot's code resolves the probe's model from each profile's configured default, so a rotation is followed [observed] (provider_watchdog.py, lines 135-161). It can also probe a second model named by the operator, and it counts the probe as a success if any probed model answers [observed] (provider_watchdog.py, lines 329-358). The account does not say which revision of the watchdog ran that night.

Ask: does my watchdog's probe test the model my agents use now? Read: `hermes -p <profile> config get model.default` [help: HLP2, HLP8].

### 2. A restart does not clear a window that the server holds

Observed in one setup: model A returned 429 to every request before and after a reboot, which also started every process afresh.

Ask: when the failures are HTTP 429 from the provider, can anything on my machine change the provider's answer? If not, a restart only interrupts work (this page's inference from the account). Read the error log for the pattern: `hermes logs errors --since 6h` [help: HLP7].

### 3. A reboot is not a recovery for a server-side window

Observed in one setup: after the reboot the first minutes still collected 429 lines.

Ask: is my failure keyed to my machine, or to my key and model? The journal of the gateway shows what happened around a reboot: `journalctl --user -u hermes-gateway.service --no-pager -n 20` [convention].

### 4. One model for every profile is a single point of failure; a second model is the cheapest mitigation

The maintainer's conclusion from this one incident: the cheapest mitigation is a second model, not a second key. Observed in one setup: model B on the same key and endpoint kept working.

Hermes documents a fallback chain that is tried when the main model fails with a rate limit or similar error [docs: DOC1, DOC2], and separately documents several keys for one provider [docs: DOC5]. The account does not say whether a fallback chain was configured that night. The documentation also says that a rate-limited primary is benched until the reset time that the response names, and that a provider which names none gets an exponential backoff from 60 seconds to 4 hours [docs: DOC3]. In this incident the responses named no reset time.

Ask: do all my profiles share one model, and is a fallback chain set? Read: `hermes fallback list` [help: HLP4], and `hermes -p <profile> config get model.default` [help: HLP2, HLP8].

### 5. A retry loop that respawns workers feeds the wall

Observed in one setup: the dispatcher respawned a worker about every one to two minutes, each dying after about 60 seconds, roughly 50 runs on one task. The maintainer's conclusion: a retry loop should stop respawning after a set number of consecutive rate-limit failures on one task.

The documentation read on 2026-12-14 describes more than the account shows. It says a worker that exits because the provider was rate-limited is recorded as rate-limited and its task is requeued without counting a failure [docs: DOC19], that a cooldown holds the card afterwards [docs: DOC20], and that the dispatcher refuses to respawn a card whose latest ended run recorded a quota, auth or 429 error [docs: DOC21]. The account does not state the Hermes version that ran that night, so this page does not say whether those features were present, and it does not reconcile the documentation with what the operator saw. Check your own version against the documentation.

The snapshot's second script reports workers that look silent; it neither counts rate-limit failures nor stops respawning [observed] (child_worker_watchdog.py, lines 254-350). The conclusion in this lesson is not implemented there.

For a loop that is running now, Hermes has a global pause for new work, described as halting cron and kanban dispatch and new gateway turns while letting running turns finish [help: HLP9]. That command changes state, so it is not in the read-only table.

Ask: does anything respawn failed workers on a timer, and what makes it stop? Read: `hermes --version` [help: HLP1], then compare with the documentation.

### 6. Detection was fast; acting was blocked by the dry-run default, which was the intended behaviour

Observed in one setup: 42 seconds from the first failure to the declaration, and one message saying what the watchdog would do.

The lesson is about expectation. A dry-run watchdog reports and does not act. It told the operator within a minute; whether the operator could act on the message was a separate matter. For this failure the action that worked was a model change, which the watchdog does not make.

Ask: do I know what my watchdog does when it detects a failure, and who reads its message? Read: `journalctl --user -u hermes-watchdog.service --no-pager -n 20` [convention].

### 7. The fix of record was rotating each affected profile to a model that answers

Observed in one setup: one configuration command per profile moved it to model B, and the first turn succeeded within minutes. Model A was still returning 429 hours later, so this was a workaround and not a recovery. Model B ran at roughly 27 tokens per second, usable but slower.

The snapshot does not rotate models. When only a model other than the configured default answers, it skips the restart and sends a message asking for a rotation [observed] (provider_watchdog.py, lines 650-667 and 720-732).

Ask: do I know which model answers right now, and the command and the list of profiles to move? Read: `hermes -p <profile> config get model.default` [help: HLP2, HLP8].

## What the snapshot does of the maintainer's four conclusions

The maintainer concluded four things from this one incident. The table says which of them the repository at commit 8d47ca7 implements, as far as this page could verify by reading its code.

| Conclusion | At commit 8d47ca7 | Source |
|------------|-------------------|--------|
| A second model is the cheapest mitigation | The repository does not configure models. It can probe a second model if the operator names one | [observed] (provider_watchdog.py, lines 140-160) |
| The fix on a sustained wall is rotating each affected profile | It does not rotate. It tells the operator that a rotation is needed | [observed] (provider_watchdog.py, lines 650-667 and 720-732) |
| A retry loop should stop respawning after N consecutive rate-limit failures | Not implemented there | [observed] (child_worker_watchdog.py, lines 254-350) |
| A recovery probe should test the configured model and a known-good fallback, and judge recovery by the usable one | Implemented: it probes the configured model, and a second one if named; success means any model answered; a restart is skipped if only a non-default model answered | [observed] (provider_watchdog.py, lines 135-161, 329-358 and 639-667) |

The repository does not fix this incident. It would not have: a restart cannot clear a window that the server holds.

## What this account does not tell you

- The Hermes version that ran that night.
- Which revision of the watchdog ran that night.
- Whether a fallback chain was configured.
- The provider's limits. They are not stated here and no vendor quote supports any.
- The size of the limit and when it reset. The response gave no way to know.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.
