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
  Dolphin, Firefox, Chrome and Podman. Add the keyboard and Hyprland
  groups separately below.

`just doctor` checks the default packages and links. `just update`
fast-forwards this checkout and runs the same checks. Both accept group names.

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

## Window shortcuts

Run `just stow hyprland` on CachyOS. Add `require("dotfiles")` last in
`~/.config/hypr/hyprland.lua`. Run `hyprctl reload` and `hyprctl configerrors`.
Remove that line and reload to undo. Keep the CachyOS Noctalia files in place.

Use left Win on the K70 with Kanata, or Option on the Mac.
On macOS, set Option+Space in Alfred and Option+Shift+V in your clipboard app.
AeroSpace uses accordion layouts for W and S.

| Keys | Action |
| --- | --- |
| H J K L | Focus left, down, up, right. Add Shift to move |
| 1–0 | Workspace 1–10. Add Shift to send without following |
| Enter, Space, T | WezTerm, launcher, Zed |
| B, V, E | Next split right, below, or flip the current split |
| F, Shift+Space, W, Q | Fullscreen, float, group, close |
| R | Resize with H J K L, then Esc or Enter |
| Shift+C | Reload |
| C, Shift+V, Shift+B | Calculator, clipboard history, browser |

On the K70, physical left Alt sends Super. C/V/S/T/W are available to apps.
Super+Ctrl+S toggles the scratchpad. Win+Alt+G toggles passthrough mode.

The overlay requests 10-bit color on CachyOS's `MONITOR1` (all unmatched
outputs if unset). Run `just display` after reloading. If the format stays
8-bit, try a lower advertised 3440x1440 refresh rate in `config/monitors.lua`.
No refresh rate or HDR mode is forced.
