# Roll back: the summarize-notes skill

Fictional example. This runbook undoes the 2026-03-02 entry by moving the skill
out of the Hermes skills folder into a `parked/` folder inside the setup repo.
Nothing is deleted, so the skill can be moved back.

## Steps

1. Create the parking folder if it is missing.

   ```
   mkdir -p ~/agent-setup/parked
   ```

2. Move the skill out of the Hermes skills folder.

   ```
   mv ~/.hermes/skills/summarize-notes ~/agent-setup/parked/summarize-notes
   ```

## Confirm

Run `hermes skills list | grep -c summarize-notes`. It prints `0`. (`grep -c`
exits with status 1 when nothing matches; that is expected here.)

To bring the skill back, run `mv ~/agent-setup/parked/summarize-notes ~/.hermes/skills/summarize-notes`.
