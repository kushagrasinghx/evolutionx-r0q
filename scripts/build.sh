#!/bin/bash
# Build the ROM (run through enter.sh): build.sh [target...]   default target: evolution
# Tuned for 15 GB RAM: the Soong analysis heap is capped and few heavy Java/link jobs run at once.
cd "$(dirname "$0")/../src" || exit 1
export GOMEMLIMIT=${GOMEMLIMIT:-22GiB} GOGC=${GOGC:-50} SKIP_ABI_CHECKS=true
# prune.sh hides test and other-device folders; anything missing that is really needed still fails when it is built.
export ALLOW_MISSING_DEPENDENCIES=true
export NINJA_HIGHMEM_NUM_JOBS=1
export _JAVA_OPTIONS="${_JAVA_OPTIONS:--Xmx4g}"
ccache -M 15G >/dev/null
. build/envsetup.sh >/dev/null
lunch "lineage_r0q-${RELEASE:-bp4a}-${VARIANT:-userdebug}" || exit 1
# Stop this build (only this one) if the disk gets below MIN_FREE_GB, so it can't fill the drive.
m -j"${JOBS:-4}" -k${KEEP_GOING:-0} "${@:-evolution}" &
pid=$!
while kill -0 $pid 2>/dev/null; do
  free=$(df --output=avail -BG . | tail -1 | tr -dc 0-9)
  if [ "$free" -lt "${MIN_FREE_GB:-10}" ]; then
    echo "BUILD STOPPED: only ${free} GB free"
    pkill -INT -x soong_ui
    wait $pid; exit 3
  fi
  sleep 5
done
wait $pid
rc=$?
[ $rc = 0 ] && echo "BUILD OK" || echo "BUILD FAILED ($rc)"
exit $rc
