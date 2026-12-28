#!/bin/bash
# Build single output files from the existing build plan, without re-planning (run through enter.sh).
cd "$(dirname "$0")/../src" || exit 1
export JAVA_HOME=$PWD/prebuilts/jdk/jdk21/linux-x86
export TMPDIR=$PWD/out/soong/.temp OUT_DIR=out PATH=$JAVA_HOME/bin:$PWD/prebuilts/build-tools/path/linux-x86:$PWD/prebuilts/build-tools/linux-x86/bin:/usr/bin:/bin
exec prebuilts/build-tools/linux-x86/bin/ninja -w dupbuild=warn -f out/combined-lineage_r0q.ninja -j4 "$@"
