# Deployment: Disaster Response Coordination

How to run a tagged release of this system on a machine, how to check it is healthy, and what is true about hosting. **Status, stated up front (2026-12-07):** a free demo is hosted at `https://drazer886.pythonanywhere.com` (section 5). It was first deployed from the branch `HW-submissions`, not from the tag, and has not yet been redeployed from `v1.0.0`: a redeploy from the tag was not recorded (no date, time or smoke-test output exist for it); the tag itself was cloned and run on a clean Ubuntu virtual machine (section 7). The steps in section 2 run the release on one machine over plain HTTP. Proof that the setup works on a clean environment is in section 7.

The annotated tag `v1.0.0` exists on the remote (commit `f680a14`; the GitHub release was published on 2026-11-30). The steps below were run from that tag on a clean Ubuntu virtual machine on 2026-12-07 (section 7, third environment) and the build's own CI job runs the same path.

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

What each step should do (from `docs/evidence/m13-command-outputs.md` for `./script/setup`, `./script/seed` and the account step that `./script/bootstrap` runs in sequence; `./script/bootstrap` itself was recorded in the section 7 runs):

1. `git checkout v1.0.0` prints a note that you are in a detached HEAD state. That is normal for a tag. Confirm with `git describe --tags`, which must print `v1.0.0`.
2. `./script/bootstrap` runs setup (virtual environment, pinned packages, nine migrations), seed (demo units and one scenario run) and `./script/enrol`. Recorded for the steps it chains: setup ends with `migrate.py: 9 migration(s) applied, database at data/dev.sqlite` then `setup complete`; seed ends with `seed complete`; the account step prints `Account ready: demo-dispatcher (dispatcher) in data/dev.sqlite` and a one-time password and phone setup key, **shown once, so write them down**. It ends with `bootstrap complete` (recorded: container, CI runner and clean VM runs in section 7; 23 seconds on the VM).
3. Type the phone setup key into an authenticator app.
4. `./script/start` keeps the terminal busy and serves `http://127.0.0.1:8080`.

If you prefer the steps one at a time, `./script/setup`, `./script/seed` and `./script/enrol` are identical to what `./script/bootstrap` calls, in that order.

To move to a different tag later, stop the app and see `docs/runbook.md` section 9 (rollback): the same procedure applies in both directions.

## 3. Verify health

1. Liveness: in a second window, `curl http://127.0.0.1:8080/healthz` must print `{"status":"ok"}` (recorded, HTTP 200). HTTP 500 means the database cannot be opened: `docs/runbook.md` section 6, F-08.
2. A signed-out page must be refused: `GET /dispatcher` answers HTTP 401 (recorded). That is correct, not a fault.
3. Post-deploy smoke test against a running URL: `python tools/smoke_remote.py BASE_URL` (add `--check-host` for a local URL). It exits 1 with one `FAIL` line per problem. Recorded output against a local deployment in a bare container and in CI: `PASS all smoke checks against http://127.0.0.1:8080`. Against the hosted URL it printed `PASS all smoke checks against https://drazer886.pythonanywhere.com` on 2026-11-29 (section 5, from the branch commit); the same check from a redeploy of the tag was not recorded; the deployed-system smoke test now runs against the site every six hours (section 4). The repository's own `./script/smoke` is a different, local check and ends with `smoke: all checks passed` (recorded).
4. End to end: `./script/demo-proposal`, sign in at `http://127.0.0.1:8080/login`, and approve the proposal on `/dispatcher` within 4 minutes.

## 4. Where logs live

- Application output: the terminal window that runs `./script/start` (Flask's development-server warning and one line per request). Nothing else is written to disk.
- Sign-in events: rows in the `auth_events` table of the database.
- Test and capture records: `docs/evidence/`.

### Monitoring (added 2026-12-07)

- **Health endpoint:** `GET /healthz` answers `{"status":"ok"}` with HTTP 200.
- **Check:** `.github/workflows/monitor.yml` runs `tools/smoke_remote.py` against the deployed address every six hours (and on demand from the Actions tab). The release workflow runs the same check after a release is published (job `smoke-deployed`). The address is the repository variable `DEPLOYED_URL`, or the author's PythonAnywhere demo if it is not set.
- **Log destination somebody other than the author can read:** each run's log in the repository's Actions tab. The repository is public, so anyone with a GitHub account can open it.
- **Alert:** a failed run turns red, and GitHub emails the person who last edited the schedule line in `monitor.yml` (and anyone watching the repository's Actions). It has not yet been proven by a real failure: until one happens, this is how GitHub documents it, not something observed here.
- **Limits:** GitHub switches scheduled workflows off after 60 days without repository activity; and the free PythonAnywhere demo expires after a month unless Extend is pressed, which turns the check red on purpose.

There is no log shipping, rotation or retention. On the hosted demo the host's own pages hold the logs: the host's own log pages are on its Web tab (their names were not recorded here), and the readable log destination is the monitor's run log in the repository's Actions tab. No log destination other than the author's account exists.

## 5. Hosting options

The host is a PythonAnywhere free (Beginner) account. This section records what the author did on the night of 2026-11-29 (Attempt 1), the vendor facts read that day, the steps used, and the answers to the four questions the assignment asks about a deployment.

### Attempt 1: trial deployment from the branch (2026-11-29, evening Central) — what actually happened

Deployed by the author on a PythonAnywhere free (Beginner) account, from branch `HW-submissions` at commit `0332190` (the tag `v1.0.0` did not exist yet; it was created the next day, and the deployment was not redone from it on the host: a redeploy from the tag was not recorded). URL: `https://drazer886.pythonanywhere.com`. The author typed the console and Web-tab steps; the assistant checked the public site from outside.

| Step | Result (real, in order) |
|---|---|
| Python version | `python3.11` was available; `python3.11 -m venv .venv` worked |
| `pip install --require-hashes -r requirements.txt` | succeeded: Flask 3.1.3, argon2-cffi 25.1.0, Jinja2 3.1.6, Werkzeug 3.1.9 and the other runtime pins (screenshot taken by the author) |
| First mistake (the author's, from a placeholder in the instructions) | `export DB_PATH=/home/USER/data/app.sqlite` left the word `USER` in: `./script/seed` stopped with `mkdir: cannot create directory '/home/USER': Permission denied` |
| Second mistake | the home folder is `/home/Drazer886` (capital D); Linux paths are case-sensitive, so `/home/drazer886/...` failed with `Permission denied`. Fixed by using `$HOME/data/app.sqlite` |
| Running `./script/start` on the host | `Address already in use`: PythonAnywhere owns port 8080 and runs the app through its WSGI file; `./script/start` is not used there |
| Before the web app existed | `https://drazer886.pythonanywhere.com/healthz` answered HTTP 404 with PythonAnywhere's "Coming Soon" page (HTTPS worked) |
| After the web app was created and reloaded | `/healthz` answered `HTTP 200 {"status":"ok"}` with the security headers (Content-Security-Policy, X-Frame-Options, X-Content-Type-Options, Cache-Control: no-store); `/login` answered HTTP 200 |
| **First smoke test of the live site** | `python tools/smoke_remote.py https://drazer886.pythonanywhere.com` printed `FAIL /dispatcher: answered 200 while signed out, so the sign-in is OFF (expected 401)`. **A real defect (DEF-044, S2):** production mode did not force the sign-in on when the host did not set `AUTH_ENFORCED=1`. The console was open to a signed-out caller for about ten minutes (demo data only) |
| Mitigation | the author added `os.environ["AUTH_ENFORCED"] = "1"` to the WSGI file and reloaded |
| Smoke test after the mitigation | `PASS all smoke checks against https://drazer886.pythonanywhere.com`; signed-out `/dispatcher` answered HTTP 401; `/login` HTTP 200; `/healthz` `{"status":"ok"}` |
| Code fix | production mode now always enforces the sign-in (DEF-044, commit `1df9e2a`, regression test `tests/integration/test_production_gate.py`) |

Confirmed by the author on 2026-11-29: the PythonAnywhere signup was free and asked for **no payment card**. The elapsed time of the first deployment was not recorded. The elapsed time of a redeploy from the tag, and the author's signed-in check of the console over HTTPS on the live site, were not recorded.

### The steps (prepared from the vendor pages, then used in Attempt 1; mistakes and fixes are in the table above)

Source: vendor pages read on 2026-11-29 (`help.pythonanywhere.com/pages/FreeAccountsFeatures/`, `pythonanywhere.com/pricing/`, `blog.pythonanywhere.com/221/`), all undated pages. Facts the research could not confirm at the time, and what the attempt then showed: signup needed no card (author, 2026-11-29); Python 3.11 was offered (Attempt 1 table); the host passed the `Host` name unchanged (the smoke test passed with `ALLOWED_HOSTS` set); whether it forwards `X-Forwarded-Proto` was not checked. Facts it did find: a 512 MiB private home directory (so the SQLite file survives restarts), free HTTPS, one web app at `<username>.pythonanywhere.com`, and that a free app expires after 1 month unless you click Extend. Render (no persistent disk), Fly.io (card on file) and Hugging Face Docker Spaces (paid plan) were ruled out from their own pages.

1. Sign up for a Beginner account (it asked for no card).
2. In a Bash console: `git clone https://github.com/DranzerZERogue56/disaster-response-coordination.git app`, `cd app`, `git checkout v1.0.0` (Attempt 1 used the branch; a redeploy from the tag was not recorded).
3. Create a virtual environment with Python 3.11 (3.12 if 3.11 is not offered: say so in the transcript) and run `pip install --require-hashes -r requirements.txt` inside it.
4. Web tab: Add a new web app, Manual configuration, the same Python version, the virtual environment, source directory `/home/<user>/app`.
5. In the WSGI file the Web tab links to, set the production settings **before** the app is created, then expose it:
   ```python
   import os, sys
   sys.path.insert(0, "/home/<user>/app")
   os.environ["APP_ENV"] = "production"
   os.environ["AUTH_ENFORCED"] = "1"   # belt and braces: since DEF-044 production always enforces the sign-in anyway
   os.environ["DB_PATH"] = "/home/<user>/data/app.sqlite"
   os.environ["SESSION_SIGNER"] = "<48 random characters, never committed>"
   os.environ["ALLOWED_HOSTS"] = "<user>.pythonanywhere.com"
   from src.web_ui.app import create_app
   application = create_app()
   ```
   Generate the signer value with `python -c "import secrets;print(secrets.token_urlsafe(48))"`. Do not paste it into any file in the repository.
6. `mkdir ~/data`, then create the database and a first account from the console with the same environment variables set: `DB_PATH=/home/<user>/data/app.sqlite python tools/migrate.py /home/<user>/data/app.sqlite`, then `./script/enrol` with that `DB_PATH` (type the phone key into an authenticator app).
7. Press Reload on the Web tab and open `https://<user>.pythonanywhere.com/login`. Sign in with the password and the phone code.
8. Verify: `python tools/smoke_remote.py https://<user>.pythonanywhere.com` must print `PASS all smoke checks`.
9. Press Extend on the Web tab (the app expires in one month otherwise).

What production mode already does for a hosted deployment: the app refuses to start unless `DB_PATH`, `SESSION_SIGNER` and `ALLOWED_HOSTS` are set, it refuses `AUTH_ENFORCED=0`, and the session cookie is always `Secure` (DEF-042) even though TLS ends at the host's proxy. The host passed the original `Host` header unchanged (the smoke test passed with `ALLOWED_HOSTS` set); if every request ever answers HTTP 400, check `ALLOWED_HOSTS` first.

The four questions the assignment asks, answered:

| Question | Answer |
|---|---|
| Which host, and what was deployed? | PythonAnywhere free (Beginner) account, user `drazer886`. First deployed from branch `HW-submissions` at `0332190` on 2026-11-29; a redeploy from `v1.0.0` was not recorded |
| Which constraints in section 1 did the host change? | HTTPS: the host ends it (free HTTPS), and production mode makes the session cookie Secure-only (DEF-042). Host names: `ALLOWED_HOSTS` set to the site name; the host passes `Host` unchanged. Persistent disk: a 512 MiB private home folder holds the SQLite file. No other change |
| What did it cost and who pays? | $0. No card was asked for (author, 2026-11-29). Vendor pages read 2026-11-29. No paid plan was researched. The free app expires after one month unless Extend is pressed (vendor blog, read 2026-11-29). The author owns the account |
| URL and health check | `https://drazer886.pythonanywhere.com`; `/healthz` answered HTTP 200 `{"status":"ok"}` (Attempt 1 table) |

## 6. If the free host lapses: the fallback

The hosted demo is a free account with a one-month expiry and one web app. If it lapses or is deleted, the equivalent is the local run in section 2 on any machine with git, Python 3.11 or newer and curl, which section 7 shows working on clean machines, together with the recorded demo `docs/presentation/demo-fallback.mp4`. The author has no hosting budget (confirmed by the author, 2026-12-07), so a move to an always-on host would need someone to choose and pay for one. This document does not price one: no paid plan was researched. A real production deployment would also need HTTPS designed by the project (CR-013), a persistent disk for the SQLite file and backups (`docs/runbook.md` section 4, backup row).

## 7. Proof of reproduction

Three environments are recorded below: a bare Debian container (the author's laptop), a GitHub-hosted runner (CI), and a clean Ubuntu virtual machine (the author's laptop, 2026-12-07). Run 2 of `docs/clean-machine-test.md` was recorded on the clean virtual machine below; a run by a second person has not been done.

Do not write anything in the table below that was not observed. A field that was not recorded says "not recorded".

| Field | Value |
|---|---|
| Environment (where: machine, OS, container or CI runner, who owns it) | A bare `debian:bookworm-slim` container (Debian 12, x86_64, no git, no Python, no curl) under Docker Desktop on the author's laptop. Owner: the author. A second environment, a GitHub-hosted Ubuntu runner, is the CI "fresh-install" job (its run summary is added here once it has run). |
| Tag or commit deployed | Branch `HW-submissions` at commit `9fb6db0` (the `v1.0.0` tag did not exist yet; the rollback used a local stand-in tag `v1.0.0-rehearsal`. The tag itself was run on the VM, below) |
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

### Third environment: a clean virtual machine (2026-12-07)

| Field | Value |
|---|---|
| Environment | A new WSL2 virtual machine, Ubuntu 24.04.5 LTS, Python 3.12.3, git 2.43.0, on the author's own laptop and network (not another person's computer). Normal user `tester`; no copy of the author's `.env` or virtual environment. |
| Approval | The author reports that the instructor approved the use of a virtual machine for this run; no written confirmation is in the repository. |
| Tag or commit deployed | `v1.0.0` (`f680a14`) cloned from GitHub. The demo seed tool is not in the tag, so the six demo steps and the test suite were run from branch `HW-submissions` at `2a6ca3e` |
| Date | 2026-12-08 00:34 UTC (2026-12-07 6:34 PM Central) |
| Operator | The assistant typed the commands; the author supplied the phone code for the sign-in |
| Elapsed | clone 1 s, `./script/bootstrap` 23 s (exit 0), `/healthz` after 1 s; `PASS all smoke checks` |
| What broke | Nothing in the tag run. The suite on Ubuntu had one failure (`tests/unit/test_exe.py`: the test looks for a program named `python`; Ubuntu only has `python3`). 954 passed, 1 failed, 96.26% coverage, 326 s |
| Demo | All six demo steps produced the output in `docs/presentation/demo-script.md` (driven by a script, 22 seconds in all, so it says nothing about timing under a human) |

Full record: `docs/evidence/m15-clean-vm-run.md`.

Related evidence that already exists and is not a substitute for this table: `docs/clean-machine-test.md` (run 1, by a tester who was not the author, on 2026-11-21: a partial run that was not timed; run 2, on a clean virtual machine, 2026-12-07) and `docs/evidence/m13-command-outputs.md` (the recorded run of every documented command on 2026-11-23).
