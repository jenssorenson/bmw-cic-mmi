# CICINFO • experimental E70 USB diagnostic

Host tested only. The owner accepts uncertainty about factory launcher writes.
The launcher runs before this script and can have effects outside its control.
Do not use if that risk is unacceptable. No installation or coding is required.

## Prepare a dedicated empty FAT32 volume

Use a single FAT32 partition on a USB stick or USB SD reader. An existing
prepared card needs no reformatting. Reader support on the CIC is unverified.
Keep at least 70 MiB free. Never combine this with another installer.
Compare the ZIP hash to CICINFO.zip.sha256 before extraction.

* macOS — in Terminal run `shasum -a 256 CICINFO.zip`, then
  `unzip CICINFO.zip -d /Volumes/CICINFO`. Eject in Finder.
* Linux — run `sha256sum -c CICINFO.zip.sha256`, then
  `unzip CICINFO.zip -d /media/$USER/CICINFO`. Eject in Files.
* Windows — run `Get-FileHash .\CICINFO.zip -Algorithm SHA256` in PowerShell.
  In Explorer select Extract All and choose the drive root, such as E:\.
  Use Safely Remove Hardware.

Adjust the mount path for your computer. Verify copie_scr.sh, CIC.TAG,
PROFILES.CSV, assess.py and README.TXT are directly at the root. Keep the encoded script
unchanged. Encoding does not authenticate it. Keep the card under your control.

## Parked test

1. Park securely, select Park and set the parking brake. Maintain adequate
   battery charge. Leave the reader unplugged while iDrive starts.
2. Once the normal menu is responsive, insert the reader in the glovebox USB
   port, not the console media port. Leave iDrive alone. No on-screen message,
   restart or menu is expected. If an installer appears do not select anything.
3. Allow at least five minutes and wait for activity to cease. Timing and LED
   behavior are unverified. For removal, turn the vehicle off normally and
   allow full vehicle sleep with the reader attached. Remove only once the
   port is powered down. If power or activity is uncertain, leave connected
   until shutdown is confirmed. Do not force a reboot.
4. On a computer require all four outputs, readable CICINFO.TXT and
   COMPATIBILITY.TXT, valid CICINFO.JSON and a DIAGNOSTIC.LOG ending in
   COMPLETE. A light or elapsed time alone cannot confirm success. Missing or
   partial output is inconclusive. Archive results privately and remove all
   four outputs and any DSP.BIN or HMI.BIN on the computer before retrying. Never commit vehicle output.

## Interpreting results

All JSON values are strings. Checksums use POSIX cksum CRC and sizes are
bytes. A missing tool or file can leave unknowns. The file at
/usr/Hmi/bin/HmiMain may be absent or different from the running image.
The DSP file is /mnt/EFS_RO/DSP/DM642/dvd_dm642.bin. Neither identifies a
loaded image conclusively. Matching the build string and DSP length only
selects an upstream profile. No checksum mapping is assumed. Unsupported HMI
builds remain unsupported even if the DSP differs. No profile is inferred
from year, PDC, MX or TX. No hardware class, part numbers, DSP version,
coding, screen or audio settings are inferred from indirect evidence.

PROFILES.CSV records upstream facts from the Supported HmiMain builds table
at https://github.com/wdijahah/bmw-cic-mmi/blob/COMMIT/cpl/README.md
(replace COMMIT with the row's commit). Tested means upstream in-car testing,
untested means supported without car testing, unsupported means explicitly
excluded. Yellow means untested in 2026.12.16 and 2026.12.19-pr2, but
supported and not recommended in 2026.12.19-pr3dev. Both newer versions are
prereleases. Other versions are unknown. This assesses the upstream native
CarPlay plugin only. It cannot establish factory CarPlay entitlement.

## Execution and provenance

The original shell probe runs via the factory hook. It checks numbered usb and umass mounts
under /fs and /mnt for CIC.TAG and copie_scr.sh. Connect only one prepared
reader. It logs START before checking QNX SuperH. STOP OS or STOP ARCH
means the platform check failed or uname was unavailable. It refuses existing reports and
uses relative, non-clobbering output. It assumes a genuine FAT mount and
trusted system utilities. No paths are supplied by the user. Shell builtins
control flow and write fixed report names. Standard errors go to /dev/null.
uname reads platform details. cksum or wc reads the two files. strings and
awk filter HMI text in memory. Unless explicitly unsupported, pidin info
and df -k report only selected CPU, free memory and hbdebug free space fields.
Explicitly unsupported profiles skip these optional queries. No raw command
output, logs, private records, FS0, temporary files, global sync, remount,
service actions, DSP helpers or installer code are requested. Utility internals
and QNX shell behavior remain unverified. A write failure can leave partial
files. The final marker does not guarantee physical media flush.

Build from repo root with `python3 diagnostic/build.py out`. No QNX SDK.
The existing aa/tools/encdec_sh.py host encoder is used as in cpl/tools/build.py
at jenssorenson/bmw-cic-mmi commit 56ffa77b4c50db630d14301af2010a4183eaaf69.
See aa/LICENSE.md (PolyForm Noncommercial 1.0.0), cpl/LICENSE and NOTICE.
No upstream executable or encoder source is shipped. Personal experimental use.

## Version 3 logging

Each echo opens and closes its USB file. No printf or extra persistent file
descriptors are needed. START confirms the first write. PLATFORM_OK confirms
the platform checks passed. HMI_CHECKED and DSP_CHECKED mean the respective
fingerprint attempts returned, including when a file was absent. REPORTS
precedes report creation. Only COMPLETE plus valid reports indicates success.
An empty log cannot distinguish shell failure from interrupted writes or
unflushed media. Archive and clear old reports on the computer before retrying.

## Version 4 USB discovery

Versions 2 and 3 relied on wildcard matches before the first log entry.
Version 4 also checks named USB paths from the Android Auto entry cited in
the audit and /mnt/umass20100t12 from https://github.com/wdijahah/bmw-cic-mmi/issues/250.
Both package files and the marker are still required. Disabling wildcard
expansion in host tests reproduces a silent exit in v3 and succeeds on those
two tested paths in v4. This does not establish how the E70 lists mounts or
whether the launcher ran. No additional vehicle data is collected.

## Version 5 architecture diagnostics

After QNX identification, DIAGNOSTIC.LOG records UNAME_M (uname -m) and
UNAME_P (uname -p). Each shows the returned identifier, EMPTY, ERROR with
the exit status, or REDACTED for unexpected characters or over 32 bytes.
Only letters, digits and . _ + / - are allowed. No hostname or raw errors
are requested for logging. The processor response is informational only.
A failed or unrecognized machine check still ends at STOP ARCH before
firmware reads. In that case only DIAGNOSTIC.LOG is expected.

## Version 6 machine check

On QNX, HB_SH7785 requires a successful uname -p returning exactly shle.
The report records machine and architecture separately. Earlier generic
SuperH matches remain unchanged. Passing this gate permits diagnostic reads
only. It establishes neither the CIC hardware tier nor CarPlay compatibility.

## Version 7 file and tool checks

After platform validation the probe reports the first readable regular file
at each original path or a fixed alternative. /proc/boot/HmiMain,
/mnt/EFS_RO/Hmi/bin/HmiMain and the lowercase dm642 directory are candidate
locations only. No recursive search or flash image access. A readable file
does not establish which version is running. If cksum and wc fail, ls -lnL
or ls -l supplies a numeric file length only for a regular file listing.
Shell command lookup reports availability, not successful execution.

Unless a profile explicitly excludes the unit, the probe now attempts
memory and disk summaries even with an unknown build. It filters first-line
software identifiers from /etc/L6Version.txt and /mnt/hbdata/.version
(paths from com/instmenu/src/instmenu.c at base 56ffa77, example formats
from upstream issue 250). Only a letter, five digits and a letter or a
recognized LxH build prefix through its numeric changelist are retained.
These values are not HmiMain build identifiers. No raw lines are saved.

## Version 8 host assessment

The USB script retains version 6 startup and version 7 file checks.
Only explicit exclusions remain on the CIC. Release matching runs on the
computer. Version 8 used an experimental 7,000-byte limit. Version 9 uses the successful version 7 size as its ceiling.
After COMPLETE, use a trusted local checkout or freshly extracted ZIP on the
computer. Run the local copy of assess.py with Python 3 and the USB root
as its argument. Never execute a script from returned media.

* Linux — `python3 diagnostic/assess.py /media/$USER/CICINFO`
* macOS — `python3 diagnostic/assess.py /Volumes/CICINFO`
* Windows — `py diagnostic/assess.py E:/`

From a local ZIP extraction, omit diagnostic/ in these examples. The helper
reads CICINFO.JSON, the completion marker and the local profile table. It
prints evidence to the console and leaves all vehicle reports unchanged.

## Version 9 single parked run

Use only the diagnostic drive. Leave network adapters disconnected. No
networking, remote shell or services are started. Address any battery warning
before testing. This version adds two private, local firmware copies to the
four reports when the corresponding files are accessible. Allow 70 MiB free.
Treat returned files as proprietary. Do not upload, commit or execute them.

After the existing checks, cat with exclusive shell redirection or cp as a
fallback copies only dvd_dm642.bin to DSP.BIN and HmiMain to HMI.BIN.
The additional image filesystem paths /ifs/usr/Hmi/bin/HmiMain and
/proc/boot/usr/Hmi/bin/HmiMain are unverified candidates. Inputs must be
readable regular files with a known positive size of at most 32 MiB each.
Preexisting outputs block startup. Explicitly excluded builds skip copies.
A copy error prevents COMPLETE. Unavailable files or commands can leave
missing binaries even on completion. Neither FS0 nor live process memory,
personal records or configuration files are copied.

Run the trusted host helper as described above. It checks sizes, computes
SHA-256 and looks for a single HMI build string. The stock DSP 4.05 check
compares size, big-endian entry word and FNV-1a over unmodified bytes.
The constants come from kImg in cpl/src/dsp/dspload/dspload.c at
https://github.com/jenssorenson/bmw-cic-mmi/blob/56ffa77b4c50db630d14301af2010a4183eaaf69/cpl/src/dsp/dspload/dspload.c#L130-L133
(GPLv3 source, factual parameters only). No DSP utility is included.
A match is profile evidence only. Other DSP profiles remain unconfirmed.
The helper cannot certify the active image, coding or hardware options.
Keep all returned files private and clear them on the host before reuse.

See [the separate V10 option](TARGET.md) for a bounded, named boot-image
file read on the matching E70. The default V9 build does not enable it.
