typeset -U path PATH

path_prepend() {
  local dir
  for dir in "$@"; do
    [[ -d "$dir" ]] && path=("$dir" "${path[@]}")
  done
  return 0
}

path_prepend \
  "$HOME/dev/Odin" \
  "${KREW_ROOT:-$HOME/.krew}/bin" \
  "$HOME/go/bin" \
  "$HOME/.local/bin" \
  "$HOME/.deno/bin"

export EDITOR="nvim"

HISTFILE="$HOME/.zsh_history"
HISTSIZE=100000
SAVEHIST=$HISTSIZE
setopt extended_history share_history hist_ignore_all_dups hist_ignore_space hist_reduce_blanks hist_verify

if [[ "$OSTYPE" == linux* ]] && command -v sheldon >/dev/null 2>&1; then
  eval "$(sheldon source)"
fi

if ! (( $+functions[compdef] )); then
  autoload -Uz compinit
  compinit
fi

command -v nvim >/dev/null 2>&1 && alias vim='nvim'
alias siz='source ~/.zshrc'
alias viz='vim ~/.zshrc'
command -v fd >/dev/null 2>&1 && alias f='fd'
if command -v eza >/dev/null 2>&1; then
  alias ls='eza --icons'
  alias ll='eza -l --icons --git'
fi
command -v bat >/dev/null 2>&1 && alias cat='bat'
command -v rg >/dev/null 2>&1 && alias grep='rg'

alias gst='git status'
alias gc='git commit'
alias gsm='git switch main'
alias gp='git pull'
alias gpp='git push'
alias gca='git commit --amend'
alias grm='git rebase -i origin/main'

if command -v atuin >/dev/null 2>&1; then
  eval "$(atuin init zsh)"
fi

if command -v starship >/dev/null 2>&1; then
  eval "$(starship init zsh)"
fi

export PNPM_HOME="${PNPM_HOME:-${XDG_DATA_HOME:-$HOME/.local/share}/pnpm}"
path_prepend "$PNPM_HOME" "$PNPM_HOME/bin"

if command -v mise >/dev/null 2>&1; then
  eval "$(mise activate zsh)"
fi

if [[ -r "$HOME/.config/dotfiles-local/shell.zsh" ]]; then
  source "$HOME/.config/dotfiles-local/shell.zsh"
fi

if [[ -r "$HOME/.config/zellij/init.zsh" ]]; then
  source "$HOME/.config/zellij/init.zsh"
fi
