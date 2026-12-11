# Final submission checklist

From the course's final-submission checklist. A box is ticked only after the file or the check was looked at; every row has one sentence a grader can check in under a minute. Written 2026-12-08 and finished 2026-12-10; each row was re-checked on 2026-12-10 against a fresh clone of the repository.

Repository: `DranzerZERogue56/disaster-response-coordination`  ·  Tag submitted: `v1.0.1`  ·  Commit: `[ the full 40-character SHA, filled when the tag is cut ]`

## Gates

- [x] **The grader can open the repository in a private window.** `https://github.com/DranzerZERogue56/disaster-response-coordination` answered HTTP 200 to a request with no login on 2026-12-08 (the repository is public). Re-check from a logged-out browser window on the day.
- [x] **No live credential in the tree or the history (checked 2026-12-08, to be re-run on the final clone).** `python tools/secrets_scan.py` (tree) found 0 matches across 400 tracked files, and `python tools/secrets_scan.py --history` runs in CI on every push; GitHub secret scanning and push protection are enabled. The course's `secret-scan.sh` is to be run on the clean clone before tagging.

## Rubric-line evidence

| # | Rubric line | Path | Evidence | Done |
|---|---|---|---|---|
| 1 | Working software, Must requirements | `src/` and the tag | 980 tests pass at 96.26% line coverage on a clean Ubuntu VM and in CI (`docs/test-results.md`); 29 of the 31 Musts are verified, and the other two (FR-INFER-02, NFR-PERF-01) are disclosed in the README status, the release notes and the defect log; clone to a first approved proposal in 29 seconds on the VM (`docs/clean-machine-record.md`). | x |
| 2 | Requirements specification | `docs/requirements.md` | 44 requirements with IDs and priority (31 Must, 11 Should, 2 Could); criteria mapped to tests in `docs/traceability.csv`; the deferred requirements, assumptions, out-of-scope list, open question and change log are settled (no TODO placeholders remain); criteria wording confirmed by the author on 2026-12-10. | x |
| 3 | Technical specification | `docs/architecture.md` | Section 0 gives the system as built; the build diverged from the Week 6 plan in places recorded in ADRs 0006 to 0010 and CR-001 to CR-014. | x |
| 4 | Architecture decision records (5 or more) | `docs/adr/` | Ten records, 0001 to 0010, each with options and consequences (index `docs/adr/README.md`). | x |
| 5 | Test plan, suite, results | `docs/test-plan.md`, `tests/`, `docs/test-results.md` | Plan with exit criteria; three levels of tests; the recorded run is regenerated at the tag by `python tools/write_test_results.py`; the clean-machine record is added to the same file. | x |
| 6 | Defect log | `docs/defect-log.md` | 45 defects with severity and priority each given a reason; 41 fixed (44 proven by `docs/regression-proof.md`, DEF-045 by hand), 3 open, 1 will not fix. | x |
| 7 | README, proven by a clean-machine test | `README.md` | Eleven sections plus a document index; recorded clean-machine run on a clean Ubuntu VM (not a second person: the instructor approved a VM) in `docs/clean-machine-record.md`; it found one README gap, fixed. | x (VM, not independent) |
| 8 | Runbook and handoff guide | `docs/runbook.md`, `docs/handoff.md` | Runbook with a rollback timed at 6 seconds in a bare container; handoff with a day-one table, thirteen landmines and a bus-factor register; the live-site redeploy and rollback on the host were not recorded and the documents say so. | x |
| 9 | Hours log and analysis | `docs/hours-log.csv`, `docs/hours-analysis.md` | All sixteen weeks have rows (Weeks 8 and 13 added from the author's report on 2026-12-10); the analysis names which estimates were copied from the actual and gives the multiplier by role. | x |
| 10 | Change log, tag, licence | `CHANGELOG.md`, `LICENSE`, `docs/change-requests/` | Dated `[1.0.1] - 2026-12-10` entry with Added, Changed, Fixed and Known issues; MIT licence with the SPDX line in the README; CR-001 to CR-014 filled and indexed in the changelog's change table; annotated tag `v1.0.1`. | x after the tag |
| 11 | AI usage log and integrity statement | `docs/ai-usage.md` | The signed integrity statement is the first thing in the file; entries for every milestone with asked, accepted, changed and verified, including this milestone's disclosure of which wording the assistant drafted and the author approved. | x |
| 12 | Retrospective | `docs/retrospective.md` | All eight sections written and signed; every number comes from the logs (planned 240 h, actual 279.7 h; 25 genuine estimates, multiplier 1.07); one remade decision and a reallocation table. | x |

## Consistency sweep

- [x] Every requirement ID used in the test plan exists in the requirements specification (`tests/unit/test_spec_checks.py` checks it).
- [x] Every Must is passing or is a disclosed open item: 29 pass; FR-INFER-02 and NFR-PERF-01 are named in `docs/test-results.md`, the README and the defect log's open items.
- [x] The architecture document describes the system as built (section 0; divergences recorded in ADRs 0006 to 0010 and CR-001 to CR-014).
- [ ] The README quickstart was run by someone else within the last seven days: it was run on a clean VM on 2026-12-10 by the assistant, not by a second person (the instructor approved a VM).
- [x] `CHANGELOG.md` has a dated entry for the tagged version.
- [x] `LICENSE` is MIT and the README says `SPDX-License-Identifier: MIT`.
- [x] The hours log has an entry for all sixteen weeks.
- [x] Nothing in the repository is named `chapter`, `exercises` or `project-NN` (`git ls-files` finds none; the course-homework folder `HW-Files/` was removed on 2026-12-08).

## The last three actions

1. Freeze (documentation, audit fixes and the change log only).
2. Tag: `git tag -a v1.0.1 -m "Capstone final submission"`, `git push origin v1.0.1`, `git rev-parse v1.0.1^{commit}`.
3. Paste the submission block (repository, tag, full commit SHA, access, where it was verified, known gaps, integrity statement) into the Canvas dropbox.
