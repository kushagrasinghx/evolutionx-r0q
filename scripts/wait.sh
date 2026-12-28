#!/bin/bash
# Wait until the build ends, or [seconds] pass; then show progress and failures so far.
cd "$(dirname "$0")/.."; end=$((SECONDS+${1:-580}))
sleep 5; while [ $SECONDS -lt $end ]; do podman ps --format '{{.Names}}' | grep -q evox-build || { echo "== build ended"; break; }; sleep 5; done
tail -c 500 logs/build.log | tail -4 | cut -c1-300; echo "failures: $(grep -c '^FAILED' logs/build.log)"; grep '^FAILED' logs/build.log | cut -c1-200 | tail -${N:-15}
free -g | awk 'NR>1{print $1,$3"/"$2}' | tr '\n' ' '; df -h . | tail -1
