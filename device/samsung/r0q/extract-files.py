#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils python3
#
# SPDX-FileCopyrightText: 2025 The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#

import os

from extract_utils.fixups_blob import (
    blob_fixup,
    blob_fixups_user_type,
)
from extract_utils.fixups_lib import (
    lib_fixup_remove,
    lib_fixups,
    lib_fixups_user_type,
)
from extract_utils.tools import patchelf_version_path_map
from extract_utils.utils import run_cmd
from extract_utils.main import (
    ExtractUtils,
    ExtractUtilsModule,
)

namespace_imports = [
    'device/samsung/r0q',
    'vendor/samsung/r0q',
    'vendor/qcom/opensource/display',
    'hardware/qcom-caf/sm8450',
    'hardware/samsung',
    'vendor/qcom/opensource/dataservices',
    'hardware/qcom-caf/wlan',
    'hardware/qcom/wlan/legacy',
    'hardware/qcom-caf/common/libqti-perfd-client',
]

# Lib fixups
def lib_fixup_vendor_suffix(lib: str, partition: str, *args, **kwargs):
    return f'{lib}_{partition}' if partition == 'vendor' else None

lib_fixups: lib_fixups_user_type = {
    **lib_fixups,
    (
        'libagm',
        'libagmclient',
        'libagmmixer',
        'libats',
        'libar-pal',
        'libar-acdb',
        'libar-gsl',
        'libar-gpr',
        'libbatterylistener',
        'liblx-osal',
        'liblx-ar_util',
        'libfmpal',
        'lib_bt_aptx',
        'lib_bt_ble',
        'lib_bt_bundle',
        'libpalclient',
        'libsndcardparser',
        'libagm_mixer_plugin',
        'libagm_compress_plugin',
        'libagm_pcm_plugin',
        'vendor.qti.hardware.pal@1.0-impl',
        'vendor.qti.hardware.AGMIPC@1.0-impl',
        'vendor.qti.hardware.AGMIPC@1.0',
    ): lib_fixup_remove,
}

def hyper_check_service(ctx, file, file_path, *args, tmp_dir=None, **kwargs):
    """Look the HyPer service up without waiting. The ROM does not ship it, and AServiceManager_getService() blocks
    for 5 seconds per call, which makes every camera open time out."""
    map_path = os.path.join(tmp_dir, 'symbols.txt')
    with open(map_path, 'w') as f:
        f.write('AServiceManager_getService AServiceManager_checkService\n')
    run_cmd([patchelf_version_path_map['0_18'], '--rename-dynamic-symbols', map_path, file_path])


blob_fixups: blob_fixups_user_type = {
    ('vendor/lib/libhypervintf.so',
     'vendor/lib64/libhypervintf.so'): blob_fixup()
        .call(hyper_check_service),

    # These blobs implement KeyMint V1 and have the V1 vtable layout. With a newer interface library, getInterfaceVersion()
    # is called past the end of their vtable, so they must load the V1 libraries.
    ('vendor/bin/hw/android.hardware.security.keymint-service.samsung',
     'vendor/lib64/libskeymint_cli.so',
     'vendor/lib64/libskeymint10device.so',
     'vendor/lib64/vendor.samsung.hardware.keymint-V1-ndk_platform.so'): blob_fixup()
        .replace_needed('android.hardware.security.keymint-V1-ndk_platform.so', 'android.hardware.security.keymint-V1-ndk.so')
        .replace_needed('android.hardware.security.secureclock-V1-ndk_platform.so', 'android.hardware.security.secureclock-V1-ndk.so')
        .replace_needed('android.hardware.security.sharedsecret-V1-ndk_platform.so', 'android.hardware.security.sharedsecret-V1-ndk.so')
        .add_needed('android.hardware.security.rkp-V1-ndk.so')
        .replace_needed('libcrypto.so', 'libcrypto-v33.so')
        .replace_needed('libcppbor_external.so', 'libcppbor.so')
        # Unused by the service, and it pulls in the newest KeyMint interface libraries.
        .remove_needed('libkeymint.so')
        # android::base::Trim(const std::string&)
        .add_needed('libbase_shim.so'),

    # AOSP's reference KeyMint service installs to the same path, so the Samsung one gets its own name.
    'vendor/etc/init/android.hardware.security.keymint-service.rc': blob_fixup()
        .regex_replace(r'keymint-service\n', 'keymint-service.samsung\n'),

    # XMLDocument grew from 776 to about 1600 bytes in Android 16; these blobs keep it on their own stack.
    ('vendor/lib/camx.device@3.4-ext-impl.so',
     'vendor/lib/camx.device@3.5-ext-impl.so',
     'vendor/lib/camx.device@3.6-ext-impl.so',
     'vendor/lib/camx.provider@2.4-external.so',
     'vendor/lib/camx.provider@2.4-impl.so',
     'vendor/lib/camx.provider@2.4-legacy.so',
     'vendor/lib/camx.provider@2.5-external.so',
     'vendor/lib/camx.provider@2.5-legacy.so',
     'vendor/lib/camx.provider@2.6-legacy.so',
     'vendor/lib64/camx.device@3.4-ext-impl.so',
     'vendor/lib64/camx.device@3.5-ext-impl.so',
     'vendor/lib64/camx.device@3.6-ext-impl.so',
     'vendor/lib64/camx.provider@2.4-external.so',
     'vendor/lib64/camx.provider@2.4-impl.so',
     'vendor/lib64/camx.provider@2.4-legacy.so',
     'vendor/lib64/camx.provider@2.5-external.so',
     'vendor/lib64/camx.provider@2.5-legacy.so',
     'vendor/lib64/camx.provider@2.6-legacy.so',
     'vendor/lib64/libdpps.so',
     'vendor/lib64/liblearningmodule.so',
     'vendor/lib64/libsnapdragoncolor-manager.so'): blob_fixup()
        .replace_needed('libtinyxml2.so', 'libtinyxml2-v34.so'),

    ('vendor/lib64/hw/gatekeeper.mdfpp.so',
     'vendor/lib64/libqtikeymaster4.so',
     'vendor/lib64/libkeymasterutils.so',
     'vendor/lib64/libengmode15.so',
     'vendor/lib64/hw/vendor.qti.hardware.eid@1.0-impl.so',
     'vendor/lib64/libkeymasterdeviceutils.so',
     'vendor/lib64/libspcom.so',
     'vendor/bin/hw/android.hardware.keymaster@4.0-strongbox-service-qti',
     'vendor/bin/vendor.samsung.hardware.security.fkeymaster-service'): blob_fixup()
        .replace_needed('libcrypto.so', 'libcrypto-v33.so'),

     'vendor/lib64/libSecC2ComponentStore.so': blob_fixup()
        .add_needed('libshim_c2.so'),

    # Samsung's camera HAL subclasses these. AOSP's current versions have a different class layout and corrupt memory,
    # so ship Samsung's under other names.
    ('vendor/lib64/camera.device@1.0-impl-samsung.so',
     'vendor/lib64/camera.device@3.2-impl-samsung.so',
     'vendor/lib64/camera.device@3.3-impl-samsung.so',
     'vendor/lib64/camera.device@3.4-impl-samsung.so',
     'vendor/lib64/camera.device@3.5-impl-samsung.so'): blob_fixup()
        .fix_soname()
        .replace_needed('camera.device@3.2-impl.so', 'camera.device@3.2-impl-samsung.so')
        .replace_needed('camera.device@3.3-impl.so', 'camera.device@3.3-impl-samsung.so')
        .replace_needed('camera.device@3.4-impl.so', 'camera.device@3.4-impl-samsung.so'),

    ('vendor/lib64/vendor.samsung.hardware.camera.provider@4.0-legacy.so',
     'vendor/lib64/vendor.samsung.hardware.camera.device@5.0-impl.so'): blob_fixup()
        .replace_needed('camera.device@1.0-impl.so', 'camera.device@1.0-impl-samsung.so')
        .replace_needed('camera.device@3.2-impl.so', 'camera.device@3.2-impl-samsung.so')
        .replace_needed('camera.device@3.3-impl.so', 'camera.device@3.3-impl-samsung.so')
        .replace_needed('camera.device@3.4-impl.so', 'camera.device@3.4-impl-samsung.so')
        .replace_needed('camera.device@3.5-impl.so', 'camera.device@3.5-impl-samsung.so'),

    ('vendor/lib64/libmpp_common_vendor.so',
     'vendor/lib64/libc2filterplugin.so',
     'vendor/lib64/unihal_android.so',
     'vendor/lib/libapex_cmn.so'): blob_fixup()
        .add_needed('libui_shim.so'),

    'vendor/bin/hw/macloader': blob_fixup()
        .binary_regex_replace(b'vendor.wifi.dualconcurrent.interface', b'vendor.wiff.dualconcurrent.interface')
        .binary_regex_replace(b'ro.vendor.wifi.sap.interface', b'ru.vendor.wifi.sap.interface'),

    # AOSP dropped the _platform suffix from its NDK interface libraries; the interfaces are the same.
    ('vendor/bin/vendor.samsung.hardware.security.hdcp.wifidisplay-service',
     'vendor/lib/vendor.qti.hardware.display.config-V1-ndk_platform.so',
     'vendor/lib/vendor.qti.hardware.display.config-V2-ndk_platform.so',
     'vendor/lib/vendor.qti.hardware.display.config-V3-ndk_platform.so',
     'vendor/lib/vendor.qti.hardware.display.config-V4-ndk_platform.so',
     'vendor/lib/vendor.qti.hardware.display.config-V5-ndk_platform.so',
     'vendor/lib/vendor.qti.hardware.display.config-V6-ndk_platform.so',
     'vendor/lib64/vendor.qti.hardware.display.config-V1-ndk_platform.so',
     'vendor/lib64/vendor.qti.hardware.display.config-V2-ndk_platform.so',
     'vendor/lib64/vendor.qti.hardware.display.config-V3-ndk_platform.so',
     'vendor/lib64/vendor.qti.hardware.display.config-V4-ndk_platform.so',
     'vendor/lib64/vendor.qti.hardware.display.config-V5-ndk_platform.so',
     'vendor/lib64/vendor.qti.hardware.display.config-V6-ndk_platform.so',
     'vendor/lib64/vendor.samsung.hardware.media.converter-V1-ndk_platform.so',
     'vendor/lib64/vendor.samsung.hardware.media.converter-V2-ndk_platform.so',
     'vendor/lib64/vendor.samsung.hardware.media.mpp-V5-ndk_platform.so',
     'vendor/lib64/vendor.samsung.hardware.security.hdcp.wifidisplay-V2-ndk_platform.so'): blob_fixup()
        .replace_needed('android.hardware.common-V2-ndk_platform.so', 'android.hardware.common-V2-ndk.so'),

    ('vendor/bin/hw/android.hardware.gnss-aidl-service-qti',
     'vendor/lib/hw/android.hardware.gnss-aidl-impl-qti.so',
     'vendor/lib64/hw/android.hardware.gnss-aidl-impl-qti.so'): blob_fixup()
        .replace_needed('android.hardware.gnss-V1-ndk_platform.so', 'android.hardware.gnss-V1-ndk.so'),

    ('vendor/bin/hw/vendor.samsung.hardware.light-service',
     'vendor/lib64/vendor.samsung.hardware.light-V1-ndk_platform.so'): blob_fixup()
        .replace_needed('android.hardware.light-V1-ndk_platform.so', 'android.hardware.light-V1-ndk.so'),

    'vendor/bin/hw/vendor.qti.hardware.memtrack-service': blob_fixup()
        .replace_needed('android.hardware.memtrack-V1-ndk_platform.so', 'android.hardware.memtrack-V1-ndk.so'),
}

module = ExtractUtilsModule(
    'r0q',
    'samsung',
    blob_fixups=blob_fixups,
    lib_fixups=lib_fixups,
    namespace_imports=namespace_imports,
)

if __name__ == '__main__':
    utils = ExtractUtils.device_with_common(
        module, 'r0q', module.vendor
    )
    utils.run()
