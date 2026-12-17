# Zellij needs literal paths in SwitchSession and default_shell. Keep those
# and the optional per-machine bindings outside the shared Stow directory.
() {
  emulate -L zsh
  local dir="$HOME/.config/zellij"
  local base="$dir/config.kdl" bindings="$HOME/.config/dotfiles-local/sessions.kdl"
  local cache="${XDG_CACHE_HOME:-$HOME/.cache}/dotfiles-zellij"
  local config="$cache/config.kdl" tmp shell_path line
  [[ -z "$ZELLIJ_CONFIG_FILE" || "$ZELLIJ_CONFIG_FILE" == "$config" ]] || return 0
  [[ -r "$base" && -x "$dir/login-shell" ]] || return 0

  if [[ ! -f "$config" || "$base" -nt "$config" || "$dir/init.zsh" -nt "$config" ||
        "$bindings" -nt "$config" || "$HOME/.config/dotfiles-local" -nt "$config" ||
        ( ! -r "$bindings" && "$(<"$config")" == *'// Private sessions'* ) ]]; then
    mkdir -p -m 700 "$cache" || return 1
    tmp=$(mktemp "$cache/config.XXXXXXXX") || return 1
    shell_path=${dir//\\/\\\\}/login-shell
    shell_path=${shell_path//\"/\\\"}
    {
      while IFS= read -r line; do
        if [[ "$line" == *'// LOCAL_SESSION_BINDINGS' ]]; then
          if [[ -r "$bindings" ]]; then
            print -r -- '        // Private sessions'
            print -r -- "$(<"$bindings")"
          fi
        else
          print -r -- "$line"
        fi
      done < "$base"
      print -r -- "default_shell \"$shell_path\""
    } > "$tmp" && mv -f "$tmp" "$config" || return 1
  fi
  export ZELLIJ_CONFIG_FILE="$config"
}
