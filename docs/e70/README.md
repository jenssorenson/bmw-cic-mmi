# 2012 BMW X5 E70 xDrive35d — integration plan

Status: UNVALIDATED on this vehicle. Candidate code only. Initial stable baseline is upstream tag 2026.12.16, commit b2821cbd1fac725af876d4c2ddd82c52fd0a4cb7. Upstream report [#124](https://github.com/wdijahah/bmw-cic-mmi/issues/124) describes wired success on a 2011 E70 35d (CIC HIGH, C1A, B1107-501-1121A, DSP image 2363004, 1280x480, HiFi); not proof of compatibility with this car.

## Compatibility record
| Item | This vehicle |
|---|---|
| Model | 2012 E70 xDrive35d |
| CIC type / HmiMain exact build / DSP image size | Unknown: read before installation |
| Coding index / microphone routing / audio option | Unknown |
| Glovebox USB data port | Verify |
| iPhone/iOS | Record during testing |
| Recovery access and battery support | Verify before changes |

Use official upstream [compatibility table](https://github.com/wdijahah/bmw-cic-mmi/blob/2026.12.16/cpl/README.md). Do not use map year as firmware version. Record original coding separately (including REMOTE_HMI, SVS, MIC_OVER_MOST); don't change MIC_OVER_MOST blindly. Stop if unsupported or recovery unavailable. Do not share full FS0 dumps. Start wired, then evaluate RTL8821CU dongle only once stable. Authorized MFi identity is a prerequisite, kept off Git; no bypass or credential sharing.

## Gate
Read [build](BUILD.md), [recovery](RECOVERY.md), [licensing](LICENSING.md) and [PR 215](PR-215.md). Owner must approve exact commit and any release. An initial baseline branch is not vehicle acceptance.
