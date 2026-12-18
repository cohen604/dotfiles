#!/usr/bin/env bash
set -euo pipefail

name=$1
branch=$2
if [[ ! "$name" =~ ^[a-zA-Z0-9][a-zA-Z0-9._-]*$ || "$name" == *.git ]]; then
  echo "Use a project name without a path or .git suffix." >&2
  exit 1
fi
git check-ref-format --branch "$branch" >/dev/null

umask 077
repo="$HOME/git/$name.git"
mkdir -p "$HOME/git"
mkdir "$repo"
git init --bare --initial-branch="$branch" "$repo"
