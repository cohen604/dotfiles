if [[ -d "$HOME/.docker/bin" ]]; then
  export PATH="$PATH:$HOME/.docker/bin"
fi

if [[ -x /opt/homebrew/bin/brew ]]; then
  eval "$(/opt/homebrew/bin/brew shellenv zsh)"
elif [[ -x /usr/local/bin/brew ]]; then
  eval "$(/usr/local/bin/brew shellenv zsh)"
fi

if [[ -r "$HOME/.config/zellij/init.zsh" ]]; then
  source "$HOME/.config/zellij/init.zsh"
fi
