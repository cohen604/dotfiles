# Corsair K70 on CachyOS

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

Use the existing CachyOS Noctalia v4 or v5 Lua configuration.
Run `just stow hyprland`. Add `require("dotfiles")` last in
`~/.config/hypr/hyprland.lua`, after the CachyOS modules.

```sh
Hyprland --verify-config && hyprctl reload && hyprctl configerrors
```

Remove the added line and reload to undo. Do not put Lua in `hyprland.conf`.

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

## LG ultrawide

The overlay requests 10-bit color on CachyOS's `MONITOR1` (all unmatched
outputs if unset). Run `just display` after reloading. If the format stays
8-bit, try a lower advertised 3440x1440 refresh rate in `config/monitors.lua`.
No refresh rate or HDR mode is forced.
