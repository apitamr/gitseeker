# gitseeker

A terminal UI for git, written in [Blood](https://blood-lang.org). It opens on what needs you now: your changes, what you shelved and what you have not pushed. It has vim keys and opens files in the Neovim you started it from.

```
 ◉ shopfront  feature/monitoring     [Work]  History   Branches                    a  stage 3 files

  Changes 3                         TS  index.ts src/ax                                       +5 -1
▌ ◐ TS  index.ts src/ax    +5 -1    import { http } from '../http'     1     1  import { http } from …
  ● { } package.json       +1 -1    ────────────────────────────────────  ●  2  import { log } from '…
  ○ TSX client.tsx src       new                                       2     3
                                    export const TIMEOUT = 5000       12  ○ 16  export const TIMEOUT …
  Not pushed 1
  ◆ feat devtools show fail…  5d    TSX client.tsx src                                           +1
                                    ────────────────────────────────────  ○  1  hydrate()
  Latest
  ◇ fix map use bold glyphs   9d

  space  stage    e  edit    d  discard    s  shelve    v  style                       ?  commands
```

- **The circle fills as you stage:** `○` not staged, `◐` partly, `●` staged. `◆` commits exist only on your computer.
- **`` ` `` shows the changes in their folders**, and gitseeker remembers it. `space` on a folder stages everything in it, or takes it out again when all of it is staged; on `/` at the top that is everything. `enter` or a click on the arrow folds one. `d` discards everything in it, after a question. The diff of a folder has its first 8 files.
- **The next step is always on the screen**, with its key: stage, commit, pull or push. It is the button at the top right, and the first key at the bottom.
- **`?` opens every command** that works on the selected item. `j` and `k` move, `/` finds one by name, `enter` runs it.
- **Diffs are side by side** when the window has room: blue for changed lines, green for added, grey for removed, with the changed words marked. Both sides read on without gaps, and a change bends from its old place to its new one (in a smooth curve in Rex, Ghostty, kitty and WezTerm, also inside Neovim 0.12 or later with the plugin; in tmux and other terminals the bend is made of characters and has corners). Where a change moved far, its bend gets faint in the middle. `l` gives the diff the whole window.
- **Long lines go on in the next row**, marked with `↳`, so no code is hidden.
- **`v` chooses the style of diffs**, and gitseeker remembers it (in `~/.local/state/gitseeker/style`). *Side by side* is the one above. *Margin* shows the new file in one column, with the old code of each change beside it, each in half of the width. *Seam* is one column that splits where lines were edited. *One column* has the old lines above the new ones. Margin needs 130 columns for the diff and the other two 100; with less room you get one column.
- **You can stage part of a file:** `]` and `[` go from change to change and on to the next file, and `space` stages the one you are on. Its circle works like the one in the list, and you can click it.
- **Or single lines:** `enter` in the diff picks lines instead of whole changes. `j` and `k` go from line to line, and `space` stages one and goes on to the next. Every line then has its own circle, also later, while only some lines of a change are staged. An edited line counts as one where as many lines came as went; otherwise the old and the new lines are picked one by one. `h` goes back to whole changes. New and deleted files work too.
- **Conflicts are settled side by side:** ours, the result and theirs. What git merged by itself is already in the result. `»` or `o` takes ours, `«` or `t` takes theirs, both keep both, `x` keeps neither, and `space` saves the file once all are settled. Nothing is written before that, and never over a file that changed in the meantime. It needs a window of 110 columns.
- **It fetches by itself**, when it opens and then a minute after each fetch, and `↓` counts what there is to pull. That never deletes a remote branch here; `f` does, for those that are gone on the server.
- **Pull and push run in the background** too, so you can read on meanwhile. If one fails, press its key again to run it in the terminal, where git can ask for a password.
- **`z` undoes the last step**, and the one before it after that: staging, a commit or amend, discarded changes, a shelf, a merge, pull or revert, a switch, and a new or deleted branch. It asks first, and does nothing if something else has changed since. Only steps taken in this window count, so discarded changes are gone once you quit. A push, a rebase and a settled conflict cannot be undone.
- **`c` takes a title and a description.** `tab` goes from one to the other, `enter` in the title or `ctrl-s` commits, and you can paste into both. If you leave with `esc`, or a hook stops the commit, the next `c` goes on with what you wrote.
- **Commits that are not pushed can be edited** in the list: `r` changes the message, `+` and `-` (or `shift` with `↑` and `↓`) move one up or down, `S` squashes one into the commit below it, `i` inserts what is staged into it, and `d` drops it. There is no rebase that can stop halfway: if the edit does not fit, gitseeker says why and nothing changes. The commits after it get new hashes, and git hooks do not run. It needs git 2.40, and does not go past a merge.
- **A merge or rebase that stopped** shows at the top. `m` continues it once the conflicts are settled, `X` cancels it.
- **`/` seeks everything at once:** files, shelved work, commits and authors.
- **The mouse works:** click rows, tabs, buttons and keys, click a circle to stage, and scroll either side. To select text, hold `shift` (`option` in some macOS terminals).
- **Narrow windows** show the list and the diff in turn, so it works in an editor split.

It has a dark and a light theme and follows your terminal's background. Terminals with 256 or 16 colours get a simpler version of them.

## Install

You need git, and Blood 0.0.28 with its C compiler (on macOS, the Xcode Command Line Tools).

```sh
blood build gitseeker.main -o ./gitseeker
ln -s "$PWD/gitseeker" ~/.local/bin/gitseeker   # or any directory on your PATH
gitseeker [PATH]
```

## Keys

| Where | Keys |
|---|---|
| Views | `1` work, `2` history (the latest 300 commits), `3` branches |
| Move | `j` `k` up and down, in Work within a group; `tab` next group, where you left it; `g` `G` top and bottom of the list |
| Diff | `l` or `enter` goes in, `h` or `esc` comes back; `J` `K`, `ctrl-d` `ctrl-u` scroll it from the list; `v` chooses the style |
| In the diff | `]` `[` (or `F7` `shift-F7`) next and previous change, `space` stage or unstage that change; `enter` picks lines: `j` `k` next and previous line, `space` stage or unstage it, `h` back to whole changes |
| In a conflict | `]` `[` next and previous, `o` ours, `t` theirs, `x` neither (press again to undo), `space` save and stage, `e` edit by hand |
| Seek | `/`, then `enter` keeps the filter and `esc` clears it |
| Changes | `` ` `` folders or one list, `enter` fold a folder, `space` stage or unstage a file or folder, `a` all, `c` commit, `C` commit in your editor, `A` amend, `d` discard, `e` edit, `s` shelve everything (`git stash`) |
| Shelved | `space` apply, `u` unshelve (apply and remove), `d` drop |
| Commits | `space` check out, `t` revert; not pushed yet: `r` change the message, `+` `-` move up or down, `S` squash into the one below, `i` insert what is staged, `d` drop |
| Branches | `space` check out, `n` new (from any view), `d` delete, `M` merge into current |
| Anywhere | `z` undo, `m` continue and `X` cancel a merge or rebase, `p` pull, `P` push, `f` fetch, `R` refresh, `?` or `ctrl-p` commands, `q` quit |

Commands that may ask for a password, run hooks or open an editor get the whole terminal while they run.

`e` and `C` use the editor git uses: `$GIT_EDITOR`, then `core.editor`, `$VISUAL` and `$EDITOR`.

## Neovim and Vim

Add this repository as a plugin, with the `gitseeker` binary on your `PATH`. For lazy.nvim:

```lua
{
  dir = "~/path/to/gitseeker",
  cmd = "GitSeeker",
  keys = { { "<leader>gg", "<cmd>GitSeeker<cr>", desc = "GitSeeker" } },
}
```

- **Neovim:** `:GitSeeker` opens a floating window on the current file's repository. `e` closes it and opens the file in the window you came from. Without the plugin, in a plain `:terminal`, `e` opens the file in a new tab.
- **Vim:** `:GitSeeker` runs full screen in the terminal, and `e` starts your editor inside it.

## Develop

```sh
blood check && blood lint && blood test
```

`git.blood` runs git and parses its output, `diff.blood` cleans up patches, `merge.blood` lines up conflicts, `app.blood` maps keys to actions without doing any I/O, `theme.blood` has the colours, `view.blood` draws, and `main.blood` is the event loop.
