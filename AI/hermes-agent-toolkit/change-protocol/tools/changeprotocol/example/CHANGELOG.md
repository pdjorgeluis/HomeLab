# Example changelog (fictional)

**Abstract.** This is a worked example of a `CHANGELOG.md` kept under the
change-protocol method. The setup it describes is invented: a small personal
agent setup in a git repository at `~/agent-setup`, with a preferences file and
one skill. The dates, names and file contents are made up. The commands in the
Verification and Undo fields are ordinary commands that were run on a throwaway
copy of this setup, and the results quoted are what they printed. In your own
changelog, write only results that really appeared.

Read it from the bottom up to follow the story, or from the top to see the
newest-first order the checker requires. The newest entry corrects a mistake in
an older one by adding a new entry; the older entry is left exactly as it was.
Check this file with:

```
python3 -I -B tools/changeprotocol/chgcheck.py --kind changelog tools/changeprotocol/example/CHANGELOG.md
```

## 2026-03-16 - Correct the rollback runbook for the summarize-notes skill
- **What:** Added a missing first step to `runbooks/summarize-notes-skill.md`: create the `parked/` folder before moving the skill into it. The skill itself is unchanged.
- **Why:** I rehearsed the rollback once, as the method asks. Step 1 stopped with `No such file or directory`, because `parked/` did not exist. The 2026-03-02 entry points at that runbook as if it worked; it did not. That entry stays as it was written, and this entry records the correction.
- **Scope:** One runbook file. It does not touch the skill, the skills folder, `prefs.yaml` or any older entry.
- **Verification:** Ran the corrected steps in order. Both exited 0, and `hermes skills list | grep -c summarize-notes` printed `0`. Then moved the skill back, and `hermes skills list` showed `summarize-notes` as `local` and `enabled` again.
- **Undo:**
  1. Return the runbook to its earlier text, valid only while this is the newest commit: `git -C ~/agent-setup revert --no-edit HEAD`

## 2026-03-09 - Make replies more detailed
- **What:** Changed `reply_length` from `short` to `detailed` in `prefs.yaml`.
- **Why:** The five-bullet summaries left out the reasons behind each point.
- **Scope:** That one line of `prefs.yaml`. No skill and no other setting changed.
- **Verification:** `grep -n '^reply_length' ~/agent-setup/prefs.yaml` printed `3:reply_length: detailed`.
- **Undo:** `runbooks/prefs-reply-length.md`

## 2026-03-02 - Add the summarize-notes skill
- **What:** Copied `skills/summarize-notes/` from the setup repo into `~/.hermes/skills/summarize-notes`, so Hermes can load it.
- **Why:** I summarize the same notes folder every week and wanted the steps written down once.
- **Scope:** One new folder in the Hermes skills folder. Nothing existing was changed or removed.
- **Verification:** `hermes skills list | grep summarize-notes` printed a row showing `summarize-notes` as `local` and `enabled`.
- **Undo:** `runbooks/summarize-notes-skill.md`

## 2026-02-23 - Start recording changes
- **What:** Put `prefs.yaml` under git in `~/agent-setup`, and added this `CHANGELOG.md` and an empty `runbooks/` folder.
- **Why:** Changes to the setup were being made from memory, with nothing to read back later.
- **Scope:** A new folder in my home directory only. Hermes itself was not touched.
- **Verification:** `git -C ~/agent-setup log --oneline | wc -l` printed `1`.
- **Undo:**
  1. Move the folder aside instead of deleting it: `mv ~/agent-setup ~/agent-setup-parked`
