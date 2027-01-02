# Keys

`?` lists every command in gitseeker, and the footer shows the ones you need next.

## Everywhere

| Where | Keys |
|---|---|
| Views | `1` work, `2` history, with a graph of its branches and merges, which reads older commits as you go down, `3` branches, `4` reviews |
| Move | `j` `k` up and down, in Work within a group; `tab` next group; `g` `G` top and bottom |
| Anywhere | `z` undo, `$` the git commands behind what you did, to copy, `L` lost commits, `F` find the commit that broke something (bisect; `X` ends it), `m` continue and `X` cancel a merge or rebase, `p` pull, `P` push, `f` fetch, `y` copy the path, hash or name of what is selected, `V` choose the theme, `R` refresh, `?` or `ctrl-p` commands, `q` quit |
| Seek | `/` finds files, shelved work, commits and authors; `enter` keeps the filter, `esc` clears it. `/` also searches a long list to choose from |
| Search in code | `I` from anywhere: you type a part of a line, and get the commits that added or removed it, whatever the case, each open at that place; `esc` goes back |

## Your changes

| Where | Keys |
|---|---|
| Changes | `space` stage or unstage a file or folder, `a` all, `` ` `` folders or one list, `enter` fold a folder, `c` commit, `C` commit in your editor, `A` amend, `d` discard, `i` ignore a new file, its folder or its ending, or take a file out of git, `e` edit, `S` shelve a file or folder (`git stash`), `s` shelve everything, or only what is staged or not |
| Several | `x` selects a row or lets go of it, and goes on to the next; a folder selects its files; then `space` `d` `S` `i` on files, `S` (into one) `d` `t` `b` on commits, `d` on branches, tags and shelves, `y` copies; `esc` lets go |
| A file | `H` every commit that changed it, also before it moved; `b` blame: who last changed each line (`enter` opens that commit, `]` `[` go to the next one). Both work in a diff too |
| Diff | `l` or `enter` goes in, `h` or `esc` comes back; `J` `K`, `ctrl-d` `ctrl-u` scroll it from the list; `v` chooses the style, `w` hides whitespace changes or shows them |
| In the diff | `]` `[` (or `F7` `shift-F7`) next and previous change, `space` stage or unstage it; `enter` goes to single lines and letters, see below. In a commit, `space` offers to make the change in your files too, to undo it there, or to take it out of the commit; `x` selects several changes or lines first, also in different files |
| Lines and letters | The cursor is on a letter, as in vim, in a request and after `enter` in Work and History: `h` `l` by letter, `w` `b` by word, `0` `^` `$` to the ends of the line, `tab` to the old or new side. `v` selects from there and `V` whole lines. `y` copies the selection, or the word. `B` shows who last changed each line. In Work `space` stages or unstages the lines, and `esc` goes back to whole changes |
| Find in a diff | `/` in the diff, `n` `N` next and previous match, `esc` ends it |
| In a conflict | `]` `[` next and previous, `o` ours, `t` theirs, `x` neither (press again to undo), `space` save and stage, `e` edit by hand |
| Commit message | `tab` title or description, `enter` in the title or `ctrl-s` commits, `esc` keeps what you wrote for the next `c` |

## Commits and branches

| Where | Keys |
|---|---|
| Commits | `space` check out, `t` revert, `T` tag, `N` new branch from it, `B` reset your branch to it and keep or drop the changes, `O` open in the browser, `=` compare it with the commit you go to next (`=` or `esc` ends it), `M` move the commits from here to the newest onto another branch; not pushed yet: `r` change the message, `+` `-` (or `shift` with `↑` `↓`) move up or down, `S` squash into the one below, `i` insert what is staged, `d` drop, `e` stop there to change its files (`m` puts in what you staged and goes on, `X` cancels), `u` change the author or add a co-author |
| Shelved | `space` apply, `u` unshelve (apply and remove), `r` rename, which also makes it the first, `d` drop |
| Branches | `space` check out, `o` open its commits (there, `b` brings one to your branch), `n` new (from any view), `e` rename, `d` delete, `D` delete all that are merged into the main branch (also squashed), which the list marks, `W` open it in a folder of its own (worktree), `u` update from the server without checking it out, `t` choose which branch there it follows, `M` merge into current (also squashed or only forward), `r` rebase the current one onto it, `=` compare: what yours has that it does not, then the other way, `O` start a pull or merge request in the browser |
| On the server | branches that none of yours follows: `space` check out as one of yours, `o`, `M`, `r`, `=` and `O` as above, `d` delete for everyone |
| Tags | in `3` branches: `space` check out, `u` push, `d` delete here, `o` and `=` as above |
| Servers | in `3` branches: `e` address, `r` rename, `d` remove; `@` adds one from anywhere |
| Worktrees, submodules | in `3` branches: `enter` open, `esc` back; worktree: `d` remove; submodule: `u` get or update |

## Pull and merge requests

| Where | Keys |
|---|---|
| Reviews | `4` lists the open pull or merge requests: ✓ all checks passed, ✗ one failed, ● one still runs. `l` read the code, `r` comment, approve, ask for changes, or ask someone for a review, `M` merge, `space` check out, `O` open in the browser, `o` list all, yours, or those that wait for your review |
| Start a request | `O` on a branch in `3`: here, as a draft, or in the browser |
| Code of a request | `j` `k` go to a line, `tab` to the old or new side, `r` comments on it, and `tab` while you type keeps the comment to send all of them as one review, also after you quit. `}` `{` go to the next or previous open comment, where `r` answers and `x` resolves, `t` takes over the code it suggests, and on your own `e` edits and `d` deletes. On one that is not sent yet `e` edits and `x` drops it |
| Read files | `space` in the code of a request marks the file as read, folds it and goes to the next one; again opens it. It opens by itself when it changes. Only gitseeker knows this, not the server |
| Words of a request | Select words, then `r` comments with them as a quote, and `e` suggests something else for them |
| Suggest a change | `e` on a line of a request, or on several that you selected with `v`, opens their code. Change it, `ctrl-s` sends it, and the author can take it over with `t`, or a click in the browser. `ctrl-k` keeps it for your review |
| Failed checks | `e` on a request, or on a check in it, opens the log at the first error. `]` `[` go to the next or previous error, `r` runs the check again, `O` opens its page |

## Mouse

Click rows, tabs, buttons, keys and circles, and scroll either side. To select text, hold `shift` (`option` in some macOS terminals).
