#!/usr/bin/env python3
"""verify_regression.py - prove that every fixed defect's named regression test fails on the
commit just before the fix and passes on the current build (Milestone 11: "a named regression
test that fails against the pre-fix commit").

    python tools/verify_regression.py            # runs everything, writes docs/regression-proof.md

For each defect it makes a throwaway git worktree at <fix commit>^ (the parent), copies the
CURRENT tests into it (the fix commit's tests did not exist before the fix), runs the named test
there, and expects it to fail (an assertion failure, or an error because the feature did not exist
yet). Then it runs the same test on the current tree and expects a pass. Nothing in your working
tree is touched; the worktree is removed afterwards. Exit status is 1 if any defect is not proven.
"""
import shutil
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path
from exe import path_of

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "regression-proof.md"

# defect id, fix commit, test node (file::name). The fix commit's parent is the "pre-fix" build.
DEFECTS = [
    ("DEF-001", "c2638bb", "tests/unit/test_classify_propose.py::test_classifying_twice_does_not_make_a_second_proposal"),
    ("DEF-002", "068c3ef", "tests/integration/test_clock_and_atomicity_http.py::test_sweeper_frees_an_expired_reservation_with_nobody_asking"),
    ("DEF-003", "b8c124e", "tests/unit/test_human_decision.py::test_a_held_proposal_whose_clock_runs_out_times_out_and_leaves_the_pending_list"),
    ("DEF-004", "068c3ef", "tests/unit/test_clock_and_atomicity.py::test_auto_approve_failing_midway_does_not_leave_an_assigned_unit"),
    ("DEF-005", "068c3ef", "tests/integration/test_clock_and_atomicity_http.py::test_unit_lost_twice_gets_its_own_error_code_and_dispatches_nothing"),
    ("DEF-006", "b8c124e", "tests/integration/test_timestamps_and_concurrency_http.py::test_offline_queue_orders_by_real_time_across_time_zones"),
    ("DEF-007", "4eaa83e", "tests/unit/test_override_assignment.py::test_the_override_log_and_its_follow_ups_cannot_be_edited"),
    ("DEF-008", "d51b9e0", "tests/unit/test_spec_checks.py::test_no_must_requirement_sentence_contains_a_placeholder"),
    ("DEF-009", "4f4a5cc", "tests/unit/test_intake_validation.py::test_a_body_that_is_not_a_json_object_is_refused_not_crashed"),
    ("DEF-010", "4f4a5cc", "tests/unit/test_intake_validation.py::test_a_list_or_object_where_text_belongs_is_invalid_not_a_crash"),
    ("DEF-011", "4f4a5cc", "tests/unit/test_intake_validation.py::test_whitespace_only_text_is_invalid"),
    ("DEF-012", "4f4a5cc", "tests/unit/test_intake_validation.py::test_a_number_or_boolean_is_not_accepted_as_text"),
    # the same four, at assertion level: the hostile-data cases the defects were found by
    ("DEF-009", "4f4a5cc", "tests/integration/test_data_families_http.py::test_hostile_input_never_crashes_the_server[json-list-instead-of-object]"),
    ("DEF-010", "4f4a5cc", "tests/integration/test_data_families_http.py::test_hostile_input_never_crashes_the_server[list-as-severity]"),
    ("DEF-011", "4f4a5cc", "tests/integration/test_data_families_http.py::test_hostile_input_the_specification_rejects_is_rejected[whitespace-only-location]"),
    ("DEF-012", "4f4a5cc", "tests/integration/test_data_families_http.py::test_hostile_input_the_specification_rejects_is_rejected[number-as-location]"),
    ("DEF-013", "9607340", "tests/integration/test_human_approval_second_path_http.py::test_a_lost_unit_is_replaced_by_an_alternative_when_the_dispatcher_approves"),
    ("DEF-014", "9607340", "tests/unit/test_proposal_input_data.py::test_the_proposal_records_the_input_data_and_the_confidence_when_it_is_generated"),
    ("DEF-015", "4a0afc2", "tests/unit/test_model_answer_validation.py::test_reasoning_must_be_non_empty_text"),
    ("DEF-016", "b0fd744", "tests/unit/test_broadcast.py::test_every_agent_sees_a_status_change"),
    ("DEF-021", "6c470be", "tests/unit/test_broadcast.py::test_confirming_recovery_leaves_nothing_cached_behind"),
    ("DEF-022", "6c470be", "tests/unit/test_broadcast.py::test_a_node_that_has_resumed_receives_updates_at_once_and_no_false_warning_is_raised"),
    ("DEF-023", "6c470be", "tests/integration/test_dispatcher_ui_http.py::test_json_routes_survive_a_body_that_is_not_an_object[body0-/proposals/1/decision]"),
    ("DEF-024", "6c470be", "tests/unit/test_negotiation.py::test_a_requeued_proposal_whose_unit_is_taken_in_the_gap_escalates_instead_of_vanishing"),
    ("DEF-025", "6c470be", "tests/integration/test_dispatcher_ui_http.py::test_an_unknown_action_is_a_plain_404_not_a_redirect"),
    ("DEF-026", "eb522c9", "tests/unit/test_def026_027.py::test_a_proposal_does_not_start_from_a_unit_the_proposing_agents_view_shows_as_taken"),
    ("DEF-027", "eb522c9", "tests/unit/test_def026_027.py::test_two_live_proposals_on_one_incident_are_settled_by_the_same_tiebreak_and_logged"),
    ("DEF-028", "eb522c9", "tests/integration/test_dispatcher_ui_http.py::test_a_banner_forged_in_the_address_is_not_shown"),
    ("DEF-029", "b7030ae", "tests/unit/test_def029.py::test_decide_auto_holds_a_real_model_proposal_at_75_but_approves_a_rules_proposal_at_75"),
    ("DEF-030", "3c4513b", "tests/unit/test_def030_031.py::test_the_scheduled_run_deletes_what_is_older_than_24_hours_and_keeps_the_rest"),
    ("DEF-031", "3c4513b", "tests/unit/test_def030_031.py::test_every_response_carries_the_browser_security_headers[/healthz]"),
    ("DEF-033", "bc0a867", "tests/integration/test_hostile_python_inputs.py::test_a_deeply_nested_body_is_refused_cleanly_not_a_500[nested-list-/reports]"),
    ("DEF-034", "bc0a867", "tests/integration/test_hostile_python_inputs.py::test_a_lone_surrogate_in_a_text_field_is_refused_cleanly_not_a_500"),
    ("DEF-035", "fcf88fa", "tests/unit/test_ollama_client.py::test_a_reply_of_many_unclosed_thinking_tags_is_handled_in_linear_time"),
    ("DEF-036", "4de41e2", "tests/integration/test_flask_web_layer.py::test_a_request_for_a_foreign_host_name_is_refused[evil.example]"),
    ("DEF-037", "4de41e2", "tests/integration/test_flask_web_layer.py::test_pages_and_data_are_never_stored_by_the_browser_or_a_proxy[/dispatcher]"),
    ("DEF-038", "4de41e2", "tests/integration/test_flask_web_layer.py::test_a_request_body_over_one_megabyte_is_refused_with_413_and_stores_nothing"),
    ("DEF-039", "4de41e2", "tests/integration/test_flask_web_layer.py::test_the_console_shows_at_most_200_waiting_proposals_oldest_first_and_says_how_many_are_hidden"),
    ("DEF-040", "eea20c5", "tests/unit/test_password_hashing.py::test_signing_in_with_an_old_scrypt_hash_upgrades_it_to_argon2id"),
    ("DEF-041", "414fe16", "tests/unit/test_pipeline_and_script_hygiene.py::test_the_token_is_limited_to_reading_the_repository[ci.yml]"),
    ("DEF-042", "0c50166", "tests/integration/test_production_cookie.py::test_production_sets_the_secure_flag_on_the_session_cookie_over_plain_http"),
    ("DEF-043", "2fe0e3f", "tests/unit/test_pipeline_and_script_hygiene.py::test_every_script_is_executable_in_git"),
    ("DEF-044", "1df9e2a", "tests/integration/test_production_gate.py::test_production_without_auth_enforced_set_still_refuses_a_signed_out_caller[/dispatcher]"),
    ("DEF-018", "6eb890b", "tests/acceptance/test_acceptance_criteria.py::test_FR_AUTH_01_AC2_an_unauthenticated_caller_cannot_approve"),
]


def git(*args, cwd=ROOT):
    return subprocess.run([path_of("git"), *args], cwd=cwd, capture_output=True, text=True, check=False)


def run_test(directory, node):
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", node, "-q", "--no-header", "-p", "no:cacheprovider", "-x"],
        cwd=directory,
        capture_output=True,
        text=True,
        check=False,
    )
    out = proc.stdout + proc.stderr
    if proc.returncode == 0:
        return "pass", out
    if proc.returncode in (2, 4, 5) or "ImportError" in out or "ModuleNotFoundError" in out or "cannot import" in out:
        return "error (the feature did not exist yet)", out
    return "fail (assertion)", out


def main():
    rows, unproven = [], []
    head = git("rev-parse", "--short", "HEAD").stdout.strip()
    for defect_id, fix, node in DEFECTS:
        parent = git("rev-parse", "--short", f"{fix}^").stdout.strip()
        with tempfile.TemporaryDirectory() as tmp:
            tree = Path(tmp) / "pre-fix"
            added = git("worktree", "add", "--detach", str(tree), parent)
            if added.returncode != 0:
                rows.append((defect_id, fix, parent, node, "could not check out", "-"))
                unproven.append(defect_id)
                continue
            try:
                # the current tests (and config), on the old code
                shutil.copytree(ROOT / "tests", tree / "tests", dirs_exist_ok=True)
                shutil.copy(ROOT / "pytest.ini", tree / "pytest.ini")
                if "test_spec_checks" in node:
                    # the document checks need their helper and the defect log to import; the
                    # requirements text is NOT copied, because the old text is what is under test
                    (tree / "tools").mkdir(exist_ok=True)
                    shutil.copy(ROOT / "tools" / "build_traceability.py", tree / "tools" / "build_traceability.py")
                    shutil.copy(ROOT / "docs" / "defect-log.md", tree / "docs" / "defect-log.md")
                before, _ = run_test(tree, node)
            finally:
                git("worktree", "remove", "--force", str(tree))
        after, _ = run_test(ROOT, node)
        ok = before != "pass" and after == "pass"
        if not ok:
            unproven.append(defect_id)
        rows.append((defect_id, fix, parent, node, before, after))
        print(f"{defect_id}  before fix: {before:40} now: {after}")

    lines = [
        "# Regression proof",
        "",
        f"Generated by `python tools/verify_regression.py` on {date.today().isoformat()} at commit `{head}`.",
        "",
        "For each fixed defect: the named regression test, run against the commit just before the fix "
        "(with the current tests copied onto the old code), must **not pass**; run on the current build it must **pass**.",
        "",
        "| Defect | Fix commit | Pre-fix commit | Regression test | Before the fix | Now |",
        "|---|---|---|---|---|---|",
    ]
    for defect_id, fix, parent, node, before, after in rows:
        lines.append(f"| {defect_id} | `{fix}` | `{parent}` | `{node.split('::')[1]}` | {before} | {after} |")
    lines += ["", f"**Result:** {len(rows) - len(unproven)} of {len(rows)} fixed defects proven." + (f" Not proven: {', '.join(unproven)}." if unproven else ""), ""]
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"\n{len(rows) - len(unproven)} of {len(rows)} proven; wrote {OUT.relative_to(ROOT)}")
    return 1 if unproven else 0


if __name__ == "__main__":
    sys.exit(main())
