# Final submission checklist

From the course's final-submission checklist. A box is ticked only after the file or the check was looked at; every row has one sentence a grader can check in under a minute. Written 2026-12-08, **not final**: the rows marked open are still open, and every row is re-checked against a fresh clone of the submitted tag before submission.

Repository: `DranzerZERogue56/disaster-response-coordination`  ·  Tag submitted: `v1.0.1` (planned; not yet cut)  ·  Commit: `[ the full 40-character SHA, filled when the tag is cut ]`

## Gates

- [x] **The grader can open the repository in a private window.** `https://github.com/DranzerZERogue56/disaster-response-coordination` answered HTTP 200 to a request with no login on 2026-12-08 (the repository is public). Re-check from a logged-out browser window on the day.
- [x] **No live credential in the tree or the history (checked 2026-12-08, to be re-run on the final clone).** `python tools/secrets_scan.py` (tree) found 0 matches across 400 tracked files, and `python tools/secrets_scan.py --history` runs in CI on every push; GitHub secret scanning and push protection are enabled. The course's `secret-scan.sh` is to be run on the clean clone before tagging.

## Rubric-line evidence

| # | Rubric line | Path | Evidence | Done |
|---|---|---|---|---|
| 1 | Working software, Must requirements | `src/` and the tag | 976 tests pass at 96.26% line coverage on commit `f4c36f0` (`docs/test-results.md`); 29 of the 31 Musts are verified, and the other two (FR-INFER-02, NFR-PERF-01) are disclosed in the README status, the release notes and the defect log; a clean Ubuntu VM went from clone to a healthy app in about 25 seconds (`docs/deployment.md` section 7). | open: re-verify at the tag |
| 2 | Requirements specification | `docs/requirements.md` | 44 requirements with IDs and priority (31 Must, 11 Should, 2 Could); the criteria are mapped to tests in `docs/traceability.csv`. Placeholders remain for requirements deferred in CR-012 and must be settled by the author before submission. | open |
| 3 | Technical specification | `docs/architecture.md` | Section 0 gives the system as built; the build diverged from the Week 6 plan in places recorded in ADRs 0006 to 0010 and CR-001 to CR-014. | open: re-read against the code |
| 4 | Architecture decision records (5 or more) | `docs/adr/` | Ten records, 0001 to 0010, each with options and consequences (index `docs/adr/README.md`). | x |
| 5 | Test plan, suite, results | `docs/test-plan.md`, `tests/`, `docs/test-results.md` | Plan with exit criteria; three levels of tests; the recorded run is regenerated at the tag by `python tools/write_test_results.py`; the clean-machine record is added to the same file. | open: record at the tag |
| 6 | Defect log | `docs/defect-log.md` | 45 defects with severity and priority each given a reason; 41 fixed (44 proven by `docs/regression-proof.md`, DEF-045 by hand), 3 open, 1 will not fix. | x |
| 7 | README, proven by a clean-machine test | `README.md` | Eleven sections, a document index in section 11; the recorded test by a person who is not the author is not done yet (see the gap list). | open |
| 8 | Runbook and handoff guide | `docs/runbook.md`, `docs/handoff.md` | Runbook with a rollback timed at 6 seconds in a bare container; handoff with a day-one table, thirteen landmines and a bus-factor register of eight rows; some live-site markers are still open. | open |
| 9 | Hours log and analysis | `docs/hours-log.csv`, `docs/hours-analysis.md` | The analysis is written from the log by `python tools/hours_report.py`; **weeks 8 and 13 have no rows**, so sixteen weeks are not yet covered. | open |
| 10 | Change log, tag, licence | `CHANGELOG.md`, `LICENSE`, `docs/change-requests/` | `[1.0.0]` is dated and `v1.0.0` is an annotated tag; MIT licence, SPDX line in the README; the v1.0.1 entry and tag are not cut yet. | open |
| 11 | AI usage log and integrity statement | `docs/ai-usage.md` | Entries with what was asked, accepted, changed and verified; the signed integrity statement is not yet at the top of the file. | open |
| 12 | Retrospective | `docs/retrospective.md` | The numbers and tables are filled from the logs; the author's own sections are still to be written. | open |

## Consistency sweep

- [ ] Every requirement ID used in the test plan exists in the requirements specification.
- [x] Every Must is passing or is a disclosed open item: 29 pass; FR-INFER-02 and NFR-PERF-01 are named in `docs/test-results.md`, the README and the defect log's open items.
- [ ] The architecture document describes the system as built.
- [ ] The README quickstart was run by someone else within the last seven days.
- [ ] `CHANGELOG.md` has a dated entry for the tagged version.
- [x] `LICENSE` is MIT and the README says `SPDX-License-Identifier: MIT`.
- [ ] The hours log has an entry for all sixteen weeks (weeks 8 and 13 are missing).
- [x] Nothing in the repository is named `chapter`, `exercises` or `project-NN` (`git ls-files` finds none; the course-homework folder `HW-Files/` was removed on 2026-12-08).

## The last three actions

1. Freeze (documentation, audit fixes and the change log only).
2. Tag: `git tag -a v1.0.1 -m "Capstone final submission"`, `git push origin v1.0.1`, `git rev-parse v1.0.1^{commit}`.
3. Paste the submission block (repository, tag, full commit SHA, access, where it was verified, known gaps, integrity statement) into the Canvas dropbox.
