# Roll back: reply_length set to detailed

Fictional example. This runbook undoes the 2026-03-09 entry by putting the
earlier value of one line back.

## Steps

1. Put the earlier value back.

   ```
   sed -i 's/^reply_length: detailed$/reply_length: short/' ~/agent-setup/prefs.yaml
   ```

## Confirm

Run `grep -n '^reply_length' ~/agent-setup/prefs.yaml`. It prints `3:reply_length: short`.
