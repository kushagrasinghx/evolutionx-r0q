#!/bin/bash
# shadetrace.sh OUT: trace the notification shade opening and closing 3 times (~7 s) with atrace. Phone must be unlocked and untouched.
A=$(cd "$(dirname "$0")/../.." && pwd)/src/out/host/linux-x86/bin/adb
[ "$(timeout 8 $A shell 'dumpsys telephony.registry | grep -cE "mCallState=[12]"' | tr -d '\r')" = 0 ] || { echo "on a call, stopping"; exit 3; }
timeout 45 $A shell 'input keyevent KEYCODE_WAKEUP; input keyevent KEYCODE_HOME; sleep 1; dumpsys gfxinfo com.android.systemui reset >/dev/null
(sleep 1; for i in 1 2 3; do cmd statusbar expand-notifications; sleep 0.8; cmd statusbar collapse; sleep 0.8; done) &
atrace -b 65536 -t 6 gfx view sched freq > /data/local/tmp/shade.txt 2>&1; wait
dumpsys gfxinfo com.android.systemui | grep -E "Total frames|Janky frames:|Slow UI|Slow issue|50th|90th" | grep -v gpu; ls -la /data/local/tmp/shade.txt; pidof com.android.systemui; pidof surfaceflinger'
timeout 40 $A pull /data/local/tmp/shade.txt "$1" | cut -c1-90; $A shell rm -f /data/local/tmp/shade.txt
