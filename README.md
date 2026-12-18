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
just bootstrap core git shell terminal editor ai build
just doctor core git shell terminal editor ai build
```

`bootstrap` detects the host, installs the selected packages and links
their configs. For separate steps, use `just install` or `just stow` with
the group names. Resolve Stow conflicts before linking.

- **macOS** uses Homebrew and leaves Zsh and Antidote alone.
  See `./scripts/bootstrap-macos.sh --help` for a fresh Mac.
- **CachyOS** uses pacman, then paru for AUR packages. With Python 3,
  run `python3 scripts/profile.py bootstrap` for the defaults, including
  Dolphin, Firefox, Chrome and Podman. Set up the [K70, Hyprland shortcuts
  and 10-bit display](docs/desktop.md) separately.

`just doctor` checks the default packages and links. `just update`
fast-forwards this checkout and runs the same checks. Both accept group names.

## Existing Mac

Run `just check-stow macos` from the checkout that owns your links.
If AeroSpace and Neovim already point there, keep those links. Merging
changes what they load. Review Zed settings before moving your local file
aside and linking the editor group. WezTerm reads the linked
`~/.config/wezterm/wezterm.lua` before `~/.wezterm.lua`.

## Projects

`just projects` shows local Git status under `~/dev` without fetching.
See [private projects](docs/projects.md) for the desktop remote, offline work
and the later move to Forgejo.

For an optional remote session, install and link Zellij on the PC.
Run `ssh -t desktop zellij attach --create work` from the Mac.
Detach with `Ctrl+G`, then `w`, then `d`.

## Notes and files

`just install notes` installs Obsidian and Syncthing without pairing devices.
[Pair the two devices](https://docs.syncthing.net/intro/getting-started.html)
and share only the folders you choose, such as `~/.sync/vaults`,
`~/.sync/org` or `~/.sync/roam`. Avoid sharing all of `~/.sync` or `~/dev`.
Use one sync service per vault. Wait for sync to finish before switching.

## Languages

Select any of these groups as needed.

```sh
just install rust javascript go python
just stow javascript go
mise install
rustup toolchain install stable --profile default --component rust-analyzer
```

The mise defaults are Node 26 and Go latest. Project pins take precedence.
CachyOS Zsh activates mise. On Mac, add `eval "$(mise activate zsh)"` to
your local Zsh config if needed. Use `uv` for Python and each project's
own package manager for JavaScript.

## Terminal and editor

WezTerm opens a Zsh login shell. Use Cmd+C/V on macOS or Super+C/V on Linux
to copy and paste. Selecting text leaves the clipboard alone.

Zellij is optional. Run `just bootstrap zellij`.
Start `zellij` for one shell or `zellij --layout dev` for two.
Press `Ctrl+G` for panes, then `t` for tabs. Press `Ctrl+G` again to exit.

Zed uses Vim mode and the Claude Code and Codex agents.
Keep credentials local.

The managed Zsh config reads optional aliases from
`~/.config/dotfiles-local/shell.zsh` and Zellij bindings from
`~/.config/dotfiles-local/sessions.kdl`. Restart the shell after edits.
