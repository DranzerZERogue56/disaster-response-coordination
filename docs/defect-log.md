# Defect Log — Milestone 11

Every defect has all seven fields: (1) ID and title, (2) environment, (3) steps to reproduce, (4) expected versus actual, (5) evidence, (6) severity and priority, assigned separately each with a reason, (7) traceability and status. `tools/verify_regression.py` checks, for every defect marked Fixed, that its named regression test **fails on the commit before the fix and passes now**; the result is in `docs/regression-proof.md`.

**Status.** The defects, evidence and fixes are real. The severity and priority values were proposed by the assistant and **confirmed by Ben on 2026-11-05**; severity is a fact about the product, priority is Ben's decision about his remaining hours (the template says to write down which hat you wore, so both are stated with a reason).

**Severity:** S1 data loss, security exposure, or the system will not run · S2 a Must requirement is not met and there is no acceptable workaround · S3 a requirement is partly met, or there is a real workaround · S4 cosmetic, wording, or a Could-priority gap.
**Priority:** P1 fix now · P2 fix this iteration · P3 fix if hours remain, otherwise ship as a known defect · P4 will not fix, with the reason.

Environment for all unless stated: Windows 11, Python 3.11.8, SQLite 3.43.1, fake rules model, a fresh seeded database (`seed/iteration-1.sql`), the build at the commit named under "Found at".

## Summary table

| ID | Title | Req | Sev | Pri | Found by | Status | Fix commit | Regression test |
|---|---|---|---|---|---|---|---|---|
| DEF-001 | A report can be classified twice, making a second proposal | FR-AGENT-02 | S3 | P2 | self-review (M10) | Fixed | `c2638bb` | `test_classifying_twice_does_not_make_a_second_proposal` |
| DEF-002 | Expired reservations are only freed when someone next asks, not on a clock | FR-RES-03-AC4 | S2 | P1 | self-review (M10) | Fixed | `068c3ef` | `test_sweeper_frees_an_expired_reservation_with_nobody_asking` |
| DEF-003 | A held proposal whose unit's time ran out stays on the pending list | FR-RES-03-AC4 | S3 | P2 | self-review (M10) | Fixed | `b8c124e` | `test_a_held_proposal_whose_clock_runs_out_times_out_and_leaves_the_pending_list` |
| DEF-004 | Approving saves the unit and the decision separately; a stop between leaves them disagreeing | FR-AGENT-03 | S2 | P1 | self-review (M10) | Fixed | `068c3ef` | `test_auto_approve_failing_midway_does_not_leave_an_assigned_unit` |
| DEF-005 | When auto-approval loses the unit, the response says no reservation was made | FR-RES-01-AC2 | S4 | P3 | self-review (M10) | Fixed | `068c3ef` | `test_unit_lost_twice_gets_its_own_error_code_and_dispatches_nothing` |
| DEF-006 | Offline queue orders reports by time written as text, wrong across time zones | FR-INTAKE-01-AC2 | S2 | P1 | self-review (M10) | Fixed | `b8c124e` | `test_offline_queue_orders_by_real_time_across_time_zones` |
| DEF-007 | The override log (and its follow-up) can be edited after the fact | FR-AUDIT-02 | S2 | P2 | self-review (M10) | Fixed | `4eaa83e` | `test_the_override_log_and_its_follow_ups_cannot_be_edited` |
| DEF-008 | Two Must requirements contain a literal "[X] seconds", so cannot be tested | FR-ALERT-01, FR-INFER-02 | S3 | P2 | test planning (M11) | Fixed | `d51b9e0` | `test_no_must_requirement_sentence_contains_a_placeholder` |
| DEF-009 | A JSON list or string body crashes the intake route with HTTP 500 | FR-INTAKE-02 | S2 | P1 | hostile test data (M11) | Fixed | `4f4a5cc` | `test_a_body_that_is_not_a_json_object_is_refused_not_crashed` |
| DEF-010 | A list or object where text belongs crashes the intake route with HTTP 500 | FR-INTAKE-02 | S2 | P1 | hostile test data (M11) | Fixed | `4f4a5cc` | `test_a_list_or_object_where_text_belongs_is_invalid_not_a_crash` |
| DEF-011 | Whitespace-only text is accepted as a valid location or description | FR-INTAKE-02 | S3 | P2 | hostile test data (M11) | Fixed | `4f4a5cc` | `test_whitespace_only_text_is_invalid` |
| DEF-012 | A number or boolean is accepted as text | FR-INTAKE-02 | S3 | P2 | hostile test data (M11) | Fixed | `4f4a5cc` | `test_a_number_or_boolean_is_not_accepted_as_text` |
| DEF-013 | A dispatcher's approval gives no second path when the held unit was lost | FR-RES-01-AC2 | S2 | P2 | acceptance test (M11) | Fixed | `9607340` | `test_a_lost_unit_is_replaced_by_an_alternative_when_the_dispatcher_approves` |
| DEF-014 | The proposal log does not record the input data the agent used | FR-AUDIT-01-AC1 | S3 | P2 | acceptance test (M11) | Fixed | `9607340` | `test_the_proposal_records_the_input_data_and_the_confidence_when_it_is_generated` |
| DEF-015 | The model-answer validator accepts non-text reasoning and boolean confidence | FR-AGENT-01-AC2 | S3 | P2 | property test (M11) | Fixed | `4a0afc2` | `test_reasoning_must_be_non_empty_text` |
| DEF-016 | Unit status changes and reservations are not sent to "every agent" (no agents exist) | FR-RES-03-AC1..AC3 | S3 | P3 | traceability gap (M11) | Fixed | `b0fd744` | `test_every_agent_sees_a_status_change` |
| DEF-017 | "Notify" only records a row; there is no way to notify a responder from the software | FR-ALERT-01 | S3 | P3 | peer reviewer (M10, Q10) | Open | none | none (needs a channel decision) |
| DEF-018 | Anyone who can reach the server can approve or override; there is no login | FR-AUTH-01-AC2 | S2 | P2 | acceptance test (M11) | Fixed | `6eb890b` | `test_FR_AUTH_01_AC2_an_unauthenticated_caller_cannot_approve` |
| DEF-019 | No length limit: a 100,000-character location is accepted and stored | FR-INTAKE-02 | S4 | P4 | hostile test data (M11) | Will not fix | none | `test_hostile_text_that_is_accepted_is_stored_exactly_as_sent[100k-character-location]` (passes: stored safely) |
| DEF-020 | A report timestamped in the year 2099 is accepted | FR-INTAKE-02 | S4 | P3 | hostile test data (M11) | Open | none | `test_hostile_text_that_is_accepted_is_stored_exactly_as_sent[far-future-time]` (passes: stored safely) |
| DEF-021 | Updates cached for a node are stranded if a human confirms its recovery before its next heartbeat | FR-RES-03-AC2 | S3 | P2 | independent review (M11) | Fixed | `6c470be` | `test_confirming_recovery_leaves_nothing_cached_behind` |
| DEF-022 | A node that has answered again but is not yet confirmed is treated as down: false "could not be delivered" warnings | FR-RES-03-AC2 | S4 | P3 | independent review (M11) | Fixed | `6c470be` | `test_a_node_that_has_resumed_receives_updates_at_once_and_no_false_warning_is_raised` |
| DEF-023 | A JSON list or number body crashes four more routes with HTTP 500 (decision, override, follow-up, connectivity) | NFR-REL-01 | S3 | P2 | independent review (M11) | Fixed | `6c470be` | `test_json_routes_survive_a_body_that_is_not_an_object` |
| DEF-024 | A tiebreak loser's replacement proposal that loses its unit in a race is left with no unit and no escalation | FR-COORD-01-AC2 | S3 | P2 | independent review (M11) | Fixed | `6c470be` | `test_a_requeued_proposal_whose_unit_is_taken_in_the_gap_escalates_instead_of_vanishing` |
| DEF-025 | An unknown console action answers a redirect with status 404, so the explanation is never shown | NFR-REL-01 | S4 | P3 | independent review (M11) | Fixed | `6c470be` | `test_an_unknown_action_is_a_plain_404_not_a_redirect` |
| DEF-026 | Agents' proposals do not consult the broadcast view: a reserved unit can still be proposed when none is free | FR-RES-03-AC3 | S3 | P3 | independent review (M11) | Fixed | `eb522c9` | `test_a_proposal_does_not_start_from_a_unit_the_proposing_agents_view_shows_as_taken` |
| DEF-027 | The tiebreak is applied only to same-unit conflicts; FR-COORD-03-AC1 ("other kinds of conflict") is shown by a test of the function alone | FR-COORD-03-AC1 | S3 | P3 | independent review (M11) | Fixed | `eb522c9` | `test_two_live_proposals_on_one_incident_are_settled_by_the_same_tiebreak_and_logged` |
| DEF-028 | The console's success or error banner is read from the address, so a link can display a false "approved" message | NFR-ACC-01 (console) | S4 | P4 | independent review (M11) | Fixed | `eb522c9` | `test_a_banner_forged_in_the_address_is_not_shown` |
| DEF-029 | A real model can score a barely informative report at exactly the auto-dispatch confidence (75) and send a unit with no human review | FR-AGENT-03 | S2 | P1 | real-model run (M12) | Fixed | `b7030ae` | `test_decide_auto_holds_a_real_model_proposal_at_75_but_approves_a_rules_proposal_at_75` |
| DEF-030 | The 24-hour purge never runs by itself: nothing in the app or its start script calls it | NFR-PRIV-01 | S2 | P1 | security fact sheet (M12) | Fixed | `3c4513b` | `test_the_scheduled_run_deletes_what_is_older_than_24_hours_and_keeps_the_rest` |
| DEF-031 | No browser security headers are sent (CSP, X-Frame-Options, X-Content-Type-Options, Referrer-Policy) | NFR-SEC-01 (transport/browser hardening) | S3 | P2 | security fact sheet (M12) | Fixed | `3c4513b` | `test_every_response_carries_the_browser_security_headers` |
| DEF-032 | With the sign-in on, field reports, the scenario tool and node heartbeats over HTTP are refused: they have no account | FR-INTAKE-01, FR-SIM-01, FR-DEGRADE-01 | S3 | P3 | login build (M12) | Open | none | none (needs a service key; backlog B-07) |
| DEF-033 | A deeply nested JSON body (tens of thousands of levels) crashes the route with HTTP 500 (RecursionError) | NFR-REL-01 | S3 | P2 | Python-vulnerability probe (M13) | Fixed | `bc0a867` | `test_a_deeply_nested_body_is_refused_cleanly_not_a_500` |
| DEF-034 | A text field containing a lone surrogate character (JSON escape \ud800) crashes the route with HTTP 500 (UnicodeEncodeError) | NFR-REL-01 | S3 | P2 | Python-vulnerability probe (M13) | Fixed | `bc0a867` | `test_a_lone_surrogate_in_a_text_field_is_refused_cleanly_not_a_500` |
| DEF-035 | The model client's regex that strips thinking blocks takes quadratic time on many unclosed tags: 109 KB freezes it for 15.7 s | NFR-REL-01 | S3 | P2 | Python-vulnerability probe (M13) | Fixed | `fcf88fa` | `test_a_reply_of_many_unclosed_thinking_tags_is_handled_in_linear_time` |
| DEF-036 | Any Host name is served: DNS rebinding and Host-header abuse reach the console when the sign-in is off | NFR-SEC (area 5) | S3 | P2 | Flask web-layer audit (M13) | Fixed | `4de41e2` | `test_a_request_for_a_foreign_host_name_is_refused` |
| DEF-037 | Signed-in pages and data carry no Cache-Control | NFR-SEC (area 5) | S4 | P3 | Flask web-layer audit (M13) | Fixed | `4de41e2` | `test_pages_and_data_are_never_stored_by_the_browser_or_a_proxy` |
| DEF-038 | No request size limit: a 20 MB body is read and stored | NFR-REL-01 | S4 | P3 | Flask web-layer audit (M13) | Fixed | `4de41e2` | `test_a_request_body_over_one_megabyte_is_refused_with_413_and_stores_nothing` |
| DEF-039 | The console renders every waiting proposal (3.9 MB for 3,000) | NFR-REL-01 | S4 | P3 | Flask web-layer audit (M13) | Fixed | `4de41e2` | `test_the_console_shows_at_most_200_waiting_proposals_oldest_first_and_says_how_many_are_hidden` |
| DEF-040 | Passwords hashed with scrypt at N=2^14 in a bare hex format: below the current OWASP cost, settings not stored with the hash, no upgrade path, no length cap | NFR-SEC (area 3) | S4 | P3 | password-hashing audit (M13) | Fixed | `eea20c5` | `test_signing_in_with_an_old_scrypt_hash_upgrades_it_to_argon2id` |
| DEF-041 | The CI workflow sets no token permissions, leaves the checkout token in the git config and has no job time limit | NFR-SEC (supply chain) | S4 | P3 | pipeline audit (M13) | Fixed | `414fe16` | `test_the_token_is_limited_to_reading_the_repository` |
| DEF-042 | In production the session cookie is Secure only when the app itself sees HTTPS; behind a hosting proxy that ends TLS it is sent without the Secure flag | NFR-SEC (area 3) | S4 | P3 | Milestone 14 deployment planning | Fixed | `0c50166` | `test_production_sets_the_secure_flag_on_the_session_cookie_over_plain_http` |
| DEF-043 | `script/bootstrap` was committed without the executable bit, so the fresh-install CI job failed with 'Permission denied' on Linux | NFR-MNT-01 | S3 | P2 | fresh-install CI job (M14) | Fixed | `2fe0e3f` | `test_every_script_is_executable_in_git` |
| DEF-044 | In production the sign-in is off unless the host also sets AUTH_ENFORCED=1: the first hosted deployment served the dispatcher console to a signed-out caller | FR-AUTH-01 | S2 | P1 | post-deploy smoke test against the live site (M14) | Fixed | `1df9e2a` | `test_production_without_auth_enforced_set_still_refuses_a_signed_out_caller` |
| DEF-045 | A unit test fails on a stock Ubuntu machine because it expects a program named `python` on the PATH, which Ubuntu does not provide | NFR-MNT-01 | S4 | P3 | clean virtual machine run (M15) | Fixed | `[COMMIT HASH]` | `test_the_python_running_this_test_can_be_found_by_name` |

---

## Defect reports

### DEF-001 — A report can be classified twice, making a second proposal
- **Environment:** commit `bd53194`; seeded database.
- **Steps:** 1. Submit a report (it is classified). 2. Call Classify & Propose again with the same report id.
- **Expected vs actual:** Expected: refused, one proposal per report. Actual: a second `agent_proposals` row, a second recommendation.
- **Evidence:** found by reading the code in the Milestone 10 self-review (finding 1.1); `tests/unit/test_classify_propose.py::test_classifying_twice_does_not_make_a_second_proposal`.
- **Severity S3:** FR-AGENT-02 is partly met and no dispatch happens twice; **Priority P2:** cheap to fix and on the demo path.
- **Traceability and status:** FR-AGENT-02-AC1; Fixed in `c2638bb` (`ALREADY_CLASSIFIED`). Owner: Ben.

### DEF-002 — Expired reservations are only freed when someone next asks
- **Environment:** commit `fdee37b`.
- **Steps:** 1. Submit a vague report (confidence 40): its unit is reserved and the proposal is held. 2. Wait more than 4 minutes and send no other request.
- **Expected vs actual:** Expected: the unit returns to available within 4 minutes (FR-RES-03-AC4, NFR-REL-02). Actual: it stays reserved until the next reservation request.
- **Evidence:** self-review finding 2.2; `tests/integration/test_clock_and_atomicity_http.py::test_sweeper_frees_an_expired_reservation_with_nobody_asking`.
- **Severity S2:** a Must requirement's timing is not met with no workaround short of sending a request; **Priority P1:** Ben asked for a visible, running clock.
- **Traceability and status:** FR-RES-03-AC4, NFR-REL-02-AC1; Fixed in `068c3ef` (5-second sweeper, `/units` clock). Owner: Ben.

### DEF-003 — A held proposal whose unit's time ran out stays on the pending list
- **Environment:** commit `a98ea9a`.
- **Steps:** 1. Hold a proposal (confidence 40). 2. Let its 4 minutes pass. 3. List pending proposals, then approve.
- **Expected vs actual:** Expected: the proposal times out and leaves the list. Actual: it stayed listed with no unit; approving failed with `UNIT_NO_LONGER_AVAILABLE`.
- **Evidence:** self-review finding 2.3; `tests/unit/test_human_decision.py::test_a_held_proposal_whose_clock_runs_out_times_out_and_leaves_the_pending_list`.
- **Severity S3:** a dispatcher could be asked to approve something already dead; no wrong dispatch occurs; **Priority P2.**
- **Traceability and status:** FR-RES-03-AC4; Fixed in `b8c124e` (`rejected` / `timeout`). Owner: Ben.

### DEF-004 — Approving saves the unit and the decision separately
- **Environment:** commit `353b437`.
- **Steps:** 1. Auto-approve a proposal. 2. Make the second save (the proposal update) fail.
- **Expected vs actual:** Expected: both saved or neither. Actual: the unit stayed `assigned` while the proposal stayed undecided.
- **Evidence:** self-review finding 3.2; `tests/unit/test_clock_and_atomicity.py::test_auto_approve_failing_midway_does_not_leave_an_assigned_unit`.
- **Severity S2:** a dispatch without an approved proposal violates NFR-SEC-02; **Priority P1.**
- **Traceability and status:** FR-AGENT-03, NFR-SEC-02; Fixed in `068c3ef` (one transaction), then enforced by the database in `fb08be3` (CR-001). Owner: Ben.

### DEF-005 — When auto-approval loses the unit, the response says no reservation was made
- **Environment:** commit `a98ea9a`.
- **Steps:** 1. Reserve succeeds. 2. The unit is lost before the automatic approval finishes.
- **Expected vs actual:** Expected: an error that says the unit was lost, with the reservation shown. Actual: `reservation: null` and a generic error.
- **Evidence:** self-review finding 3.3; `tests/integration/test_clock_and_atomicity_http.py::test_unit_lost_twice_gets_its_own_error_code_and_dispatches_nothing`.
- **Severity S4:** a misleading message only; nothing wrongly dispatched; **Priority P3.**
- **Traceability and status:** FR-RES-01-AC2; Fixed in `068c3ef` (`UNIT_LOST_BEFORE_APPROVAL`, one automatic retry). Owner: Ben.

### DEF-006 — Offline queue orders reports by time written as text
- **Environment:** commit `65d343b`.
- **Steps:** 1. Go offline. 2. Submit a report stamped `2026-11-01T07:30:00-05:00` (12:30 UTC) and one stamped `2026-11-01T12:10:00Z`. 3. Reconnect.
- **Expected vs actual:** Expected: the 12:10 report first (oldest). Actual: the text sorts `07:30...` first, so the later report was processed first.
- **Evidence:** self-review finding 6.4; `tests/integration/test_timestamps_and_concurrency_http.py::test_offline_queue_orders_by_real_time_across_time_zones`, and property test P2.
- **Severity S2:** FR-INTAKE-01-AC2 requires timestamp order; **Priority P1.**
- **Traceability and status:** FR-INTAKE-01-AC2; Fixed in `b8c124e` (times stored as UTC). Owner: Ben.

### DEF-007 — The override log can be edited after the fact
- **Environment:** commit `a16e311`.
- **Steps:** 1. Record an override with a follow-up. 2. Edit the follow-up or the override reason directly.
- **Expected vs actual:** Expected: data can only be added, never changed or removed (Ben's FR-AUDIT-02 criterion). Actual: the follow-up rewrote the same row, so the log was rewritable.
- **Evidence:** self-review finding 7.2; `tests/unit/test_override_assignment.py::test_the_override_log_and_its_follow_ups_cannot_be_edited`.
- **Severity S2:** an editable audit trail defeats FR-AUDIT-02; **Priority P2.**
- **Traceability and status:** FR-AUDIT-02-AC2; Fixed in `4eaa83e` (append-only table, CR-002). Owner: Ben.

### DEF-008 — Two Must requirements contain a literal "[X] seconds"
- **Environment:** `docs/requirements.md` v1.3 at `bbcae34`.
- **Steps:** 1. Read FR-ALERT-01 and FR-INFER-02.
- **Expected vs actual:** Expected: a number that a test can check. Actual: "within [X] seconds", so neither requirement could be tested.
- **Evidence:** found while writing the test plan; `tests/unit/test_spec_checks.py::test_no_must_requirement_sentence_contains_a_placeholder`.
- **Severity S3:** two Must requirements untestable (a specification defect, not a code defect); **Priority P2.**
- **Traceability and status:** FR-ALERT-01, FR-INFER-02; Fixed in `d51b9e0` (CR-003: 10 seconds and 5 seconds, Ben's numbers). Owner: Ben.

### DEF-009 — A JSON list or string body crashes the intake route with HTTP 500
- **Environment:** commit `0e9cfdf`; hostile data family.
- **Steps:** 1. `POST /reports` with a body of `[1, 2, 3]` or `"just a string"`.
- **Expected vs actual:** Expected: HTTP 400 rejecting the report. Actual: HTTP 500 (`AttributeError: 'list' object has no attribute 'get'`).
- **Evidence:** `tests/integration/test_data_families_http.py` entries `json-list-instead-of-object`, `json-string-instead-of-object` (strict xfail at `d51b9e0`).
- **Severity S2:** FR-INTAKE-02 says bad input is rejected, and a crash is not a rejection; the sender gets no usable answer; **Priority P1:** it is the front door.
- **Traceability and status:** FR-INTAKE-02-AC1; Fixed in `4f4a5cc` (`INVALID_BODY`, HTTP 400). Owner: Ben.

### DEF-010 — A list or object where text belongs crashes the intake route
- **Environment:** commit `0e9cfdf`; hostile data family.
- **Steps:** 1. `POST /reports` with `severity_raw` as a list, `location` as an object, or deeply nested lists.
- **Expected vs actual:** Expected: HTTP 400 naming the field. Actual: HTTP 500 (`sqlite3.ProgrammingError: Error binding parameter`).
- **Evidence:** entries `list-as-severity`, `object-as-location`, `deeply-nested-values`.
- **Severity S2:** same reasoning as DEF-009; **Priority P1.**
- **Traceability and status:** FR-INTAKE-02-AC1; Fixed in `4f4a5cc` (`FIELD_INVALID`). Owner: Ben.

### DEF-011 — Whitespace-only text is accepted
- **Environment:** commit `0e9cfdf`; hostile data family.
- **Steps:** 1. `POST /reports` with `location` of three spaces, or `severity_raw` of a tab and a newline.
- **Expected vs actual:** Expected: rejected as improperly filled. Actual: HTTP 201, a report with an empty-looking location.
- **Evidence:** entries `whitespace-only-location`, `whitespace-only-severity`.
- **Severity S3:** the requirement is partly met (a truly empty field is rejected) and a dispatcher can phone for the location; **Priority P2.**
- **Traceability and status:** FR-INTAKE-02-AC1; Fixed in `4f4a5cc`. Owner: Ben.

### DEF-012 — A number or boolean is accepted as text
- **Environment:** commit `0e9cfdf`; hostile data family.
- **Steps:** 1. `POST /reports` with `location: 123` or `reporting_unit: true`.
- **Expected vs actual:** Expected: rejected. Actual: HTTP 201, the value stored as if it were text.
- **Evidence:** entries `number-as-location`, `boolean-as-reporting-unit`.
- **Severity S3:** wrong data stored, nothing dispatched on it directly; **Priority P2.**
- **Traceability and status:** FR-INTAKE-02-AC1; Fixed in `4f4a5cc`. Owner: Ben.

### DEF-013 — A dispatcher's approval gives no second path when the held unit was lost
- **Environment:** commit `0e9cfdf`; acceptance test.
- **Steps:** 1. Submit a vague report (held, unit reserved). 2. The unit becomes unavailable. 3. The dispatcher approves.
- **Expected vs actual:** Expected (FR-RES-01-AC2): a second path to a responder instead of leaving the incident without one. Actual: HTTP 409; nothing assigned; the incident has no responder.
- **Evidence:** `tests/acceptance/test_acceptance_criteria.py::test_FR_RES_01_AC2_...` (strict xfail at `0e9cfdf`).
- **Severity S2:** a Must criterion not met on the human path, with no workaround except a second manual approval; **Priority P2.**
- **Traceability and status:** FR-RES-01-AC2; Fixed in `9607340` (the alternatives are tried, then approved). Owner: Ben.

### DEF-014 — The proposal log does not record the input data the agent used
- **Environment:** commit `0e9cfdf`; acceptance test.
- **Steps:** 1. Submit a report. 2. Read the proposal's log entry.
- **Expected vs actual:** Expected (Ben's FR-AUDIT-01 criterion): the entry includes the input data and the confidence. Actual: confidence and reasoning, but only a pointer (`report_id`) to the input, a row that can change or be purged after 24 hours.
- **Evidence:** `tests/acceptance/test_acceptance_criteria.py::test_FR_AUDIT_01_AC1_...` (strict xfail at `0e9cfdf`).
- **Severity S3:** the audit is partly met; **Priority P2.**
- **Traceability and status:** FR-AUDIT-01-AC1; Fixed in `9607340` (migration 0004, CR-004: a snapshot that cannot be changed). Owner: Ben.

### DEF-015 — The model-answer validator accepts non-text reasoning and boolean confidence
- **Environment:** commit `b20aa94`; property test P4.
- **Steps:** 1. Give the validator an answer with `reasoning: None` (or a number or list), or `confidence: true`.
- **Expected vs actual:** Expected: refused (`MODEL_OUTPUT_INVALID`). Actual: accepted; `None` became the text "None".
- **Evidence:** Hypothesis's failing example `{'severity': 'Minor', 'unit_type': 'Medical', 'confidence': 0, 'reasoning': None}`; `tests/unit/test_properties.py::test_P4_...` (strict xfail at `b20aa94`).
- **Severity S3:** a malformed model answer could be stored as a proposal; the real model is not wired in yet; **Priority P2.**
- **Traceability and status:** FR-AGENT-01-AC2; Fixed in `4a0afc2`. Owner: Ben.

### DEF-016 — Status changes and reservations are not sent to "every agent"
- **Environment:** commit `4a0afc2`.
- **Steps:** 1. Read FR-RES-03-AC1 to AC3 ("every agent sees the updated status", "sent to the other agents"). 2. Look for agents.
- **Expected vs actual:** Expected: other agents receive status and reservation updates. Actual: there were no separate agents; one process and one database were the single source of truth.
- **Evidence:** the three criteria showed as gaps in `docs/traceability.csv`; no test was possible without agent nodes (`agent_nodes` and heartbeats arrived in Tasks 8 and 14).
- **Severity S3:** the safety effect (no double-booking) was met by the database and the property test P3; the broadcast was not; **Priority P3:** scheduled with the negotiation work.
- **Traceability and status:** FR-RES-03-AC1, AC2, AC3; Fixed in `b0fd744` (migration 0008: a trigger publishes every status change to every other agent node, caches it for a silent node and warns the others; CR-010). The limit found by review (proposals ignoring the view) was closed in DEF-026. Owner: Ben.

### DEF-017 — "Notify" only records a row; the software cannot notify a responder
- **Environment:** commit `4a0afc2`.
- **Steps:** 1. Auto-approve a proposal. 2. Look for a message sent to the unit.
- **Expected vs actual:** Expected (FR-ALERT-01): the responder is notified. Actual: a `notifications` row is written; nothing leaves the machine.
- **Evidence:** self-review finding 5.1; the peer reviewer's answer to Q10: "there should be a way to do it in the software".
- **Severity S3:** a real workaround (the dispatcher notifies outside the software); **Priority P3:** the delivery channel is an open design question (OQ-2).
- **Traceability and status:** FR-ALERT-01-AC1 is met only as "recorded within 10 seconds"; Open. Owner: Ben.

### DEF-018 — There is no login: anyone who reaches the server can approve or override
- **Environment:** commit `4a0afc2`; acceptance test.
- **Steps:** 1. Start the app. 2. Send `POST /proposals/1/decision` with no credentials.
- **Expected vs actual:** Expected (FR-AUTH-01-AC2): an action outside the caller's role is refused. Actual: it is accepted, always as the stand-in dispatcher.
- **Evidence:** `tests/acceptance/test_acceptance_criteria.py::test_FR_AUTH_01_AC2_an_unauthenticated_caller_cannot_approve` (strict xfail).
- **Severity S2:** a decision that dispatches a unit with no authentication; **Priority P2:** FR-AUTH-01 is Should this release, the app listens only on 127.0.0.1, and the demo says so aloud; real login is planned before Milestone 12.
- **Traceability and status:** FR-AUTH-01-AC2; Fixed in `6eb890b`: a two-factor sign-in (password plus a six-digit code from the person's own phone, `src/auth/`, migration 0009) gates every route except `/healthz` and `/login` when `AUTH_ENFORCED=1`, which `script/start` sets by default; every POST needs a per-session forgery token; sessions end on logout and on restart. Not in this version: a trusted-computer rule, a station IP allow-list, a QR code (the key is typed into the app), role levels beyond the three existing roles. Owner: Ben.

### DEF-019 — No length limit on text fields
- **Environment:** commit `4a0afc2`; hostile data family.
- **Steps:** 1. `POST /reports` with a 100,000-character `location`.
- **Expected vs actual:** Expected: no requirement says. Actual: accepted and stored exactly as sent, with no crash.
- **Evidence:** hostile entries `10k-character-severity`, `100k-character-location` pass.
- **Severity S4:** nothing is lost or exposed; the database copes; **Priority P4:** will not fix this release, because no requirement sets a limit and adding one would be an invented requirement; revisit if a real feed shows long text.
- **Traceability and status:** FR-INTAKE-02 (silent on length); Will not fix. Owner: Ben.

### DEF-020 — A report timestamped in the year 2099 is accepted
- **Environment:** commit `4a0afc2`; hostile data family.
- **Steps:** 1. `POST /reports` with `timestamp_reported` of `2099-01-01T00:00:00+00:00`.
- **Expected vs actual:** Expected: the specification does not say whether the future is a "bad value". Actual: accepted and stored as UTC.
- **Evidence:** hostile entry `far-future-time` passes (marked "safe", not "reject", on purpose).
- **Severity S4:** a far-future time sorts last in the queue and misleads nobody into a wrong dispatch (workaround: the dispatcher reads the report time on the page and the queue is oldest-first); **Priority P3:** needs Ben's decision on whether FR-INTAKE-02 should reject times more than some margin ahead.
- **Traceability and status:** FR-INTAKE-02; Open. Owner: Ben.

### DEF-021 — Updates cached for a node are stranded if a human confirms recovery first
- **Environment:** commit `b0fd744`; found by the independent whole-branch review.
- **Steps:** 1. Node 3 goes silent and resumes. 2. A unit is reserved while the node is still `not_responding`: the update is cached. 3. A dispatcher confirms the recovery. 4. The node sends more heartbeats.
- **Expected vs actual:** Expected (FR-RES-03-AC2): the cached update reaches the node. Actual: delivery ran only in the heartbeat of a `not_responding` node, so the row stayed cached for good and the node's view said `available` for a reserved unit.
- **Evidence:** review snippet reproduced it; `tests/unit/test_broadcast.py::test_confirming_recovery_leaves_nothing_cached_behind`.
- **Severity S3:** a recovered node would act on a stale picture, but the registry still refuses a double booking; **Priority P2.**
- **Traceability and status:** FR-RES-03-AC2; Fixed in `6c470be` (`confirm_recovery` delivers what is cached). Owner: Ben.

### DEF-022 — A node that answered again is treated as down by the broadcast
- **Environment:** commit `b0fd744`; found by the independent whole-branch review.
- **Steps:** 1. Node 3 goes silent, then answers a heartbeat (late recovery marked, not yet confirmed). 2. A unit is reserved.
- **Expected vs actual:** Expected: node 3 receives the update at once and nobody is warned. Actual: the trigger keyed on status alone, so the update was cached, and a "could not be delivered to node 3" warning went to its peers, attached to an alert already marked as a late recovery.
- **Evidence:** `tests/unit/test_broadcast.py::test_a_node_that_has_resumed_receives_updates_at_once_and_no_false_warning_is_raised`.
- **Severity S4:** a misleading warning, no data lost; **Priority P3.**
- **Traceability and status:** FR-RES-03-AC2; Fixed in `6c470be` (migration 0008 now caches only for a node that is silent: not_responding and its latest alert not resumed). Owner: Ben.

### DEF-023 — A JSON list or number body crashes four more routes
- **Environment:** commit `b0fd744`; found by the independent whole-branch review.
- **Steps:** 1. `POST /proposals/1/decision` (or `/assignments/1/override`, `/overrides/1/follow-up`, `/connectivity`) with the JSON body `[1, 2]`.
- **Expected vs actual:** Expected: handled as an empty body and refused with a clear error. Actual: `AttributeError`, HTTP 500. The same class of defect as DEF-009, copied into four routes.
- **Evidence:** review ran all four; `tests/integration/test_dispatcher_ui_http.py::test_json_routes_survive_a_body_that_is_not_an_object` (16 cases).
- **Severity S3:** a crash, not a wrong dispatch; **Priority P2.**
- **Traceability and status:** NFR-REL-01 (no unhandled exception reaches the user); Fixed in `6c470be` (one `json_object()` helper). Owner: Ben.

### DEF-024 — A tiebreak loser's replacement can be left with no unit and no escalation
- **Environment:** commit `b0fd744`; found by the independent whole-branch review (by reading).
- **Steps:** 1. A proposal loses a tiebreak; its incident gets a replacement proposal for the next unit. 2. That unit is taken between choosing it and reserving it.
- **Expected vs actual:** Expected (FR-COORD-01-AC2): the incident is placed or put in front of a human. Actual: the reserve failed after the replacement was committed, the error propagated and nothing escalated.
- **Evidence:** `tests/unit/test_negotiation.py::test_a_requeued_proposal_whose_unit_is_taken_in_the_gap_escalates_instead_of_vanishing`.
- **Severity S3:** an incident could be silently without a unit, in a narrow race; **Priority P2.**
- **Traceability and status:** FR-COORD-01-AC2; Fixed in `6c470be`. The wider point (`contest` still commits in several steps) is not changed. Owner: Ben.

### DEF-025 — An unknown console action answers a redirect with status 404
- **Environment:** commit `b0fd744`; found by the independent whole-branch review.
- **Steps:** 1. `POST /dispatcher/proposals/1/explode`.
- **Expected vs actual:** Expected: a plain 404. Actual: a 404 carrying a redirect location, which browsers do not follow, so the message is never shown.
- **Evidence:** `tests/integration/test_dispatcher_ui_http.py::test_an_unknown_action_is_a_plain_404_not_a_redirect`.
- **Severity S4:** cosmetic; **Priority P3.**
- **Traceability and status:** NFR-REL-01; Fixed in `6c470be`. Owner: Ben.

### DEF-026 — Proposals do not consult the broadcast view
- **Environment:** commit `b0fd744`; found by the independent whole-branch review.
- **Steps:** 1. Reserve every unit of a type. 2. Classify another report of that type.
- **Expected vs actual:** Expected (FR-RES-03-AC3): "their decisions exclude that unit". Actual: `classify_and_propose` reads `units` directly and, when none is free, proposes a reserved one (FR-AGENT-02-AC2 wants a proposal anyway); the later tiebreak settles it. `choices()` exists and is tested but nothing in the proposal step calls it.
- **Evidence:** `grep` for callers of `choices` and `agent_view`; the broadcast tests exercise the functions only.
- **Severity S3:** no double booking happens (the registry refuses it); the criterion is met by the view, not by the decision path; **Priority P3:** wiring it in changes how FR-AGENT-02-AC2 behaves and needs a design decision.
- **Traceability and status:** FR-RES-03-AC3; Fixed in `eb522c9`: the proposal step ranks the proposing agent's own view (the agent whose role matches the unit type) after the registry's state, so a unit the agent believes is taken is not the first offer; with healthy views nothing changes. Owner: Ben.

### DEF-027 — The tiebreak is only reached through same-unit conflicts
- **Environment:** commit `b0fd744`; found by the independent whole-branch review.
- **Steps:** 1. Look for any production caller of `resolve_conflict` other than `contest`.
- **Expected vs actual:** Expected (FR-COORD-03-AC1): the same tiebreak resolves conflicts "other than claiming the same unit". Actual: the rule is one reusable function and its test shows that, but the only conflict the system detects is two proposals claiming one unit.
- **Evidence:** `tests/unit/test_negotiation.py` (function level); no other caller.
- **Severity S3:** the rule is correct and shared; no other conflict kind is produced yet; **Priority P3:** other conflict kinds need requirements first.
- **Traceability and status:** FR-COORD-03-AC1; Fixed in `eb522c9`: `settle_report_conflict` settles two live proposals on one incident with the same tiebreak and logs it (a loser already approved goes to a person), and runs after every proposal is written. Owner: Ben.

### DEF-028 — The console banner can be spoofed from the address
- **Environment:** commit `b0fd744`; found by the independent whole-branch review.
- **Steps:** 1. Open `/dispatcher?notice=Proposal+7+approved&ok=1`.
- **Expected vs actual:** Expected: a banner only for something that happened. Actual: the page shows the green message. Escaping is correct, so there is no script injection.
- **Evidence:** review ran it.
- **Severity S4:** misleading text, no state change, local-only server; **Priority P4:** a real fix is a signed flash message, which needs sign-in (DEF-018).
- **Traceability and status:** console; Fixed in `eb522c9`: the banner is a signed, two-minute token made by the server; an address carrying anything else shows nothing. Owner: Ben.

### DEF-029 — A real model can auto-dispatch on a barely informative report
- **Environment:** commit `d8d0bcb`; Ollama 0.40.15, `qwen3:1.7b`, this laptop, 2026-11-11.
- **Steps:** 1. Start the app with `OLLAMA_ENABLED=1`. 2. Submit "something happened, not sure how bad, no one is answering". 3. Read the proposal.
- **Expected vs actual:** Expected (FR-AGENT-03, NFR-SEC-02 intent): an almost empty report is held for a person. Actual: the real model answered Serious / Shelter with confidence 75, which is exactly the auto-dispatch threshold, so the safety rule lets it go without a human. The fake rules model scored the same text 40 and held it. The rule is correct as written; the model's confidence is not calibrated.
- **Evidence:** the 2026-11-11 run recorded in `docs/change-requests/CR-011-ollama-client.md`.
- **Severity S2:** a unit could be dispatched on almost no information with no human check; **Priority P1:** it only appears now that a real model is wired in, and it is the product's central safety rule.
- **Traceability and status:** FR-AGENT-03, NFR-SEC-02; Fixed in `b7030ae`. Fix decided by Ben 2026-11-15: answers from a real model need human review below a stricter confidence threshold than the spec's 75 (the spec's 75 stays for the rules tier). The default bar of 85 was proposed by the assistant and confirmed by Ben on 2026-11-15 (env MODEL_AUTO_APPROVE_MIN, never below 75). Owner: Ben.

### DEF-030 — The 24-hour purge never runs by itself
- **Environment:** commit `b7030ae`; found while reading the code for the Milestone 12 security review (`docs/security-review-facts.md`).
- **Steps:** 1. Start the app with `./script/start`. 2. Create reports. 3. Wait more than 24 hours. 4. Look at the database.
- **Expected vs actual:** Expected (NFR-PRIV-01): incident data is deleted 24 hours after receipt. Actual: the purge job exists and is tested, but only runs when someone runs `tools/purge.py` by hand; nothing in `script/start` or the app calls it, so the data stays.
- **Evidence:** `grep` for callers of `purge(` finds only the tool and the tests.
- **Severity S2:** a Must privacy requirement is not met in normal running and there is no automatic workaround; **Priority P1:** it is the privacy promise of the product and the fix is small.
- **Traceability and status:** NFR-PRIV-01-AC1; Fixed in `3c4513b` (`run_once` and an hourly `purge-job` thread, on by default in `script/start`; failures are reported on stderr and the job keeps running). Owner: Ben.

### DEF-031 — No browser security headers are sent
- **Environment:** commit `b7030ae`; found while reading the code for the Milestone 12 security review.
- **Steps:** 1. Request `/dispatcher` or any route. 2. Read the response headers.
- **Expected vs actual:** Expected (hardening): the page is not framable, content types are not sniffed, and only same-origin resources load. Actual: none of Content-Security-Policy, X-Frame-Options, X-Content-Type-Options or Referrer-Policy is sent.
- **Evidence:** the fact sheet's area 5; a test-client request showed no such headers.
- **Severity S3:** clickjacking and sniffing are possible against a console that has no login; the app listens only on 127.0.0.1; **Priority P2:** small and testable.
- **Traceability and status:** security review area 5; Fixed in `3c4513b` (all four headers on every response; the policy allows no inline script or style). Owner: Ben.

### DEF-032 — With the sign-in on, field reports, the scenario tool and heartbeats over HTTP are refused
- **Environment:** commit `7d31997`; found while building the login (Ben chose "dispatcher sign-in only" on 2026-11-15).
- **Steps:** 1. Start the app with `./script/start` (the sign-in is on by default). 2. Run `python tools/play_scenario.py seed/scenarios/demo-scenario.json`, or `POST /reports`, or `POST /nodes/1/heartbeat`, with no session.
- **Expected vs actual:** Expected (FR-INTAKE-01, FR-SIM-01, FR-DEGRADE-01): reports and heartbeats are accepted. Actual: HTTP 401, because only a signed-in dispatcher is allowed through.
- **Evidence:** `tests/integration/test_login_http.py::test_every_route_except_health_and_login_refuses_a_caller_with_no_session_and_changes_nothing`.
- **Severity S3:** field intake over HTTP and the scenario tool do not work while the gate is on, but the workaround is real; **Priority P3:** a shared service key for these callers is planned with the rest of the login work.
- **Traceability and status:** FR-INTAKE-01, FR-SIM-01, FR-DEGRADE-01; Open; workaround: run with `AUTH_ENFORCED=0` (field-intake and scenario demos, tests), or sign in and use the session token. Owner: Ben.

### DEF-033 — A deeply nested JSON body crashes the route with HTTP 500
- **Environment:** commit `449bfaf`; Python 3.11.8; found by a hostile-input probe run for the Python-vulnerability audit (`docs/python-vulnerability-audit.md`).
- **Steps:** 1. `POST /reports` (or `/proposals/1/decision`) with a body of 100,000 `[` followed by 100,000 `]` and `Content-Type: application/json`.
- **Expected vs actual:** Expected (NFR-REL-01, no unhandled exception reaches the user): a clean HTTP 400. Actual: HTTP 500 from an unhandled `RecursionError` raised by the JSON parser; the same class of problem as DEF-009 and DEF-023, which handled lists but not depth.
- **Evidence:** the probe's status table; `tests/integration/test_hostile_python_inputs.py`.
- **Severity S3:** a crash that costs one request, no data loss or exposure; **Priority P2:** one helper fixes every route.
- **Traceability and status:** NFR-REL-01; Fixed in `bc0a867` (a `read_json()` helper catches the RecursionError; a UnicodeEncodeError handler answers HTTP 400 INVALID_TEXT). Owner: Ben.

### DEF-034 — A lone surrogate character in a text field crashes the route with HTTP 500
- **Environment:** commit `449bfaf`; Python 3.11.8; found by the same probe.
- **Steps:** 1. `POST /reports` with the JSON text `{"location":"\ud800", ...}` (a UTF-16 surrogate half with no partner).
- **Expected vs actual:** Expected: a clean HTTP 400. Actual: HTTP 500 (`UnicodeEncodeError: 'utf-8' codec can't encode character '\ud800'`) when the value is stored; any route that stores free text has the same weakness.
- **Evidence:** the probe's status table; `tests/integration/test_hostile_python_inputs.py`.
- **Severity S3:** a crash that costs one request; **Priority P2:** one handler covers every route.
- **Traceability and status:** NFR-REL-01; Fixed in `bc0a867` (a `read_json()` helper catches the RecursionError; a UnicodeEncodeError handler answers HTTP 400 INVALID_TEXT). Owner: Ben.

### DEF-035 — The thinking-block regex takes quadratic time on many unclosed tags
- **Environment:** commit `59dd756`; Python 3.11.8; found by a timing probe for the Python-vulnerability audit (`docs/python-vulnerability-audit.md`).
- **Steps:** 1. Give `OllamaModel._parse` a reply made of `<think>` repeated, never closed (a model reply can be steered by report text). 2. Time it at 2,000, 4,000, 8,000 and 16,000 repeats.
- **Expected vs actual:** Expected: linear time, so a reply of the 1 MB cap cannot hold a worker. Actual: `re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)` rescans to the end from every opening tag: 14 KB took 0.1 s, 27 KB 0.5 s, 55 KB 1.7 s and 109 KB 15.7 s, so the 1 MB cap would take hours.
- **Evidence:** the timings above; `tests/unit/test_ollama_client.py::test_a_reply_of_many_unclosed_thinking_tags_is_handled_in_linear_time`.
- **Severity S3:** a denial of service against one report, and only through a model reply; the model server is on this machine; **Priority P2:** a few lines replace the regex.
- **Traceability and status:** NFR-REL-01, NFR-SEC-01; Fixed in `fcf88fa` (a linear `_strip_thinking`; the same 210 KB reply is now handled in well under a second). Owner: Ben.


### DEF-036 — Any Host name is served (DNS rebinding and Host header abuse)
- **Environment:** commit `7ad03ac`; found by the Flask web-layer audit (`docs/flask-template-audit.md`).
- **Steps:** 1. Send `GET /healthz` or `POST /reports` with `Host: evil.example` (a rebinding page's request reaches 127.0.0.1 with the attacker's name).
- **Expected vs actual:** Expected (hardening): only `localhost` and `127.0.0.1` are served, so a web page on another site cannot drive the console. Actual: HTTP 200 for every Host value, and a POST with a foreign Host and Origin ran the route (sign-in off).
- **Evidence:** the audit probe; `tests/integration/test_flask_web_layer.py::test_a_request_for_a_foreign_host_name_is_refused`.
- **Severity S3:** with the sign-in off (field-intake demos), a rebinding page could post decisions; the app listens on 127.0.0.1 only and the sign-in is on by default; **Priority P2:** one config key.
- **Traceability and status:** NFR-SEC (security review area 5); Fixed (`TRUSTED_HOSTS` = localhost and 127.0.0.1, plus names in `ALLOWED_HOSTS`; IPv6 literals are not served because Werkzeug cannot match them). Owner: Ben.

### DEF-037 — Signed-in pages and data carry no Cache-Control
- **Environment:** commit `7ad03ac`; same audit.
- **Steps:** 1. Sign in. 2. `GET /dispatcher`. 3. Read the headers.
- **Expected vs actual:** Expected: `Cache-Control: no-store`, so a shared machine's browser or a proxy never keeps incident data. Actual: no Cache-Control header.
- **Evidence:** `tests/integration/test_flask_web_layer.py::test_pages_and_data_are_never_stored_by_the_browser_or_a_proxy`.
- **Severity S4:** needs access to the same browser profile; **Priority P3:** one header.
- **Traceability and status:** NFR-SEC (security review area 5); Fixed (every non-static response says `no-store`). Owner: Ben.

### DEF-038 — No request size limit
- **Environment:** commit `7ad03ac`; same audit; the accepted risk S-05 and DEF-019.
- **Steps:** 1. `POST /reports` with a 20 MB JSON body.
- **Expected vs actual:** Expected (hardening): refused before it is read. Actual: HTTP 201, the whole body read and stored (about 1 s).
- **Evidence:** the audit probe; `tests/integration/test_flask_web_layer.py::test_a_request_body_over_one_megabyte_is_refused_with_413_and_stores_nothing`.
- **Severity S4:** one request costs memory and a second, nothing leaks; **Priority P3:** two config keys. Ben chose to fix it on 2026-11-18, which retires the "accepted" part of S-05; DEF-019 (no per-field length rule) stays Will not fix, because no requirement sets a field length.
- **Traceability and status:** NFR-REL-01; Fixed (`MAX_CONTENT_LENGTH` 1 MiB, `MAX_FORM_PARTS` 100). Owner: Ben.

### DEF-039 — The console renders every waiting proposal
- **Environment:** commit `7ad03ac`; same audit.
- **Steps:** 1. Create 3,000 waiting proposals. 2. `GET /dispatcher`.
- **Expected vs actual:** Expected: a page a person can use. Actual: a 3.9 MB page (0.08 s on this machine, but a dispatcher cannot act on 3,000 rows).
- **Evidence:** the audit probe; `tests/integration/test_flask_web_layer.py::test_the_console_shows_at_most_200_waiting_proposals_oldest_first_and_says_how_many_are_hidden`.
- **Severity S4:** no loss; hidden proposals still time out and free their unit as before; **Priority P3:** a slice and a notice.
- **Traceability and status:** NFR-REL-01; Fixed (the 200 oldest are shown with a "N more are not shown" notice). Owner: Ben.

### DEF-040 — Password hashing is below current guidance and cannot be upgraded
- **Environment:** commit `3e962c6`; found by the password-hashing review on 2026-11-18 (`docs/password-hashing-audit.md`).
- **Steps:** 1. Read `src/auth/passwords.py`. 2. Time one hash.
- **Expected vs actual:** Expected (hardening): Argon2id or scrypt at the current OWASP cost, settings stored with each hash so they can be raised, a length cap. Actual: scrypt at N=2^14 (0.043 s here against 0.37 s for the N=2^17 OWASP setting), the hash and salt as bare hex in two columns with the settings only in code, and no password length cap.
- **Evidence:** the timings; `tests/unit/test_password_hashing.py`.
- **Severity S4:** every password is system-generated with 128 random bits, so offline guessing was already impractical; **Priority P3:** Ben asked for Argon2 on 2026-11-18.
- **Traceability and status:** NFR-SEC (security review area 3); Fixed (Argon2id with `m=19456, t=2, p=1`, self-describing encoded hash, 1,024-character cap; old scrypt hashes still verify and are replaced at the next sign-in). Owner: Ben.

### DEF-041 — The CI workflow grants the default token permissions
- **Environment:** commit `f94435c`; found by the pipeline audit on 2026-11-18 (`docs/pipeline-security-audit.md`).
- **Steps:** 1. Read `.github/workflows/ci.yml`.
- **Expected vs actual:** Expected (least privilege): a top-level `permissions: contents: read`, `persist-credentials: false` on checkout, and a job time limit. Actual: none of the three, so the token got the repository's default permissions (read/write on older repositories), stayed in `.git/config` for every later step, and a hung job could run for six hours.
- **Evidence:** `tests/unit/test_pipeline_and_script_hygiene.py` (three tests fail on the old file).
- **Severity S4:** no step runs untrusted code or uses a secret, and the repository setting was not checked; **Priority P3:** three lines.
- **Traceability and status:** NFR-SEC (supply chain, with the 2026-11-18 pinning work); Fixed (`permissions: contents: read`, `persist-credentials: false`, `timeout-minutes: 30`; Dependabot proposes action and package updates weekly). Owner: Ben.

### DEF-042 — The session cookie is not marked Secure behind an HTTPS proxy
- **Environment:** commit `e0cbae2`; found while planning the hosted deployment (`docs/deployment.md`).
- **Steps:** 1. Run with `APP_ENV=production`. 2. Sign in through a proxy that ends TLS, so the app sees plain `http`. 3. Read the `Set-Cookie` header.
- **Expected vs actual:** Expected: the session cookie carries `Secure` whenever the app is in production, so a browser never sends it over plain http. Actual: `Secure` was set only when `request.is_secure` was true, which a TLS-terminating proxy hides.
- **Evidence:** `tests/integration/test_production_cookie.py` (fails before the fix).
- **Severity S4:** needs a downgrade or a proxy mistake; the cookie is also `HttpOnly` and `SameSite=Strict`; **Priority P3:** one line, and it matters the moment the app is hosted.
- **Traceability and status:** NFR-SEC (security review area 3); Fixed (production always sets `Secure`; development over plain http is unchanged). Owner: Ben.

### DEF-043 — `script/bootstrap` is not executable in git
- **Environment:** commit `9fb6db0`; found by the first run of the CI fresh-install job on a GitHub-hosted Ubuntu runner.
- **Steps:** 1. Clone the repository on Linux. 2. Run `./script/bootstrap`.
- **Expected vs actual:** Expected: the bootstrap script runs, as the README says. Actual: `./script/bootstrap: Permission denied` (exit 126). On Windows the file looked fine because Windows has no executable bit; the author's own runs of the README went through the other scripts, and the container run used `./script/setup` rather than `./script/bootstrap`.
- **Evidence:** the fresh-install job log (run for `9fb6db0`); `tests/unit/test_pipeline_and_script_hygiene.py::test_every_script_is_executable_in_git` (fails before the fix).
- **Severity S3:** the documented one-command bootstrap fails on every Linux and macOS clone; the step-by-step path still works; **Priority P2:** one `git update-index --chmod=+x`.
- **Traceability and status:** NFR-MNT-01; Fixed (executable bit set in the index; a test now checks every script). Owner: Ben.

### DEF-044 — Production mode did not force the sign-in on
- **Environment:** commit `0332190`; the first hosted deployment (PythonAnywhere, 2026-11-29 about 21:45 Central), found by `tools/smoke_remote.py` run against the live URL.
- **Steps:** 1. Deploy with `APP_ENV=production`, `DB_PATH`, `SESSION_SIGNER` and `ALLOWED_HOSTS` set (the four settings the documentation listed) and nothing else. 2. `GET /dispatcher` while signed out.
- **Expected vs actual:** Expected: HTTP 401, because FR-AUTH-01 says a caller who is not signed in cannot approve anything. Actual: HTTP 200 and the whole console, with working Approve and Reject buttons. The sign-in was only enforced when `AUTH_ENFORCED=1` was set; `script/start` sets it, a hosting WSGI file does not. Production mode refused `AUTH_ENFORCED=0` but did not require it.
- **Evidence:** the smoke test output `FAIL /dispatcher: answered 200 while signed out, so the sign-in is OFF (expected 401)`; `tests/integration/test_production_gate.py` (5 tests fail before the fix).
- **Severity S2:** on the public internet anyone could approve or override; it was reachable for about ten minutes and held only demo data, and it was closed at once by adding `AUTH_ENFORCED=1` to the host's settings; **Priority P1:** fixed the same evening, before submission.
- **Traceability and status:** FR-AUTH-01, DEF-018 (the same class, in the default start path); Fixed (the gate is always on when `APP_ENV=production`). Owner: Ben.

### DEF-045 — A unit test assumes `python` is on the PATH
- **Environment:** commit `2a6ca3e`; a clean Ubuntu 24.04.5 virtual machine (WSL2), Python 3.12.3, project virtual environment not activated (`./script/test` calls the environment's interpreter by path); 2026-12-07.
- **Steps:** 1. Clone the repository on a stock Ubuntu machine. 2. `./script/bootstrap`. 3. `./script/test`.
- **Expected vs actual:** Expected: the whole suite passes on a clean machine (NFR-MNT-01, the documented setup path). Actual: 954 passed and 1 failed: `tests/unit/test_exe.py::test_the_python_running_this_test_can_be_found_by_name` raised `ProgramNotFound: 'python' was not found in any absolute PATH entry`. The code under test (`tools/exe.py`) behaved as designed; the test asked for a program by the interpreter's file name (`python`) while the machine's PATH only holds `python3`.
- **Evidence:** the VM run recorded in `docs/evidence/m15-clean-vm-run.md`; on the same VM on 2026-12-07 the old test failed (1 failed, 5 passed) and the fixed test passed (6 passed). On Windows and in CI the old test passed, because `python` is on their PATH, so the automated regression proof (`tools/verify_regression.py`) cannot show it failing; this one is proven by the two VM runs above, by hand.
- **Severity S4:** a test fails on a clean machine, but no product behaviour is wrong and CI is green; **Priority P3:** a one-test fix, done because a clean-machine run is a deliverable. (Proposed by the assistant and confirmed by the author on 2026-12-07.)
- **Traceability and status:** NFR-MNT-01 (a clean checkout runs the suite); Fixed (the test now puts the running interpreter's folder on the PATH for the duration of the test). Owner: Ben.
