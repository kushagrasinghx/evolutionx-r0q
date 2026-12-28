package me.kushagra.r0q.battery;

/** Dolby Atmos picker: Settings > Sound, and long-press on the Quick Settings tile. */
public class DolbyActivity extends ChoiceActivity {
    static final String[] LABELS = {"Off", "Auto", "Movie", "Music", "Voice"};

    @Override CharSequence title() { return "Dolby Atmos"; }
    @Override CharSequence[] labels() { return LABELS; }

    @Override
    int selected() {
        int i = DolbyController.profile() + 1;   // -1 (off) is the first entry
        return i >= 0 && i < LABELS.length ? i : 0;
    }

    @Override void choose(int index) { DolbyController.setProfile(index - 1); }
}
