<p align="center">
  <img src="assets/banner.png" alt="Evolution X" width="100%">
</p>

<h1 align="center">Evolution X for the Galaxy S22</h1>

<p align="center">
  A clean, Pixel-style Android 16 for the Snapdragon Galaxy S22 (<b>SM-S901E</b>, also called <b>r0q</b>).<br>
  Unofficial, and made with a real S22 in daily use.
</p>

---

## What you get

- **Android 16** with the Pixel look, Google apps and Evolution X's customisation
- **120 Hz that stays at 120 Hz**, even after unlocking
- **Smooth notification shade and app drawer**, tuned for the S22's chip
- **Calls over 4G and 5G (VoLTE)**, tested on Jio
- **Battery protection**, to limit charging and help the battery last longer
- **Dolby Atmos** switch with Auto, Movie, Music and Voice modes
- **USB-C headphones and DACs** work
- **Adjustable flashlight brightness**

## Is it ready?

It's an early version. It runs well as a daily phone for me, but please read this first.

| Works | Not fully checked yet |
|---|---|
| Calls and mobile data (Jio) | Emergency calls |
| Speaker and USB-C audio | Other mobile networks and Wi-Fi calling |
| Photos and 1080p video | 4K and 8K video |
| Wi-Fi and charging | Fingerprint, NFC and Bluetooth |
| 120 Hz display | Always On Display battery use |

> [!WARNING]
> **Don't rely on this phone for emergency calls.** They haven't been tested on this ROM. Keep another way to call for help.

Good to know:

- Some of Android's built-in security protection (SELinux) is relaxed in this early version.
- The included kernel comes with KernelSU, which is a root tool.
- Banking and payment apps may not work.

## Will it work on my phone?

| Phone | Supported |
|---|---|
| Galaxy S22 Snapdragon, **SM-S901E** | ✅ Yes, tested |
| Other Snapdragon S22 models | ⚠️ Not tested |
| Galaxy S22 Exynos, **SM-S901B** | ❌ No |
| Galaxy S22+ and S22 Ultra | ❌ No |

You can find your model in **Settings → About phone**.

## Download

Ready-to-install files will appear on the [**Releases**](../../releases) page, together with a simple install guide. There's nothing to download there yet.

Before you install any custom ROM:

1. **Back up everything.** Installing erases the phone.
2. Your **bootloader must be unlocked**. On Samsung phones this permanently turns off Knox features such as Samsung Pay and Secure Folder.
3. Charge the phone to at least 50%.

## Build it yourself

You need a Linux PC, about 250 GB of free space and some patience. Two commands do the work:

```bash
git clone https://github.com/kushagrasinghx/evolutionx-r0q
cd evolutionx-r0q

./setup.sh    # downloads and prepares everything
./build.sh    # builds the ROM
```

More help is in the [build guide](docs/BUILDING.md).

## Found a problem?

Open an [issue](../../issues) and tell me:

- what you did and what happened
- your phone model and mobile network
- the ROM version, from **Settings → About phone**

Please remove phone numbers and your IMEI from screenshots and logs.

## Thanks

- [Evolution X](https://github.com/Evolution-X), for the ROM and the banner
- [LineageOS](https://github.com/LineageOS), which it all builds on
- [wonderful-mobile](https://github.com/wonderful-mobile) (Phapoom Saksri), for the S22 device files and kernel this project started from
- [yoro1836](https://github.com/yoro1836/android_vendor_samsung_r0q) and [samsung-sm8450-dev](https://github.com/samsung-sm8450-dev), for the collections of phone files
- [phhusson](https://github.com/phhusson) and [krazey](https://github.com/krazey/ims), for the open-source calling app

---

<sub>Not affiliated with Samsung, Google or the Evolution X team. Installing custom software is at your own risk. See [LICENSE](LICENSE) and [NOTICE](NOTICE).</sub>
