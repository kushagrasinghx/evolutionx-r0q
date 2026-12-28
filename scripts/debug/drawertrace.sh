#!/bin/bash
# drawertrace.sh OUT: trace the app drawer opening and closing 3 times (swipe up, then down) (~7 s) with atrace. Phone must be unlocked and untouched.
A=$(cd "$(dirname "$0")/../.." && pwd)/src/out/host/linux-x86/bin/adb
[ "$(timeout 8 $A shell 'dumpsys telephony.registry | grep -cE "mCallState=[12]"' | tr -d '\r')" = 0 ] || { echo "on a call, stopping"; exit 3; }
timeout 45 $A shell 'input keyevent KEYCODE_WAKEUP; input keyevent KEYCODE_HOME; sleep 1; dumpsys gfxinfo com.google.android.apps.nexuslauncher reset >/dev/null
(sleep 1; for i in 1 2 3; do input swipe 540 1700 540 600 150; sleep 0.8; input swipe 540 700 540 1900 150; sleep 0.8; done) &
atrace -b 65536 -t 6 gfx view sched freq > /data/local/tmp/drawer.txt 2>&1; wait
dumpsys gfxinfo com.google.android.apps.nexuslauncher | grep -E "Total frames|Janky frames:|Slow UI|Slow issue|50th|90th" | grep -v gpu; ls -la /data/local/tmp/drawer.txt; pidof com.android.systemui; pidof surfaceflinger'
timeout 40 $A pull /data/local/tmp/drawer.txt "$1" | cut -c1-90; $A shell rm -f /data/local/tmp/drawer.txt
