# Dotfiles

This repo is organized for GNU Stow. Each top-level directory is a stow
package whose contents are linked relative to `$HOME`.

## Bootstrap

On a new macOS machine:

```sh
./scripts/bootstrap-macos.sh --stow
```

The script installs Homebrew if needed, runs `brew bundle` against
`Brewfile`, installs non-Brew user tools, and optionally stows all config
packages:

- `aerospace`
- `nvim`
- `starship`
- `wezterm`
- `zellij`
- `zsh`

Current package inventory covered by the repo:

- Homebrew: 191 installed formulae total on this machine, represented by the
  requested formulae, taps, casks, Go package, Krew plugin, and npm package in
  `Brewfile`.
- Casks: `aerospace`, `codex`, `dbeaver-community`, `localsend`, `maccy`,
  `mitmproxy`, `wezterm@nightly`, plus `font-iosevka-term-nerd-font` for the
  prompt and terminal icons.
- Cargo tools: `cargo-about`, `cargo-deny`, `cargo-nextest`, and `uv`.
- Krew plugins: `neat`. Krew itself is installed with Homebrew.
- Go tools: `github.com/google/pprof`.

Machine-local state that is intentionally not managed:

- shell history, completion dumps, and sessions
- credentials and app login state
- `.nvm` Node versions
- `.cargo`, `.deno`, `.krew`, and package-manager caches
- local source checkouts such as `~/dev/Odin`
- the local Servo checkout that provided the Cargo `crown` binary

If Homebrew reports that `/opt/homebrew/Cellar` or
`~/Library/Caches/Homebrew` is not writable, fix ownership before running the
bootstrap:

```sh
sudo chown -R "$USER" /opt/homebrew/Cellar "$HOME/Library/Caches/Homebrew"
```

## WezTerm and Zellij

WezTerm starts a login zsh and then attaches to the Zellij `main` session. The
login shell loads `.zprofile` first, so Zellij and its panes inherit Homebrew's
`PATH`. WezTerm owns the native macOS window and Zellij owns development
sessions, tabs, and panes. Closing the WezTerm window detaches from Zellij
rather than terminating the session.

Zellij starts in locked mode so terminal applications receive their normal
keybindings. `Alt-q` opens a Vim-style Pane mode; `Ctrl-g` is an alternate
leader. The bottom bar then shows the available pane actions. Navigation stays
in Pane mode, while one-shot actions return to locked mode automatically:

| Shortcut | Action |
| --- | --- |
| `Alt-h` / `Alt-l` | Previous / next tab directly from locked mode |
| `Alt-q`, then `h/j/k/l` | Move between panes and keep the hints open |
| `Alt-q`, then `n` | Open an automatically placed pane |
| `Alt-q`, then `v` / `s` | Split right / split down |
| `Alt-q`, then `f` | Toggle floating panes |
| `Alt-q`, then `z` / `Z` | Zoom with bars / zoom without bars |
| `Alt-q`, then `x` | Close the focused pane |
| `Alt-q`, then `c` | Rename the focused pane |
| `Alt-q`, then `t` | Tab mode (`n` new, `x` close, `h/l` navigate, `r` rename) |
| `Alt-q`, then `r` | Resize mode (`h/j/k/l`; uppercase shrinks; `Esc` exits) |
| `Alt-q`, then `m` | Move mode (`h/j/k/l`; `Esc` exits) |
| `Alt-q`, then `b` | Scrollback mode (Vim movement; `/` searches; `Esc` exits) |
| `Alt-q`, then `w`, then `w` | Open the session manager |
| `Alt-q`, then `0` | Switch to the `main` session |
| `Alt-q`, then `1/2/3` | Switch to locally configured project sessions |

`Cmd-t`, `Cmd-Shift-[` / `Cmd-Shift-]`, and `Cmd-0/1/2/3` are forwarded by
WezTerm to their corresponding Zellij actions. New repository sessions use the
`dev` layout rooted at the repository. Its `code` tab opens Neovim on the left
and Codex on the right; its `git` tab opens Lazygit. Application panes launch
through login zsh before replacing it with the application, and dynamically
created shell panes use the same login-shell behavior. Both paths load
`.zprofile` and `.zshrc` even when the Zellij server has an older environment.

## Private settings

Keep machine-specific settings in `~/.config/dotfiles-local/` outside the
Stow tree. Zsh reads `shell.zsh` there for optional paths, functions and
aliases. Store private Zellij Pane-mode bindings in `sessions.kdl` in the
same directory. A binding for one project might look like this.

```kdl
bind "1" {
    SwitchSession {
        name "example"
        layout "dev"
        cwd "/absolute/path/to/project"
    }
    SwitchToMode "Locked"
}
```

Zsh combines the shared config and optional bindings in a user-only runtime
file under `${XDG_CACHE_HOME:-~/.cache}/dotfiles-zellij/`. Start a new login
shell after editing either file. Keep the runtime file out of version control.

## Zsh

The live zsh setup maps to these managed files:

- `zsh/.zshrc`
- `zsh/.zshenv`
- `zsh/.zprofile`
- `zsh/.config/sheldon/plugins.toml`
- `starship/.config/starship.toml`

Do not stow generated or machine-local zsh state:

- `.oh-my-zsh`
- `.nvm`
- `.cargo`
- `.deno`
- `.krew`
- `.zcompdump*`
- `.zsh_history`
- `.zsh_sessions`

If the target machine already has real files at `~/.zshrc`, `~/.zshenv`,
`~/.zprofile`, or `~/.config/sheldon/plugins.toml`, move those aside before
running stow.

To stow only the shell packages manually:

```sh
stow -d "$PWD" -t "$HOME" zsh starship
```
