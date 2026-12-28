#!/bin/bash
# Collect the phone's own files (drivers, camera, sound, ...) and put them in src/vendor/samsung/r0q.
# They belong to Samsung / Qualcomm, so they are downloaded from public collections instead of being stored here.
set -euo pipefail
cd "$(dirname "$0")/.."; mkdir -p firmware logs
get(){ # NAME URL COMMIT
  [ "$(git -C "firmware/$1" rev-parse HEAD 2>/dev/null)" = "$3" ] && [ -d "firmware/$1/proprietary" ] && { echo "already have $1"; return; }
  echo "downloading $1 ..."; git init -q "firmware/$1"
  git -C "firmware/$1" fetch -q --depth 1 "$2" "$3"; git -C "firmware/$1" checkout -q --force FETCH_HEAD
}
get yoro-r0q https://github.com/yoro1836/android_vendor_samsung_r0q 81634e38abbdc159712546da8a2e3b67c84847a8
get gts8wifi https://github.com/samsung-sm8450-dev/proprietary_vendor_samsung_gts8wifi 87ed98044793081f502ad8c653dc42a970812bf4
rm -rf firmware/r0q-dump
python3 scripts/assemble-blobs.py device/samsung/r0q/proprietary-files.txt firmware/r0q-dump firmware/yoro-r0q/proprietary firmware/gts8wifi/proprietary
if [ -s firmware/r0q-dump-report.tsv ] && grep -q . firmware/r0q-dump-report.tsv; then
  echo "Some files are missing or changed:"; cat firmware/r0q-dump-report.tsv; exit 1
fi
rm -rf src/vendor/samsung/r0q
CNAME=evox-extract WD=$PWD/src/device/samsung/r0q scripts/enter.sh ./extract-files.py --keep-dump "$PWD/firmware/r0q-dump" > logs/extract.log 2>&1 || true
[ -f src/vendor/samsung/r0q/r0q-vendor.mk ] ||
  { grep -aE "expected to have|not found in source|Error|failed" logs/extract.log | tail -20; echo "Extraction failed, see logs/extract.log"; exit 1; }
echo "phone files ready in src/vendor/samsung/r0q"
