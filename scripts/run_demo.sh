#!/usr/bin/env bash
set -euo pipefail
PROJECT=${1:-demo}
BRIEF_FILE=${2:-data/samples/briefs/demo.txt}
if [ ! -f "$BRIEF_FILE" ]; then
  echo "Brief file not found: $BRIEF_FILE" >&2
  exit 1
fi
BRIEF=$(cat "$BRIEF_FILE")
python -m app.cli.main start "$PROJECT" "$BRIEF"
python -m app.cli.main approve-prd "$PROJECT"
python -m app.cli.main continue-hld "$PROJECT" "$BRIEF"
python -m app.cli.main export "$PROJECT"
python -m app.cli.main status "$PROJECT"
