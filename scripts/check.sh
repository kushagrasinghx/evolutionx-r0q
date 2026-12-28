#!/bin/bash
# Analysis-only pass; prints just the errors.
cd "$(dirname "$0")/.."
# wait for the whole analysis, including Make
CNAME=evox-build scripts/enter.sh "$PWD/scripts/build.sh" "${@:-nothing}" > logs/nothing.log 2>&1; echo "rc=$?"
grep -nE "^error|error:|panic|<-- prev|^ *\"|BUILD (OK|FAILED|STOPPED)|\.mk:[0-9]+:" logs/nothing.log | grep -v "warning:" | cut -c1-420 | head -${N:-60}
