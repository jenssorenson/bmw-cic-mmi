# V10 targeted HmiMain diagnostic for E70

This separately selected package reads boot image metadata from /dev/fs0
and copies only the named HmiMain file to HMI.BIN. No full flash dump.
Use only with the matching vehicle, after resolving the battery warning.
No Wi-Fi adapter is needed. Factory launcher effects remain unverified.

## Scope and failure handling

Use the USB preparation and parked procedure below. Expect HMI.BIN plus the
four reports on success. Do not remove power or pull the drive while active.
There is no reliable on-screen completion signal. Neither a dark display nor
30 seconds establishes that storage is idle. Keep returned firmware private.
A STOP entry may be the only output. NO_dd, NO_od or an OPTIONS failure
means the required commands are missing or incompatible. A missing log is
inconclusive. Do not use a partial file or fall back to an installer.

On the computer run the local trusted copy of assess.py from the verified
ZIP directory with the returned volume root as its only argument, e.g.
`python3 assess.py /media/jens/CICINFO` on Linux. Never run the returned
binary. The host prints a SHA-256 digest and checks for a unique build
string against the release table. The on-drive reports retain unknown for
the build and checksum until host assessment. This run checks the factory
DSP file size only. It does not repeat V9's DSP copy. An on-disk build
alone cannot prove which executable is running or identify the hardware tier.

## Audit

Build with `python3 diagnostic/build.py out --target-hmi`. The default
remains V9 without raw-device reads. V10 shares its USB marker, platform
checks and report writer. It also requires HB_SH7785, shle, QNX 6.3.2,
the expected L6 software ID and a 2363004-byte DSP. ls reads file sizes.
The shell checks dd and od on the USB marker before device access.

od reads a header at 0x740000, bounded directory fields and the ELF
header. The script rejects big-endian metadata, a directory over 1 MiB,
more than 512 entries, images over 32 MiB, missing or duplicate target
entries, invalid extents and unexpected ELF class, endian or architecture.
dd checks the ELF location independently and writes only the selected
extent to standard output redirected to a new USB file. Size is rechecked.
Utilities may read ahead or skip sequentially. No other device bytes are
saved. No write handle to flash, configuration edits, service actions,
networking, global sync, mounting or raw directory output. Unsupported
commands, slow seeks and other layouts can prevent success.

Format references are aa/tools/hmi_profile.py and cpl/tools/extract_fs0.py
at jenssorenson/bmw-cic-mmi 56ffa77b4c50db630d14301af2010a4183eaaf69
(PolyForm Noncommercial and GPLv3 respectively) and the field definitions at
https://github.com/vocho/openqnx/blob/master/trunk/services/system/public/sys/image.h
Original shell implementation. No upstream extractor or target binary bundled.
Validation uses synthetic images only. Remove media after shutdown to
discontinue. Revert the V10 topic commit to remove the optional builder.
