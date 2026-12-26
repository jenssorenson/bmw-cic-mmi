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
    cases = []
    for hmi, (sizes, states) in table.items():
        assignments = " ".join(f"{k}={states.get(t, 'unknown')}" for k, t in zip("abc", releases))
        cases.append(f"    '{hmi}') expected={next(iter(sizes))}; {assignments} ;;")
    checks = [f'assess {t} "${k}"' for k, t in zip("abc", releases)]
    return ((HERE / "probe.sh").read_text().replace("@PROFILES@", "\n".join(cases))
            .replace("@ASSESS@", "\n".join(checks)))


def package(out):
    out.mkdir(exist_ok=True, parents=True)
    archive = out / "CICINFO.zip"
    with ZipFile(archive, "w") as z:
        for name, data in {
            "copie_scr.sh": transform(render().encode()),
            "CIC.TAG": b"CICINFO-USB-1\n",
            "PROFILES.CSV": (HERE / "profiles.csv").read_bytes(),
            "README.TXT": (HERE / "README.md").read_bytes(),
        }.items():
            z.writestr(ZipInfo(name), data)
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    archive.with_suffix(".zip.sha256").write_text(f"{digest}  {archive.name}\n")
    return archive


if __name__ == "__main__":
    package(Path(sys.argv[1]))
