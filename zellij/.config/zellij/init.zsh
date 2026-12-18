() {
  emulate -L zsh
  local base="$HOME/.config/zellij/config.kdl"
  local bindings="$HOME/.config/dotfiles-local/sessions.kdl"
  local cache="${XDG_CACHE_HOME:-$HOME/.cache}/dotfiles-zellij"
  local config="$cache/config.kdl"

  if [[ -n "$ZELLIJ_CONFIG_FILE" && "$ZELLIJ_CONFIG_FILE" != "$config" ]]; then
    return 0
  fi
  if [[ ! -r "$base" || ! -r "$bindings" ]]; then
    unset ZELLIJ_CONFIG_FILE
    return 0
  fi

  if [[ ! -f "$config" || "$base" -nt "$config" || "$bindings" -nt "$config" ]]; then
    mkdir -p -m 700 "$cache" || return 1
    local tmp
    tmp=$(mktemp "$cache/config.XXXXXXXX") || return 1
    sed "/LOCAL_SESSION_BINDINGS/r $bindings" "$base" > "$tmp" || return 1
    mv -f "$tmp" "$config" || return 1
  fi
  export ZELLIJ_CONFIG_FILE="$config"
}
