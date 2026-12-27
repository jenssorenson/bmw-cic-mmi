"""Read completed USB reports and print upstream evidence on the host."""
import csv
import json
import hashlib
import re
from pathlib import Path
import sys


def assess(report, database):
    results = {}
    for row in csv.DictReader(database.read_text().splitlines()):
        tag = row["release"]
        results.setdefault(tag, ("unknown", "no build match", row["commit"]))
        if row["hmi"] != report["hmi_file_build"]:
            continue
        state = row["status"]
        if state != "unsupported" and report["dsp_bytes"] != row["dsp_bytes"]:
            state = "unknown"
        results[tag] = (state, "expected DSP bytes " + row["dsp_bytes"], row["commit"])
    return results


def stock_dsp(data):
    if len(data) != 2363004 or data[:4] != bytes.fromhex("819de0a0"):
        return False
    checksum = 2166136261
    for byte in data:
        checksum = ((checksum ^ byte) * 16777619) & 0xffffffff
    return checksum == 0x097e4234


def inspect_files(root, report):
    for key in ("dsp", "hmi"):
        name = key.upper() + ".BIN"
        path = root / name
        if not path.exists():
            continue
        size = path.stat().st_size
        if (path.is_symlink() or not path.is_file() or not 0 < size <= 33554432
                or str(size) != report[key + "_bytes"]):
            raise SystemExit("Invalid or incomplete " + name)
        data = path.read_bytes()
        print(name, size, "bytes SHA-256", hashlib.sha256(data).hexdigest())
        if key == "dsp":
            print("DSP 4.05 stock profile", "match" if stock_dsp(data) else "unconfirmed")
            continue
        builds = set(re.findall(
            rb"CIC_L[56]_[A-Za-z0-9]{1,12} B[0-9]{4}-[0-9]{3}-[0-9]{4}[A-Z]{1,2} Build [0-9]{1,4}(?![0-9])",
            data))
        if len(builds) == 1:
            build = builds.pop().decode("ascii")
            if report["hmi_file_build"] in ("unknown", build):
                report["hmi_file_build"] = build
                continue
        report["hmi_file_build"] = "unknown"


def main(root):
    if (root / "DIAGNOSTIC.LOG").read_text().splitlines()[-1:] != ["COMPLETE"]:
        raise SystemExit("Incomplete run")
    report = json.loads((root / "CICINFO.JSON").read_text())
    inspect_files(root, report)
    here = Path(__file__).resolve().parent
    db = here / "profiles.csv"
    if not db.exists():
        db = here / "PROFILES.CSV"
    print("Upstream file profiles only. Vehicle compatibility unknown.")
    print("HmiMain", ascii(report["hmi_file_build"]), "DSP bytes", ascii(report["dsp_bytes"]))
    for tag, (state, reason, sha) in assess(report, db).items():
        print(tag, state, reason)
        print(f"https://github.com/wdijahah/bmw-cic-mmi/blob/{sha}/cpl/README.md")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
