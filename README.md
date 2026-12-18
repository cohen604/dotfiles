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

## Corsair K70 on CachyOS

Left Alt sends Super (Cmd), left Win sends Alt, and Caps Lock sends Esc.
Esc, Ctrl, Shift and right Alt keep their usual behavior.

The optional `keyboard` group uses a user service. Members of the `kanata`
group can read the K70 and send virtual input.

```sh
just install keyboard
just stow keyboard
kanata --check --cfg ~/.config/kanata/kanata.kbd
sudo groupadd --system --force kanata
sudo usermod -aG kanata "$USER"
sudo install -Dm644 linux/udev/99-kanata-k70.rules /etc/udev/rules.d/99-kanata-k70.rules
```

Reboot and run `ls -lL /dev/input/kanata-k70 /dev/uinput`.
If both devices show group `kanata`, run
`systemctl --user enable --now kanata-k70.service`.

Press left Ctrl+Space+Esc to stop remapping.
To disable it, run `systemctl --user disable --now kanata-k70.service`.
