# Handoff Guide: Disaster Response Coordination

This follows the course handoff template section by section. It is written for the engineer who inherits this project and cannot ask the author a question.

**How to read the status marks.** Command outputs in section 1 are copied from `docs/evidence/m13-command-outputs.md`, a real recorded run in a fresh clone (2026-11-23, Windows, Python 3.11.8). Anything not recorded is marked **UNVERIFIED**. Anything still waiting for the author is marked in square brackets, for example `[TAG REDEPLOY]`. Where a decision was the author's, the sentence says he confirmed it and on what date. The licence defence in section 9 is the author's own wording.

## 0. Thirty-second orientation

- **What it is:** a decision-support tool for an emergency dispatcher: field reports go in, the system proposes which responder unit to send and how sure it is, and a person approves, modifies or rejects the proposal.
- **Who uses it:** a dispatcher (one person at one console), and a student or evaluator reading the design. There are no production users: the only deployment is a free demo on PythonAnywhere (section 3).
- **Status as of 2026-11-29:** prototype, working on one machine over plain HTTP; release v1.0.0 was tagged and published on 2026-11-30 (see `CHANGELOG.md`). Open defects are in `docs/defect-log.md`; section 5 lists the ones that matter.
- **Deployed at:** a free demo on PythonAnywhere, `https://drazer886.pythonanywhere.com` (first deployed from branch `HW-submissions` on 2026-11-29; [TAG REDEPLOY: redeployed from the `v1.0.0` tag on a date to be recorded]). It also runs locally; see `docs/deployment.md` for what happened and why.
- **Start here:** `README.md` to run it, `docs/architecture.md` (section 0) to understand it, this file to take it over, `docs/onboarding.md` for the vocabulary.

## 1. Day one: get it running (target: under 30 minutes)

Windows 11 needs Git Bash for every `./script/...` command. Recorded timings are from the author's machine, not a stranger's; the independent run is in `docs/clean-machine-test.md`.

| Step | Command | Expected result | If it fails |
|---|---|---|---|
| 1 | `git clone https://github.com/DranzerZERogue56/disaster-response-coordination.git` then `cd disaster-response-coordination` | `Cloning into 'repo'...` (recorded, 1.6 s, with a folder name given) | check `git --version` (recorded: `git version 2.46.0.windows.1`) |
| 2 | `./script/setup` | ends with `migrate.py: 9 migration(s) applied, database at data/dev.sqlite` then `setup complete` (recorded, 75.6 s; pip may print a harmless `[notice] A new release of pip is available`) | Python must be 3.11 or newer (recorded: `Python 3.11.8`); run from Git Bash, not PowerShell |
| 3 | `./script/seed` | ends with `seed complete` (recorded) | do not add `--reset`: it deletes the database (section 4) |
| 4 | `./script/enrol` | `Account ready: demo-dispatcher (dispatcher) in data/dev.sqlite`, then a one-time password and a phone setup key, shown once (the recorded run replaced those lines with `[redacted]`); type the key into an authenticator app | to reset the account, run the same command again |
| 5 | `./script/start` | the terminal stays busy and serves `http://127.0.0.1:8080` | port 8080 busy: stop the other process; see `docs/runbook.md` section 6, F-08 |
| 6 | in a second Git Bash window: `curl http://127.0.0.1:8080/healthz` | `{"status":"ok"}` (recorded, HTTP 200) | HTTP 500 means the database cannot be opened; `docs/runbook.md` F-08 |
| 7 | `./script/demo-proposal`, then open `http://127.0.0.1:8080/dispatcher`, sign in, press Approve within 4 minutes | `Proposal 1 is waiting for a person (unit 1 is held for it).` then `Open http://127.0.0.1:8080/dispatcher, sign in, and approve it within 4 minutes.` (recorded); after Approve the page shows `Proposal 1 approved; unit 1 notified.` (from `README.md`, section 6, not part of the recorded capture) | a late approval fails because the unit was released after 4 minutes; run the command again |
| 8 | `./script/smoke` | last line `smoke: all checks passed`; a Python traceback ending `sqlite3.OperationalError: unable to open database file` just above it is expected (the check breaks the database on purpose) | see `README.md` section 9 |
| 9 | `./script/test` | recorded run: `Required test coverage of 90% reached. Total coverage: 96.19%` and `820 passed in 439.67s (0:07:19)`. The README records `831 passed` for a later run; the count grows as tests are added | any failure on a clean checkout is a bug: open an issue with the output |

Also available: `./script/bootstrap` (setup, seed and the account step in one command, ending `bootstrap complete`). It was run on three clean environments (a Debian container, the GitHub runner and an Ubuntu virtual machine, 23 seconds there; `docs/deployment.md` section 7). Its output is not in the Windows capture above; use the table above if you work on Windows.

If you can reach step 7 and approve a proposal, you have the whole system running.

## 2. Week one: a ramp that ends in a merged change

1. **Read** `docs/onboarding.md` (10 minutes), then `docs/architecture.md` section 0 (20 minutes) and the ADR index `docs/adr/README.md`. Read ADR 0008 (sign-in) and ADR 0010 (the data-store direction) in full.
2. **Trace one request end to end**: a field report. `POST /reports` in `src/web_ui/app.py` (the route at line 303 at the time of writing) calls `submit_report` in `src/intake_gateway/service.py`, which validates and stores the report; `classify_and_propose` in `src/classify_propose/service.py` runs the model chain (`src/classify_propose/chain.py`: local model, smaller model, rules stand-in) and writes a proposal; `needs_human` and `decide_auto` in `src/decide_proposal/service.py` apply the safety rule; `src/unit_registry/service.py` holds the unit for 4 minutes. The matching tests are in `tests/integration/` and `tests/unit/`.
3. **Run the checks you will be held to:** `./script/lint`, `./script/secrets-check`, `./script/test` (about 7 minutes; line coverage of `src/` must stay at or above 90%).
4. **Fix the starter issue:** the unclaimed issue is B-12, second half: write `docs/dependencies.md`, one row per pinned package (purpose, licence, review date, review cadence). It is GitHub issue #16 (also drafted in `docs/backlog-issues.md`) and carries the `good-first-issue` label on purpose. It touches one new file and needs no code change. Its acceptance criteria are in that draft and in `docs/backlog.md` under B-12.
5. **Ship it:** create a branch from `main` (the author's decision, 2026-12-07: `main` is the working branch once he has merged `HW-submissions` into it; merged on 2026-12-07), commit, run the checks above, push the branch, open a pull request, watch the CI jobs in `docs/ci-pipeline.md`, and merge when green and reviewed. Do not merge Dependabot pull requests unasked (landmine 8).

The week ends when step 4 is merged. Nothing in this plan has been done by a second person: **UNVERIFIED** until someone does it and the record is added here.

## 3. Accounts, keys, and who pays for what

| Thing | Where it lives | Currently owned by | Cost | Rotation / transfer step |
|---|---|---|---|---|
| Source repository | `https://github.com/DranzerZERogue56/disaster-response-coordination` | Dranzer Rogue (GitHub user DranzerZERogue56) | $0: GitHub Free plan (author, 2026-12-07); the repository is public | Transfer ownership in the repository settings, then re-check branch settings and Dependabot |
| CI | GitHub Actions, `.github/workflows/ci.yml` | same | free for a public repository: GitHub's billing page (read 2026-12-07, `docs.github.com/en/billing/concepts/product-billing/github-actions`) says standard GitHub-hosted runners in public repositories are free; a private repository would have a minutes quota that depends on the plan. The workflow uses a read-only token and no secrets (`docs/ci-pipeline.md`) | nothing to transfer: there are no CI secrets |
| Dependency updates | Dependabot, `.github/dependabot.yml` | same | no extra charge: the same GitHub billing page lists Dependabot runs on standard runners as free | transfers with the repository |
| Deploy target | PythonAnywhere free (Beginner) account, user `drazer886`, one web app at `https://drazer886.pythonanywhere.com` | Dranzer Rogue | $0: the author reports the signup was free and asked for no payment card (2026-11-29); the free app expires after one month unless Extend is pressed on the Web tab (vendor blog, UNVERIFIED by us) | log in at pythonanywhere.com, Web tab; the production settings are in that account's WSGI file (never in the repository); rotate `SESSION_SIGNER` per `docs/secret-rotation.md` |
| Domain name | none | n/a | no spend | n/a |
| Database | one SQLite file at the path named by `DB_PATH` (default `data/dev.sqlite`), not committed | whoever runs the app | no spend | back up by stopping the app and copying the file; restore by putting the copy back (**UNVERIFIED**, see `docs/runbook.md` section 9) |
| Local language model | Ollama on the same machine (tested with 0.40.16), model `qwen3:1.7b`, about 1.4 GB download | whoever runs it | no per-request cost; machine time only | no key exists; `OLLAMA_ENABLED=0` turns it off with no restart |
| Dispatcher account and phone code | rows in the `dispatcher_accounts` table; the six-digit code comes from an authenticator app on the account holder's phone | each account holder | an authenticator app is free | reset with `./script/enrol <username> dispatcher`; a lost phone means a reset |
| Session signing key | environment variable `SESSION_SIGNER`, unset by default | n/a | none | unset means a new random key at every start; restarting rotates it |
| Canvas | the course site where the author submitted work | the author's university | not part of the product; the product never calls it | n/a |
| Any model or cloud API key | none exist | n/a | none | n/a |

Credential check (run for this document): `python tools/secrets_scan.py` printed `secrets check: 0 matches across 337 tracked files` on the working tree. **Credentials found in git history: none.** `python tools/secrets_scan.py --history` (whole history, all refs, run in CI on every push) reported 0 unreviewed matches and 5 reviewed false positives on 2026-11-29 (each is a variable name or a sentence of prose with no value; they are listed in `HISTORY_ACCEPTED` in `tools/secrets_scan.py`). Rotation of compromised credentials: none was needed. The credentials the project uses, their owners and how to replace each are in `docs/secret-rotation.md`. GitHub's own secret scanning was disabled on 2026-11-29 and is now enabled (the author turned it on; the date was not recorded). Push protection was switched on by the author on 2026-12-07 (GitHub's repository settings showed it enabled when checked later that day).

> Every row with a person's name in it is a liability. Before this project is truly handed off, the repository owner row must change to the new owner, and the dispatcher accounts must be re-enrolled on the new owner's machine.

## 4. Landmines: things that will bite you

1. **A proposal disappears after four minutes.** Actually: a unit is held for a proposal for 4 minutes (`RESERVATION_MINUTES = 4` in `src/unit_registry/service.py`), and a background sweeper (`SWEEP_SECONDS`, 1 second under `./script/start`) releases the unit and times the proposal out. Do: approve inside the window, or run `./script/demo-proposal` again. This is deliberate (NFR-REL-02), not a bug.
2. **Field reports over HTTP are refused with 401 while the sign-in is on.** Actually: the sign-in has no non-human account type, so `POST /reports`, the scenario tool and node heartbeats are refused (DEF-032, open; the fix is a service key, GitHub issue #18). This is also why a fresh install shows an empty console and why `tools/add_demo_proposal.py` exists: it writes a proposal straight into the database. Do: use that tool for demos; `AUTH_ENFORCED=0 ./script/start` for local experiments only.
3. **`./script/seed --reset` deletes the database file** at `DB_PATH`: every report, proposal, account and log. `./script/seed-test-data` deletes `data/test.sqlite`. Do: copy the file first (`docs/runbook.md` section 4).
4. **Sessions end on every restart.** Actually: with `SESSION_SIGNER` unset the session cookie is signed with a new random key at each start. Do: set `SESSION_SIGNER` in `.env` if that bothers you; it is a secret, never commit it.
5. **One SQLite file, one machine, one writer at a time.** Actually: `src/db.py` sets no busy timeout, so Python's default of 5 seconds applies and a long write makes others fail; the database is not shared between machines. A lock timeout has no test and no handler (`docs/architecture.md`, failure table, row 4). Do not put two app instances on one file.
6. **The safety rule lives in database triggers, not only in Python.** The 11 triggers in `migrations/*.sql` stop a unit being assigned to an unapproved proposal and protect the override, tiebreak, reconciliation and sign-in logs from edits. Moving the data store (the MongoDB direction, ADR 0010, GitHub issue #20) means re-creating every one of them as code and validators, each with a test that fails first. Do not drop a trigger to "fix" a log.
7. **Windows needs Git Bash.** The `./script/*` files are bash scripts. PowerShell and Command Prompt cannot run them. The scripts pick the project's Python from `.venv/Scripts/python.exe` or `.venv/bin/python` (`script/common.sh`).
8. **Dependabot opens pull requests every week** (`.github/dependabot.yml`, pip and GitHub Actions). On 2026-11-18 five were open (numbers 9 to 13); the current list is on the repository's Pull requests tab. They are never merged automatically and were left unmerged on purpose. Do: read each, let CI run, merge only with the owner's agreement. The workflow pins actions to commit hashes and Dependabot updates the hash and the version comment together.
9. **`ruff.toml` has per-file ignores for security rules.** Tests ignore the assert and throwaway-password rules; `tools/**` ignores shell-call rules; `src/purge/job.py` ignores the SQL-string rule because it joins fixed table names and passes user data only as a bound parameter. Do not copy those ignores into `src/`; a new one needs a written reason (the existing ones have it in the file).
10. **Incident data is purged after 24 hours.** `src/purge/job.py` deletes reports older than 24 hours (NFR-PRIV-01), hourly (`PURGE_CHECK_SECONDS=3600`). Old demo reports vanish. The backlog item B-13 (keep a month) conflicts with the requirement as written and needs a change request first.
11. **Rolling back to an older tag can lock people out.** Migrations are forward-only (no down step), and passwords are upgraded from scrypt to Argon2id the next time their owner signs in (`src/auth/passwords.py`, DEF-040). Code from `v0.9.0-rc.2` verifies only scrypt hashes, so any account upgraded since then cannot sign in there. See `docs/runbook.md` section 9.
12. **The model's confidence number is not calibrated.** A real model once scored an almost empty report exactly at the auto-dispatch bar (DEF-029). Real-model answers need 85 to skip a person, and Severe or Critical severity always waits for a person. Keep that rule if you swap the model (section 6).
13. **The live-site monitor can turn red or switch itself off.** `.github/workflows/monitor.yml` checks the deployed address every six hours. It goes red when the free PythonAnywhere app expires (press Extend on the Web tab, about monthly) and GitHub stops scheduled workflows after 60 days without repository activity (push anything, or re-enable it in the Actions tab). Set the repository variable `DEPLOYED_URL` if the address changes.

## 5. Known defects and deferred work

Pull the live list from the issue tracker and `docs/defect-log.md`; this is the shape of it as of 2026-11-29 (defects with status Open in the log at commit a27684d).

| ID | Severity | Summary | Why it is still open |
|---|---|---|---|
| DEF-017 | S3 | "Notify" only records a database row; nothing leaves the machine (FR-ALERT-01) | no delivery channel has been chosen (open question OQ-2 in `docs/architecture.md` section 11); backlog B-04 |
| DEF-020 | S4 | A report timestamped in the year 2099 is accepted (FR-INTAKE-02) | the author has not decided what bound to apply; stored safely meanwhile; backlog B-08 |
| DEF-032 | S3 | With the sign-in on, field reports, the scenario tool and node heartbeats over HTTP are refused | needs a service key design; backlog B-07 area |

Other deferred work: HTTPS (CR-013, backlog B-11), hardware-target verification (B-10), duplicate-report detection (B-01), the MongoDB move (B-17), the terminal-free dashboard (B-18). Severity and priority values are as recorded in the defect log; the author owns any change to them.

## 6. AI dependencies

- **Where the system calls a model:** classification of a report, `OllamaModel.classify` in `src/classify_propose/ollama_client.py`, called through the chain in `src/classify_propose/chain.py`. No other feature calls a model.
- **Model pinned to:** the model tag `qwen3:1.7b` served by Ollama (tested with 0.40.16), set through `OLLAMA_MODEL`; an optional second model through `OLLAMA_SMALLER_MODEL`. The switch is `OLLAMA_ENABLED` (`1` on, `0` or unset off, read on every report).
- **Prompts live in:** the `SYSTEM_PROMPT` constant in `src/classify_propose/ollama_client.py`. It is code; change it through review.
- **Behaviour you must not assume is stable:** the confidence number (landmine 12), and the response format across model or server versions (a changed format is treated as a failure and falls to the next tier, but accuracy can drift without any error).
- **If the model is retired or the server is down:** the chain falls to the smaller model, then to the rules stand-in, and the proposal's reasoning says which tier answered. Reports are never lost. Proof is listed in `docs/architecture.md` (failure table, Ollama row).
- **Cost owner and budget alarm:** no per-request cost and no key exist, so there is no alarm; the cost is machine time. Owner: whoever runs Ollama.
- **Evaluation to re-run after any model change:** the timing and answer checks in `docs/performance.md` and `python tools/measure_nfrs.py` (read its header before running); the model-chain tests in `tests/unit/test_ollama_client.py` and `tests/integration/test_model_chain_http.py`.
- **Successor guide:** the full table, and how AI assistance was used to build the project, is in `docs/ai-usage.md` (the section "Successor guide: the AI dependencies of this project" and the dated log above it).

## 7. What only I know (bus-factor register)

Eight items, each closed by a guard, a document or a landmine. "Closed" means the knowledge is written down and findable; it does not mean a second person has tested the guard.

| Knowledge | Consequence if lost | Now written down at |
|---|---|---|
| Why the console is empty on a fresh install and why the demo needs the add_demo_proposal tool: field intake over HTTP is refused while sign-in is on (DEF-032) | the next person thinks the install is broken, or switches the sign-in off for good | landmine 2 here; the docstring of `tools/add_demo_proposal.py`; `docs/runbook.md` F-01 (guard: the tool and its docstring) |
| How the regression proofs are produced: `tools/verify_regression.py` checks out each fix commit's parent in a throwaway worktree and shows the named test fails there and passes now | defects get "fixed" with tests that never failed, and the proof file goes stale | `docs/regression-proof.md` and the header of `tools/verify_regression.py` (guard: the tool) |
| How recorded command output is captured: `tools/m13_capture.py` clones fresh, runs each documented command and writes `docs/evidence/m13-command-outputs.md`; one-time secrets are redacted | docs drift from reality, and commands get invented from memory | the header of `tools/m13_capture.py`; section 1 of this file (guard: the capture tool) |
| Where decisions live: ADRs, change requests, the defect log, the backlog | someone reverses a decision (for example the stack choice) without knowing the reason | `docs/adr/README.md`, `docs/change-requests/`, `docs/defect-log.md`, `docs/backlog.md`, `docs/onboarding.md` section 5 (doc) |
| Course rules on authorship: the author writes every requirement, acceptance criterion, change-request disposition and the quality memo; an assistant drafts structure and code but is not the source of a command, number or security claim | an assistant, or a new maintainer, quietly rewrites requirements or fills in unverified outputs | `docs/ai-usage.md` (policy at the top and the dated entries); `docs/onboarding.md` section 4 (doc) |
| The safety rule is enforced in database triggers as well as in Python (11 triggers across the migrations) | a data-store move silently drops the rule that a unit cannot be assigned to an unapproved proposal | landmine 6 here; `docs/architecture.md` section 0; the test `tests/integration/test_database_rule.py` (guard: a failing test) |
| Migrations are forward-only and password hashes upgrade on sign-in, so rollback is not a plain checkout | a rollback leaves the database ahead of the code and accounts locked out | landmine 11 here and `docs/runbook.md` section 9 (doc; the rollback was rehearsed once in a bare container on 2026-11-29, 6 seconds, and [TAG REDEPLOY: on the hosted site on a date to be recorded]) |
| Where the clean-machine test result lives and what it found | the 60-minute onboarding claim is trusted without evidence | `docs/clean-machine-test.md`, `docs/performance.md` row NFR-MNT-01 (doc) |

## 8. If nobody picks this up

One free demo is hosted on PythonAnywhere (see section 3); it costs nothing and stops being served when its free period lapses, so a successor should press Extend or let it lapse on purpose. The repository stays on GitHub under the owner's account; GitHub Actions and Dependabot keep running on it for as long as the repository exists. The data lives only in SQLite files on the machines of whoever ran the app, and is purged after 24 hours by design. If the project is archived, set the GitHub repository to archived and replace the first line of `README.md` with a deprecation notice naming the date and where the final release is. 

## 9. Licence

The project is under the MIT licence (`LICENSE`; ADR 0005 records the choice and the dependency licence check).



> I chose the MIT licence because the point of this project is to let someone else take it, change it and use it, 
and MIT asks only that my copyright notice stays with the code. 
I checked that the licences of the packages I depend on (listed in `THIRD-PARTY-NOTICES.md`) 
do not require me to publish under anything stricter.
If someone finds a use for my project, I am more than willing to let them have it.

---

**Maintainer of record:** Dranzer Rogue (the author) · **This file last verified against a real run on:** the command outputs in section 1 come from the run recorded 2026-11-23; 