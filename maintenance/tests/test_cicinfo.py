"""Simulate the decoded probe with isolated host paths and commands."""
import json
from pathlib import Path
import resource
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from diagnostic import build, assess

GOOD = "CIC_L6_1107 B1107-501-1123S Build 46"
BAD = "CIC_L6_Release B0903-500-0846A Build 43"


class Probe(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.usb = root / "umass20100t12"
        self.bin = root / "commands"
        self.bin.mkdir()
        self.hmi = root / "HmiMain"
        self.dsp = root / "dvd_dm642.bin"
        with zipfile.ZipFile(build.package(root)) as archive:
            archive.extractall(self.usb)
        raw = build.transform((self.usb / "copie_scr.sh").read_bytes()).decode()
        self.assertEqual(raw, build.render())
        self.script = (raw.replace("/fs/", str(root) + "/fs/").replace("/mnt/usb", str(root) + "/usb").replace("/mnt/umass", str(root) + "/umass")
                       .replace("/etc/L6Version.txt", str(root / "L6Version.txt"))
                       .replace("/mnt/hbdata/.version", str(root / "hbversion"))
                       .replace("/proc/boot/HmiMain", str(root / "bootHmi"))
                       .replace("/mnt/EFS_RO/Hmi/bin/HmiMain", str(root / "efsHmi"))
                       .replace("/mnt/EFS_RO/DSP/dm642/dvd_dm642.bin", str(root / "altDsp"))
                       .replace("/ifs/usr/Hmi/bin/HmiMain", str(root / "ifsHmi"))
                       .replace("/proc/boot/usr/Hmi/bin/HmiMain", str(root / "procHmi"))
                       .replace("/usr/Hmi/bin/HmiMain", str(self.hmi))
                       .replace("/mnt/EFS_RO/DSP/DM642/dvd_dm642.bin", str(self.dsp))
                       .replace(next(x for x in raw.splitlines() if x.startswith("PATH=")),
                                "PATH=" + str(self.bin)))
        for cmd in ("strings", "awk", "wc", "cksum", "ls"):
            (self.bin / cmd).symlink_to(shutil.which(cmd))
        self.stub("uname", 'case "$1" in -s) echo QNX;; -m) echo shle;; -p) echo sh;; -r) echo 6.3.2;; esac')
        self.stub("pidin", 'echo SH7785; echo FreeMem: 32M; echo SECRET')
        self.stub("df", 'echo disk 300 100 200 33% /mnt/hbdebug')
        self.hmi.write_bytes(b"SECRET\0" + GOOD.encode() + b"\0")
        self.dsp.write_bytes(bytes(2363004))

    def stub(self, name, code):
        p = self.bin / name
        p.write_text("#!/bin/sh\n" + code + "\n")
        p.chmod(0o700)

    def invoke(self, limit=None):
        def restrict():
            resource.setrlimit(resource.RLIMIT_FSIZE, (limit, limit))
        return subprocess.run(["/bin/sh", "-c", self.script], timeout=5,
                              preexec_fn=restrict if limit else None).returncode

    def report(self):
        self.assertEqual(self.invoke(), 0)
        for name in ("CICINFO.JSON", "CICINFO.TXT", "COMPATIBILITY.TXT", "DIAGNOSTIC.LOG"):
            self.assertNotIn("SECRET", (self.usb / name).read_text())
        self.assertEqual((self.usb / "DIAGNOSTIC.LOG").read_text(), "START\nUNAME_M shle\nUNAME_P sh\nPLATFORM_OK\nHMI_CHECKED\nDSP_CHECKED\nREPORTS\nCOMPLETE\n")
        report = json.loads((self.usb / "CICINFO.JSON").read_text())
        results = assess.assess(report, self.usb / "PROFILES.CSV")
        report.update({tag: values[0] for tag, values in results.items()})
        return report

    def test_known(self):
        r = self.report()
        self.assertEqual(r["2026.12.16"], "tested")
        self.assertEqual(r["processor"], "SH7785")
        self.assertTrue(r["dsp_cksum"].isdigit())
        self.assertNotEqual(self.invoke(), 0)

    def test_unsupported(self):
        self.hmi.write_text(BAD)
        self.assertEqual(self.report()["2026.12.16"], "unsupported")

    def test_changed_legend(self):
        self.hmi.write_text("CIC_L6_1009 B1009-500-1019C Build 91")
        self.dsp.write_bytes(bytes(2356132))
        self.assertEqual(self.report()["2026.12.19-pr3dev"], "not-recommended")

    def test_mismatch(self):
        self.dsp.write_bytes(b"x")
        self.assertEqual(self.report()["2026.12.16"], "unknown")

    def test_missing(self):
        self.hmi.unlink()
        self.dsp.unlink()
        self.assertEqual(self.report()["hmi_bytes"], "unknown")

    def test_missing_commands(self):
        for cmd in ("cksum", "awk", "strings"):
            (self.bin / cmd).unlink()
        r = self.report()
        self.assertEqual(r["dsp_bytes"], "2363004")
        self.assertEqual(r["hmi_file_build"], "unknown")

    def test_space_limit(self):
        self.assertNotEqual(self.invoke(64), 0)
        self.assertNotIn("COMPLETE", (self.usb / "DIAGNOSTIC.LOG").read_text())

    def test_interruption(self):
        self.script = self.script.replace("stage PLATFORM_OK", "exit 9", 1)
        self.assertEqual(self.invoke(), 9)
        self.assertNotEqual(self.invoke(), 0)
        self.assertEqual((self.usb / "DIAGNOSTIC.LOG").read_text(), "START\nUNAME_M shle\nUNAME_P sh\n")

    def test_wrong_device(self):
        (self.usb / "CIC.TAG").unlink()
        self.assertNotEqual(self.invoke(), 0)
        self.assertFalse((self.usb / "DIAGNOSTIC.LOG").exists())

    def test_platform_stop(self):
        self.stub("uname", "echo Linux")
        self.assertEqual(self.invoke(), 2)
        self.assertEqual((self.usb / "DIAGNOSTIC.LOG").read_text(), "START\nSTOP OS\n")
        self.assertFalse((self.usb / "CICINFO.JSON").exists())

    def test_original_mount(self):
        old = self.usb.parent / "fs/usb0"
        old.parent.mkdir()
        self.usb.rename(old)
        self.usb = old
        self.assertEqual(self.report()["2026.12.16"], "tested")

    def test_no_printf_or_extra_descriptors(self):
        self.assertNotIn("printf", self.script)
        self.assertNotRegex(self.script, r"[3-9]>|>&[3-9]")
        self.assertEqual(self.report()["architecture"], "shle")

    def test_empty_log_protected(self):
        log = self.usb / "DIAGNOSTIC.LOG"
        log.touch()
        self.assertNotEqual(self.invoke(), 0)
        self.assertEqual(log.read_bytes(), b"")

    def test_direct_usb_path_without_directory_listing(self):
        # Model a mount reachable by name but absent from wildcard expansion.
        self.script = self.script.replace("set +f", "set -f")
        self.test_original_mount()

    def test_direct_umass_path_without_directory_listing(self):
        self.script = self.script.replace("set +f", "set -f")
        self.assertEqual(self.report()["2026.12.16"], "tested")

    def test_other_numbered_mount(self):
        other = self.usb.parent / "umass30100t11"
        self.usb.rename(other)
        self.usb = other
        self.assertEqual(self.report()["2026.12.16"], "tested")

    def test_arch_diagnostics(self):
        for command, expected in [
            ("echo SH7785", "SH7785"),
            ("exit 0", "EMPTY"),
            ("echo shle; exit 7", "ERROR 7"),
            ("echo bad; echo SECRET", "REDACTED"),
            ("echo " + "x" * 33, "REDACTED"),
        ]:
            with self.subTest(command=command):
                self.stub("uname", 'case "$1" in -s) echo QNX;; -m) ' + command +
                          ';; -p) echo shle;; esac')
                self.assertEqual(self.invoke(), 2)
                log = self.usb / "DIAGNOSTIC.LOG"
                self.assertEqual(log.read_text(),
                                 f"START\nUNAME_M {expected}\nUNAME_P shle\nSTOP ARCH\n")
                self.assertFalse((self.usb / "CICINFO.JSON").exists())
                log.unlink()

    def test_optional_processor_unavailable(self):
        self.stub("uname", 'case "$1" in -s) echo QNX;; -m) echo shle;; -p) exit 1;; esac')
        self.assertEqual(self.invoke(), 0)
        self.assertIn("UNAME_P ERROR 1\nPLATFORM_OK", (self.usb / "DIAGNOSTIC.LOG").read_text())

    def test_hb_superh(self):
        self.stub("uname", 'case "$1" in -s) echo QNX;; -m) echo HB_SH7785;; -p) echo shle;; esac')
        self.assertEqual(self.invoke(), 0)
        r = json.loads((self.usb / "CICINFO.JSON").read_text())
        self.assertEqual((r["machine"], r["architecture"]), ("HB_SH7785", "shle"))
        self.assertTrue((self.usb / "DIAGNOSTIC.LOG").read_text().endswith("COMPLETE\n"))

    def test_hb_requires_successful_matching_processor(self):
        for reply in ("echo shbe", "exit 0", "echo shle; exit 1"):
            with self.subTest(reply=reply):
                self.stub("uname", 'case "$1" in -s) echo QNX;; -m) echo HB_SH7785;; -p) ' + reply + ';; esac')
                self.assertEqual(self.invoke(), 2)
                log = self.usb / "DIAGNOSTIC.LOG"
                self.assertTrue(log.read_text().endswith("STOP ARCH\n"))
                self.assertFalse((self.usb / "CICINFO.JSON").exists())
                log.unlink()

    def test_v7_limited_tools(self):
        root = self.hmi.parent
        self.hmi.rename(root / "bootHmi")
        self.dsp.rename(root / "altDsp")
        for tool in ("cksum", "wc", "awk", "strings"):
            (self.bin / tool).unlink()
        (root / "L6Version.txt").write_text("M11431A\nSECRET")
        (root / "hbversion").write_text("LxH_U_I09471A_CL34325_us|SECRET")
        r = self.report()
        self.assertEqual(r["l6_version"], "M11431A")
        self.assertEqual(r["hbdata_build"], "LxH_U_I09471A_CL34325")
        self.assertEqual(r["dsp_bytes"], "2363004")
        self.assertEqual(r["tool_cksum"], "unavailable")
        self.assertEqual(r["tool_ls"], "available")
        self.assertEqual(r["free_ram"], "32M")
        self.assertEqual(r["hbdebug_free_kib"], "200")
        self.assertEqual(r["hmi_readable_path"], str(root / "bootHmi"))

    def test_version_filter(self):
        (self.hmi.parent / "L6Version.txt").write_text("SECRET")
        (self.hmi.parent / "hbversion").write_text("LxH_U_I09471A_CL34325|SECRET")
        r = self.report()
        self.assertEqual(r["hbdata_build"], "LxH_U_I09471A_CL34325")
        self.assertEqual(r["l6_version"], "unknown")

    def test_compact_host_assessment(self):
        self.assertLessEqual((self.usb / "copie_scr.sh").stat().st_size, 8967)
        self.assertNotIn("2026.12.16", self.script)
        command = [sys.executable, str(self.usb / "assess.py"), str(self.usb)]
        self.report()
        self.assertIn("2026.12.16 tested", subprocess.check_output(command, text=True))
        (self.usb / "DIAGNOSTIC.LOG").write_text("START\n")
        self.assertNotEqual(subprocess.run(command, capture_output=True).returncode, 0)

    def test_v9_one_pass(self):
        for tool in ("awk", "strings", "cksum", "wc"):
            (self.bin / tool).unlink()
        (self.bin / "cat").symlink_to(shutil.which("cat"))
        self.hmi.rename(self.hmi.parent / "ifsHmi")
        (self.hmi.parent / "L6Version.txt").write_bytes(b"M11431A\r\n")
        self.assertEqual(self.invoke(), 0)
        self.assertEqual((self.usb / "DSP.BIN").read_bytes(), self.dsp.read_bytes())
        report = json.loads((self.usb / "CICINFO.JSON").read_text())
        self.assertEqual(report["l6_version"], "M11431A")
        self.assertEqual(report["hmi_file_build"], "unknown")
        output = subprocess.check_output([sys.executable, str(self.usb / "assess.py"),
                                          str(self.usb)], text=True)
        self.assertIn(GOOD, output)
        self.assertIn("DSP 4.05 stock profile unconfirmed", output)
        self.assertNotIn("SECRET", output)
        (self.usb / "DSP.BIN").write_bytes(b"partial")
        with self.assertRaises(SystemExit):
            assess.inspect_files(self.usb, report)

    def test_v9_excluded(self):
        (self.bin / "cat").symlink_to(shutil.which("cat"))
        self.hmi.write_text(BAD)
        self.assertEqual(self.invoke(), 0)
        self.assertFalse(list(self.usb.glob("*.BIN")))

    def test_v9_copy_failed(self):
        self.stub("cp", "exit 1")
        self.assertNotEqual(self.invoke(), 0)
        self.assertNotIn("COMPLETE", (self.usb / "DIAGNOSTIC.LOG").read_text())

    def test_v9_cp_only(self):
        (self.bin / "cp").symlink_to(shutil.which("cp"))
        self.hmi.unlink()
        self.assertEqual(self.invoke(), 0)
        self.assertEqual((self.usb / "DSP.BIN").read_bytes(), self.dsp.read_bytes())
        self.assertFalse((self.usb / "HMI.BIN").exists())

    def test_v9_existing_capture(self):
        (self.usb / "DSP.BIN").write_bytes(b"old")
        self.assertNotEqual(self.invoke(), 0)
        self.assertEqual((self.usb / "DSP.BIN").read_bytes(), b"old")
