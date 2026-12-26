# E70 USB diagnostic safety review

**Stop before insertion.** Neither upstream extraction workflow meets the USB-only write and privacy requirements. Choosing Extract FS0 or cancelling cannot prevent work already started. Do not use either installer as a diagnostic stick, even when no plugin is expected.

## Evidence from static review

* [Combined menu, lines 64–134](https://github.com/wdijahah/bmw-cic-mmi/blob/0c9c3b160d7c8b5ddc32083ad2b8d2b08844048f/com/instmenu/installer/copie_scr.plain.sh#L64-L134) removes temporary state, stages a helper under /tmp and launches background log collection independent of the selection. It can copy core files and remove original logs from both plugins under /mnt/hbdebug after copying. These files have no privacy allowlist. [Extract FS0](https://github.com/wdijahah/bmw-cic-mmi/blob/0c9c3b160d7c8b5ddc32083ad2b8d2b08844048f/com/instmenu/README.md) copies raw flash. Its no-restart behavior does not address those earlier effects.
* [Standalone CarPlay entry](https://github.com/wdijahah/bmw-cic-mmi/blob/0c9c3b160d7c8b5ddc32083ad2b8d2b08844048f/cpl/installer/copie_scr.plain.sh) stages dspload and delegates to [cpl_install.sh](https://github.com/wdijahah/bmw-cic-mmi/blob/0c9c3b160d7c8b5ddc32083ad2b8d2b08844048f/cpl/installer/cpl_install.sh), which includes writable EFS remounts (169) and log deletion (290). Changes can trigger reboot.
* [Android Auto entry](https://github.com/josemalm32/bmw-cic-androidauto/blob/f689dfac28a10ce87443c3da4023b19fdb5a1416/installer/copie_scr.plain.sh#L111-L357) can delete verified source logs (125), patch a temporary DSP image (307) and install it (336) before checking dumpflash (354). The flag adds extraction to installation.

The encoded USB script and the installer are distinct. [The host encoder](https://github.com/josemalm32/bmw-cic-androidauto/blob/f689dfac28a10ce87443c3da4023b19fdb5a1416/tools/encdec_sh.py) describes encoding only. The reviewed sources do not establish what the vehicle launcher writes during decoding, execution or cleanup on this unknown unit. A fresh shell payload could omit installer actions but cannot establish those guarantees by itself. This is an evidence gap, not proof that every custom script writes flash.

Before reconsidering, verify launcher behavior for the target firmware and a reliable way to identify the removable mount and fail closed on removal or unsupported hardware. Audit each dependency before reuse. Exclude raw images, logs and cores.

## Vehicle and validation

CIC Professional is unconfirmed. MX-003.004.031 and TX-003.004.031 do not establish an exact HmiMain and DSP pair. Hardware, build fingerprints and compatibility with 2026.12.16 and later releases remain unknown. Rear PDC wiring faults provide no firmware evidence.

Review stopped at disqualifying operations. No full dependency certification, target build, simulated report tests or vehicle execution. Existing host maintenance checks cover repository policy only. No payload or release. No code copied (CarPlay GPLv3 license file, combined menu and Android Auto PolyForm Noncommercial 1.0.0). Roll back by reverting this documentation change.
