# Deployment: Disaster Response Coordination

How to run a tagged release of this system on a machine, how to check it is healthy, and what is true about hosting. **Status, stated up front:** nothing is hosted today. The steps below run the release on one machine over plain HTTP. The sections on hosting and on proof of reproduction are deliberately incomplete and say what will fill them.

The tag `v1.0.0` is created by the release workstream of Milestone 14. Until it exists in the repository, `git checkout v1.0.0` fails; the latest tag at the time of writing is `v0.9.0-rc.2`. **UNVERIFIED** until the tag exists and the steps below have been run from it.

## 1. Target and constraints

| Item | What is true |
|---|---|
| Target | one machine, one process, `http://127.0.0.1:8080`, one SQLite file (`DB_PATH`, default `data/dev.sqlite`) |
| Operating system | built and recorded on Windows 11 with Git Bash; CI runs on Linux with Python 3.11 and 3.12 (`docs/ci-pipeline.md`) |
| Python | 3.11.8 recorded; the CI also runs 3.12 |
| Network | the app listens on `127.0.0.1` only (`script/start`). Other host names are refused with HTTP 400 unless listed in `ALLOWED_HOSTS` (DEF-036). It speaks plain HTTP: there is no HTTPS yet (CR-013, deferred) |
| Sign-in | a password plus a six-digit code from an authenticator app on the account holder's phone (ADR 0008). Field intake over HTTP is refused while the sign-in is on (DEF-032) |
| Model | optional local Ollama on the same machine; off by default (`OLLAMA_ENABLED=0`) |
| Concurrency | one SQLite file, one instance; do not run two instances on one file |
| Secrets | none are required. `SESSION_SIGNER` is optional. Configuration is documented in `.env.example` |

## 2. Run the system from a tag

From Git Bash, in a folder where you want the project:

```
git clone https://github.com/DranzerZERogue56/disaster-response-coordination.git
cd disaster-response-coordination
git checkout v1.0.0
./script/bootstrap
./script/start
```

What each step should do (from `docs/evidence/m13-command-outputs.md` for `./script/setup`, `./script/seed` and the account step that `./script/bootstrap` runs in sequence; `./script/bootstrap` itself has no recorded output yet and is **UNVERIFIED** here):

1. `git checkout v1.0.0` prints a note that you are in a detached HEAD state. That is normal for a tag. Confirm with `git describe --tags`, which must print `v1.0.0`.
2. `./script/bootstrap` runs setup (virtual environment, pinned packages, nine migrations), seed (demo units and one scenario run) and `./script/enrol`. Recorded for the steps it chains: setup ends with `migrate.py: 9 migration(s) applied, database at data/dev.sqlite` then `setup complete`; seed ends with `seed complete`; the account step prints `Account ready: demo-dispatcher (dispatcher) in data/dev.sqlite` and a one-time password and phone setup key, **shown once, so write them down**. It ends with `bootstrap complete` (from the script's source, not from a recorded run).
3. Type the phone setup key into an authenticator app.
4. `./script/start` keeps the terminal busy and serves `http://127.0.0.1:8080`.

If you prefer the steps one at a time, `./script/setup`, `./script/seed` and `./script/enrol` are identical to what `./script/bootstrap` calls, in that order.

To move to a different tag later, stop the app and see `docs/runbook.md` section 9 (rollback): the same procedure applies in both directions.

## 3. Verify health

1. Liveness: in a second window, `curl http://127.0.0.1:8080/healthz` must print `{"status":"ok"}` (recorded, HTTP 200). HTTP 500 means the database cannot be opened: `docs/runbook.md` section 6, F-08.
2. A signed-out page must be refused: `GET /dispatcher` answers HTTP 401 (recorded). That is correct, not a fault.
3. Post-deploy smoke test against a running URL: `python tools/smoke_remote.py http://127.0.0.1:8080`. That tool is added by another workstream of this milestone and may not exist in your checkout; if the file is missing, use steps 1 and 2 and the repository's own `./script/smoke`, which ends with `smoke: all checks passed` (recorded). **UNVERIFIED** until the tool is integrated and run.
4. End to end: `./script/demo-proposal`, sign in at `http://127.0.0.1:8080/login`, and approve the proposal on `/dispatcher` within 4 minutes.

## 4. Where logs live

- Application output: the terminal window that runs `./script/start` (Flask's development-server warning and one line per request). Nothing else is written to disk.
- Sign-in events: rows in the `auth_events` table of the database.
- Test and capture records: `docs/evidence/`.

There is no log shipping, rotation or retention. **UNVERIFIED** for any hosted setup, because none exists.

## 5. Hosting options

A free host is being attempted by the author on the night of 2026-11-29. This section will be completed from what he actually does: the host chosen, the commands run, what worked, what broke and how long it took. Until then it holds no claims about any hosting service, and nothing below should be read as a verified procedure.

Questions this section must answer once the attempt is done, so the record is not left vague:

1. Which host, and what was the tag deployed?
2. Which of the constraints in section 1 did the host change (HTTPS, host names, a persistent disk for the SQLite file)?
3. What did it cost and who pays?
4. What was the URL, and did `curl <URL>/healthz` print `{"status":"ok"}`?

## 6. If it is not hosted: the constraint and the equivalent

If the free-host attempt does not produce a working deployment, this is the argued position and the equivalent the project offers instead.

**The constraint.**
- **No HTTPS yet.** CR-013 deferred transport security. A sign-in over plain HTTP on the public internet would send the password in the clear, so putting the current build on a public address would be a security regression, not a deployment.
- **A phone-code sign-in.** Every dispatcher needs an account with a phone-held key created by a command-line tool (`tools/enrol_dispatcher.py`); there is no sign-up page (backlog B-18).
- **A localhost-only design.** `script/start` binds `127.0.0.1`, other Host names are refused (DEF-036), and the SQLite file lives on the machine's disk. The design assumes one trusted machine.
- **No budget.** Nothing in the project is paid for; the author has stated no hosting budget (**Ben to confirm**).

**The equivalent.** The release is deployed from the tag onto a machine that is not the author's development checkout, with the same steps a host would need: clone, `git checkout v1.0.0`, `./script/bootstrap`, `./script/start`, health check. The proof that this works on a machine that is not the author's is the CI fresh-install job and the independent clean-machine run, recorded in section 7 once they exist. Existing evidence of the same path being run by a person other than the author: `docs/clean-machine-test.md`. Existing recorded run of every documented command, in a fresh clone: `docs/evidence/m13-command-outputs.md`.

**Honest hosting cost estimate (UNVERIFIED, not sourced).** Providers' free plans, prices and sleep policies change and I have not checked any of them for this document. As a planning assumption only: a free tier is plausible for a single small process with a small disk, a paid always-on small instance is in the range of a few US dollars a month, and a domain name is an extra yearly cost. Treat all of that as a guess to be replaced by the price shown on the provider's page on the day. A real deployment would also need HTTPS (CR-013), a persistent disk for the SQLite file, and backups (`docs/runbook.md` section 4, backup row, **UNVERIFIED**).

## 7. Proof of reproduction

TO BE FILLED FROM A REAL RUN: the CI fresh-install job summary and the independent clean-machine run.

Do not write anything in the table below that was not observed. A field that was not recorded says "not recorded".

| Field | Value |
|---|---|
| Environment (where: machine, OS, container or CI runner, who owns it) | A bare `debian:bookworm-slim` container (Debian 12, x86_64, no git, no Python, no curl) under Docker Desktop on the author's laptop. Owner: the author. A second environment, a GitHub-hosted Ubuntu runner, is the CI "fresh-install" job (its run summary is added here once it has run). |
| Tag or commit deployed | Branch `HW-submissions` at commit `9fb6db0` (the `v1.0.0` tag does not exist yet; the rollback used a local stand-in tag `v1.0.0-rehearsal`) |
| Date and start time | 2026-11-30 01:27 UTC (2026-11-29 19:27 Central) |
| Operator (who typed the commands) | The assistant ran `tools/container_proof.sh` at the author's request; the author has not yet re-run it by hand |
| Elapsed time, from `git clone` to a healthy `/healthz` | About 15 seconds (clone at +18 s, healthy answer at +32 s of the 45-second container run), after 17 seconds to install git, Python 3.11.2 and curl |
| Attempts and what broke (one line per failure: command, message, fix) | Attempt 1: `git: command not found` (fix: Debian install line in the README); `setup stopped: no Python 3.11 or newer was found` (the new prerequisite check; fix: install python3 and python3-venv); `python: command not found` in the README's enrol step (fix: `./script/enrol` and `./script/demo-proposal`). Attempt 2: no failures. |
| Final check output (`curl .../healthz`) | `{"status":"ok"}` with `HTTP 200`; `python tools/smoke_remote.py` printed `PASS all smoke checks`; the signed-out console answered HTTP 401 |

The full unedited transcript is `docs/evidence/m14-container-proof-and-rollback.md`.

### Second environment: a GitHub-hosted runner (CI job "fresh-install")

| Field | Value |
|---|---|
| Environment | A GitHub Actions hosted virtual machine: Linux 7.0.0-1020-azure, Ubuntu 26.04.1 LTS, x86_64, Python 3.14.4 (not the 3.11 the project is tested on; the pinned packages installed and ran anyway). Owned by GitHub, not by the author. |
| Run | https://github.com/DranzerZERogue56/disaster-response-coordination/actions/runs/46335401476 (job "fresh-install", commit `20d4f1a`, 2026-11-30 01:31 UTC) |
| Operator | The workflow itself (no human typing): a new empty clone, `./script/bootstrap`, `./script/start`, `./script/demo-proposal` (the job calls the same Python tool), `python tools/smoke_remote.py` |
| Elapsed | `./script/bootstrap` took **7 seconds**; `/healthz` answered after **2 seconds** of waiting |
| What broke the first time | The first two runs (commits `9fb6db0` and `36d06a6`) **failed at `./script/bootstrap` with `Permission denied`**: the file had no executable bit in git (DEF-043). Fixed in `084bdeb` with a test that checks every script. The same runs also failed the history secret scan because a line in `tools/container_proof.sh` named a password variable; it was reworded and the old commit was recorded as a reviewed false positive. |
| Result | `GET /healthz` returned `{"status":"ok"}`; the demo proposal was created (`Proposal 1 is waiting for a person (unit 1 is held for it).`); `PASS all smoke checks against http://127.0.0.1:8080`; "All steps passed." |

Related evidence that already exists and is not a substitute for this table: `docs/clean-machine-test.md` (run 1, by a tester who was not the author, on 2026-11-21: a partial run that was not timed; run 2 on the final documentation is still to do) and `docs/evidence/m13-command-outputs.md` (the recorded run of every documented command on 2026-11-23).
