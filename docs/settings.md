# Settings

What you choose in gitseeker is kept in `~/.config/gitseeker/config.toml`, or under `$XDG_CONFIG_HOME` if you set it. The first start makes the file, and you can edit it yourself:

```toml
theme = "Tokyo Night"          # any name from below, or your own
diff_style = "Side by side"    # "One column", "Side by side", "Margin" or "Seam"
file_list = "folders"          # "flat" or "folders"
update_check = "on"            # "off" never asks GitHub for a new version
reviews = "all"                # the requests to list: "all", "yours" or "to review"
```

With `update_check` on, gitseeker asks GitHub once a day, when it starts, whether there is a new version, and shows what is new and how to get it. The window comes back at every start until you upgrade. It sends nothing about you or your repositories.

gitseeker changes only the values, so your comments stay, and the file can be a link into your dotfiles. An edit counts from the next start.

## Your own keys and commands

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

## Diff styles

`v` chooses one, and gitseeker remembers it.

| Style | What it shows | Columns it needs |
|---|---|---|
| Side by side | both files, with bends between them | 100 |
| Margin | the new file, with the old code of each change beside it | 130 |
| Seam | one column that splits where lines were edited | 100 |
| One column | old lines above the new ones | any |

With less room you get one column. In a window narrower than 90 columns the code stands below the list, if there are 30 rows or more; `l` gives it the whole window. Conflicts need 110 columns. The bends are smooth curves in Rex, Ghostty, kitty and WezTerm, and made of characters in other terminals and in tmux.

## Themes

`V` shows each theme on your own screen as you move, and `enter` keeps it. `/` searches the names and descriptions, and `dark` or `light` finds all of that kind:

| | Themes |
|---|---|
| Like your terminal | Violet, light or dark |
| Made for Blood | Blood, Blood Moon, Bone (light) |
| Dark | Ayu, Catppuccin, Dracula, Everforest, GitHub Dark, Gruvbox, Kanagawa, Monokai, Night Owl, Nord, One Dark, Rosé Pine, Solarized Dark, Synthwave '84, Tokyo Night |
| Light | Catppuccin Latte, GitHub Light, Gruvbox Light, Rosé Pine Dawn, Solarized Light |

### Your own theme

Press `V`, go to the theme that comes closest, and press `e`. Type a name, and your editor opens a copy of it with every colour explained. Once you are back in gitseeker, you see your theme. On one of your own, `e` opens it again.

Each one is a file in `~/.config/gitseeker/themes`, and the name of the file is the name of the theme. You can also write it by hand, with only the colours you want to be different. This is a whole theme, `Evening.toml`:

```toml
from = "Nord"
accent = "#ff9e64"
```

The colours are `base`, `card`, `raised`, `select`, `text`, `muted`, `faint`, `accent`, `green`, `red`, `yellow`, `blue` and `cyan`. The backgrounds of changed lines are mixed from `green`, `red` and `blue`.
