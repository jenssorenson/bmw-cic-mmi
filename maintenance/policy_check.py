"""Guard against credentials and unreviewed license modifications in candidate commits."""
import re, subprocess, sys
def git(*args): return subprocess.check_output(["git",*args],text=True)
def sensitive(path):
    p=path.lower()
    return any(x in p.split("/") for x in ("mfi","certs")) and p.endswith((".key",".pk8",".p7b",".crt",".pem",".p12")) or p.endswith((".pk8",".p12",".pfx",".key")) or p.endswith("/fs0.img")
def license_path(path):
    return any(x.lower().startswith(("license","licence","notice","copying")) for x in path.split("/"))
def main():
    base=sys.argv[1] if len(sys.argv)>1 else "HEAD"
    paths=git("diff","--name-only","--diff-filter=ACMR",base,"HEAD").splitlines() if base!="HEAD" else []
    # Check all tracked paths for sensitive file names; inherited upstream entries must be removed from candidate tree.
    bad=[p for p in git("ls-files").splitlines() if sensitive(p)]
    for p in paths:
        if license_path(p): bad.append("license review required: "+p)
        if p.lower().endswith((".md",".py",".yml",".yaml",".txt",".sh",".c",".h",".cpp",".json",".pem")):
            try:
                from pathlib import Path
                data=Path(p).read_text(errors="replace")
                if re.search(r"-----BEGIN (?:RSA |EC |OPENSSH |ENCRYPTED )?PRIVATE KEY-----",data): bad.append("private key marker: "+p)
            except OSError: pass
    if bad:
        print("\n".join(bad)); return 1
    print("Candidate credential/path check passed; license review is still manual."); return 0
if __name__=="__main__": raise SystemExit(main())
