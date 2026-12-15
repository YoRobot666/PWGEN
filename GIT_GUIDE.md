# Git cheat sheet

How to publish changes to this repository. Commands are PowerShell, but they work the same in any shell.

## The everyday loop

```powershell
cd code\tools
git status
git add .
git commit -m "short description of what changed"
git push
```

What each one does:

| Command | What it means |
| ------- | ------------- |
| `cd code\tools` | Enter the repository folder. Skip it if you are already there. |
| `git status` | Show what changed and what is still unstaged. Read-only. |
| `git add .` | Stage everything in this folder. Nothing leaves your PC yet. |
| `git commit -m "..."` | Seal the staged changes into a labeled snapshot (a commit). |
| `git push` | Upload the commits to GitHub. |

Analogy: `add` puts things in the box, `commit` closes and labels it, `push` ships it.

## Useful variations

```powershell
git add PWGEN_DIC_1026.py     # stage a single file
git add -u                     # only already-tracked files (no new ones)
git log --oneline -10          # last 10 commits
git diff                       # unstaged changes, line by line
git diff --staged              # what is about to be committed
```

## Undo

```powershell
git restore <file>             # discard unstaged changes in a file
git restore --staged <file>    # unstage, keep the changes on disk
git commit --amend -m "new msg"  # rewrite the last commit message
```

`git commit --amend` changes history, so it needs `git push --force-with-lease` if the commit was already pushed. Use it only on your own branches.

## First-time setup (already done on this machine)

```powershell
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```

GitHub credentials are stored in the Windows Credential Manager, so `git push` does not ask for a password every time.

## Releases

A release is a tag plus attached files (here: the compiled `.exe`).

```powershell
git tag -a v10.27 -m "v10.27"
git push origin v10.27
```

Then attach the binary on the GitHub *Releases* page. Tags are permanent: never reuse a version number.

## Rules of thumb

1. Commit small and often; one change per commit.
2. Write messages in the imperative: `add three-language selector`, not `added stuff`.
3. Never commit secrets, tokens or `.env` files.
4. `build/`, `dist/` and `__pycache__/` stay out — `.gitignore` already handles them.
