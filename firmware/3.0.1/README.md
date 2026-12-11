# WH-1000XM4 firmware 3.0.1

| Image | Purpose | Verification |
| --- | --- | --- |
| [Stock 3.0.1](UPG_3.0.1_enc.bin) | Original Sony image for WH-1000XM4, model code MDRID294300 | Stock reinstall and Bluetooth reconnection tested on macOS |
| [Experimental 3.0.1](WH-1000XM4_3.0.1_wireless-start-off_experimental.bin) | Starts with noise cancelling off after “Power on” when no cable is attached, retaining normal CUSTOM button operation | Owner confirmed the image worked on one WH-1000XM4 after installation from macOS. Bluetooth recovery after a failed boot remains unverified |

Both images are 4,151,872 bytes. The device reports the same firmware version for both variants if installation succeeds. The experimental image is a community modification. Use the filenames and [SHA-256 checksums](SHA256SUMS) to identify them. To verify both downloads from this directory, run:

```sh
shasum -a 256 -c SHA256SUMS
```

The stock image is also available in the [MDR_Proxy archive](https://github.com/lzghzr/MDR_Proxy/tree/master/firmware/2943/MDRID294300). The NVDM backup created by the app contains device-specific data and is unsuitable for the firmware installer.
