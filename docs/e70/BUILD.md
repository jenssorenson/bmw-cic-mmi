# Reproducible build plan

1. Record exact commit/tree, all submodule SHAs, upstream tag, source archive hash, and source/license origins. Use isolated build workspace with no personal credentials or vehicle dump. Pin Python and host OS.
2. Obtain legitimately licensed QNX Momentics 6.3.0 SP3 SH4 toolchain and TI C6000 CGT 7.4.24 from authorized sources. Record installer version/checksum, architecture, QNX_HOST, QNX_TARGET, TI_CGT and DSP_BUILD. Never redistribute proprietary SDK or firmware. Verify toolchain executables before use.
3. Follow pinned cpl/README.md and build scripts; build with no MFI_DIR and no private inputs. Pin submodules and dependencies. Track any outputs that vary between runs (timestamps, archive ordering); compare unpacked file hashes and record SHA256. Do not claim bit reproducibility until two clean independent builds agree.
4. Run host tests and target compilation; capture compiler logs, warnings, test summary, artifact manifest and source provenance. No upload of identity, device dumps or SDK. No CI flash or release. Only authorized owner can privately add an identity to a reviewed USB image.
5. Validate in a bench/parked vehicle per RECOVERY.md. Owner approves the exact commit and digest before stable promotion. Keep existing upstream release ZIP and its published checksum separately for comparison; do not assume candidate binary equals upstream.

Status: toolchain, builds, binaries, bench and vehicle validation not yet established. CI runs host-only maintenance checks, not QNX compilation.
