#!/usr/bin/env bash
set -euo pipefail

root=$1
if [[ ! -d "$root" ]]; then
  echo "No project directory at $root" >&2
  exit 1
fi

for repo in "$root"/*; do
  [[ -e "$repo/.git" && ! -L "$repo" ]] || continue
  if ! status=$(git --no-optional-locks -C "$repo" status --porcelain --branch); then
    echo "${repo##*/}  status unavailable" >&2
    continue
  fi
  read -r _ branch <<< "$status"
  changes=""
  if [[ "$status" == *$'\n'* ]]; then
    changes="  (uncommitted)"
  fi
  printf '%-24s %s%s\n' "${repo##*/}" "$branch" "$changes"
done
