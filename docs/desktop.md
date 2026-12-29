# Corsair K70 on CachyOS

In desktop mode, left Alt sends Super (Cmd) and left Win sends Alt.
Caps Lock sends Esc in both desktop and gaming modes.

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
Run `just stow hyprland`. Add `require("dotfiles")` in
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
Super+Ctrl+S toggles the scratchpad.

In Hyprland desktop mode, use **Alt+2** for workspace 2 and **Alt+G** to
return to the `gaming` workspace where CachyOS puts fullscreen Steam games.
On the remapped K70, press **Left Win+2** and **Left Win+G**.

## Gaming mode

Press **Left Win+Left Alt+G** on the K70 and release all three keys.
Hyprland shows the selected mode briefly.

- **Gaming mode** restores left Alt and left Win to their labeled functions.
  Hyprland passes shortcuts such as Alt+1 and Alt+Q through to the game.
- Press the same keys again for **Desktop mode** to restore the swap and
  window shortcuts.

Both modes use the same running Kanata service. When upgrading from the
old config, reload Hyprland and run `systemctl --user restart kanata-k70.service`
once. On keyboards without Kanata, Win+Alt+G only toggles Hyprland passthrough.

## Automatic game settings

The optional `hyprland-games` group works independently of Win+Alt+G.

- Guild Wars 2 uses a software cursor with direct scanout off while focused
  to prevent flicker on hover. Switching away or closing it restores both settings.
- Steam games, Gamescope, Guild Wars 2, WoW, WoW Classic and windows marked
  as games share one performance profile hold. Closing the last game releases
  it. Check for a `performance` profile with `powerprofilesctl list`.
- The LG UltraGear uses fullscreen VRR and 10-bit sRGB. Hyprland switches
  to HDR when fullscreen content requests it.

Run `just check-stow cachyos hyprland-games` first. If you already have local
copies of the two Lua modules or the user service, compare them with
`hyprland-games/.config/` and move the originals aside before linking.

```sh
just bootstrap hyprland-games
systemctl --user daemon-reload
```

Add `require("games")` after `require("dotfiles")` in
`~/.config/hypr/hyprland.lua`. This replaces separate imports of
`config.game-performance` and `config.gw2-cursor` and any duplicate
UltraGear and `cm_auto_hdr` overrides. Verify and reload as above.
Hyprland starts and stops `hyprland-game-performance.service` on demand.

## LG ultrawide

The base overlay requests 10-bit color on CachyOS's `MONITOR1` (all unmatched
outputs if unset). The `hyprland-games` rule matches the LG by description
so it follows the display across ports. It uses `highres` to choose the
fastest rate at full resolution. On DisplayPort this UltraGear advertises
both 60 and 143.92 Hz as preferred at 3440×1440.

Run `just display` on the desktop after reloading. Expect 3440×1440 at
143.92 Hz and a 10-bit format such as `XRGB2101010` on DisplayPort.
VRR normally shows as inactive until a window goes fullscreen.
If the fastest mode is missing, check `hyprctl monitors` and the monitor's
input settings. HDMI can offer different rates.
