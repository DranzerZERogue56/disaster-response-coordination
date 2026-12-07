#!/usr/bin/env python3
"""rehearse.py - a stopwatch for the three timed rehearsal passes (Milestone 15).

    python tools/rehearse.py            # one pass; the pass number is the next one in the log
    python tools/rehearse.py --pass 2   # force a pass number

Give the whole talk out loud with the deck open. Press Enter when you START, and press Enter again at the end of each section
(the section names and planned minutes come from docs/presentation/run-sheet.md). When the pass ends it appends one row per
section to docs/presentation/rehearsal-log.csv (columns pass,section,planned_min,actual_min,note), offers a one-line note per
section, and prints the course's pace report. Nothing is typed or invented: the numbers are your own clock.
"""
import csv
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUN_SHEET = ROOT / "docs" / "presentation" / "run-sheet.md"
LOG = ROOT / "docs" / "presentation" / "rehearsal-log.csv"
HEADER = ["pass", "section", "planned_min", "actual_min", "note"]


def read_sections(text):
    sections = []
    for line in text.splitlines():
        match = re.match(r"\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|\s*([\d.]+)\s*\|", line)
        if match:
            sections.append((match.group(2), float(match.group(3))))
    return sections


def next_pass(path):
    if not path.exists():
        return 1
    passes = [int(row[0]) for row in csv.reader(path.open(encoding="utf-8")) if row and row[0].isdigit()]
    return max(passes, default=0) + 1


def run_pass(sections, number, clock=time.monotonic, wait=input):
    rows = []
    wait(f"Pass {number}: press Enter to START section 1 ({sections[0][0]}). ")
    started = clock()
    for index, (name, planned) in enumerate(sections):
        following = sections[index + 1][0] if index + 1 < len(sections) else "the end"
        wait(f"  [{name}, planned {planned} min] press Enter when you finish it (next: {following}). ")
        ended = clock()
        rows.append((number, name, planned, round((ended - started) / 60, 2), ""))
        started = ended
    return rows


def append_rows(path, rows):
    new = not path.exists() or path.stat().st_size == 0
    with path.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        if new:
            writer.writerow(HEADER)
        writer.writerows(rows)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    sections = read_sections(RUN_SHEET.read_text(encoding="utf-8"))
    number = int(argv[argv.index("--pass") + 1]) if "--pass" in argv else next_pass(LOG)
    rows = run_pass(sections, number)
    print(f"\nPass {number} total: {sum(r[3] for r in rows):.1f} min (planned {sum(r[2] for r in rows):.1f}).")
    noted = []
    for row in rows:
        note = input(f"  note for {row[1]} (Enter to skip): ").strip().replace(",", ";")
        noted.append((*row[:4], note))
    append_rows(LOG, noted)
    print(f"\nappended {len(noted)} rows to {LOG}\n")
    subprocess.run([sys.executable, str(ROOT / "tools" / "pace.py"), str(LOG)], check=False)  # noqa: S603


if __name__ == "__main__":
    main()
