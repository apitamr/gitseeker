<h1 align="center">gitseeker</h1>

<p align="center">
  A terminal UI for git with vim keys, side by side diffs and code review.<br>
  Written in <a href="https://blood-lang.org">Blood</a>, for macOS and Linux, and inside Neovim.
</p>

<p align="center">
  <a href="#install">Install</a> ·
  <a href="#use">Use</a> ·
  <a href="#neovim-and-vim">Neovim</a> ·
  <a href="#benchmark">Benchmark</a> ·
  <a href="https://github.com/apitamr/gitseeker/releases">Releases</a>
</p>

<p align="center">
  <img src="docs/tour.gif" alt="A tour: staging changes and lines, committing, the graph of the history, and answering a pull request">
</p>

## What it does

### Stage exactly what you want

A file, a folder, a change or single lines. Each change bends from its old place to its new one, so you read both files without gaps.

<a href="docs/work.png"><img src="docs/work.png" alt="Changed files on the left, and the old and the new code side by side, linked by curves"></a>

### Review pull requests without the browser

For GitHub and GitLab. Read the code, comment on words or lines, suggest a change or take one over, mark files as read, look into failed checks, approve and merge. This needs `gh` or `glab`, signed in.

<a href="docs/review.png"><img src="docs/review.png" alt="A pull request with its checks, its code, and a comment that suggests a change"></a>

### Read and change the history

A graph of branches and merges. Reword, squash, move or drop what you have not pushed, or take changes out of it.

<a href="docs/history.png"><img src="docs/history.png" alt="The graph of commits on the left, and the code of one on the right"></a>

### And more

- **Undo** with `z`: staging, commits, discarded changes, merges, deleted branches.
- **Settle conflicts** with ours, the result and theirs beside each other.
- **Search in code** with `I`: the commits that added or removed a text.
- **Find the commit that broke something** with `F`, and **lost commits** with `L`.
- **Worktrees, submodules, servers and shelved work** in one place.
- **24 themes**, or your own, and your own keys and commands.
- **The next step is always on the screen**, with its key.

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

| Key | |
|---|---|
| `1` `2` `3` `4` | Work, History, Branches, Reviews |
| `j` `k` | move |
| `l` `h` | into the diff, and back |
| `space` | stage |
| `enter` | in a diff: single lines and words, with `w` `b` `v` `y` as in vim |
| `c` `p` `P` | commit, pull, push |
| `/` | find |
| `z` | undo |
| `?` | everything else |

More: [all keys](docs/keys.md) · [settings, diff styles and themes](docs/settings.md) · [good to know](docs/good-to-know.md)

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
| Time | gitseeker 0.6.3 | lazygit 0.69.0 | gitui 0.28.1 |
|---|--:|--:|--:|
| Start, until the first diff | **73 ms** (72–73) | 118 ms (115–121) | 89 ms (88–89) |
| Start with a diff of 2,000 lines | **74 ms** (74–75) | 135 ms (128–141) | 89 ms (88–89) |
| That diff with a cold file cache | 110 ms (109–112) | 198 ms (195–204) | **108 ms** (106–109) |
| That diff in 100,000 files and commits | **185 ms** (184–188) | 225 ms (221–234) | 301 ms (293–312) |
| Next file, until its diff | **1.1 ms** (1.0–1.2) | 5.6 ms (5.4–5.7) | 5.8 ms (5.6–5.9) |
| Stage a file, until git has it | 5.5 ms (5.3–5.5) | **4.9 ms** (4.9–5.3) | 5.7 ms (5.5–5.9) |
| Next commit, until its diff | **1.1 ms** (1.0–1.3) | 15 ms (15–15) | – |
| Processor time of a whole round | **170 ms** (169–171) | 1933 ms (1923–1938) | 1107 ms (1103–1121) |

| Memory | gitseeker 0.6.3 | lazygit 0.69.0 | gitui 0.28.1 |
|---|--:|--:|--:|
| The program, after a round | **3.6 MB** (3.6–3.6) | 76 MB (76–77) | 18 MB (18–18) |
| The most in a round, with git | **39 MB** (38–39) | 127 MB (127–129) | 60 MB (60–61) |
| The program, in 100,000 files and commits | **3.9 MB** (3.9–3.9) | 76 MB (76–76) | 13 MB (13–14) |
| The most there, with git | **79 MB** (77–83) | 117 MB (117–118) | **75 MB** (75–86) |
| The program, with 100,000 changed lines | **15 MB** (15–15) | 35 MB (34–35) | 65 MB (65–65) |
| The most there, with git | 66 MB (66–67) | **62 MB** (62–62) | 66 MB (66–66) |

Less is better. Medians, and the range of the middle half of the runs. In bold: the best, and what is too close to it to call. Measured on 2027-01-02 with Intel(R) Xeon(R) 6975P-C with 4 cores, Ubuntu 24.04.5 LTS, git 2.56.1, in git's own repository at v2.50.0.

- **Who made this:** the author of gitseeker. All three run with their own default settings, and the script is there for you to check.
- **Runs:** 10 rounds for the keys, 20 starts and 5 runs for the memory. A start includes 59 ms of measuring.
- **With git:** gitseeker and lazygit run git for their work, and gitui has its own built in. So compare the rows with git. What two processes share counts twice, and a git that ends within a few milliseconds can be missed.
- **Not the same work:** gitseeker shows only the first 1 MB of a diff and says so below it, which cuts the 100,000 changed lines, and nothing else here. gitui shows no diff next to its commits.
- **Cold** means that the program, git and the repository are not in the file cache. The libraries of the system are, so it is not like after a restart.
- **The repository with 100,000 files and commits** is made by the script. Its files are tiny, and it has no branches.
<!-- /bench -->

[hyperfine](https://github.com/sharkdp/hyperfine) measures the start, and [scripts/bench.py](scripts/bench.py) the keys, from the press until the right thing is on the screen, and the memory. Between two keys is a pause of 0.15 seconds, in which gitseeker already gets the next diff. To measure on your own computer:

```sh
python3 -m venv /tmp/bench && /tmp/bench/bin/pip install pyte==0.8.2
/tmp/bench/bin/python scripts/bench.py
```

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
