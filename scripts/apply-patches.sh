#!/bin/bash
# Apply vendor/r0q/patches/<project>/*.patch to src/. Safe to re-run: skips patches already applied. --undo removes them.
set -uo pipefail
cd "$(dirname "$0")/../src" || exit 1
declare -A DIR=([build_soong]=build/soong [hardware_interfaces]=hardware/interfaces [system_core]=system/core
  [frameworks_base]=frameworks/base [frameworks_opt_telephony]=frameworks/opt/telephony
  [packages_services_Telecomm]=packages/services/Telecomm [packages_apps_PhhIms]=packages/apps/PhhIms
  [kernel_samsung_sm8450]=kernel/samsung/sm8450 [hardware_qcom-caf_common]=hardware/qcom-caf/common [vendor_gms]=vendor/gms)
rc=0; undo=${1:-}
[ "$undo" = --undo ] || "$PWD/../scripts/prune.sh"   # hide folders this phone never uses, so the build needs less memory
for d in "$PWD"/../vendor/r0q/patches/*/; do
  p=$(basename "$d"); t=${DIR[$p]:-}
  [ -n "$t" ] && [ -d "$t" ] || { [ "$undo" = --undo ] || { echo "SKIP $p (not downloaded)"; rc=1; }; continue; }
  L=("$d"*.patch); [ "$undo" = --undo ] && mapfile -t L < <(printf '%s\n' "${L[@]}" | sort -r)
  for f in "${L[@]}"; do n=$p/$(basename "$f")
    if git -C "$t" apply --check --reverse "$f" 2>/dev/null; then
      if [ "$undo" = --undo ]; then git -C "$t" apply --reverse "$f" && echo "removed  $n"; else echo "already  $n"; fi
    elif [ "$undo" = --undo ]; then :
    elif git -C "$t" apply --check "$f" 2>/dev/null && git -C "$t" apply "$f"; then echo "applied  $n"
    else echo "FAILED   $n"; rc=1; fi
  done
done
exit $rc
