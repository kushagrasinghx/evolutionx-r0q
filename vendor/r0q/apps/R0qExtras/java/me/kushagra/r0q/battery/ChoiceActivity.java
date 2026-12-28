package me.kushagra.r0q.battery;

import android.app.Activity;
import android.app.AlertDialog;
import android.os.Bundle;

/** Single-choice dialog opened from Settings. */
abstract class ChoiceActivity extends Activity {
    abstract CharSequence title();
    abstract CharSequence[] labels();
    abstract int selected();
    abstract void choose(int index);

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        new AlertDialog.Builder(this, android.R.style.Theme_DeviceDefault_Dialog_Alert)
                .setTitle(title())
                .setSingleChoiceItems(labels(), selected(), (d, which) -> {
                    choose(which);
                    d.dismiss();
                })
                .setNegativeButton(android.R.string.cancel, null)
                .setOnDismissListener(d -> finish())
                .show();
    }
}
