# Evidence: the three numbers and where each came from

The three evidence slides (9, 10, 11) use only the figures below. Each was produced by a command that can be re-run, and each slide's footer cites its source and date.

## 1. Verification: the tests (slide 9)

| Figure | Value | Where it came from |
|---|---|---|
| Tests passing | 958 | `python tools/write_test_results.py`, which runs `./script/test` and writes `docs/test-results.md` (2026-12-07, commit `a613999`, 478 s) |
| Line coverage of `src/` | 96.26% | the same run (the gate is 90%) |
| Must requirements verified | 29 of 31 (94%) | `python tools/build_traceability.py`, written into `docs/test-results.md`; a requirement counts only if every acceptance criterion has a passing test |
| Regression proof | 44 of 44 fixed defects proven automatically; DEF-045 proven by hand on a clean VM | `python tools/verify_regression.py` (run 2026-11-29; `docs/regression-proof.md`): each fixed defect's test fails on the commit before the fix |
| CI | green on Python 3.11 and 3.12 at the `v1.0.0` tag | GitHub Actions run for commit `f680a14` (build 3.11, build 3.12, audit, fresh-install) |
| Not tested | the two GPU-target Musts (FR-INFER-02, NFR-PERF-01); real responder notification (DEF-017); the keyboard-only check was self-reported | `docs/test-results.md`, `docs/performance.md` row 11 |

## 2. Defects (slide 10)

| Figure | Value | Where it came from |
|---|---|---|
| Logged | 45 | rows DEF-001 to DEF-045 in `docs/defect-log.md` |
| Fixed / open / will not fix | 41 / 3 / 1 | the status column of the same table |
| By severity | S2 11, S3 21, S4 13, no S1 | the severity column |
| Worst open | DEF-017 (S3): nothing is sent to a responder | `docs/defect-log.md` |

## 3. A measured non-functional number (slide 11)

NFR-REL-01, a dead node is detected within 30 seconds of its missed heartbeat. **Measured 20.99 s at p95 (p50 20.74 s), 20 trials**, on the author's laptop on 2026-11-15, with `python tools/measure_heartbeat.py --trials 20`: 20 real node processes were killed together and the watcher polled each second. Raw output: `docs/evidence/m12-rel01-20-trials.txt`; analysis: `docs/performance.md` row 2. The target asks for 5 trials; 20 were run. Kill-to-alert was 29.06 s in every trial, under 30 s but by only 0.94 s; that figure includes up to one heartbeat interval before the miss (stated in `docs/performance.md`).
