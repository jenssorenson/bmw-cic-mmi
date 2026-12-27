"""Build only the read-only probe using the existing host encoder."""
import csv
import hashlib
from pathlib import Path
import re
import sys
from zipfile import ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "aa/tools"))
from encdec_sh import transform


def render():
    table = {}
    releases = {}
    for row in csv.DictReader((HERE / "profiles.csv").read_text().splitlines()):
        tag, commit, hmi, size, state = row.values()
        if not (re.fullmatch(r"[0-9.a-z-]+", tag)
                and re.fullmatch(r"[0-9a-f]{40}", commit)
                and re.fullmatch(r"[A-Za-z0-9_ -]+", hmi)
                and re.fullmatch(r"[0-9]+", size)
                and state in {"tested", "untested", "unsupported", "not-recommended"}):
            raise ValueError(row)
        releases[tag] = commit
        sizes, states = table.setdefault(hmi, (set(), {}))
        sizes.add(size)
        if tag in states or len(sizes) != 1:
            raise ValueError(row)
        states[tag] = state
    if list(releases) != ["2026.12.16", "2026.12.19-pr2", "2026.12.19-pr3dev"]:
        raise ValueError("Update template for new releases")
    blocked = ["'" + hmi + "'" for hmi, (_, states) in table.items()
               if "unsupported" in states.values()]
    script = (HERE / "probe.sh").read_text().replace("@BLOCKED@", "|".join(blocked))
    if not blocked or len(script.encode()) > 8967:
        raise ValueError("Check safety exclusions and USB script size")
    return script


def targeted():
    common = render()
    header = common[:common.index("stage PLATFORM_OK") + len("stage PLATFORM_OK")]
    reports = common[common.index("stage REPORTS"):common.index("capture() {")]
    reports = reports.replace("cat cp;", "cat cp dd od;")
    script = header + "\n" + (HERE / "target.sh").read_text() + reports + "stage COMPLETE\n"
    if len(script.encode()) > 8967:
        raise ValueError("Target probe exceeds tested script length")
    return script


def package(out, target=False):
    out.mkdir(exist_ok=True, parents=True)
    archive = out / "CICINFO.zip"
    readme = (HERE / "README.md").read_text()
    if target:
        readme = ((HERE / "TARGET.md").read_text() + "\n" +
                  readme[readme.index("## Prepare"):readme.index("## Interpreting")])
    with ZipFile(archive, "w") as z:
        for name, data in {
            "copie_scr.sh": transform((targeted() if target else render()).encode()),
            "CIC.TAG": b"CICINFO-USB-1\n",
            "PROFILES.CSV": (HERE / "profiles.csv").read_bytes(),
            "assess.py": (HERE / "assess.py").read_bytes(),
            "README.TXT": readme.encode(),
        }.items():
            z.writestr(ZipInfo(name), data)
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    archive.with_suffix(".zip.sha256").write_text(f"{digest}  {archive.name}\n")
    return archive


if __name__ == "__main__":
    package(Path(sys.argv[1]), target="--target-hmi" in sys.argv[2:])
