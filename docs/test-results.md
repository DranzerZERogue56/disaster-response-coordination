# Test results

The record of the last full run, written by `python tools/write_test_results.py` (nothing here is typed by hand except the sections marked as commentary).

| Item | Value |
|---|---|
| Commit tested | `2fe2f7f` |
| Date | 2026-12-11 03:29 UTC |
| Command | `./script/test` (equivalent: `python -m pytest --cov=src --cov-report=term-missing:skip-covered --cov-fail-under=90`) |
| Result | 980 passed |
| Duration | 964.56 s |
| Plan | `docs/test-plan.md` v1.0 |

## The four coverage numbers (`tools/coverage_report.py` on `docs/traceability.csv`)

| Number | Value |
|---|---|
| Total requirements | 44 |
| Verified requirements | 30 |
| **Verified-requirement coverage** | **68%** |
| Must requirements | 31 |
| Verified Must requirements | 29 |
| **Verified-Must coverage** | **94%** |

For comparison, and beneath the number that matters: line coverage of `src/` is **96.26%**. High line coverage with low verified-requirement coverage is the course's own warning: the code that exists is well exercised, but many promises in the specification have nothing built behind them yet.

A requirement is *verified* only if every one of its acceptance criteria has at least one passing test. A criterion that was never written, or that no test covers, counts against it.

## Exit criteria (docs/test-plan.md section 6), checked against this build

| Exit criterion | Result | Measured |
|---|---|---|
| Verified-Must coverage at least 90% | MET | 29 of 31 = 94% |
| 0 open defects at severity S1 or S2 | MET | open: none |
| Every open S3/S4 defect has a documented workaround | MET | all documented |
| Every fixed defect has a regression test that fails on the pre-fix commit | MET | Result: 44 of 44 fixed defects proven |
| The suite runs from one command (`./script/test`) and passes | MET | 980 passed; CI: the latest completed CI run on GitHub is on commit `eec21ed` with result **success** |
| Line coverage of src/ at least 90% | MET | 96.26% |

### Misses, annotated (not edited away)

- None.

### Must requirements not yet verified (2 of 31)

| Requirement | Why |
|---|---|
| FR-INFER-02 | names the target hardware (RTX 3090/4090) and a real model; neither is available, so it stays unverified instead of being passed on the fake model |
| NFR-PERF-01 | names the target hardware and a real model; the fake-model measurement exists in docs/measurements.md but is not claimed as verification |

## Open defects at the time of this run

- DEF-017: "Notify" only records a row; there is no way to notify a responder from the software (S3/P3, Open)
- DEF-019: No length limit: a 100,000-character location is accepted and stored (S4/P4, Will not fix)
- DEF-020: A report timestamped in the year 2099 is accepted (S4/P3, Open)
- DEF-032: With the sign-in on, field reports, the scenario tool and node heartbeats over HTTP are refused: they have no account (S3/P3, Open)

## What this run does not show

- The classifier is a rules-based fake. Nothing here says a real language model will classify correctly or fast enough (`docs/measurements.md`).
- Several "fails before the fix" proofs for the older defects are collection errors because the fixed feature did not exist yet; for DEF-009 to DEF-012 the hostile-data cases give the assertion-level proof (see `docs/regression-proof.md`).
- DEF-045 (a test that assumed `python` is on the PATH) is Fixed but is not in the automated count above: Windows and CI have `python` on the PATH, so `tools/verify_regression.py` cannot show its test failing. It is proven by hand, on a clean Ubuntu virtual machine, where the old test failed and the fixed test passed (`docs/defect-log.md`, `docs/evidence/m15-clean-vm-run.md`).
- CI on the final pushed commit is checked after pushing: the latest completed CI run on GitHub is on commit `eec21ed` with result **success**.

## Clean-machine acceptance test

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
