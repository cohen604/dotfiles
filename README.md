# Dotfiles

Use Python 3, Just and GNU Stow. Run commands from the repo root.

## Preview

```sh
just plan macos
just plan cachyos
just plan cachyos browsers containers
just check-stow cachyos shell
just test
```

Plans combine [shared groups](profiles/shared.json) with [macOS](profiles/macos.json)
or [CachyOS](profiles/cachyos.json). Omit group names to preview the defaults.
`check-stow` checks your current home directory without changing it.

## Install and link

```sh
just install core shell browsers
just stow shell
```

Both commands detect the host and apply only the groups you name.
Review any Stow conflicts before moving existing files.

- **macOS** uses Homebrew and leaves Zsh and Antidote alone.
  Run `./scripts/bootstrap-macos.sh --help` for first-time setup.
- **CachyOS** uses pacman, with paru for AUR packages.
  The shell group links Zsh, Sheldon and Starship.

Without Just, use `python3 scripts/profile.py install` and
`python3 scripts/profile.py stow` to apply the defaults.

## Terminal and editor

WezTerm opens a Zsh login shell. Use Cmd+C/V on macOS or Super+C/V on Linux
to copy and paste. Selecting text leaves the clipboard alone.

Zellij is optional. Run `just install zellij`, then `just stow zellij`.
Start `zellij` for one shell or `zellij --layout dev` for two.
Press `Ctrl+G` for pane shortcuts, then `t` for tabs. Press `Ctrl+G` again to exit shortcuts.

Zed uses Vim mode and the Claude Code and Codex agents.
Keep credentials local.

The managed Zsh config reads optional aliases from
`~/.config/dotfiles-local/shell.zsh` and Zellij bindings from
`~/.config/dotfiles-local/sessions.kdl`. Restart the shell after edits.
