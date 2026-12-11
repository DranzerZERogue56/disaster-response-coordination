# CR-012: Retroactive record of the three Milestone 7 deferrals

> This records a decision made on 2026-10-10, before baseline v1.0 (2026-10-18), and filed as a change request afterwards (2026-11-15). Wording drafted by the assistant from the repository record and approved by the author on 2026-12-10; the author's own notes below are kept word for word.

| Field | Value |
|---|---|
| Raised by | Ben (Dranzer Rogue) |
| Date raised | 2026-10-10 (the decision); filed retroactively on 2026-11-15 |
| Baseline affected | spec-baseline-v1.0 (the requirements below already carried their Won't status when the baseline was declared) |
| Trigger | The Milestone 7 scope decision of 2026-10-10 (`docs/plan.md` section 7): the plan was 14.1 h over plannable capacity after re-estimation and a capacity increase, and six tasks were deferred. Three of them move a requirement from Should to Won't (this release). Release-candidate exit criterion 9 (`docs/rc-exit-criteria.md`) asks that every cut requirement carry a CR reference. |

## What changes (facts)

| Requirement | Before | After | Task and hours recovered (`docs/plan.md` section 7) | Backlog |
|---|---|---|---|---|
| FR-INTAKE-03 Duplicate report detection | Should | Won't (this release) | T-3.3, 4.17 h | B-01 |
| FR-INFER-03 Hardware capability check | Should | Won't (this release) | T-2.1b, 1.17 h | B-02 |
| FR-MAP-01 Zone boundary display | Should | Won't (this release) | T-10.2 and T-12.4 together, 4.17 h | B-03 |

- The "Scope decision" line under each requirement in `docs/requirements.md` states the reason and now also carries a Status line pointing here and to the backlog item. No other requirement text was changed; the acceptance criteria are untouched.
- `docs/requirements.md` change log, version 1.3 (2026-10-10): "FR-INTAKE-03, FR-INFER-03, and FR-MAP-01 moved from Should to Won't (this release), each with a scope-decision note".
- Two other tasks deferred on the same day (T-11.2, T-11.3) cut test coverage, not requirements, and are not part of this CR.
- FR-INTAKE-03-AC1/AC2 have no test (`docs/traceability.csv`). FR-INFER-03 and FR-MAP-01 still have `TODO` placeholders for their acceptance criteria.

## Why (facts from the record)
The three Won't moves closed part of a 14.1 h gap (`docs/plan.md` section 7). The recorded reasons are: a failed model load still surfaces an error through FR-DEGRADE-02's fallback chain (FR-INFER-03); the `incident_reports` table already supports duplicates through `duplicate_of_id` (FR-INTAKE-03); FR-MAP-01's own rationale named it as the first thing to slip (FR-MAP-01).

## Impact assessment

| Dimension | Assessment |
|---|---|
| Requirements affected | FR-INTAKE-03, FR-INFER-03, FR-MAP-01 (Should to Won't for this release) |
| Specification sections affected | The three requirement entries and the version 1.3 change-log row in `docs/requirements.md` |
| Hours: added / removed | 0 added; 9.51 h of planned work removed (4.17 + 1.17 + 4.17, `docs/plan.md` section 7) |
| Schedule effect | Closed part of the 14.1 h gap over plannable capacity (`docs/plan.md` section 7) |
| Risk effect | Three Should requirements were not built; FR-INTAKE-03-AC1 and AC2 have no test; a failed model load still surfaces through the FR-DEGRADE-02 fallback chain |
| Definition of done effect | None: none of the three is a Must |

## Decision

| Field | Value |
|---|---|
| Decision | ACCEPT: FR-INTAKE-03, FR-INFER-03 and FR-MAP-01 move from Should to Won't (this release), backlog B-01, B-02, B-03 |
| Decided by | Ben (Dranzer Rogue) |
| Date | 2026-10-10 |
| Rationale | To close the 14.1 h capacity gap in the Milestone 7 plan; the recorded reasons are in the section below |

## Applied

- [x] Status line added to each of the three requirements in `docs/requirements.md`
- [x] Backlog items B-01, B-02, B-03 written in `docs/backlog.md` (proposed by the assistant; dispositions are Ben's)
- [x] Impact analysis and disposition: wording approved by the author on 2026-12-10
- [x] Traceability matrix (`docs/traceability.csv`) shows the three requirements as deferred
- [x] Row added to `CHANGELOG.md` (as "pending Ben")
- [x] New baseline tag: not applicable; none of the three is a Must requirement
