"""tools/rehearse.py: a stopwatch that logs real section times for the three timed rehearsal passes."""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import rehearse

RUN_SHEET = Path(__file__).resolve().parents[2] / "docs" / "presentation" / "run-sheet.md"


def test_the_ten_sections_and_their_planned_minutes_are_read_from_the_run_sheet():
    sections = rehearse.read_sections(RUN_SHEET.read_text(encoding="utf-8"))
    assert [name for name, _ in sections][:3] == ["Hook + what it is", "Problem + user", "Scope: committed vs. cut"]
    assert len(sections) == 10 and abs(sum(minutes for _, minutes in sections) - 29.0) < 1e-9


def test_a_pass_times_each_section_with_the_clock_it_is_given():
    sections = [("A", 1.0), ("B", 2.0)]
    ticks = iter([0.0, 90.0, 300.0])  # start, end of A (90 s), end of B (210 s after A ended)
    rows = rehearse.run_pass(sections, 2, clock=lambda: next(ticks), wait=lambda prompt: "")
    assert rows == [(2, "A", 1.0, 1.5, ""), (2, "B", 2.0, 3.5, "")]


def test_rows_are_appended_under_a_header_and_not_overwritten(tmp_path):
    path = tmp_path / "log.csv"
    rehearse.append_rows(path, [(1, "A", 1.0, 1.5, "")])
    rehearse.append_rows(path, [(2, "A", 1.0, 1.2, "cut the story")])
    rows = list(csv.reader(path.open(encoding="utf-8")))
    assert rows[0] == ["pass", "section", "planned_min", "actual_min", "note"]
    assert len(rows) == 3 and rows[2][4] == "cut the story"
