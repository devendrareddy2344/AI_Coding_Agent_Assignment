#!/usr/bin/env bash
set -euo pipefail

# Usage: ./publish_to_github.sh <remote-or-gh-repo>
# Examples:
# ./publish_to_github.sh https://github.com/user/repo.git
# ./publish_to_github.sh user/repo   (uses gh to create the repo if available)

ARG=${1:-}
if [ -z "$ARG" ]; then
  echo "Usage: $0 <git-remote-url or gh-repo (user/repo)>"
  exit 1
fi

# If gh CLI exists and a gh-style name (user/repo) was provided, prefer creating via gh
if command -v gh >/dev/null 2>&1 && [[ "$ARG" == *"/"* ]] && [[ ! "$ARG" =~ ^https?:// ]]; then
  echo "Creating GitHub repo via gh: $ARG"
  gh repo create "$ARG" --public --source=. --remote=origin --push
  exit 0
fi

# Otherwise assume a remote git URL was provided
REMOTE_URL="$ARG"

echo "Initializing local git repository and pushing to: $REMOTE_URL"
if [ ! -d .git ]; then
  git init
fi

git add --all
if git rev-parse --verify HEAD >/dev/null 2>&1; then
  git commit -m "chore: update" || true
else
  git commit -m "chore: initial commit"
fi

git remote remove origin 2>/dev/null || true
git remote add origin "$REMOTE_URL"
git branch -M main || true

git push -u origin main

echo "Pushed to $REMOTE_URL"
