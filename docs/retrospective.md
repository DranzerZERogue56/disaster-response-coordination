# Capstone Retrospective: Disaster Response Coordination

Built from the course template. **Facts** (the numbers, the tables, the open items) are copied from `docs/hours-log.csv` (analysis: `docs/hours-analysis.md`, written by `python tools/hours_report.py --write`), `docs/requirements.md`, `docs/test-results.md`, `docs/defect-log.md` and `docs/presentation/not-done.md`, and were assembled on 2026-12-08 by the assistant. Every sentence marked `[ TO BE WRITTEN BY ME ]` is the author's judgment and is written by the author alone; nothing in those places has been drafted for him.

---

## 1. What I set out to build

`[ TO BE WRITTEN BY ME: one paragraph written from the Week 1 charter / the scoping decision (`docs/scoping-decision.md`, `PROJECT.md`) without editing it to look prescient. ]`

What I actually shipped, in the same terms (facts, `docs/test-results.md`, 2026-12-07): a decision-support prototype for an emergency dispatcher, released as `v1.0.0` (the final submission is `v1.0.1`). A report goes in, the system proposes which unit to send and how sure it is, a person approves, modifies or rejects it, and a rule enforced in the database stops a unit being assigned twice. 29 of the 31 Must requirements are verified by their written acceptance criteria; 976 tests pass at 96.26% line coverage; it runs on one machine over plain HTTP with a free hosted demo.

## 2. The numbers

| | Planned | Actual | Delta |
|---|---:|---:|---:|
| Total hours | 240 | 243.7 | +3.7 |
| Hours in construction (Weeks 9 to 12) | 63 | 65 | +2 |
| Requirements: Must / Should / Could | 31 / 11 / 2 | 29 of 31 Musts verified; 30 of 44 requirements verified | -2 Musts |
| Musts shipped and passing | 31 | 29 | -2 |
| Defects logged / open at submission | n/a | 45 logged; 3 open, 1 will not fix, 41 fixed | n/a |
| Largest single-task estimate error | n/a | +4.0 h (2026-09-26, "HW 5 research and prep": planned 4, actual 8) | +4.0 |

Notes that keep these numbers honest:
- "Planned 240" is the course's 240-hour budget. The "planned" figures for construction are the sums of the `estimate_hours` column for Weeks 9 to 12 (7, 17, 15 and 24 hours; actual 5, 16, 20 and 24).
- **The hours log has no rows at all for Week 8 and Week 13** (`docs/hours-analysis.md`). The totals above are the totals of the rows that exist. `[ TO BE WRITTEN BY ME: the hours for Weeks 8 and 13 from my own record, entered in docs/hours-log.csv, or an honest sentence saying they were not recorded. ]`
- From Week 12 on, the estimate in the log equals the actual (no estimate was recorded), so those weeks do not measure estimating. 26 of 51 rows are in that position. The accuracy figures in section 3 use only the 25 rows with a genuine estimate.
- The template's sample row is left out of the totals (it is still in the log).

## 3. Estimate versus actual

The three largest misses among genuine estimates (`docs/hours-analysis.md`):

| Date | Task | Planned (h) | Actual (h) | Miss (h) |
|---|---|---:|---:|---:|
| 2026-09-26 | HW 5 research and prep (2pm-10pm) | 4.0 | 8.0 | +4.0 |
| 2026-10-05 | HW 7: pulled the assignment | 8.0 | 4.0 | -4.0 |
| 2026-09-13 | hw3 | 6.0 | 9.0 | +3.0 |

Across the 25 rows with a genuine estimate, planned 119.0 h against actual 127.7 h (a multiplier of 1.07 overall). By role the largest underestimates were architect work (planned 18, actual 28: 1.56) and project management (planned 7, actual 11: 1.57); planning work was overestimated (planned 20, actual 15: 0.75).

`[ TO BE WRITTEN BY ME: the reason for each of the three misses, and the rule with a number in it: what kind of task I systematically underestimate, and by what multiplier. ]`

## 4. The decision I would make differently

`[ TO BE WRITTEN BY ME: one decision (a scoping call, an ADR, a stack choice, a week spent on the wrong thing): what I knew then, what I know now, what I would do instead. ]`

## 5. The same 240 hours, spent better

| Take hours from | Hours | Give them to | Why |
|---|---:|---|---|
| `[ TO BE WRITTEN BY ME ]` | | | |
| `[ TO BE WRITTEN BY ME ]` | | | |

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

`[ TO BE WRITTEN BY ME: three to five sentences about the process (requirements, estimation, review, testing, documentation, handoff), not about the framework. ]`

## 8. What I would tell the version of me in Week 1

`[ TO BE WRITTEN BY ME: one paragraph, written to be read by a stranger. ]`

---

*Signed:* `[ TO BE SIGNED BY ME ]`, `[ date ]`
