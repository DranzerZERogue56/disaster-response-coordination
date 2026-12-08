"""tools/hours_report.py: the estimate-versus-actual analysis reads the real log and does not flatter it."""
import csv
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import hours_report as hr


def log(tmp_path, rows):
    path = tmp_path / "hours.csv"
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["date", "hat", "task", "estimate_hours", "actual_hours", "ai_assisted", "notes"])
        writer.writerows(rows)
    return path


def test_the_course_weeks_start_on_the_first_monday():
    assert hr.course_week(date(2026, 8, 24)) == 1 and hr.course_week(date(2026, 8, 30)) == 1
    assert hr.course_week(date(2026, 10, 25)) == 9  # Milestone 9 was due at the end of week 9
    assert hr.course_week(date(2026, 12, 7)) == 16


def test_a_week_with_no_rows_is_named_and_the_template_sample_row_is_left_out(tmp_path):
    rows = hr.load(log(tmp_path, [
        ["2026-08-24", "Project manager", "SAMPLE - delete before Milestone 1", "1", "1", "", ""],
        ["2026-08-25", "student", "reading", "4", "6", "", ""],
        ["2026-09-08", "student", "writing", "3", "3", "", ""],
    ]))
    assert [r["task"] for r in rows] == ["reading", "writing"]
    result = hr.analyse(rows)
    assert result["weeks"][1]["rows"] == 1 and result["weeks"][2]["rows"] == 0
    assert 2 in result["missing"] and 1 not in result["missing"]
    assert "no hours logged" in hr.render(result)


def test_an_estimate_copied_from_the_actual_is_not_counted_as_a_genuine_estimate(tmp_path):
    rows = hr.load(log(tmp_path, [
        ["2026-08-25", "student", "a", "4", "6", "", ""],
        ["2026-08-26", "student", "b", "5", "5", "", "The estimate is not recorded, so it is set equal to the actual."],
        ["2026-08-27", "student", "c", "2", "2", "", ""],
    ]))
    result = hr.analyse(rows)
    assert result["rows"] == 3 and result["real_rows"] == 1 and result["copied_rows"] == 2
    assert abs(result["multiplier"] - 1.5) < 1e-9
    assert [r["task"] for r in result["worst"]] == ["a"]


def test_the_real_log_is_analysed_and_reports_the_weeks_it_lacks():
    result = hr.analyse(hr.load())
    assert result["rows"] > 40 and result["total_actual"] > 200
    assert result["real_rows"] > 0 and result["multiplier"]
    assert set(result["missing"]) <= set(range(1, 17))
