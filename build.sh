#!/bin/bash
# Build the ROM. The finished zip is printed at the end; progress is in logs/build.log. JOBS=8 ./build.sh for a bigger PC.
cd "$(dirname "$0")"; mkdir -p logs docker/home ccache
[ -d src/vendor/samsung/r0q ] || { echo "Run ./setup.sh first."; exit 1; }
[ -f logs/build.log ] && mv logs/build.log logs/build.prev.log
echo "Building... follow it with: tail -f logs/build.log"
JOBS=${JOBS:-4} CNAME=evox-build scripts/enter.sh "$PWD/scripts/build.sh" "$@" > logs/build.log 2>&1; rc=$?
if [ $rc = 0 ]; then echo "Done:"; ls -t src/out/target/product/r0q/EvolutionX-*.zip | head -1
else echo "The build failed. First errors:"; python3 scripts/failures.py | head -40; tail -5 logs/build.log; fi
exit $rc
