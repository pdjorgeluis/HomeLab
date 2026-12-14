---
name: code-worktree
description: "Use when working in a separate git worktree and branch."
version: 1.0.0
---

# Worktree: one slice, one branch, one working directory

A git worktree is a second working directory for the same repository, with its own branch checked out. Giving each slice one keeps two pieces of work from overwriting each other and keeps the main checkout untouched while work is open. A skill is text that a model reads; it enforces nothing, so nothing here stops a command from running. The rules hold because you keep them and the next reader checks.

## When to use

- You carry a builder card that names a branch and a worktree.
- You are the verifier or the orchestrator and must run commands in a builder's worktree without changing it.
- You need a throwaway worktree for a comparison or a bisect.

## Steps

1. **Read what the card names.** Three facts: the branch, the worktree path, the base commit. If any is missing, block the card; do not invent a name.
2. **Create it if the card says to, or find it if it exists.** From the main checkout: `git worktree add -b <branch> <path> <base commit>`. Choose a path outside the main checkout's folder (a sibling folder), so that the main tree never contains it. If the card says it already exists, confirm with `git worktree list`: the path and the branch must both appear. If the path exists but is not listed, stop and block the card.
3. **Enter and verify.** In the worktree run `git branch --show-current` (it prints the card's branch), `git status --short` (it prints nothing) and `git rev-parse --short HEAD` (it prints the base commit). Anything else, stop and report it.
4. **Work only there.** Every edit, every test run and every commit happens inside the worktree. Do not edit the main checkout, and do not run in it a command that writes files. Git will not check out one branch in two places at once (inside the worktree `git switch main` printed: `fatal: 'main' is already used by worktree at ...`); do not look for a way around that message.
5. **Commit in small steps.** One behaviour or one move per commit. Stage by name, `git add <path>`, never everything at once, because caches and local files get swept in. Before each commit read `git status --short`: only your paths may appear. Commit with `git commit -m "<type>: <what>"`. Take the commit id from `git rev-parse --short HEAD`.
6. **Check that you stayed in bounds.** `git diff --name-only <base commit>..HEAD` lists the paths you changed; every one must be a path on the card. `git log --oneline <base commit>..HEAD` lists your commits; they match the BUILD record's Commits list exactly.
7. **Hand over clean.** At handoff `git status --short` prints nothing. Uncommitted work is not handed over.
8. **After the handoff, history only grows.** Once a BUILD record exists or a verifier has read the branch, commit ids are what was judged. Do not amend a commit, rebase, reset away commits, delete the branch or force anything. To undo a change, add a commit: `git revert --no-edit <commit id>` writes one that reverses it. A fix round adds new commits on top, or goes on the new branch the card names.
9. **Never push, merge, tag or publish.** After a SHIP gate the human does it. `Pushed: no` in the record must be true.
10. **Leave the main branch alone.** Do not commit on it, move it, or merge your branch into it.
11. **Clean up only when the human says.** `git worktree remove <path>` removes a worktree; it refuses when the worktree holds modified or untracked files (it printed `fatal: '<path>' contains modified or untracked files, use --force to delete it`). Do not use the force option on your own judgement: ask. Removing a worktree leaves its branch in place; deleting the branch is the human's choice too. Remove through git, not by deleting the folder.
12. **Throwaway worktrees.** For a bisect or a baseline run, make one with a name that shows what it is: `git worktree add -b scratch/<name> <path> <base commit>`. List every worktree you made under Not done, so the human can remove them; do not remove them yourself unless the card says so.

## As the verifier or orchestrator

Use the worktree read-only by convention. Run the commands the card lists, then run `git status --short` and confirm it prints what it printed before. If a command writes untracked files that the repository does not ignore, say so in a finding. You do not commit, switch branches or create files in it.

## What this skill does NOT do

- It does not enforce the boundary. Any process can read or write any path your user account can reach; staying inside the worktree is a convention that you keep.
- It does not create the card, name the branch or choose the base commit.
- It does not push, merge, tag, rebase, amend or delete.
- It does not decide when a worktree is no longer needed.

## Pitfalls

- **A worktree inside the main checkout.** The main tree then shows it as untracked content. Put it beside, not inside.
- **Staging everything.** One stray file in a commit is a blocker for the verifier. Stage by name.
- **Build output committed.** If your tools write caches or output into the tree, they need an ignore rule (a change the card must allow) or must be left unstaged.
- **A detached HEAD after a bisect.** Run `git bisect reset` before you commit, and check `git branch --show-current`.
- **Rewriting after a verdict.** The verdict names commits; a rewrite changes what was judged and the record no longer matches the branch.
- **A dirty worktree at handoff.** The verifier cannot tell your leftovers from your work.
- **Removing a worktree because it looks finished.** Wait for the human.
- **A path or branch copied from memory.** Read both from the card each time.

## Related

`code-build` and `code-refactor` (the work done inside); `code-rootcause` (bisecting in a throwaway worktree); `code-verdict` and `code-probe` (reading a worktree without changing it); `code-lead-lanes` (where the card's branch and worktree come from).
