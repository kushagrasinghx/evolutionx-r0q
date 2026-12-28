#!/bin/bash
# Hide folders a phone build never installs (test suites, code for other chips, virtual devices) from the build's
# analysis, which otherwise needs more memory than this machine has. Undo with: prune.sh --undo
cd "$(dirname "$0")/../src" || exit 1
# hidden, but with the few parts the system needs (jsonlib, Compose motion values, aconfig demo flags) left visible
D=(test/cts-root art/build/sdk external/OpenCL-CTS external/igt-gpu-tools device/google/cuttlefish kernel/samsung)
for d in cts/*/ cts/libs/*/ platform_testing/*/ platform_testing/libraries/*/ development/samples/*/; do
  case $d in cts/libs/|cts/libs/json/|platform_testing/libraries/|platform_testing/libraries/motion/|*AconfigDemo/|*aconfig*) ;; *) D+=("${d%/}");; esac
done
for d in hardware/qcom-caf/{msm8953,msm8996,msm8998,sdm660,sdm845,sm8150,sm8250,sm8350,sm8450-6.6,sm8550,sm8650,sm8750}; do D+=("$d"); done
D+=(art/test/[0-9]*/)
for d in "${D[@]}"; do
  [ -d "$d" ] || { echo "no $d"; continue; }
  if [ "$1" = --undo ]; then rm -f "$d/.find-ignore"; else touch "$d/.find-ignore"; fi
done
