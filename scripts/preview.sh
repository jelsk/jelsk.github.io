#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

mode="${1:---serve}"
if (( $# > 1 )); then
  echo "Use one of --serve, --build or --drafts" >&2
  exit 2
fi
export JEKYLL_ENV=production
args=(serve --host 127.0.0.1 --port "${PORT:-8012}")
case "$mode" in
  --serve) ;;
  --build) args=(build) ;;
  --drafts) args+=(--drafts --future) ;;
  *) echo "Usage: $0 [--serve|--build|--drafts]" >&2; exit 2 ;;
esac
bundle check
exec bundle exec jekyll "${args[@]}" --plugins scripts/jekyll
