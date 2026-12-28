# Galaxy S22 (r0q) tweaks ported from github.com/kushagrasinghx/pixelos-gsi-s22. Inherited by lineage_r0q.mk.
R0Q_PATH := vendor/r0q

PRODUCT_SOONG_NAMESPACES += $(R0Q_PATH)

# Battery protection, Dolby Atmos, flashlight levels, 120 Hz lock, Google backup restore
PRODUCT_PACKAGES += \
    R0qExtras \
    r0q-battery.rc \
    r0q-perf.rc \
    r0q-usb.rc \
    r0q-aod.rc

# Brightness curve, status bar, 5 GHz hotspot channel
PRODUCT_PACKAGES += \
    R0qBrightnessOverlay \
    R0qSystemUIOverlay \
    R0qWifiOverlay

PRODUCT_COPY_FILES += \
    $(R0Q_PATH)/configs/display_port_130.xml:$(TARGET_COPY_OUT_PRODUCT)/etc/displayconfig/display_port_130.xml

# VoLTE / VoWiFi / SMS over IMS (PhhIms, built from source)
PRODUCT_PACKAGES += \
    PhhIms \
    Iwlan \
    QualifiedNetworksService \
    R0qImsFrameworkOverlay \
    R0qCarrierConfigOverlay \
    R0qPhhImsPolicyOverlay

PRODUCT_COPY_FILES += \
    $(R0Q_PATH)/configs/privapp-permissions-me.phh.ims.xml:$(TARGET_COPY_OUT_SYSTEM)/etc/permissions/privapp-permissions-me.phh.ims.xml

PRODUCT_SYSTEM_PROPERTIES += \
    persist.dbg.volte_avail_ovr=1 \
    persist.dbg.wfc_avail_ovr=1 \
    persist.dbg.allow_ims_off=1

# Smoothness. Product properties load after vendor's, so these undo Samsung's One UI-only SurfaceFlinger tuning.
# OpenGL for SurfaceFlinger and apps: Vulkan drew video with artefacts on this Adreno driver. SF wakes 4 ms earlier
# while compositing on the GPU. The brightness slider is linear in panel level, like One UI.
PRODUCT_PRODUCT_PROPERTIES += \
    debug.sf.predict_hwc_composition_strategy=1 \
    debug.sf.disable_client_composition_cache=0 \
    debug.renderengine.backend=skiaglthreaded \
    debug.hwui.renderer=skiagl \
    debug.sf.high_fps_early_gl_phase_offset_ns=-4000000 \
    debug.sf.early_gl_phase_offset_ns=-4000000 \
    sys.brightness.disable_gamma_conversion=true

