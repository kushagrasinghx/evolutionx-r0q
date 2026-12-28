#!/bin/bash
# Download / update the Evolution X source into src/ (run through enter.sh).
# Default: the exact versions this ROM was built with (manifests/pinned.xml). --latest: the newest Evolution X code.
set -uo pipefail
R=$(cd "$(dirname "$0")/.." && pwd); mkdir -p "$R/src"; cd "$R/src" || exit 1
git config --global user.name  >/dev/null || git config --global user.name "r0q builder"
git config --global user.email >/dev/null || git config --global user.email "builder@localhost"
git config --global color.ui false; git lfs install --skip-repo >/dev/null
[ -d .repo/manifests ] || repo init -u https://github.com/Evolution-X/manifest -b bka --git-lfs --depth=1 --no-clone-bundle </dev/null || exit 1
mkdir -p .repo/local_manifests; M=()
if [ "${1:-}" = --latest ]; then
  cp "$R/manifests/r0q.xml" .repo/local_manifests/r0q.xml
else
  rm -f .repo/local_manifests/r0q.xml            # the pinned list already includes these projects
  cp "$R/manifests/pinned.xml" .repo/manifests/r0q-pinned.xml; M=(-m r0q-pinned.xml)
fi
for try in 1 2 3 4 5 6; do   # Google's server limits big downloads, so retry
  echo "=== download attempt $try $(date +%T)"
  repo sync "${M[@]}" -c -j$((try<3?8:4)) --no-tags --no-clone-bundle --force-sync --optimized-fetch ${SYNC_ONLY:-} && { echo "SYNC OK $(date +%T)"; exit 0; }
  sleep 20
done
echo "SYNC FAILED"; exit 1
