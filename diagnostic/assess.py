"""Read completed USB reports and print upstream evidence on the host."""
import csv
import json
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


def main(root):
    if (root / "DIAGNOSTIC.LOG").read_text().splitlines()[-1:] != ["COMPLETE"]:
        raise SystemExit("Incomplete run")
    report = json.loads((root / "CICINFO.JSON").read_text())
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
