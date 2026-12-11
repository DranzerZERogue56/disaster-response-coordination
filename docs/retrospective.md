# Capstone Retrospective: Disaster Response Coordination

Built from the course template. **Facts** (the numbers, the tables, the open items) are copied from `docs/hours-log.csv` (analysis: `docs/hours-analysis.md`, written by `python tools/hours_report.py --write`), `docs/requirements.md`, `docs/test-results.md`, `docs/defect-log.md` and `docs/presentation/not-done.md`, and were assembled on 2026-12-08 by the assistant. Sections 1 and 3 to 8 are the author's: on 2026-12-10 he chose each one from wording drafted by the assistant out of the repository record (or replaced it with his own) and approved it as his; that is disclosed in `docs/ai-usage.md`.

---

## 1. What I set out to build

I set out (scoping decision, 2026-09-06) to build a planning tool for an emergency-management planner: a scenario engine, resource agents negotiating allocations, incident-command reasoning with disruptions, a scenario reader, a team-size competition harness and a report generator, sized at 89 hours. I shipped the dispatcher decision-support core: reports in, proposals out, a person decides, units cannot be double-booked, with a scenario reader, negotiation and heartbeats; the team-size competition harness and the report generator were not built.

What I actually shipped, in the same terms (facts, `docs/test-results.md`, 2026-12-07): a decision-support prototype for an emergency dispatcher, released as `v1.0.0` (the final submission is `v1.0.1`). A report goes in, the system proposes which unit to send and how sure it is, a person approves, modifies or rejects it, and a rule enforced in the database stops a unit being assigned twice. 29 of the 31 Must requirements are verified by their written acceptance criteria; 980 tests pass at 96.26% line coverage; it runs on one machine over plain HTTP with a free hosted demo.

## 2. The numbers

| | Planned | Actual | Delta |
|---|---:|---:|---:|
| Total hours | 240 | 279.7 | +39.7 |
| Hours in construction (Weeks 9 to 12) | 63 | 65 | +2 |
| Requirements: Must / Should / Could | 31 / 11 / 2 | 29 of 31 Musts verified; 30 of 44 requirements verified | -2 Musts |
| Musts shipped and passing | 31 | 29 | -2 |
| Defects logged / open at submission | n/a | 45 logged; 3 open, 1 will not fix, 41 fixed | n/a |
| Largest single-task estimate error | n/a | +4.0 h (2026-09-26, "HW 5 research and prep": planned 4, actual 8) | +4.0 |

Notes that keep these numbers honest:
- "Planned 240" is the course's 240-hour budget. The "planned" figures for construction are the sums of the `estimate_hours` column for Weeks 9 to 12 (7, 17, 15 and 24 hours; actual 5, 16, 20 and 24).
- Weeks 8 and 13 had no rows until 2026-12-10, when the author added them from his own report: 3 hours a day, six days a week, no Sundays (18 hours each, not itemised, marked as logged late). The log now covers all sixteen weeks.
- From Week 12 on, the estimate in the log equals the actual (no estimate was recorded), so those weeks do not measure estimating. 38 of 63 rows are in that position (including the 12 rows added for Weeks 8 and 13). The accuracy figures in section 3 use only the 25 rows with a genuine estimate.
- The template's sample row is left out of the totals (it is still in the log).

## 3. Estimate versus actual

The three largest misses among genuine estimates (`docs/hours-analysis.md`):

| Date | Task | Planned (h) | Actual (h) | Miss (h) |
|---|---|---:|---:|---:|
| 2026-09-26 | HW 5 research and prep (2pm-10pm) | 4.0 | 8.0 | +4.0 |
| 2026-10-05 | HW 7: pulled the assignment | 8.0 | 4.0 | -4.0 |
| 2026-09-13 | hw3 | 6.0 | 9.0 | +3.0 |

Across the 25 rows with a genuine estimate, planned 119.0 h against actual 127.7 h (a multiplier of 1.07 overall). By role the largest underestimates were architect work (planned 18, actual 28: 1.56) and project management (planned 7, actual 11: 1.57); planning work was overestimated (planned 20, actual 15: 0.75).

**Rule:** architect and project-management tasks run about 1.5 times my estimate (architect work planned 18 h, actual 28 h, 1.56; project management planned 7 h, actual 11 h, 1.57), so I multiply any design or planning estimate by 1.5. The reasons for the three individual misses were not recorded in the log.

## 4. The decision I would make differently

The Week 7 scope defense (`docs/scope-defense-memo.md`, 2026-10-07): I raised the committed hours from the default 87 to 150 instead of cutting a feature. What I knew then: the plan was 70.8 h over and the Scope Sizer said 124 h. What I know now: the product shipped is the smaller decision-support core, the team-size harness and the report generator were never built, and the hours went into hardening and documentation. What I would do instead: cut the harness and the generator at Week 7 and spend those hours on verifying the two GPU Musts and a real notification channel.

## 5. The same 240 hours, spent better

| Take hours from | Hours | Give them to | Why |
|---|---:|---|---|
| Presentation tooling in Week 15 (the rehearsal dashboard, deck builder and recordings; 43 h in `docs/hours-log.csv`, 2026-11-30 to 2026-12-07) | 15 | Verifying FR-INFER-02 and NFR-PERF-01 (4 to 8 h, `docs/presentation/not-done.md`) and a real notification channel for DEF-017 (8 to 16 h) | Two Musts are unverified and nothing is sent to a responder, while the presentation was already adequate |

Every row must cite something in this repository (an hours-log row, a requirement ID, a defect number).

## 6. What did not get done, and what it would take

Facts from `docs/test-results.md`, `docs/defect-log.md`, `docs/presentation/not-done.md` and the GitHub issues. The hour figures are the author's own estimates, not measurements.

| ID | What it is | Priority | State today | Remaining effort | Where the plan lives |
|---|---|---|---|---:|---|
| FR-INFER-02 | A response within 5 seconds on the target hardware (a 24 GB GPU and a real model) | Must | Not verified: the hardware was not available; a small model was measured on a laptop instead (CR-014) | 4 to 8 h once the hardware exists | `docs/presentation/not-done.md`, `docs/performance.md`, CR-014 |
| NFR-PERF-01 | Classification within 5 s at p95 over 20 reports on the target hardware | Must | Not verified, same cause; the fake-model measurement exists but is not claimed as verification | included in the line above | the same documents |
| FR-ALERT-01 / DEF-017 (S3) | Notify an assigned responder | Must | The written criteria are met by recording a notification row; nothing is sent to a responder | 8 to 16 h (a channel, acknowledgement) | issue #19 |
| DEF-032 (S3) | Field callers (reports, scenario tool, heartbeats) are refused while the sign-in is on | n/a (touches FR-INTAKE-01, FR-SIM-01, FR-DEGRADE-01) | Open; no service-key design | 4 to 8 h | issue #18 |
| DEF-020 (S4) | A report dated in the year 2099 is accepted | n/a (FR-INTAKE-02) | Open; margin decided as 5 minutes on 2026-12-07 | no estimate recorded | issue #17 |

## 7. What the process taught me

Acceptance criteria drove everything: while they were missing (CR-003) I could not test, and once written the tests found real defects (DEF-009 to DEF-015). Estimating: an estimate copied from the actual teaches nothing, and mine were real only for part of the project. Review: independent reviews and security audits found defects my own tests missed (DEF-021 to DEF-045). Documentation: writing the runbook and handoff exposed faults tests had not (DEF-043, DEF-044). Handoff: a document is not evidence until it has been run on another machine.

## 8. What I would tell the version of me in Week 1

Record a real estimate before every task and keep it apart from the actual, from the first day. Fill in the charter in Week 1 even if it feels like paperwork, because I never did and the scope drifted. Cut scope in Week 7 instead of raising the hours. And have a second person run the README long before Week 14.

---

*Signed:* Ben Wrenn, 2026-12-10
