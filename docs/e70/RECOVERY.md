# Recovery and acceptance (manual only)

Before installation: confirm compatible CIC HIGH HmiMain/DSP, healthy unit, stable battery support suitable for coding, working USB, original coding backup and a known working recovery route. Obtain official release installer/uninstall documentation and verified archive/digest from upstream. The 2026.12.16 installer has an on-screen Uninstall option; confirm it is accessible before committing to any change. Keep an untouched baseline and recovery media independently; a raw flash dump is sensitive and is not necessarily a restorable backup. Never upload it.

Use diagnostics/read-only extraction first; no blind flash, power interruption, or unverified binary. If compatibility, power, recovery, or authorized identity is uncertain, stop. If installation fails, preserve sanitized logs, avoid repeated writes, and follow upstream recovery guidance; if normal CIC doesn't return seek a qualified BMW specialist. Do not attempt driving to test a malfunction.

Parked acceptance checklist (record result, date, build/digest, exact system versions):
- Cold boot and wake/sleep cycles; no spontaneous reboot, black screen, stuck controls or battery drain symptoms.
- Wired pairing, navigation with prompts, music, volume, source switching; repeated reconnect.
- Siri and inbound/outbound calls, microphone and audio routing.
- Reverse camera, PDC and original menu/vehicle warning visibility; verify stock behavior with plugin hidden and disconnected.
- Steering wheel buttons and iDrive; return to stock controls.
- Wireless (optional, after wired): pairing/reconnect, ignition shutdown, multi-phone behavior, audio stability.
- Uninstall/rollback on bench or safe parked unit only; verify stock features and settings. Stop on any regression.
- No actual vehicle test performed as part of repository setup. Owner sign-off required before any stable promotion.
