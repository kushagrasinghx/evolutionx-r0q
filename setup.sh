#!/bin/bash
# Prepare everything needed to build the ROM. Safe to run again: it continues where it stopped, and updates the source.
#   ./setup.sh            the exact source versions this ROM was tested with (recommended)
#   ./setup.sh --latest   the newest Evolution X source (patches may need fixing)
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p logs docker/home
say(){ printf '\n\033[1;36m== %s\033[0m\n' "$*"; }
for t in podman git rsync python3; do command -v $t >/dev/null || { echo "Please install '$t' first."; exit 1; }; done
mem=$(awk '/MemTotal|SwapTotal/{s+=$2} END{print int(s/1048576)}' /proc/meminfo)
[ "$mem" -ge 36 ] || echo "Note: you have ${mem} GB of memory + swap. Building needs about 40 GB in total, so add a swap file first (docs/BUILDING.md)."
if [ ! -d src/.repo ]; then
  free=$(df --output=avail -BG . | tail -1 | tr -dc 0-9)
  [ "$free" -ge 250 ] || { echo "Only ${free} GB free here. The source and the build need about 250 GB."; [ "${FORCE:-}" = 1 ] || { echo "Run with FORCE=1 to continue anyway."; exit 1; }; }
fi
say "1/5 Preparing the build container"; podman build -q -t evox-build:24.04 docker
say "2/5 Downloading the source (this takes hours the first time)"
[ -d src/build/soong ] && scripts/apply-patches.sh --undo
scripts/enter.sh "$PWD/scripts/sync.sh" "$@"
say "3/5 Adding the Galaxy S22 files"; scripts/copy-trees.sh
say "4/5 Adding Samsung's driver files"; scripts/get-blobs.sh
say "5/5 Applying the fixes"; scripts/apply-patches.sh
say "Ready. Start the build with: ./build.sh"
