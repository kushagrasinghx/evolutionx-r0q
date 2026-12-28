#!/bin/bash
# Copy the phone folders (device/, vendor/) into src/. --back copies your edits in src/ to this repo, ready to commit.
set -euo pipefail
cd "$(dirname "$0")/.."
for t in device/samsung/r0q vendor/r0q; do
  if [ "${1:-}" = --back ]; then from=src/$t to=$t; else from=$t to=src/$t; fi
  [ -d "$from" ] || { echo "$from does not exist"; exit 1; }
  mkdir -p "$to"; rsync -a --delete --exclude=.git "$from/" "$to/"; echo "copied $from -> $to"
done
