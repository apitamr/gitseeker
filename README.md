<h1 align="center">gitseeker</h1>

<p align="center">
  A terminal UI for git with vim keys, side by side diffs and staging by line.<br>
  Written in <a href="https://blood-lang.org">Blood</a>, for macOS and Linux, and inside Neovim.
</p>

<p align="center">
  <a href="#install">Install</a> ·
  <a href="#use">Use</a> ·
  <a href="#neovim-and-vim">Neovim</a> ·
  <a href="https://github.com/apitamr/gitseeker/releases">Releases</a> ·
  <a href="CONTRIBUTING.md">Contributing</a>
</p>

<p align="center">
  <a href="docs/side-by-side.png"><img src="docs/side-by-side.png" alt="Changed files on the left, and the old and the new code side by side, linked by curves"></a>
</p>

## Features

- **Side by side diffs** that read on without gaps: a change bends from its old place to its new one. Three other styles are a key away.
- **Stage a file, a folder, a change or a single line.** The circle fills as you stage: `○`, `◐`, `●`.
- **Settle conflicts** with ours, the result and theirs beside each other.
- **A history you can read:** a graph of branches and merges with their names, the history of a file, and who last changed each line.
- **Review pull requests without the browser:** `4` lists those open on GitHub, or the merge requests on GitLab, and whether their checks passed. Read the code, select lines as in vim, comment, answer, resolve, approve and merge. This needs `gh` or `glab`, the commands of GitHub and GitLab, signed in.
- **Search in code:** `I` finds the commits that added or removed a text, and opens each at that place.
- **Edit commits you have not pushed:** change the message, squash, drop, reorder, add what you forgot, take changes out, correct the author, or stop at one to change its files.
- **Select several** files, commits or branches with `x`, and work on them together. `D` cleans up all merged branches.
- **Nothing is lost:** `L` lists the commits that no branch has any more, to bring them back.
- **Compare any two commits**, or a branch with yours, both ways.
- **Find the commit that broke something** with `F`, by answering a few times whether it works.
- **Servers, worktrees and submodules** are in the Branches view. Worktrees and submodules open inside gitseeker, and `esc` comes back.
- **Yours to change:** 24 themes and your own, your own keys, and your own commands.
- **Undo** with `z`: staging, commits, discarded changes, merges, deleted branches and more.
- **The next step is always on the screen**, with its key. `?` lists every other command, and `$` the git commands behind what you did.
- **Fetches by itself**, and pulls and pushes in the background.

## Install

For **macOS** (15 or later, Apple silicon) and **Linux**, with git 2.40 or later.

**Install script**

```sh
curl -fsSL https://raw.githubusercontent.com/apitamr/gitseeker/main/install.sh | sh
```

It checks the latest release and puts it in `~/.local/bin`, which has to be on your `PATH`.

**Homebrew**

```sh
brew install apitamr/tap/gitseeker
```

**Nix**

```sh
nix profile install github:apitamr/gitseeker
```

**mise**

```sh
mise use -g github:apitamr/gitseeker
```

<details>
<summary><b>NixOS, with a flake</b></summary>

```nix
# flake.nix
inputs.gitseeker.url = "github:apitamr/gitseeker";

# configuration.nix, where `inputs` and `pkgs` are in reach
environment.systemPackages = [
  inputs.gitseeker.packages.${pkgs.stdenv.hostPlatform.system}.default
];
```

</details>

**Upgrade**

```sh
gitseeker upgrade
```

It upgrades in the way you installed it: with the script, Homebrew, `nix profile` or mise. A flake of your own gets the new version with `nix flake update gitseeker`. Versions up to 0.4.0 do not have this command yet, so use `brew upgrade gitseeker`, or the script again.

There is also [a plugin for Neovim and Vim](#neovim-and-vim). Or download an archive from the [latest release](https://github.com/apitamr/gitseeker/releases/latest), or [build it yourself](#build-from-source).

## Use

```sh
gitseeker          # the repository you are in
gitseeker PATH
```

`j` `k` move, `l` goes into the diff, `h` comes back, `space` stages, `c` commits, `q` quits. `?` shows the rest.

<details>
<summary><b>All keys</b></summary>

| Where | Keys |
|---|---|
| Views | `1` work, `2` history, with a graph of its branches and merges, which reads older commits as you go down, `3` branches, `4` reviews |
| Move | `j` `k` up and down, in Work within a group; `tab` next group; `g` `G` top and bottom |
| Changes | `space` stage or unstage a file or folder, `a` all, `` ` `` folders or one list, `enter` fold a folder, `c` commit, `C` commit in your editor, `A` amend, `d` discard, `i` ignore a new file, its folder or its ending, or take a file out of git, `e` edit, `S` shelve a file or folder (`git stash`), `s` shelve everything, or only what is staged or not |
| Several | `x` selects a row or lets go of it, and goes on to the next; a folder selects its files; then `space` `d` `S` `i` on files, `S` (into one) `d` `t` `b` on commits, `d` on branches, tags and shelves, `y` copies; `esc` lets go |
| A file | `H` every commit that changed it, also before it moved; `b` blame: who last changed each line (`enter` opens that commit, `]` `[` go to the next one). Both work in a diff too |
| Diff | `l` or `enter` goes in, `h` or `esc` comes back; `J` `K`, `ctrl-d` `ctrl-u` scroll it from the list; `v` chooses the style, `w` hides whitespace changes or shows them |
| In the diff | `]` `[` (or `F7` `shift-F7`) next and previous change, `space` stage or unstage it; `enter` goes to single lines: `j` `k` move, `h` `l` change the side, `v` selects, `space` stages or unstages them, `h` at the left goes back to whole changes. In a commit, `space` offers to make the change in your files too, to undo it there, or to take it out of the commit; `x` selects several changes or lines first, also in different files |
| Find in a diff | `/` in the diff, `n` `N` next and previous match, `esc` ends it |
| In a conflict | `]` `[` next and previous, `o` ours, `t` theirs, `x` neither (press again to undo), `space` save and stage, `e` edit by hand |
| Commit message | `tab` title or description, `enter` in the title or `ctrl-s` commits, `esc` keeps what you wrote for the next `c` |
| Commits | `space` check out, `t` revert, `T` tag, `N` new branch from it, `B` reset your branch to it and keep or drop the changes, `O` open in the browser, `=` compare it with the commit you go to next (`=` or `esc` ends it), `M` move the commits from here to the newest onto another branch; not pushed yet: `r` change the message, `+` `-` (or `shift` with `↑` `↓`) move up or down, `S` squash into the one below, `i` insert what is staged, `d` drop, `e` stop there to change its files (`m` puts in what you staged and goes on, `X` cancels), `u` change the author or add a co-author |
| Shelved | `space` apply, `u` unshelve (apply and remove), `r` rename, which also makes it the first, `d` drop |
| Branches | `space` check out, `o` open its commits (there, `b` brings one to your branch), `n` new (from any view), `e` rename, `d` delete, `D` delete all that are merged into the main branch (also squashed), which the list marks, `W` open it in a folder of its own (worktree), `u` update from the server without checking it out, `t` choose which branch there it follows, `M` merge into current (also squashed or only forward), `r` rebase the current one onto it, `=` compare: what yours has that it does not, then the other way, `O` start a pull or merge request in the browser |
| On the server | branches that none of yours follows: `space` check out as one of yours, `o`, `M`, `r`, `=` and `O` as above, `d` delete for everyone |
| Tags | in `3` branches: `space` check out, `u` push, `d` delete here, `o` and `=` as above |
| Servers | in `3` branches: `e` address, `r` rename, `d` remove; `@` adds one from anywhere |
| Worktrees, submodules | in `3` branches: `enter` open, `esc` back; worktree: `d` remove; submodule: `u` get or update |
| Seek | `/` finds files, shelved work, commits and authors; `enter` keeps the filter, `esc` clears it. `/` also searches a long list to choose from |
| Reviews | `4` lists the open pull or merge requests: ✓ all checks passed, ✗ one failed, ● one still runs. `l` read the code, `r` comment, approve or ask for changes, `M` merge, `space` check out, `O` open in the browser, `o` list all, yours, or those that wait for your review |
| Words of a request | The cursor is on a letter, as in vim: `h` `l` by letter, `w` `b` by word, `0` `$` to the ends of the line. `v` selects from there and `V` whole lines. Then `r` comments with the words as a quote, `e` suggests something else for them, and `y` copies them. Without a selection `y` copies the word. `B` shows who last changed each line |
| Suggest a change | `e` on a line of a request, or on several that you selected with `v`, opens their code. Change it, `ctrl-s` sends it, and the author can take it over with a click. `ctrl-k` keeps it for your review |
| Failed checks | `e` on a request, or on a check in it, opens the log at the first error. `]` `[` go to the next or previous error, `O` opens the page of the check |
| Code of a request | `j` `k` go to a line, `tab` to the old or new side, `r` comments on it, and `tab` while you type keeps the comment to send all of them as one review, also after you quit. `}` `{` go to the next or previous open comment, where `r` answers and `x` resolves, and on your own `e` edits and `d` deletes |
| Start a request | `O` on a branch in `3`: here, as a draft, or in the browser |
| Search in code | `I` from anywhere: you type a part of a line, and get the commits that added or removed it, whatever the case, each open at that place; `esc` goes back |
| Anywhere | `z` undo, `$` the git commands behind what you did, to copy, `L` lost commits, `F` find the commit that broke something (bisect; `X` ends it), `m` continue and `X` cancel a merge or rebase, `p` pull, `P` push, `f` fetch, `y` copy the path, hash or name of what is selected, `V` choose the theme, `R` refresh, `?` or `ctrl-p` commands, `q` quit |

The mouse works too: click rows, tabs, buttons, keys and circles, and scroll either side. To select text, hold `shift` (`option` in some macOS terminals).

</details>

### Diff styles

`v` chooses one, and gitseeker remembers it.

| Style | What it shows | Columns it needs |
|---|---|---|
| Side by side | both files, with bends between them | 100 |
| Margin | the new file, with the old code of each change beside it | 130 |
| Seam | one column that splits where lines were edited | 100 |
| One column | old lines above the new ones | any |

With less room you get one column. Conflicts need 110 columns. The bends are smooth curves in Rex, Ghostty, kitty and WezTerm, and made of characters in other terminals and in tmux.

### Themes

`V` shows each theme on your own screen as you move, and `enter` keeps it. `/` searches the names and descriptions, and `dark` or `light` finds all of that kind:

| | Themes |
|---|---|
| Like your terminal | Violet, light or dark |
| Made for Blood | Blood, Blood Moon, Bone (light) |
| Dark | Ayu, Catppuccin, Dracula, Everforest, GitHub Dark, Gruvbox, Kanagawa, Monokai, Night Owl, Nord, One Dark, Rosé Pine, Solarized Dark, Synthwave '84, Tokyo Night |
| Light | Catppuccin Latte, GitHub Light, Gruvbox Light, Rosé Pine Dawn, Solarized Light |

#### Your own theme

Press `V`, go to the theme that comes closest, and press `e`. Type a name, and your editor opens a copy of it with every colour explained. Once you are back in gitseeker, you see your theme. On one of your own, `e` opens it again.

Each one is a file in `~/.config/gitseeker/themes`, and the name of the file is the name of the theme. You can also write it by hand, with only the colours you want to be different. This is a whole theme, `Evening.toml`:

```toml
from = "Nord"
accent = "#ff9e64"
```

The colours are `base`, `card`, `raised`, `select`, `text`, `muted`, `faint`, `accent`, `green`, `red`, `yellow`, `blue` and `cyan`. The backgrounds of changed lines are mixed from `green`, `red` and `blue`.

### Settings

What you choose in gitseeker is kept in `~/.config/gitseeker/config.toml`, or under `$XDG_CONFIG_HOME` if you set it. The first start makes the file, and you can edit it yourself:

```toml
theme = "Tokyo Night"          # any name from above, or your own
diff_style = "Side by side"    # "One column", "Side by side", "Margin" or "Seam"
file_list = "folders"          # "flat" or "folders"
update_check = "on"            # "off" never asks GitHub for a new version
reviews = "all"                # the requests to list: "all", "yours" or "to review"
```

With `update_check` on, gitseeker asks GitHub once a day, when it starts, whether there is a new version, and shows once what is new and how to get it. It sends nothing about you or your repositories.

gitseeker changes only the values, so your comments stay, and the file can be a link into your dotfiles. An edit counts from the next start.

#### Your own keys and commands

Add them at the end of the same file:

```toml
[keys]
W = "space"        # W does what space does
"ctrl-s" = "s"
d = ""             # d does nothing

[[commands]]
key = "E"
name = "Open in VS Code"
run = "code {path}"

[[commands]]
key = "ctrl-t"
name = "Run the tests"
run = "make test"
wait = true        # what it prints stays until you press enter
```

A key is one character, `space`, `enter`, `tab`, an arrow such as `up`, or any of them after `ctrl-`. Commands run in a shell in the root of the project, and `?` lists them too. `{path}` is what is selected, also several files, `{hash}` the commit, and `{branch}` the selected branch or the current one. Each comes quoted, so write none around them.

## Neovim and Vim

The plugin opens gitseeker on the repository of the current file. It works in Neovim 0.11 or later, and in Vim.

1. Install the program, as [above](#install).
2. Add the plugin.

   With [lazy.nvim](https://github.com/folke/lazy.nvim):

   ```lua
   {
     "apitamr/gitseeker",
     cmd = "GitSeeker",
     keys = { { "<leader>gg", "<cmd>GitSeeker<cr>", desc = "GitSeeker" } },
   }
   ```

   With Neovim 0.12's own plugin manager, in `init.lua`:

   ```lua
   vim.pack.add({ "https://github.com/apitamr/gitseeker" })
   vim.keymap.set("n", "<leader>gg", "<cmd>GitSeeker<cr>", { desc = "GitSeeker" })
   ```

   With [vim-plug](https://github.com/junegunn/vim-plug):

   ```vim
   Plug 'apitamr/gitseeker'
   nnoremap <leader>gg <cmd>GitSeeker<cr>
   ```

3. Restart, and press `<leader>gg` or run `:GitSeeker`.

- **Neovim:** `:GitSeeker` opens a floating window. `e` closes it and opens the file in the window you came from. The curves need Neovim 0.12. Without the plugin, in a plain `:terminal`, `e` opens the file in a new tab.
- **Vim:** `:GitSeeker` runs full screen in the terminal, and `e` starts your editor inside it.

## Benchmark

gitseeker next to [lazygit](https://github.com/jesseduffield/lazygit) and [gitui](https://github.com/gitui-org/gitui), the newest version of each. Every release measures them again on GitHub's machines.

<!-- bench -->
| | gitseeker 0.5.0 | lazygit 0.69.0 | gitui 0.28.1 |
|---|--:|--:|--:|
| Start, until the first diff | **103 ms** | 179 ms | 127 ms |
| Next file, until its diff | **2 ms** | 7 ms | 9 ms |
| Stage a file, until git has it | 7 ms | **6 ms** | 8 ms |
| Next commit, until its diff | **1 ms** | 18 ms | – |
| Processor time of a whole round | **259 ms** | 3008 ms | 1519 ms |
| Memory of the program | **4 MB** | 76 MB | 18 MB |

Less is better. Medians of 10 rounds on 2027-01-02, in git's own repository at v2.50.0: AMD EPYC 7763 64-Core Processor with 4 cores, Ubuntu 24.04.5 LTS, git 2.56.1. The start includes 81 ms of measuring. The memory leaves out git, which gitseeker and lazygit run for their work; gitui has its own. gitui shows no diff next to its commits.
<!-- /bench -->

[hyperfine](https://github.com/sharkdp/hyperfine) measures the start, and [scripts/bench.py](scripts/bench.py) the keys: from the press until the right thing is on the screen. Between two keys is a pause of 0.15 seconds, in which gitseeker already gets the next diff. To measure on your own computer:

```sh
python3 -m venv /tmp/bench && /tmp/bench/bin/pip install pyte==0.8.2
/tmp/bench/bin/python scripts/bench.py
```

## Good to know

- **Editing commits** works back to the last merge, and git hooks do not run on the commits it makes again. If an edit does not fit, gitseeker says why and nothing changes. Only `e`, `M` and a rebase run git's own rebase, which can stop at a conflict; `e` also works across merges.
- **After a rebase or an amend** of pushed commits, `P` offers to replace the branch on the server. It refuses if someone else has pushed.
- **Lost commits** are those git still keeps, usually for 30 days or more: after a deleted branch, a reset, a rebase or an amend.
- **Renaming a branch** changes it here. The server keeps the old name until you publish the new one with `P` and delete the old one under "On the server".
- **Undo** covers what you did since you opened gitseeker. It asks first, and does nothing if something else changed since. Discarded changes are gone once you quit, and what you discard during a conflict cannot be brought back. A push, a removed worktree, a settled conflict and a rebase that stopped halfway cannot be undone.
- **The fetch by itself** runs when it opens and about a minute after the last one. It never deletes a remote branch here; `f` does, for those that are gone on the server.
- **If a pull, push or fetch fails**, press its key again to run it in the terminal, where git can ask for a password.
- **Your editor** is the one git uses: `$GIT_EDITOR`, then `core.editor`, `$VISUAL` and `$EDITOR`.
- **The browser** opens the pages of GitHub, GitLab and Bitbucket, and other servers as if they were GitHub. Over SSH, `O` copies the address instead.
- **Settings** are in `~/.config/gitseeker/config.toml`, see [Settings](#settings).

## Build from source

You need [Blood](https://blood-lang.org) 0.0.28 and a C compiler (on macOS, the Xcode Command Line Tools):

```sh
git clone https://github.com/apitamr/gitseeker && cd gitseeker
blood build gitseeker.main -o ./gitseeker
```

## Contributing

Bug reports and pull requests are welcome. [CONTRIBUTING.md](CONTRIBUTING.md) says how the code is laid out and how to test it.

## License

[MIT](LICENSE). The released programs also contain parts of Blood, whose notices are in `THIRD-PARTY-NOTICES.md` in each archive.
