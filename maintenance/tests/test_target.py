"""Exercise V10 against synthetic SH image files in temporary directories."""
import json
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from diagnostic import build

BASE = 0x740000
ID = b"CIC_L6_1107 B1107-501-1121A Build 11"


class Target(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = root = Path(temp.name)
        self.usb = root / "usb0"
        with zipfile.ZipFile(build.package(root, target=True)) as archive:
            archive.extractall(self.usb)
        raw = build.transform((self.usb / "copie_scr.sh").read_bytes()).decode()
        self.assertEqual(raw, build.targeted())
        self.tools = root / "tools"
        self.tools.mkdir()
        for name in ("ls", "od", "dd"):
            (self.tools / name).symlink_to(shutil.which(name))
        uname = self.tools / "uname"
        uname.write_text('#!/bin/sh\ncase "$1" in -m) echo HB_SH7785;; -p) echo shle;; -s) echo QNX;; -r) echo 6.3.2;; esac')
        uname.chmod(0o700)
        (root / "version").write_text("M11222A\r\n")
        (root / "dsp").write_bytes(bytes(2363004))
        self.src = root / "flash"
        self.script = (raw.replace(raw.splitlines()[1], "PATH=" + str(self.tools)).replace("/dev/fs0", str(self.src))
                       .replace("/etc/L6Version.txt", str(root / "version"))
                       .replace("/mnt/EFS_RO/DSP/DM642/dvd_dm642.bin", str(root / "dsp"))
                       .replace("/mnt/", str(root) + "/").replace("/fs/", str(root) + "/"))
        self.elf = b"\x7fELF\x01\x01\x01" + bytes(11) + b"*\0" + bytes(8192) + ID + b"\0"
        self.image = bytearray(16384)
        struct.pack_into("<7sBIII", self.image, 0, b"imagefs", 2, len(self.image), 256, 96)
        struct.pack_into("<H6xI12xII20s", self.image, 96, 52, 0o100755, 4096,
                         len(self.elf), b"usr/Hmi/bin/HmiMain")
        self.image[4096:4096+len(self.elf)] = self.elf
        self.image[-6:] = b"SECRET"

    def invoke(self):
        with self.src.open("wb") as stream:
            stream.seek(BASE)
            stream.write(self.image)
        result = subprocess.run(["/bin/sh", "-c", self.script], timeout=10)
        self.assertEqual(self.src.read_bytes()[BASE:], self.image)
        return result.returncode, (self.usb / "DIAGNOSTIC.LOG").read_text()

    def test_exact_extent(self):
        rc, log = self.invoke()
        self.assertEqual(rc, 0, log)
        self.assertEqual((self.usb / "HMI.BIN").read_bytes(), self.elf)
        self.assertFalse((self.usb / "DSP.BIN").exists())
        self.assertEqual(json.loads((self.usb / "CICINFO.JSON").read_text())["hmi_bytes"], str(len(self.elf)))
        result = subprocess.check_output([sys.executable, str(build.HERE / "assess.py"), self.usb])
        self.assertIn(ID, result)
        self.assertIn(b"2026.12.16 tested", result)

    def test_stops(self):
        for offset, value, reason in [
            (0, b"X", "MAGIC"), (7, b"\1", "ENDIAN"), (96, b"\x01", "ENTRY"),
            (128, b"X", "NO_HMI"), (120, struct.pack("<I", 40), "EXTENT"),
            (124, struct.pack("<I", 99999), "EXTENT"), (4096, b"X", "ELF"),
            (4114, b"X", "NOT_SH"), (148, bytes(self.image[96:148]), "DUPLICATE")
        ]:
            with self.subTest(reason=reason):
                saved = self.image.copy()
                self.image[offset:offset+len(value)] = value
                rc, log = self.invoke()
                self.assertNotEqual(rc, 0)
                self.assertIn("STOP " + reason, log)
                self.assertFalse((self.usb / "HMI.BIN").exists())
                (self.usb / "DIAGNOSTIC.LOG").unlink()
                self.image = saved

    def test_missing_od(self):
        (self.tools / "od").unlink()
        self.assertIn("STOP NO_od", self.invoke()[1])

    def test_truncated(self):
        del self.image[5000:]
        self.assertIn("STOP SHORT_COPY", self.invoke()[1])

    def test_unaligned(self):
        struct.pack_into("<I", self.image, 120, 4101)
        self.image[4101:4101+len(self.elf)] = self.elf
        self.test_exact_extent()

    def test_wrong_version(self):
        (self.root / "version").write_text("M99999X")
        self.assertIn("STOP VERSION", self.invoke()[1])
        self.assertFalse((self.usb / "HMI.BIN").exists())

    def test_no_dd(self):
        (self.tools / "dd").unlink()
        self.assertIn("STOP NO_dd", self.invoke()[1])
