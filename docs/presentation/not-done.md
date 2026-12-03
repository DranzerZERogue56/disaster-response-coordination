# What did not get done

Three items, chosen by the author on 2026-12-02. Each names a requirement or defect ID, a cause that is not "time", and an hour estimate to finish. **The hour figures are the author's estimates, not measurements**: the backlog carries no numbers and the hours log is not itemised per task, so no logged work could be used as a yardstick.

| # | ID | What is missing | Cause (the blocker) | Estimate to finish |
|---|---|---|---|---|
| 1 | FR-ALERT-01, DEF-017 (Open, S3) | Nothing is sent to a responder; "notify" only records a row in the database | The requirement never names a channel and I had not decided how a responder acknowledges (open question OQ-2 in `docs/architecture.md`), so only a database record is made | 8 to 16 hours (a real channel, acknowledgement, tests) |
| 2 | FR-INFER-02, NFR-PERF-01 (the two Musts still unverified) | The latency targets were never measured on the specified hardware | Both are written for a 24 GB GPU I did not have; I measured a small model on a laptop instead (CR-014, `docs/performance.md`) | 4 to 8 hours once that hardware exists |
| 3 | DEF-032 (Open, S3); FR-INTAKE-01, FR-SIM-01, FR-DEGRADE-01 | Field reports, the scenario tool and node heartbeats over HTTP are refused while the sign-in is on | The two-factor sign-in left field callers no way to prove who they are; fixing it needs a service-key design I had not made | 4 to 8 hours (a service key, the gate, tests, documentation) |

Sources: `docs/defect-log.md` (DEF-017, DEF-032), `docs/requirements.md` and `docs/test-results.md` (the two unverified Musts), `docs/backlog.md` (B-04, B-10), `docs/performance.md`, GitHub issue #18 (DEF-032) and #19 (DEF-017).

## Matching slide

Slide 12 of the deck repeats this table in three short rows (ID, what is missing, the blocker, the hours). It is written in the deck item, not here. The author owns the wording of the slide.

## Still to confirm by the author

- Whether the estimates stand or change after rehearsal.
- Whether item 2 should say "unverified" (the repo's word) or something plainer on the slide.
