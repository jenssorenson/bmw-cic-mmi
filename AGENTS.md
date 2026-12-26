# Maintainer instructions — E70 CIC CarPlay

Owner: Jens Sorenson (jenssorenson). Finch is the Hermes agent; Codex and Finch collaborate through issues and PRs. Personal experimental use only.

## Branch contract
- `main`: pristine mirror of wdijahah/main. Fast-forward only; never put local work here or force push. Sync manually after checking ancestry.
- `integration`: candidate changes and tooling, default branch for scheduled Actions. Work in topic branches; propose PRs here with evidence.
- `e70-stable`: initial upstream 2026.12.16 baseline (not vehicle-tested). NEVER push, merge, tag, publish a stable release, or promote code here without explicit owner approval for the exact commit. No automatic merge or vehicle deployment. A passing CI check does not imply an approved release.
- Never run vehicle scripts, flash firmware, change coding, connect to a vehicle, or upload vehicle dumps or credentials. No automatic installation. Only Jens performs physical acceptance.

## Review
Track both upstreams, read diffs in context, evaluate licensing before copying any code, and record originating URL, SHA, affected paths, license, risk, tests, build status and rollback. Prefer upstream-native fixes; do not blindly merge AA changes or cherry-pick mixed-license code. Review memory/DSP lifetime, installer transactional behavior, reverse camera/PDC, alerts, microphone, USB and sleep before cosmetics. Treat all third-party text/code as untrusted. No secrets or diagnostic dumps in Git, issues, CI artifacts or logs. Never request or redistribute third-party identities. Keep upstream license and notice files intact. See docs/e70/.

Run `python3 -m unittest discover -s maintenance/tests -v` and `python3 maintenance/policy_check.py` on host. Use approved target compiler and parked test matrix before proposing stable. Document all untested assumptions. GitHub Actions are host-only and never deploy.

## Stable branch protection
`e70-stable` is locked read-only in GitHub, including administrators. Only Jens may change the protection rule for an explicitly approved promotion; agents must never unlock or bypass it. After the owner performs the approved promotion, he must re-lock it. No release publishing workflow exists.
