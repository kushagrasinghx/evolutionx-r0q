#!/bin/bash
# aodstate.sh [true|false|keep]: turn AOD on for ~20 s with the low-power display property set as given; report display mode and sleep blockers; restore everything.
A=$(cd "$(dirname "$0")/../.." && pwd)/src/out/host/linux-x86/bin/adb
timeout 60 $A shell 'V='"${1:-keep}"'; [ "$(dumpsys telephony.registry | grep -cE "mCallState=[12]")" = 0 ] || { echo "on a call"; exit; }
o=$(settings get secure doze_always_on); e=$(settings get secure doze_enabled); P=$(getprop doze.display.supported); [ "$V" = keep ] || setprop doze.display.supported $V; T=$(date "+%m-%d %T.000")
settings put secure doze_always_on 1; settings put secure doze_enabled 1; input keyevent KEYCODE_WAKEUP; sleep 2; input keyevent KEYCODE_SLEEP; sleep 13
echo "prop=$(getprop doze.display.supported)"; dumpsys power | grep -oE "mWakefulness=[A-Z][a-z]+"; dumpsys display | grep -oE "^ *mScreenState=.*|mGlobalDisplayState=[A-Z_]+" | sort -u; dumpsys SurfaceFlinger | grep -E "powerMode=|renderRate=" | head -2; dumpsys power | grep -E "ref count=[1-9]"
logcat -d -b kernel,main,system -T "$T" | grep -aiE "HLPM|alpm|LP1|LP2|ss_panel_lpm|setPowerMode|power mode|vrr: VRR|DozeMachine|display_state|panel_lpm|aod" | grep -v "avc:" | cut -c7-170 | sort -u -k4 | tail -26
input keyevent KEYCODE_WAKEUP; sleep 1; settings put secure doze_enabled $e; settings put secure doze_always_on $o; setprop doze.display.supported "$P"; echo "restored: $(settings get secure doze_always_on) $(settings get secure doze_enabled) [$(getprop doze.display.supported)]"; dumpsys power | grep -oE "mWakefulness=[A-Z][a-z]+"; dumpsys SurfaceFlinger | grep -m1 powerMode='
