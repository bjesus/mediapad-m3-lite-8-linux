# postmarketOS for the Huawei MediaPad M3 Lite 8

Mainline Linux and [postmarketOS](https://postmarketos.org) (Nura) with the Phosh shell on
the Huawei MediaPad M3 Lite 8 (CPN-L03, CPN-L09, CPN-W09, CPN-AL00; Snapdragon 435 /
MSM8940). It builds on postmarketOS's generic
[`qcom-msm89x7`](https://wiki.postmarketos.org/wiki/Qualcomm_Snapdragon_425_(MSM8917)) port
and the [msm89x7-mainline](https://github.com/msm89x7-mainline) kernel, and adds this
tablet's device tree, drivers and configuration. Everything is built by CI from this
repository. AI assistance was used throughout this port, so it cannot be submitted to postmarketOS, whose contribution policy excludes AI-generated code; it is published here instead.

<!-- video -->

## Support

✅ works · ❓ not tested · ❌ not working

| Component | Status |
|---|---|
| Display | ✅ 1200x1920 panel (all three module variants), backlight, automatic rotation |
| GPU | ✅ Adreno 505 with the open freedreno driver, Phosh fully accelerated |
| Touchscreen | ✅ Novatek NT36xxx, multi-touch |
| Buttons | ✅ Power, Volume Up, Volume Down |
| Wi-Fi | ✅ 2.4 and 5 GHz |
| Bluetooth | ✅ controller and scanning · ❓ pairing and audio |
| Speakers and headphone jack | ✅ stereo speakers, PipeWire with Speaker/Headphones profiles |
| Headset microphone | ❓ |
| Battery and charging | ✅ charge level, charging over USB |
| Cameras (rear and front) | ✅ 8 MP Hynix Hi-846 through libcamera, rear autofocus; works in GNOME Snapshot |
| Hardware video decoding | ✅ H.264, VP8, HEVC in GStreamer and Firefox · ❌ VP9 and AV1 (no hardware support; Firefox is steered to H.264) |
| Accelerometer, gyroscope, ambient light | ✅ rotation and automatic brightness |
| Magnetometer | ✅ raw values · ❌ compass heading in applications |
| Proximity sensor | ❌ |
| Modem | ✅ boots, managed by ModemManager · ❓ data, calls and SMS (no SIM at hand) |
| GPS | ❓ no fix obtained indoors |
| Suspend and resume | ✅ from the power menu or the power button, CPU idle states (about 0.6 W idle) |
| USB | ✅ postmarketOS USB modes: networking (default), MTP, tethering, charging only |
| USB host (OTG) | ❓ |
| MicroSD slot | ❓ |
| Haptics | ❓ device present, not tried |
| Hall sensor (cover) | ❓ device present, not tried |
| Fingerprint reader | ❌ no mainline or libfprint support for this sensor |
| Dual boot with Android | ❌ lk2nd occupies both `boot` and `recovery` |

## Installing

### Prerequisites

- A MediaPad M3 Lite 8 with an **unlocked bootloader**. Any model with Huawei's stock
  fastboot works; the unlock code comes from Huawei or a third-party service. The port was
  developed on a CPN-L03 that ran LineageOS before.
- `fastboot` on your computer, and the two files from the
  [latest release](../../releases/latest): `lk2nd-msm8952.img` and
  `rootfs-qcom-msm89x7.simg.xz`.

Installing erases the tablet. The Wi-Fi calibration data is read from the tablet's own
Android `vendor` partition, so never erase that partition.

### Flashing

1. Power off, hold **Volume Down** while plugging in USB: Huawei's fastboot mode. Flash
   lk2nd to both slots (do not use `fastboot boot` with the Huawei bootloader, it wedges the
   device until a forced reset by holding Power for 10 seconds):

   ```sh
   fastboot flash recovery lk2nd-msm8952.img
   fastboot flash boot lk2nd-msm8952.img
   fastboot reboot
   ```

2. lk2nd now starts on every boot. Hold **Volume Down** during boot to get lk2nd's own
   fastboot mode, then flash the root filesystem:

   ```sh
   xz -d rootfs-qcom-msm89x7.simg.xz
   fastboot flash userdata rootfs-qcom-msm89x7.simg
   fastboot reboot
   ```

The first boot takes about a minute. Login: user `user`, password `147147` (also for
`sudo`). Change it with `passwd`.

To return to Android, flash the stock `boot` and `recovery` images over lk2nd with fastboot.

### Updating

```sh
sudo apk upgrade
```

The image trusts this project's package repository, so the kernel, lk2nd and the device
packages update together with postmarketOS.

## Using it with pmbootstrap

The tablet uses postmarketOS's generic `qcom-msm89x7` device with this project's kernel,
lk2nd and `huawei-cpn-config` package on top. Two ways to build your own image:

Stock pmaports plus the package repository:

```sh
pmbootstrap init                                   # device: qcom-msm89x7, UI: phosh, audio backend: pipewire
pmbootstrap config mirrors.pmaports_custom https://bjesus.github.io/pmos-packages/huawei-cpn/
pmbootstrap config extra_packages huawei-cpn-config
curl -o "$(pmbootstrap config work)/config_apk_keys/bjesus-pmos.rsa.pub" \
     https://bjesus.github.io/pmos-packages/keys/bjesus-pmos.rsa.pub
pmbootstrap install --password 147147 && pmbootstrap export
```

Or the pmaports fork (upstream pmaports plus the `pmaports/` overlay from this repository,
kept in sync by CI), to change things:

```sh
git clone -b huawei-cpn https://github.com/bjesus/pmaports
pmbootstrap config aports "$PWD/pmaports"
pmbootstrap init                                   # as above, plus extra_packages: huawei-cpn-config
pmbootstrap install --password 147147 && pmbootstrap export   # qcom-msm89x7.img and lk2nd.img
```

The overlay lives in `pmaports/`: the kernel package (kernel from
[bjesus/linux, branch `huawei-cpn`](https://github.com/bjesus/linux/tree/huawei-cpn); the same
changes as a patch in `kernel/`), `lk2nd` with this board's device tree, `libcamera` and
`iio-sensor-proxy` with the needed fixes, and `huawei-cpn-config`. Prebuilt packages are
published to `https://bjesus.github.io/pmos-packages/huawei-cpn/edge` on every release.

## Firmware notice

No firmware is redistributed. The Wi-Fi, modem, ADSP and video firmware is loaded from the
tablet's own Android partitions at boot (postmarketOS's `msm-firmware-loader`), which is
why they must stay in place.
