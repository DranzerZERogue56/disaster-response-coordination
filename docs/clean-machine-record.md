The record the course asks for (date, tester, operating system, tag, commit, minutes, every gap found). This was run on a clean VM, using a different OS, and was needed to run differently.

| Field | Value |
|---|---|
| Date | 2026-12-10 (Central; the commands ran at about 03:10 UTC on 2026-12-11) |
| Tester | No second person. The assistant typed the commands and followed `README.md` literally; the instructor approved a clean virtual machine on the author's own machine in place of a second person (the author's report; no written confirmation is in the repository). Not an independent test: the operator knew the project. |
| Operating system | Ubuntu 24.04.5 LTS in a new WSL2 virtual machine on the author's laptop (the author's own machine runs Windows 11), Python 3.12.3, git 2.43.0, a normal user, no copy of the author's `.env`, virtual environment or database |
| Tag and commit | Candidate for `v1.0.1`, commit `eec21ed624406ce297eb4bae3ce60f8a594ea8c4`, cloned from GitHub with the README's `git clone` line. The tag is cut on a later commit that adds only documentation and this record; `src/`, `migrations/` and `script/` are identical |
| Minutes to first successful run | 0.5 (29 seconds from the start of `git clone` to an approved proposal): clone 1 s, `./script/setup` 26 s, `./script/seed`, `./script/enrol`, `./script/start` answering `/healthz` at 28 s, then sign-in with the phone code and `Proposal 1 approved; unit 1 notified.` at 29 s |
| Things guessed / files other than the README opened / author intervention | 0 / 0 / none (README section 6 was followed as written; the sign-in code was computed from the setup key, standing in for an authenticator app) |
| Other README checks | `./script/smoke` ended `smoke: all checks passed` |
| Full suite on the VM | `./script/test`: **980 passed**, `Total coverage: 96.26%`, 434.75 s, with the app stopped |

**Gaps found, and fixed**
1. README section 7 did not tell the reader to stop the app before `./script/test`. With the demo app still running on port 8080, the first run reported **975 passed and 5 failed** (the five `tests/unit/test_clean_machine_tool.py` tests, which refuse to run while the port is busy). The README now says to stop the app first, and the re-run with the app stopped passed all 980.

Earlier clean-environment runs: a bare Debian container, the GitHub-hosted runner and an Ubuntu VM on 2026-12-07 are in `docs/deployment.md` section 7; run 1 by a tester who was not the author (2026-11-21, partial, untimed) is in `docs/clean-machine-test.md`.
