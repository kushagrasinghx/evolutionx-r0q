package me.kushagra.r0q.battery;

import android.content.BroadcastReceiver;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.hardware.display.DisplayManager;
import android.provider.Settings;
import android.util.Log;

/** Boot-time display defaults: 120 Hz without tint shifts, and the device's own auto-brightness curve. */
public class BootReceiver extends BroadcastReceiver {
    private static final String TAG = "R0qBoot";
    private static final String TURBO = "com.google.android.apps.turbo";
    private static final String TURBO_BRIGHTNESS =
            "com.google.android.libraries.smartbattery.brightness.library.";

    @Override
    public void onReceive(Context context, Intent intent) {
        // Each Samsung panel mode has its own colour calibration, so any mode switch shifts the tint. Switching type
        // NONE makes the app-request range equal the primary range. It is kept in memory only: set it on every boot.
        try {
            context.getSystemService(DisplayManager.class)
                    .setRefreshRateSwitchingType(DisplayManager.SWITCHING_TYPE_NONE);
        } catch (RuntimeException e) {
            Log.w(TAG, "refresh rate switching type", e);
        }
        lockRefreshRateOnce(context);
        // Google Turbo would replace the One UI-like curve with a Pixel-trained one.
        disable(context, TURBO_BRIGHTNESS + "BootReceiver");
        disable(context, TURBO_BRIGHTNESS + "PhenotypeUpdatedReceiver");
    }

    /** First boot only (setting never written): 120 Hz min and peak. Later user changes are left alone. */
    private static void lockRefreshRateOnce(Context context) {
        try {
            if (Settings.System.getString(context.getContentResolver(), Settings.System.MIN_REFRESH_RATE) != null) {
                return;
            }
            Settings.System.putFloat(context.getContentResolver(), Settings.System.MIN_REFRESH_RATE, 120f);
            Settings.System.putFloat(context.getContentResolver(), Settings.System.PEAK_REFRESH_RATE, 120f);
        } catch (RuntimeException e) {
            Log.w(TAG, "refresh rate default", e);
        }
    }

    private static void disable(Context context, String receiver) {
        try {
            PackageManager pm = context.getPackageManager();
            ComponentName c = new ComponentName(TURBO, receiver);
            if (pm.getComponentEnabledSetting(c) != PackageManager.COMPONENT_ENABLED_STATE_DISABLED) {
                pm.setComponentEnabledSetting(c, PackageManager.COMPONENT_ENABLED_STATE_DISABLED,
                        PackageManager.DONT_KILL_APP);
            }
        } catch (RuntimeException e) {
            // Turbo not installed, or it renamed the receiver.
        }
    }
}
