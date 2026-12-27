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

## E70 decision before any future installation

Keep the vehicle in diagnostic testing while a discharge warning is unresolved.
Have the battery, charging system and energy management checked. Establish
stable workshop power and a working recovery route before considering changes.
A DSP file and HmiMain are identification evidence, not a recovery image.

Compare against [2026.12.16](https://github.com/wdijahah/bmw-cic-mmi/blob/b2821cbd1fac725af876d4c2ddd82c52fd0a4cb7/cpl/README.md)
first. Distinguish the tested L6 Build 11 from untested L5 Build 12 even
when both report B1107-501-1121A. Independently check CIC HIGH, display,
audio option, coding index and microphone routing. Establish a baseline
for reverse camera, alerts, PDC wiring faults and sleep current. Resolve
unrelated faults before relying on those systems for acceptance.

Only after explicit installation approval, verified identity and recovery
readiness, evaluate a wired CarPlay-only candidate. Keep Android Auto out.
Test the parked matrix above before wireless. The baseline USB driver lists
Realtek 0bda:c820, but matching the USB ID does not establish radio behavior.
The [baseline menu](https://github.com/wdijahah/bmw-cic-mmi/blob/b2821cbd1fac725af876d4c2ddd82c52fd0a4cb7/com/instmenu/README.md)
offers Uninstall CarPlay if the CIC can boot and display the menu. It changes
storage, removes settings and restarts the unit. It is outside diagnostic
scope. Prearrange specialist recovery for loss of boot or menu access.
