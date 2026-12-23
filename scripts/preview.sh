#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
port="${PORT:-8012}"
bundle check
exec bundle exec jekyll serve --host 127.0.0.1 --port "$port" --future
