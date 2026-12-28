package me.kushagra.r0q.battery;

import android.os.SystemProperties;

import java.util.Arrays;

/** One UI 8 battery protection modes. Stores the choice; init (r0q-battery.rc) writes it to the charger. */
public class ProtectionActivity extends ChoiceActivity {
    private static final String PROP = "persist.sys.r0q.batt_protect";
    private static final String[] VALUES = {"off", "basic", "80", "85", "90", "95"};
    private static final String[] LABELS = {
        "Off",
        "Basic – stop at 100%, resume below 95%",
        "Maximum – stop charging at 80%",
        "Maximum – stop charging at 85%",
        "Maximum – stop charging at 90%",
        "Maximum – stop charging at 95%",
    };

    @Override CharSequence title() { return "Battery protection"; }
    @Override CharSequence[] labels() { return LABELS; }
    @Override int selected() { return Math.max(0, Arrays.asList(VALUES).indexOf(SystemProperties.get(PROP, "off"))); }
    @Override void choose(int index) { SystemProperties.set(PROP, VALUES[index]); }
}
