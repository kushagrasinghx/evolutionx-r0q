package me.kushagra.r0q.battery;

import android.media.audiofx.AudioEffect;
import android.os.SystemProperties;
import android.util.Log;

import java.util.UUID;

/**
 * Samsung Dolby Atmos (DAX3 in /vendor/lib64/soundfx/libswdap.so, S22 tuning /vendor/etc/dolby/dax-default.xml),
 * attached to the global output mix. One UI drives it from its own audioflinger; here a persistent process does.
 * Parameter 0 = profile: 0 Auto, 1 Movie, 2 Music, 3 Voice. -1 / unset = Dolby off (the default).
 */
final class DolbyController {
    private static final String TAG = "R0qDolby";
    static final String PROP_PROFILE = "persist.sys.r0q.dolby_profile";
    static final String PROP_LAST = "persist.sys.r0q.dolby_last";
    private static final UUID TYPE = UUID.fromString("ec7178ec-e5e1-4432-a3f4-4657e6795210");
    private static final UUID IMPL = UUID.fromString("9d4921da-8225-4f29-aefa-39537a04bcaa");
    private static final int PRIORITY = 1000;
    private static final int PARAM_PROFILE = 0;

    private static AudioEffect sFx;

    private DolbyController() {}

    static int profile() {
        return SystemProperties.getInt(PROP_PROFILE, -1);
    }

    static synchronized void apply() {
        try {
            int profile = profile();
            if (profile < 0) {
                if (sFx != null) {
                    sFx.setEnabled(false);
                    drop();
                }
                return;
            }
            if (sFx == null) sFx = new AudioEffect(TYPE, IMPL, PRIORITY, 0);
            sFx.setParameter(PARAM_PROFILE, profile);
            sFx.setEnabled(true);
        } catch (Throwable t) {
            Log.w(TAG, "apply failed", t);
            drop();
        }
    }

    /** Watchdog: recreate the effect if audioserver restarted or another client took control. */
    static synchronized void check() {
        if (profile() < 0) return;
        try {
            if (sFx != null && sFx.hasControl() && sFx.getEnabled()) return;
        } catch (Throwable t) {
            // dead handle
        }
        drop();
        apply();
    }

    static void setProfile(int profile) {
        SystemProperties.set(PROP_PROFILE, String.valueOf(profile));
        if (profile >= 0) SystemProperties.set(PROP_LAST, String.valueOf(profile));
        apply();
    }

    private static void drop() {
        if (sFx != null) {
            try {
                sFx.release();
            } catch (Throwable t) {
                // already gone
            }
        }
        sFx = null;
    }
}
