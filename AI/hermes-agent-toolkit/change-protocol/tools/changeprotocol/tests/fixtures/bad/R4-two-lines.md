# Roll back the nightly sync

## Steps

1. Stop the timer.

   ```
   systemctl --user stop sync.timer
   systemctl --user stop other.timer
   ```

2. Disable it so it does not return at login.

   ```bash
   # a comment line does not count as a command
   systemctl --user disable sync.timer
   ```

3. List what is left, filtered.

   ```
   systemctl --user list-timers | grep -c sync
   ```

## Confirm

- `systemctl --user is-active sync.timer` prints `inactive`.
