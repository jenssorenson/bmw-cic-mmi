"""Read public upstream metadata; report drift without merging or writing refs."""
import json, os, urllib.request
from pathlib import Path
BASE = Path(__file__).with_name("baseline.json")
def get(path):
    req = urllib.request.Request("https://api.github.com/repos/" + path,
        headers={"Accept":"application/vnd.github+json","User-Agent":"e70-upstream-monitor"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)
def detect(baseline, fetch=get):
    changes = []
    for repo, old in sorted(baseline.items()):
        sha = fetch(repo+"/git/ref/heads/main")["object"]["sha"]
        releases = fetch(repo+"/releases?per_page=1")
        tag = releases[0]["tag_name"] if releases else None
        for key, val in (("main",sha),("latest",tag)):
            if val != old[key]:
                changes.append({"repo":repo,"field":key,"before":old[key],"after":val})
    return changes
def main():
    changes = detect(json.loads(BASE.read_text()))
    report = ["## Upstream changes (review only)", ""]
    if not changes: report.append("No drift from reviewed baseline.")
    for c in changes:
        report.append("- {} {}: {} → {} (manual review required)".format(c["repo"],c["field"],c["before"],c["after"]))
    report += ["", "No merge, deployment, or release performed. Update baseline only after documenting triage."]
    text = "\n".join(report)
    print(text)
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"],"a") as f: f.write(text+"\n")
    if changes: print("::notice::Upstream changes detected; review the job summary")
if __name__ == "__main__": main()
