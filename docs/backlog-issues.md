# Backlog issue drafts

**These were created on GitHub on 2026-11-29 as issues #16 to #20, with the tracking issue #21 ('Post-1.0 roadmap') linking all five; the seven old task-list issues (#1 to #8) were closed with a comment saying where each was built.** The text below is the source they were created from. They are written so the author can paste each one into a new issue after he has read it. The top of the backlog, with the full acceptance criteria for each item, is `docs/backlog.md`; the defect entries are in `docs/defect-log.md`.

Rules used for these drafts:
- Exactly one issue carries the label `good-first-issue`: issue 1.
- Acceptance criteria are written as Given / When / Then. Where the project's rules reserve the wording to the author (requirements and their criteria are his to write), the criteria for issues 2 to 5 were confirmed by the author on 2026-12-07 (issue 2 with a 5-minute margin) and are still not to be copied into `docs/requirements.md` as they stand: that takes a change request in his words.
- Labels are suggestions; the five issues were created with them on 2026-11-29 (the old label-set note no longer applies).
- Estimates (the author's own, confirmed by him on 2026-12-07; they are estimates, not measurements): issue 4 (notify a responder, DEF-017) 8 to 16 hours; issue 3 (field callers, DEF-032) 4 to 8 hours. Issues 1, 2 and 5 have **no estimate recorded**. The same two ranges are in `docs/presentation/not-done.md`.
- Order is the proposed grooming order, easiest and most self-contained first. The author owns the final order.

| # | Title | Backlog / defect | Labels | Blocked on a decision by the author? |
|---|---|---|---|---|
| 1 | Write the dependency inventory | B-12 (second half) | `good-first-issue`, `documentation` | no |
| 2 | Decide and enforce a bound on far-future report times | DEF-020, B-08, FR-INTAKE-02 | `defect`, `needs-decision` | yes: the margin |
| 3 | Let field intake, the scenario tool and heartbeats work with the sign-in on | DEF-032, FR-INTAKE-01, FR-SIM-01, FR-DEGRADE-01 | `defect`, `security` | yes: the key design |
| 4 | Notify a responder through a real channel | DEF-017, B-04, FR-ALERT-01 | `enhancement`, `needs-decision` | yes: the channel (OQ-2) |
| 5 | Move the data store from SQLite to MongoDB | B-17, ADR 0010 | `enhancement`, `epic`, `needs-decision` | yes: a change request first |

B-18, a terminal-free dispatcher dashboard, was created as GitHub issue #23 on 2026-12-07 (its criteria are still proposed; `docs/backlog.md`). The tracking issue #21 lists it.

---

## Issue 1: Write the dependency inventory

**Labels:** `good-first-issue`, `documentation`
**Refs:** B-12 (second half), `docs/onboarding.md` section 6 (the unclaimed first issue)

**Problem.** Every package is pinned and hash-checked in `requirements.txt` and a CI job audits them for known vulnerabilities, but nothing says what each package is for, what licence it has, or when anyone last looked at it. A new maintainer cannot tell which package is safe to swap or remove.

**Do.** Create one new file, `docs/dependencies.md` (it does not exist yet; that is the task), with one row per package in `requirements.txt`: name and pinned version, a one-line purpose in plain words, the licence (read from the package's own metadata, for example `python -m pip show <name>` after `./script/setup`), the date you reviewed it, and what removing it would break. Add a short paragraph stating how often the list is reviewed and how Dependabot pull requests (`.github/dependabot.yml`) are handled.

**Acceptance criteria**
- Given `requirements.txt`, when a reviewer compares it with `docs/dependencies.md`, then every pinned package appears in the file exactly once, with its pinned version.
- Given any one row, when a reviewer reads it, then they can say what the package is for and what removing it would break, in one sentence, without opening another file.
- Given the file, when it is read, then it states a review cadence (for example monthly) and says who reviews and how Dependabot pull requests are handled.
- Given the change is on a branch, when `./script/test` and `./script/lint` run, then both still pass, and `python tools/check_docs.py` reports no problem.

**Files likely involved:** `docs/dependencies.md` (new); `requirements.txt` (read only); `docs/onboarding.md` (optional: update the line that says the file does not exist yet).
**Notes:** the licence field must come from the package metadata, not from memory. Mark any licence you could not read as "not checked".

---

## Issue 2: Decide and enforce a bound on far-future report times

**Labels:** `defect`, `needs-decision`
**Refs:** DEF-020 (S4, P3, Open), B-08, FR-INTAKE-02

**Problem.** A report with `timestamp_reported` of `2099-01-01T00:00:00+00:00` is accepted and stored as UTC. FR-INTAKE-02 says a report with a bad value must be rejected, but does not say whether the future counts. The defect log records the current behaviour as deliberate until the author decides.

**Decision needed (the author's, not the assistant's):** whether a time more than some margin ahead of the server clock is a "bad value", and what the margin is. Until he decides, do not start the code.

**Acceptance criteria (confirmed by the author, 2026-12-07; margin 5 minutes)**
- Given a report whose time is later than the server's clock plus the chosen margin, when `POST /reports` receives it, then it answers a rejection that names `timestamp_reported` and says the time is too far in the future, and no report row is created.
- Given a report whose time is exactly at the margin and one second after it, when each is submitted, then the first is accepted and the second is rejected (boundary).
- Given a report whose time is in the past or has no offset, when it is submitted, then behaviour is unchanged (accepted, stored as UTC).
- Given the fix, when the regression proof is run (`python tools/verify_regression.py`), then the new test fails on the commit before the fix and passes after it.

**Files likely involved:** `src/intake_gateway/service.py` (`normalize_timestamp`, `submit_report`); `tests/integration/test_data_families_http.py` (the `far-future-time` hostile entry currently marked safe, not reject); `tests/data/hostile.json`; `docs/requirements.md` (author only); `docs/defect-log.md`.

---

## Issue 3: Let field intake, the scenario tool and heartbeats work with the sign-in on

**Labels:** `defect`, `security`
**Refs:** DEF-032 (S3, P3, Open), FR-INTAKE-01, FR-SIM-01, FR-DEGRADE-01

**Problem.** With the sign-in on (the default under `./script/start`), `POST /reports`, `tools/play_scenario.py` and `POST /nodes/<id>/heartbeat` all answer HTTP 401, because only a signed-in dispatcher gets through the gate in `src/web_ui/auth_gate.py`. Field units and nodes have no account. The workaround is `AUTH_ENFORCED=0`, which switches the protection off for everything. This is also why a fresh install has an empty console and the demo needs `tools/add_demo_proposal.py`.

**Decision needed:** how a non-human caller proves who it is. The defect log says "a shared service key for these callers is planned". Whether that is one key, a key per node, or something else is the author's call, and any security claim in the design needs the author's own check.

**Acceptance criteria (confirmed by the author, 2026-12-07)**
- Given a service key is configured and sign-in is on, when a field caller sends `POST /reports` with the key, then the report is accepted, and the same request with no key or a wrong key answers HTTP 401 and changes nothing.
- Given the same key, when it is used on `/proposals/<id>/decision`, `/assignments/<id>/override` or any other dispatcher-only route, then the answer is HTTP 401 (a service key must not be able to approve or override).
- Given no service key is configured, when the app starts, then field intake stays refused exactly as today and the start-up output says so.
- Given a wrong key sent repeatedly, when the attempts pass a limit, then they are refused for a period (the same lockout idea the sign-in uses); the limit is the author's to set.
- Given the key, when it is read in logs, test output or error pages, then it never appears.

**Files likely involved:** `src/web_ui/auth_gate.py`; `src/web_ui/app.py` (the intake, heartbeat and scenario routes); `tools/play_scenario.py`; `.env.example` (a new setting, annotated); `tests/integration/test_login_http.py` (the test that currently documents the 401); `docs/runbook.md` F-01; `docs/defect-log.md`.

---

## Issue 4: Notify a responder through a real channel

**Labels:** `enhancement`, `needs-decision`
**Refs:** DEF-017 (S3, P3, Open), B-04, FR-ALERT-01, open question OQ-2 in `docs/architecture.md` section 11

**Problem.** `notify_responder` in `src/notify_responder/service.py` writes a row to the `notifications` table with `sent_at` set; nothing leaves the machine. The requirement names no channel. The peer reviewer's answer in Milestone 10 was "there should be a way to do it in the software".

**Decision needed:** the delivery channel (and therefore any cost, account or key it needs, which belongs in `docs/handoff.md` section 3). The requirement is the author's to write.

**Acceptance criteria** (the first two are the requirement's own, copied from `docs/backlog.md` B-04; the rest confirmed by the author, 2026-12-07)
- Given an assignment has been finalized, when the system notifies the assigned responder, then the notification is sent within 10 seconds of the assignment being finalized.
- Given a unit that is not assigned to an approved proposal, when the system is asked to notify that unit, then no notification is recorded for it, the system answers that the unit is not assigned, and the assignment it was asked about is left unchanged.
- Given the channel is unreachable, when the system tries to notify, then the failure is recorded and shown to the dispatcher, and the assignment is not rolled back.
- Given the channel needs a secret, when the repository is scanned, then `python tools/secrets_scan.py` finds none, and the setting is documented in `.env.example` with no default.

**Files likely involved:** `src/notify_responder/service.py` (the single INSERT the module's docstring says a real channel replaces); `src/web_ui/app.py`; `.env.example`; `tests/unit/` and `tests/integration/` for the notify path; `docs/architecture.md` (close OQ-2); `docs/handoff.md` section 3 (cost and owner).

---

## Issue 5: Move the data store from SQLite to MongoDB

**Labels:** `enhancement`, `epic`, `needs-decision`
**Refs:** B-17, ADR 0010 (draft direction; ADR 0009, PostgreSQL, is superseded), B-15 (superseded)

**Problem.** One SQLite file on one machine cannot serve several dispatchers on several machines. ADR 0010 records the direction to MongoDB behind a data-access layer. Only the units table has been moved behind a repository (`src/data/units_repo.py`).

**Prerequisite:** a change request in the author's words (it changes the stack). Do not start before it exists. This is an epic: split it when it is picked up.

**Acceptance criteria (confirmed by the author, 2026-12-07)**
- Given the app is configured for MongoDB, when the whole suite runs, then it passes.
- Given two dispatchers reserve the same unit at the same moment, when both requests run, then exactly one succeeds.
- Given each of the 11 database triggers and the CHECK and foreign-key rules in `migrations/*.sql`, when the store is moved, then each rule exists in the new store as code or a validator with a test that fails first and passes after.
- Given the hardening checklist in `docs/database-hardening.md`, when it is applied, then every line has a recorded check the author ran.
- Given a clean clone, when the README's steps are followed, then a running app is reached within the limit in NFR-MNT-01.

**Steps (from `docs/backlog.md` B-17):** finish the repository layer (proposals, reports, accounts, logs, nodes remain); write a MongoDB repository with the same methods; move the rules one at a time; use a single-node replica set, because multi-document transactions need one; apply the hardening checklist; run the suite against both stores; re-measure NFR-MNT-01 and the timing NFRs.

**Files likely involved:** `src/data/`, `src/db.py`, `migrations/` (the rules to be re-created), `tests/integration/test_database_rule.py`, `docs/adr/0010-move-to-mongodb-behind-a-data-access-layer.md`, `docs/database-hardening.md`, `docs/change-requests/` (the new request).
