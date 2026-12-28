package me.kushagra.r0q.battery;

import android.app.Application;
import android.os.Handler;
import android.os.Looper;
import android.os.SystemProperties;
import android.provider.Settings;
import android.util.Log;

/** Persistent process: keeps Dolby attached and applies the flashlight level. */
public class R0qApp extends Application {
    private static final String TILES = "sysui_qs_tiles";
    private static final String TILE_ADDED = "persist.sys.r0q.dolby_tile_added";
    private static final long WATCHDOG_MS = 15_000;

    private Handler mHandler;

    @Override
    public void onCreate() {
        super.onCreate();
        DolbyController.apply();
        addTileOnce();
        TorchLevel.start(this);
        mHandler = new Handler(Looper.getMainLooper());
        mHandler.postDelayed(this::watchdog, WATCHDOG_MS);
    }

    private void watchdog() {
        DolbyController.check();
        mHandler.postDelayed(this::watchdog, WATCHDOG_MS);
    }

    /** Appends the Dolby tile to an existing Quick Settings list once, so removing it later sticks. */
    private void addTileOnce() {
        if (SystemProperties.getBoolean(TILE_ADDED, false)) return;
        try {
            String tiles = Settings.Secure.getString(getContentResolver(), TILES);
            if (tiles == null) return;   // SystemUI defaults; writing here would replace them
            if (!tiles.contains("DolbyTile")) {
                Settings.Secure.putString(getContentResolver(), TILES,
                        tiles + ",custom(" + getPackageName() + "/.DolbyTile)");
            }
            SystemProperties.set(TILE_ADDED, "true");
        } catch (RuntimeException e) {
            Log.w("R0qApp", "add tile", e);
        }
    }
}
