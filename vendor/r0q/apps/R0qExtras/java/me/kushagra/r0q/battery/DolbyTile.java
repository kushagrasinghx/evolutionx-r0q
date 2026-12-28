package me.kushagra.r0q.battery;

import android.os.SystemProperties;
import android.service.quicksettings.Tile;
import android.service.quicksettings.TileService;

/** Quick Settings tile: tap toggles Off and the last profile (default Auto). */
public class DolbyTile extends TileService {
    @Override
    public void onStartListening() {
        update();
    }

    @Override
    public void onClick() {
        DolbyController.setProfile(DolbyController.profile() >= 0
                ? -1 : SystemProperties.getInt(DolbyController.PROP_LAST, 0));
        update();
    }

    private void update() {
        Tile tile = getQsTile();
        if (tile == null) return;
        int i = DolbyController.profile() + 1;
        if (i < 0 || i >= DolbyActivity.LABELS.length) i = 1;
        tile.setState(i == 0 ? Tile.STATE_INACTIVE : Tile.STATE_ACTIVE);
        tile.setSubtitle(DolbyActivity.LABELS[i]);
        tile.updateTile();
    }
}
