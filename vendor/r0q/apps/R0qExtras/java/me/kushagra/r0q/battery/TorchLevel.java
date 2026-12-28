package me.kushagra.r0q.battery;

import android.content.ContentResolver;
import android.content.Context;
import android.database.ContentObserver;
import android.hardware.camera2.CameraManager;
import android.os.Handler;
import android.os.Looper;
import android.provider.Settings;
import android.util.Log;

import java.io.FileOutputStream;
import java.io.IOException;

/**
 * One UI's five flashlight levels. Samsung's camera HAL reports a torch strength maximum of 1 and always turns the
 * torch on at its weakest level, so this writes the level SystemUI stores (flashlight_brightness = level / 5) to the
 * flash driver whenever the torch turns on or the slider moves.
 */
final class TorchLevel extends CameraManager.TorchCallback {
    private static final String TAG = "R0qTorch";
    private static final String SETTING = "flashlight_brightness";
    private static final String NODE = "/sys/class/camera/flash/rear_flash";
    private static final int[] DRIVER_VALUES = {1001, 1002, 1004, 1006, 1009};
    private static final float DEFAULT = 0.6f;   // level 3
    private static final String REAR_CAMERA = "0";

    private final ContentResolver mResolver;
    private boolean mOn;

    private TorchLevel(ContentResolver resolver) {
        mResolver = resolver;
    }

    static void start(Context context) {
        try {
            Handler handler = new Handler(Looper.getMainLooper());
            TorchLevel torch = new TorchLevel(context.getContentResolver());
            context.getContentResolver().registerContentObserver(Settings.System.getUriFor(SETTING), false,
                    new ContentObserver(handler) {
                        @Override
                        public void onChange(boolean selfChange) {
                            torch.apply();
                        }
                    });
            context.getSystemService(CameraManager.class).registerTorchCallback(torch, handler);
        } catch (RuntimeException e) {
            Log.w(TAG, "start failed", e);
        }
    }

    @Override
    public void onTorchModeChanged(String cameraId, boolean enabled) {
        if (!REAR_CAMERA.equals(cameraId)) return;
        mOn = enabled;
        apply();
    }

    @Override
    public void onTorchModeUnavailable(String cameraId) {
        if (REAR_CAMERA.equals(cameraId)) mOn = false;
    }

    private void apply() {
        if (!mOn) return;
        int level = Math.round(Settings.System.getFloat(mResolver, SETTING, DEFAULT) * DRIVER_VALUES.length);
        level = Math.max(1, Math.min(DRIVER_VALUES.length, level));
        try (FileOutputStream out = new FileOutputStream(NODE)) {
            out.write(String.valueOf(DRIVER_VALUES[level - 1]).getBytes());
        } catch (IOException e) {
            Log.w(TAG, "level write failed", e);
        }
    }
}
