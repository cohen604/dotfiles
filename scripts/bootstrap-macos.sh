#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd "$(dirname "$0")" && pwd)"
profile="$script_dir/profile.py"
link_configs=false
install_packages=true
install_extras=true

usage() {
  cat <<EOF
Usage: ${0##*/} [options] [group ...]

  --stow              Link the selected configs.
  --skip-brew         Skip Homebrew and its packages.
  --skip-extra-tools  Skip cargo-about and cargo-deny in the rust group.
EOF
}

find_brew() {
  if [[ -x /opt/homebrew/bin/brew ]]; then
    echo /opt/homebrew/bin/brew
  elif [[ -x /usr/local/bin/brew ]]; then
    echo /usr/local/bin/brew
  else
    command -v brew
  fi
}

setup_homebrew() {
  local brew_path installer directory
  if ! brew_path=$(find_brew); then
    echo "Installing Homebrew"
    installer=$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)
    NONINTERACTIVE=1 /bin/bash -c "$installer"
    brew_path=$(find_brew)
  fi

  eval "$("$brew_path" shellenv)"
  for directory in "$(brew --cellar)" "$(brew --cache)"; do
    if [[ -d "$directory" && ! -w "$directory" ]]; then
      echo "Warning: Homebrew cannot write to $directory" >&2
    fi
  done
}

install_cargo_tools() {
  if ! command -v rustup >/dev/null && command -v brew >/dev/null; then
    export PATH="$(brew --prefix rustup)/bin:$PATH"
  fi
  rustup run --install stable cargo install cargo-about cargo-deny
}

while (( $# )); do
  case "$1" in
    --stow) link_configs=true ;;
    --skip-brew) install_packages=false ;;
    --skip-extra-tools) install_extras=false ;;
    -h|--help) usage; exit 0 ;;
    -*) usage >&2; exit 2 ;;
    *) break ;;
  esac
  shift
done

if [[ "$(uname -s)" != Darwin ]]; then
  echo "This installer requires macOS." >&2
  exit 1
fi

python3 "$profile" plan "$@"

if [[ "$install_packages" == true ]]; then
  setup_homebrew
  python3 "$profile" install "$@"
fi

for group in "$@"; do
  if [[ "$group" == rust && "$install_extras" == true ]]; then
    install_cargo_tools
    break
  fi
done

if [[ "$link_configs" == true ]]; then
  python3 "$profile" stow "$@"
fi
