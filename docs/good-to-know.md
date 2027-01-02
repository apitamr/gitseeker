# Good to know

- **Editing commits** works back to the last merge, and git hooks do not run on the commits it makes again. If an edit does not fit, gitseeker says why and nothing changes. Only `e`, `M` and a rebase run git's own rebase, which can stop at a conflict; `e` also works across merges.
- **After a rebase or an amend** of pushed commits, `P` offers to replace the branch on the server. It refuses if someone else has pushed.
- **Lost commits** are those git still keeps, usually for 30 days or more: after a deleted branch, a reset, a rebase or an amend.
- **Renaming a branch** changes it here. The server keeps the old name until you publish the new one with `P` and delete the old one under "On the server".
- **Undo** covers what you did since you opened gitseeker. It asks first, and does nothing if something else changed since. Discarded changes are gone once you quit, and what you discard during a conflict cannot be brought back. A push, a removed worktree, a settled conflict and a rebase that stopped halfway cannot be undone.
- **The fetch by itself** runs when it opens and about a minute after the last one. It never deletes a remote branch here; `f` does, for those that are gone on the server.
- **If a pull, push or fetch fails**, press its key again to run it in the terminal, where git can ask for a password.
- **Your editor** is the one git uses: `$GIT_EDITOR`, then `core.editor`, `$VISUAL` and `$EDITOR`.
- **The browser** opens the pages of GitHub, GitLab and Bitbucket, and other servers as if they were GitHub. Over SSH, `O` copies the address instead.
- **Settings** are in `~/.config/gitseeker/config.toml`, see [Settings](settings.md).
- **Files you marked as read** in a request are kept in `.git/gitseeker-read`, on this computer only.
- **To take over a suggestion** you need the commits of the request in your branch: check it out first. It changes your files and stages nothing.
- **To ask for a review** you choose from the first 100 people the server knows for the project.
