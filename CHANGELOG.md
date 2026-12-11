## Specification changes since baseline v1.0

Baseline declared 2026-10-18 (`docs/baseline.md`). Every change request raised since is a row below, with its file under `docs/change-requests/`. A row marked "pending Ben" is a draft: the disposition is Ben's and has not been written.

| CR | Date | Change | Requirements | Hours | Decision |
|---|---|---|---|---:|---|
| CR-001 | 2026-11-01 | Database triggers: a unit is `assigned` only while its proposal is `approved`/`modified` (migration 0002) | FR-AGENT-03, NFR-SEC-02, FR-RES-01 | +0.5 | approved |
| CR-002 | 2026-11-01 | Override follow-ups become an append-only table; override rows can no longer be edited (migration 0003) | FR-RES-02, FR-AUDIT-02 | +0.5 | approved |
| CR-003 | 2026-11-05 | Acceptance criteria written for FR-ALERT-01, FR-AUDIT-01, FR-AUDIT-02, FR-SIM-01, FR-INFER-01, FR-INFER-02; "[X] seconds" set to 10 (FR-ALERT-01) and 5 (FR-INFER-02) | those six | +0.5 | approved |
| CR-004 | 2026-11-05 | Proposals record the input data the agent used (`agent_proposals.input_data`, final once written; migration 0004) | FR-AUDIT-01 | +0.5 | approved |
| CR-005 | 2026-11-05 | NFR-SEC-03: synthetic reports live in `tests/data/` and `seed/` (not `data/synthetic/`); check script `tools/check_synthetic.py` | NFR-SEC-03 | +0.5 | approved |
| CR-006 | 2026-11-05 | Tiebreak log (append-only, both richness scores) and human-escalation queue (migration 0006) | FR-COORD-01, FR-COORD-03 | +0.5 | approved |
| CR-007 | 2026-11-05 | Incident versions and an append-only reconciliation log (migration 0007) | FR-COORD-02 | +0.5 | approved |
| CR-008 | 2026-11-05 | Node-failure alerts and notices (migration 0005): flagged after 30 s silent, recovery only after a human confirms | FR-DEGRADE-01, NFR-REL-01 | +0.5 | approved |
| CR-009 | 2026-11-05 | Purge Job: units are reset not deleted, nodes untouched; success shape lists purged and reset tables (NFR-PRIV-01) | NFR-PRIV-01 | +0.25 | approved |
| CR-010 | 2026-11-05 | Unit status changes published to every other agent: events, inboxes with a cache for down nodes, warning notices (migration 0008) | FR-RES-03 | +0.75 | approved |
| CR-011 | 2026-11-11 | Ollama client as the primary model tier (kill switch `OLLAMA_ENABLED`) | FR-INFER-01, FR-INFER-02, FR-DEGRADE-02, FR-AGENT-04, NFR-SEC-01, NFR-PERF-01 | Ben to confirm | ACCEPT, with CR-013 (DEFER) and CR-014 (REJECT) carved out; Ben's notes of 2026-11-15 expanded by the assistant, Ben to rewrite and confirm (draft, `docs/change-requests/CR-011-ollama-client.md`) |
| CR-012 | 2026-11-15 | Retroactive record of the three Milestone 7 deferrals (FR-INTAKE-03, FR-INFER-03, FR-MAP-01: Should to Won't, decided 2026-10-10) | FR-INTAKE-03, FR-INFER-03, FR-MAP-01 | Ben to confirm | pending Ben (draft, `docs/change-requests/CR-012-record-of-milestone-7-deferrals.md`) |
| CR-013 | 2026-11-15 | Move the app and the model connection from HTTP to HTTPS: DEFER to the next build period (about 2026-11-29), backlog B-11 | NFR-SEC-01 (transport, security review area 5) | Ben to confirm | DEFER (Ben's notes expanded by the assistant, Ben to rewrite and confirm; `docs/change-requests/CR-013-https-transport.md`) |
| CR-014 | 2026-11-15 | Several or larger locally hosted models and the target-hardware work: REJECT in favour of one demo model (`qwen3:1.7b`) | FR-INFER-02, NFR-PERF-01 | Ben to confirm | REJECT (Ben's notes expanded by the assistant, Ben to rewrite and confirm; `docs/change-requests/CR-014-no-multi-model-or-target-hardware.md`) |

### The threshold rule — when a change needs a CR

Raise a change request (`docs/change-requests/CR-000-template.md`) if the change does any of these:

1. Adds, removes, or materially rewords a **Must** requirement.
2. Changes an **interface contract** or the **data model**.
3. Moves a **milestone date** or changes the total plan by more than **4 hours**.
4. Changes the **stack** — a new language, framework, database, or hosting provider.
5. Changes the **definition of done**.

Everything else — typos, clarifications that don't change meaning, formatting, added examples — is an ordinary commit with a clear message.

---

## Release changelog

Format: [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/). Ids in parentheses are requirements (FR-, NFR-), defects (DEF-, `docs/defect-log.md`) and change requests (CR-). Numbers come from `docs/test-results.md` and the defect log; nothing here is a claim the repo does not record.

History before this file's first release section: tag `milestone-3` (2026-09-13), tag `v0.1.0-skeleton` (2026-10-25, the walking skeleton), tag `iteration-1` (2026-11-01, Milestone 10: classify and propose, unit registry, decide proposal, notify responder, intake, override, web UI; migrations 0001 to 0003; CR-001, CR-002; defects DEF-001 to DEF-007 were found and fixed inside that tag). Everything below is after `iteration-1`.

## [1.0.0] - 2026-11-29

Everything after `0.9.0-rc.2` is in this release; the same changes, in more detail, are in the `[1.0.1]` section below (its older blocks), because that section also holds the detailed notes written before the tag, and rc.1 and rc.2 sections stay as they were. Numbers come from `docs/test-results.md` (last full run recorded there: commit `4eef905`, 936 passed, line coverage 96.26%, verified Must requirements 29 of 31, regression proof 44 of 44); the 1.0.0 run is to be recorded at release time.

### Added
- Release workflow: pushing a tag that starts with `v` re-runs lint, tests and build, refuses a lightweight tag, refuses missing or draft release notes, and publishes a GitHub release with a source archive and its SHA-256 checksum (`.github/workflows/release.yml`, `docs/release-checklist.md`; hygiene tests guard that only the release job holds `contents: write`).
- Documentation check in CI (`tools/check_docs.py`): paths and commands that documents mention must exist; headings, link text and alt text are checked; an accessibility pass over the documents (`docs/accessibility-pass.md`).
- `script/bootstrap`, a demo GIF of sign-in and approve (`docs/demo/signin-and-approve.gif`, `tools/make_demo_gif.py`), `tools/add_demo_proposal.py` (something to approve on a fresh install), `tools/m13_capture.py` (runs the README commands in a fresh clone and records the output).
- Runbook (`docs/runbook.md`), onboarding guide (`docs/onboarding.md`), ADR index, ADR 0008 (two-factor sign-in) and the clean-machine test record (`docs/clean-machine-test.md`) (NFR-MNT-01).
- CI dependency-audit job (`pip-audit`, hash-pinned tool set) on every push and weekly (backlog B-12); Dependabot for actions and packages (DEF-041).

- Configuration contract for deployment: `APP_ENV=production` makes `DB_PATH`, `SESSION_SIGNER` (at least 32 characters) and `ALLOWED_HOSTS` required with no defaults, so the app refuses to start and names each missing setting; `.env.example` documents every setting the code reads (NFR-SEC-04, NFR-MNT-01).
- `script/setup` checks its prerequisites (git, Python 3.11 or newer, venv) with readable messages and is safe to run twice; `script/enrol` and `script/demo-proposal` wrappers (NFR-MNT-01).
- A secret scan of the whole git history in CI (`tools/secrets_scan.py --history`), `docs/secret-rotation.md` (owners, rotation steps, rotation log) (NFR-SEC-04).
- `THIRD-PARTY-NOTICES.md` (47 packages, obligations named) and a CycloneDX dependency inventory `docs/sbom.cdx.json`, regenerated and checked in CI with `python tools/make_notices.py`.
- CI "fresh-install" job (a clean clone on a GitHub-hosted runner, timed transcript) and `tools/smoke_remote.py`, a post-deploy smoke test that fails loudly; `tools/container_proof.sh` (a bare-container run of the README and a timed rollback rehearsal) (NFR-MNT-01).
- `docs/handoff.md`, `docs/deployment.md`, a rehearsed rollback in `docs/runbook.md`, a bus-factor register, `docs/release-checklist.md`, five groomed GitHub issues (#16 to #20) and a tracking issue (#21).

### Changed
- In production the session cookie is always `Secure`, also behind an HTTPS proxy (NFR-SEC, DEF-042).
- Sign-in is on by default in `script/start` (`AUTH_ENFORCED=1`): two-factor sign-in with Argon2id password hashes; old scrypt hashes upgrade at the next sign-in (FR-AUTH-01, DEF-040, ADR 0008).
- Dependencies are split into runtime and developer files, hash-pinned and installed with `--require-hashes`; pip and both GitHub Actions are pinned (DEF-041).
- Real-model answers need a confidence of at least 85 before automatic dispatch (FR-AGENT-03, NFR-SEC-02, DEF-029).
- Ruff runs the security (`S`) and bugbear (`B`) rules on `src`, `tests` and `tools`.
- Database direction recorded as MongoDB (ADR 0010, draft, supersedes ADR 0009); no code changed for it.

### Fixed
- Anyone who could reach the server could approve or override as a stand-in dispatcher (FR-AUTH-01-AC2, DEF-018, S2).
- A real model could dispatch with no human review at confidence 75 (FR-AGENT-03, NFR-SEC-02, DEF-029); the 24-hour purge never ran by itself (NFR-PRIV-01, DEF-030); no browser security headers (NFR-SEC-01, DEF-031).
- Crashes and abuse on routes: deeply nested JSON and lone surrogate characters answered HTTP 500 (NFR-REL-01, DEF-033, DEF-034); the thinking-block stripper took quadratic time (DEF-035); any Host name was served (DEF-036); no Cache-Control on signed-in pages (DEF-037); no request size limit (DEF-038); the console rendered every waiting proposal (DEF-039).
- CI token had default write rights, kept the checkout credential and had no time limit (DEF-041).
- With `APP_ENV=production` the sign-in was only enforced when the host also set `AUTH_ENFORCED=1`, so the first hosted deployment served the dispatcher console to a signed-out caller for about ten minutes; found by `tools/smoke_remote.py` against the live site; production now always enforces the sign-in (FR-AUTH-01, DEF-044, S2).
- `script/bootstrap` was not executable in git, so the documented one-command bootstrap failed with "Permission denied" on Linux; found by the first run of the fresh-install CI job (NFR-MNT-01, DEF-043).
- Every fixed defect above names a regression test that fails on the commit before the fix (`docs/regression-proof.md`).

### Known issues in 1.0.0
- DEF-017 (S3, Open) - the software only writes a notification row; there is no real notification channel (FR-ALERT-01 is met only as "recorded within 10 seconds"). Workaround: the dispatcher notifies the responder outside the software. Planned: backlog B-04.
- DEF-019 (S4, Will not fix) - a 100,000-character location is accepted and stored (FR-INTAKE-02 is silent on length). It is stored safely; nothing crashes.
- DEF-020 (S4, Open) - a report stamped in the year 2099 is accepted and sorts last. Workaround: read the report time on the page. Planned: backlog B-08.
- DEF-032 (S3, Open) - with the sign-in on, field reports, the scenario tool and node heartbeats over HTTP are refused (FR-INTAKE-01, FR-SIM-01, FR-DEGRADE-01). Workaround: run with `AUTH_ENFORCED=0` for those. Planned: a service key, backlog B-07.
- No HTTPS: the app and the model connection use plain HTTP on the local machine (CR-013 DEFER, NFR-SEC-01 transport, backlog B-11).
- FR-INFER-02 and NFR-PERF-01 are not verified: both name a 24 GB GPU (RTX 3090 or 4090) and a real model, which were not available; a measurement on the fake model exists (`docs/measurements.md`) and is not claimed as verification (CR-014 REJECT of the target-hardware work, backlog B-10).
- The database is still SQLite. The MongoDB move is decided but not built (ADR 0010, backlog B-17), so the app is single-machine.
- Decisions CR-011, CR-012, CR-013 and CR-014 are drafts that Ben has not rewritten and confirmed.

## [Unreleased]

### Added
- The presenter dashboard's demo player now explains itself: a yellow highlight box and an arrow point at what each of the six steps proves, with a side panel naming the requirement (`docs/presentation/demo-annotations.json`; keys A, M, 1 to 6). The player starts muted, and while a pass is recording the jump bar and video controls are hidden, so the stage-only recording shows just the picture. Tests: annotations cover all six steps, stay inside the frame and name real requirements, and the notes panel is never inside the recorded stage.

## [1.0.1] - 2026-12-10

The final submission. No product change: `src/`, the migrations and the requirements files are identical to `v1.0.0`; this release is documentation, audit fixes, monitoring and tests on top of it.

### Added
- The deployed-system smoke test after a release and on a schedule (`.github/workflows/monitor.yml`), the course's configuration check in `./script/lint`, an estimate-versus-actual analysis of the hours log (`tools/hours_report.py`, `docs/hours-analysis.md`), `docs/retrospective.md`, `docs/submission-checklist.md`, the clean-machine record in `docs/test-results.md`, the presenter dashboard and the offline Demo-Slides copy, and the Milestone 15 presentation package.
- Hours for Weeks 8 and 13, added from the author's own report (`docs/hours-log.csv`).

### Changed
- The README states its known gaps first and carries a document index; the deployment, handoff, runbook, release-checklist and clean-machine documents record what was actually run; `docs/charter.md` is marked as a historical record; the deferred requirements and the empty sections of `docs/requirements.md` are settled; the open fields of CR-011 to CR-014 and the baseline-tag boxes of CR-005 to CR-010 are filled; the course-homework folder was removed from the repository.

### Fixed
- DEF-045: a unit test assumed `python` is on the PATH (it failed on stock Ubuntu).

### Known issues in 1.0.1
- FR-INFER-02 and NFR-PERF-01 (Musts) are not verified: they name a 24 GB GPU and a real model that were not available (CR-014).
- DEF-017 (S3): nothing is sent to a responder; approving records a database row. DEF-032 (S3): with the sign-in on, field reports, the scenario tool and node heartbeats over HTTP are refused. DEF-020 (S4): a report dated in the year 2099 is accepted.
- No HTTPS of its own (CR-013); one SQLite file on one machine.
- No clean-machine test by a second person: the instructor approved a clean virtual machine in its place (`docs/test-results.md`).

### Earlier notes kept in this section (written before the tag)

### Milestone 15 (presentation case; documentation and tooling, no product change)
- `docs/presentation/`: run sheet (29:00, questions 3:00, demo 6:00, 18 slides), one-liner, not-done list, demo script with real expected results, Q&A prep, evidence sources, deck outline and `deck.pdf` built from `deck-src/` by `tools/build_deck.py`; rehearsal files are empty until the rehearsals happen.
- The presenter dashboard has a **Play demo (D)** button that plays the recorded six-step demo inside the slide stage, with a jump button per step (the cut points come from `docs/presentation/demo-script.md`); five tests.
- `docs/presentation/Demo-Slides/index.html`: an offline copy of the presenter dashboard (the 18 slides with the notes beside them, one file, no server or network), written by `tools/build_demo_slides.py`; four tests.
- `tools/demo_seed.py` and `./script/demo-seed` (the fixed reports for the live demo; four tests), `tools/make_deck_screens.py`, `tools/build_deck.py`, `tools/pace.py` (the course's rehearsal pace report), `tools/rehearse.py` (a terminal stopwatch that logs real section times), `tools/presenter_dashboard.py` and `tools/presenter_dashboard.html` (the presenter backboard on localhost: the real slides on a stage, notes and talking points beside them, section timers against the run sheet, the rehearsal log, and a recording of the stage and the voice), `tools/record_fallback.py` (records the six-step demo with narration).

### Milestone 14 follow-up (2026-12-07; deployment and handoff, no product change)
- Added: `.github/workflows/monitor.yml` (the deployed-system smoke test every six hours and on demand) and a `smoke-deployed` job in the release workflow that runs `tools/smoke_remote.py` against the deployed address after a release is published (backlog: Medium tier items). Health endpoint, log destination and alert are described in `docs/deployment.md` section 4.
- Added: the course's `tools/check_config.py` (copied unmodified, noted in `THIRD-PARTY-NOTICES.md`) runs in `./script/lint` and CI, so a variable the code reads but `.env.example` omits fails the build; three tests.
- Changed: `docs/deployment.md`, `docs/handoff.md`, `docs/runbook.md` (the migration answer: `v0.9.0-rc.2` and `v1.0.0` have identical migrations), `docs/release-checklist.md` and `docs/clean-machine-test.md` (run 2 on a clean virtual machine) record what was actually run.
- Fixed: DEF-045, a test that assumed `python` is on the PATH (it failed on stock Ubuntu).

### Security (Python audit, 2026-11-18)
- Deeply nested JSON bodies no longer crash routes with HTTP 500 (NFR-REL-01, DEF-033); a lone surrogate character in text is refused with HTTP 400 (DEF-034); the model client's thinking-block stripper is linear, not quadratic (DEF-035). See `docs/python-vulnerability-audit.md`.
- Flask web layer: only `localhost` and `127.0.0.1` Host names are served (DEF-036); `Cache-Control: no-store` on pages and data (DEF-037); request bodies over 1 MiB are refused with 413 (DEF-038); the console shows at most 200 waiting proposals (DEF-039). Ruff now runs the security (`S`) and bugbear (`B`) rules. See `docs/flask-template-audit.md`.
- Passwords are now hashed with Argon2id (OWASP settings, self-describing format, 1,024-character cap); old scrypt hashes upgrade at the next sign-in (DEF-040). New dependency `argon2-cffi` 25.1.0. See `docs/password-hashing-audit.md`.
- CI workflow: read-only token, no stored checkout credentials, 30-minute limit, Dependabot for actions and packages (DEF-041); tests guard pinning and script hygiene. See `docs/pipeline-security-audit.md`.
- CI has a separate dependency-audit job (`pip-audit`, own hash-pinned tool set) on every push, pull request and weekly (backlog B-12, first line).
- Dependencies are hash-pinned and installed with `--require-hashes`; runtime and developer requirements are split; pip is pinned; the two GitHub Actions are pinned to commit hashes.
- Helper scripts start programs by full path and never from the current directory (`tools/exe.py`).
- Build checks: no SQL in `src/` is built from variables except one reviewed line; `src/` uses no `assert`; the unit registry's SQL lives behind `src/data/units_repo.py` (ADR 0009).

### Added
- `docs/backlog.md`: ten deferred or cut items B-01 to B-10, each with its source, estimate and acceptance criteria copied intact (proposed by the assistant; dispositions are Ben's) (CR-012, DEF-017, DEF-018, DEF-020).
- Draft change request CR-012, a retroactive record of the Milestone 7 deferrals (FR-INTAKE-03, FR-INFER-03, FR-MAP-01), and a Status line under each of those three requirements.

### Changed
- Decisions waiting on Ben: CR-011, CR-013 and CR-014 (drafted from Ben's notes) and CR-012 dispositions, to rewrite and confirm. The confidence bar of 85 for real-model answers (DEF-029) was confirmed by Ben on 2026-11-15.

## [0.9.0-rc.2] - 2026-11-15

Second release candidate, made the same night as rc.1 (which stays tagged and unchanged). It adds the two-factor sign-in that rc.1 listed as its biggest known issue.

### Added
- Two-factor sign-in: a password plus a six-digit time-based code from an authenticator app on the person's own phone (works offline; Duo Mobile's third-party account option can hold it). Scrypt-hashed passwords, one-use codes, five failed attempts lock the account for five minutes without saying so, an append-only `auth_events` log, server-tracked sessions (FR-AUTH-01, DEF-018, backlog B-07, migration 0009).
- A sign-in page, a sign-out button, a per-session forgery token on every form and POST (`X-CSRF-Token` for scripts), and `tools/enrol_dispatcher.py` to create or reset an account (shows the password and phone key once).

### Changed
- `script/start` turns the sign-in on by default (`AUTH_ENFORCED=1`). Every route except `/healthz` and `/login` needs a signed-in dispatcher. With the variable unset the app behaves as before, which is how the test suite runs.
- The seeded `demo-dispatcher` is turned into a real account by enrolment (reset it with the tool).
- **Consequence Ben chose ("dispatcher sign-in only"):** field reports, the scenario tool and node heartbeats over HTTP are refused while the sign-in is on (DEF-032). Run with `AUTH_ENFORCED=0` for those.

### Fixed
- Anyone who could reach the server could approve or override as the stand-in dispatcher (FR-AUTH-01-AC2, DEF-018, S2).

### Security
- Cross-site forged requests are refused (security review S-02); the heartbeat route is no longer open (S-03); copied session cookies stop working after sign-out or a restart.
- Not yet: a trusted private-computer rule, a station IP allow-list, a QR code for the phone app, role levels beyond admin/dispatcher/observer, a password-change page (backlog B-07); HTTPS (CR-013, B-11).

### Known issues in 0.9.0-rc.2
- DEF-032 (S3) - with the sign-in on, field reports, the scenario tool and node heartbeats over HTTP are refused (they have no account). Workaround: run with `AUTH_ENFORCED=0` for those, or sign in and send the session token. Planned: a service key, backlog B-07.
- DEF-017 (S3) - the software only writes a notification row; nothing is sent to a responder. Workaround: the dispatcher notifies the responder outside the software. Planned: backlog B-04.
- DEF-019 (S4) - a 100,000-character location is accepted and stored. Workaround: none needed, it is stored safely. Planned: with the input filtering Ben wants.
- DEF-020 (S4) - a report stamped in the year 2099 is accepted and sorts last. Workaround: the dispatcher reads the report time on the page. Planned: backlog B-08.

## [0.9.0-rc.1] - 2026-11-15

Release candidate. Exit criteria are in `docs/rc-exit-criteria.md` (written 2026-11-11, results pending). At the last full run recorded in `docs/test-results.md` (commit `f2d477c`, 2026-11-08): 547 passed, 1 expected failure, line coverage 95.85%, verified-Must 29 of 31 (94%), regression proof 28 of 28. Later commits (DEF-029, the Ollama client) are not in that run.

### Added
- Purge Job: units are reset, not deleted; nodes untouched; the success answer lists purged and reset tables (NFR-PRIV-01, CR-009).
- Synthetic-data check `tools/check_synthetic.py`; synthetic reports live in `tests/data/` and `seed/` (NFR-SEC-03, CR-005).
- Clean-machine test that follows the README and times it (NFR-MNT-01).
- Acceptance criteria for FR-ALERT-01, FR-AUDIT-01, FR-AUDIT-02, FR-SIM-01, FR-INFER-01, FR-INFER-02; the "[X] seconds" placeholders set to 10 and 5 (FR-ALERT-01, FR-INFER-02, DEF-008, CR-003).
- Proposals keep a fixed snapshot of the input data the agent used (FR-AUDIT-01, DEF-014, CR-004, migration 0004).
- Negotiation and tiebreak: conflicts resolved against the registry by a defined richness score, an append-only tiebreak log, and a human-escalation queue (FR-COORD-01, FR-COORD-03, CR-006, migration 0006).
- Reconciliation: incident versions, newest-data-wins, and an append-only log of a human override (FR-COORD-02, CR-007, migration 0007).
- Scenario Reader: paced playback of a prewritten scenario file, a demo scenario and an operator command-line tool (FR-SIM-01).
- Heartbeats and alerts: a node silent for 30 s is flagged, a late recovery is marked, and recovery counts only after a human confirms; detection time measured with five killed node processes, worst case 20.98 s (FR-DEGRADE-01, NFR-REL-01, CR-008, migration 0005).
- Model fallback chain: six retries ten seconds apart, then escalation to a human (FR-DEGRADE-02).
- Modify action: approve with a different available unit, atomically, and notify the chosen unit (FR-AGENT-03-AC2).
- Dispatcher console at `/dispatcher`: native forms, visible focus, word-plus-symbol severity, with a written keyboard-only script for Ben's pass (NFR-ACC-01, NFR-ACC-02).
- Unit-status broadcast: every status change is published to every other agent node, cached for a silent node, with warning notices to its peers (FR-RES-03, DEF-016, CR-010, migration 0008).
- Console banners are signed so a link cannot display a forged message (NFR-ACC-01 console, DEF-028).
- Ollama client as the primary model tier: loopback hosts only, no redirects, no proxy, replies over 1 MB refused, a time cap per call (default 60 s), one retry on a wrong-shaped answer, and distinct errors for down, slow, busy and changed responses; kill switch `OLLAMA_ENABLED` (off or unset means the rules tier only) (FR-INFER-01, FR-INFER-02, FR-DEGRADE-02, FR-AGENT-04, NFR-SEC-01, NFR-PERF-01, CR-011 pending). Evidence: 24 client tests, 7 wiring tests, 14 chaos tests through the real intake route, and one real run against `qwen3:1.7b` on 2026-11-11.
- Test suite in `tests/unit`, `tests/integration`, `tests/acceptance`, `tests/data` (happy, boundary and hostile families, fixed seed 20261105), property-based tests P1 to P4 with Hypothesis, a 90% line-coverage gate in `./script/test`, and `docs/traceability.csv` built from `@pytest.mark.covers` markers (NFR-MNT-01, DEF-015).

### Changed
- Real-model answers need a confidence of at least 85 before automatic dispatch; the rules tier keeps the spec's 75. Adjustable with `MODEL_AUTO_APPROVE_MIN`, never below 75. Ben confirmed the 85 on 2026-11-15 (FR-AGENT-03, NFR-SEC-02, DEF-029).
- The no-network-library rule in the acceptance tests now exempts only `src/classify_propose/ollama_client.py`, and checks that it contains the loopback-only test (NFR-SEC-01, CR-011 pending).
- `docs/requirements-traceability.csv` is the Week-4 requirement-level file renamed; `docs/traceability.csv` is the criterion-level matrix (CR-003).
- Intake accepts only a JSON object whose text fields are non-blank strings (FR-INTAKE-02, DEF-009 to DEF-012).
- Approving a held proposal whose unit was lost now tries the alternatives before failing (FR-RES-01-AC2, DEF-013).

### Fixed
- Intake and routes: a JSON list or string body, or a list or object where text belongs, answered HTTP 500; whitespace-only text and numbers or booleans as text were accepted (FR-INTAKE-02, DEF-009, DEF-010, DEF-011, DEF-012). The same crash on four more routes (decision, override, follow-up, connectivity) (NFR-REL-01, DEF-023). An unknown console action returned a 404 with a redirect (NFR-REL-01, DEF-025).
- Approval: no second path when the held unit was lost (FR-RES-01-AC2, DEF-013).
- Audit: the proposal log lacked the input data (FR-AUDIT-01-AC1, DEF-014).
- Model answers: non-text reasoning and boolean confidence were accepted (FR-AGENT-01-AC2, DEF-015).
- Broadcast and negotiation: updates stranded for a node whose recovery was confirmed first, and false "could not be delivered" warnings for a node that had answered again (FR-RES-03-AC2, DEF-021, DEF-022); a tiebreak loser's replacement left with no unit and no escalation (FR-COORD-01-AC2, DEF-024); proposals ignoring the broadcast view (FR-RES-03-AC3, DEF-026); the tiebreak applied only to same-unit conflicts (FR-COORD-03-AC1, DEF-027); no broadcast to other agents at all (FR-RES-03-AC1 to AC3, DEF-016).
- Two Must requirements with a literal "[X] seconds" (FR-ALERT-01, FR-INFER-02, DEF-008).
- A real model could score a barely informative report at exactly 75 and dispatch with no human review (FR-AGENT-03, NFR-SEC-02, DEF-029).
- The 24-hour purge never ran by itself; it now runs hourly from `script/start`, and a failed purge is reported on stderr (NFR-PRIV-01, DEF-030).
- No browser security headers were sent; every response now carries Content-Security-Policy, X-Frame-Options, X-Content-Type-Options and Referrer-Policy (NFR-SEC-01 hardening, DEF-031).
- A reserved unit whose proposal timed out was marked available about 4 seconds after the 4-minute window because the background sweeper woke every 5 seconds; the default is now 1 second (NFR-REL-02, `docs/performance.md`).
- Every fixed defect above names a regression test that fails on the commit before the fix; `docs/regression-proof.md` records the check.

### Security
- The model client refuses any host but 127.0.0.1, localhost or ::1, follows no redirects, uses no proxy, and has a 1 MB reply cap (NFR-SEC-01, CR-011 pending).
- A real model's confidence can no longer authorize automatic dispatch on its own at 75 (NFR-SEC-02, DEF-029).
- Every response carries browser security headers (DEF-031); the 24-hour purge runs by itself (DEF-030).
- A forged address banner can no longer show a false "approved" message in the console (DEF-028).
- Purge Job and synthetic-data check protect personal data handling (NFR-PRIV-01, NFR-SEC-03, CR-009, CR-005).
- Still open: there is no login (FR-AUTH-01, DEF-018); see the known issues below.

### Decisions recorded this release (Ben's notes, drafts to confirm)
- CR-011 ACCEPT (Ollama client, kill switch `OLLAMA_ENABLED`); CR-013 DEFER (HTTPS, about 2026-11-29, backlog B-11); CR-014 REJECT (several or larger local models and the target-hardware sections, in favour of one demo model).

### Known issues in 0.9.0-rc.1
- DEF-017 (S3) - the software only writes a notification row; nothing is sent to a responder. Workaround: the dispatcher notifies the responder outside the software. Planned: backlog B-04.
- DEF-018 (S2) - there is no login; anyone who can reach the server can approve or override. Workaround: the app listens only on 127.0.0.1, and the demo says so aloud. Planned: backlog B-07 (the defect log says v1.0 must not ship like this).
- DEF-019 (S4) - a 100,000-character location is accepted and stored; no requirement sets a length limit. Workaround: none needed, it is stored safely and nothing crashes. Planned: Ben to confirm (the log says Will not fix this release, priority P4; revisit if a real feed shows long text).
- DEF-020 (S4) - a report stamped in the year 2099 is accepted and sorts last in the queue. Workaround: the dispatcher reads the report time on the page; the queue is oldest-first. Planned: backlog B-08 (needs Ben's decision on a margin).

