# Contributing

## Report a bug

Say what you did, what you saw and what you expected, with `gitseeker --version`, your terminal and your `git --version`. If a diff looks wrong, a small file that shows it helps most.

## Set up

Install [Blood](https://blood-lang.org) 0.0.28, the version in `package.blood`. Then, before you open a pull request:

```sh
blood check && blood lint && blood test
blood build gitseeker.main -o ./gitseeker
python3 tests/smoke.py ./gitseeker
```

`blood test` covers everything that needs no repository. `tests/smoke.py` stages and commits with the real program, in a temporary repository. CI runs both on macOS and Linux.

## How the code is laid out

Each folder uses the ones above it in this table, and only the app's state has a few drawing types from `ui`. All of it is one namespace, `gitseeker`, and tests are beside the code, in `*_tests.blood`.

| Folder | What is in it |
|---|---|
| `src/diff` | Diffs as data: parsing, wrapping long lines, lining up sides, conflicts, the commit graph. Runs nothing. |
| `src/git` | Everything that runs git: reading the repository, staging, editing commits, undo. |
| `src/app` | The state, and what each key does. `App.on_event` takes a key and returns an `Act`; it never runs git or touches files itself. |
| `src/ui` | Draws the state into the grid of the terminal. |
| `src/session` | The event loop: reads keys, carries out each `Act`, and runs fetch, pull and push in the background. |

`lua` and `plugin` are the Neovim and Vim plugin.

So a new key usually takes three steps: an `Act` in `src/app/app.blood`, the key in `src/app/keys.blood` with a line in `commands.blood`, and what it does in `src/session/acts.blood`.

Names and small functions explain what the code does. Write a comment only for what the code cannot show: why it has to be this way, what would go wrong, or a limit that is known (`shortcut:`). Lines have at most 120 columns, and one statement each.

Two rules keep people's work safe:

- Whatever can lose changes asks first, and can be undone (`src/git/undo.blood`).
- Commits are edited beside the branch, which only moves once all of it worked (`src/git/rewrite.blood`).

## Release

1. Set the new version in `package.blood` and in `src/main.blood`, and commit that to `main`.
2. `git tag v0.2.0 && git push origin v0.2.0`

The release workflow then builds and tests all three platforms, and publishes the archives with their checksums. It stops if the tag and the version differ. Afterwards it measures the benchmark, and commits the new version in `flake.nix` and the new table in the README to `main`, so pull before you go on. `gh workflow run bench.yml` measures the benchmark again at any time. The [Homebrew tap](https://github.com/apitamr/homebrew-tap) takes the release over within a day, or at once with `gh workflow run update.yml -R apitamr/homebrew-tap`.

To move to a newer Blood, change `toolchain` in `package.blood`, the checksums and the commit in `.github/actions/setup-blood`, and run `blood pkg update`.
