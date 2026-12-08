#!/usr/bin/env python3
"""hours_report.py - the estimate-versus-actual analysis of docs/hours-log.csv (Milestone 16).

    python tools/hours_report.py                 # print the analysis
    python tools/hours_report.py --write         # also write docs/hours-analysis.md

Facts only: it groups the log by course week (week 1 starts Monday 2026-08-24, so Milestone N is due at the end of week N),
shows the planned and actual hours per week, names every week with NO rows, and separates the rows that carry a real
estimate from the rows whose estimate was simply set equal to the actual (a row whose note says so, or whose two numbers
are equal), because an "estimate" that is copied from the actual says nothing about how well anyone estimated.
The sample row that came with the course template is left out of the analysis (it is still in the log).
What the numbers mean for the author is written by the author in docs/retrospective.md, not here.
"""
import csv
import sys
from collections import OrderedDict, defaultdict
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOG = ROOT / "docs" / "hours-log.csv"
OUT = ROOT / "docs" / "hours-analysis.md"
WEEK1_START = date(2026, 8, 24)
LAST_WEEK = 16


def course_week(day):
    return (day - WEEK1_START).days // 7 + 1


def load(path=LOG):
    rows = []
    with Path(path).open(encoding="utf-8", newline="") as handle:
        for raw in csv.DictReader(handle):
            if "SAMPLE" in (raw.get("task") or "").upper():
                continue
            day = datetime.strptime(raw["date"].strip(), "%Y-%m-%d").date()
            estimate, actual = float(raw["estimate_hours"] or 0), float(raw["actual_hours"] or 0)
            note = (raw.get("notes") or "").lower()
            copied = "set equal to the actual" in note or "estimate set equal" in note or estimate == actual
            rows.append({"date": day, "week": course_week(day), "hat": (raw.get("hat") or "").strip().lower(), "task": (raw.get("task") or "").strip(),
                         "estimate": estimate, "actual": actual, "copied": copied})
    return rows


def analyse(rows):
    weeks = OrderedDict((w, {"rows": 0, "estimate": 0.0, "actual": 0.0, "copied": 0}) for w in range(1, LAST_WEEK + 1))
    for r in rows:
        if r["week"] in weeks:
            w = weeks[r["week"]]
            w["rows"] += 1
            w["estimate"] += r["estimate"]
            w["actual"] += r["actual"]
            w["copied"] += 1 if r["copied"] else 0
    real = [r for r in rows if not r["copied"]]
    by_hat = defaultdict(lambda: [0.0, 0.0, 0])
    for r in real:
        by_hat[r["hat"]][0] += r["estimate"]
        by_hat[r["hat"]][1] += r["actual"]
        by_hat[r["hat"]][2] += 1
    worst = sorted(real, key=lambda r: abs(r["actual"] - r["estimate"]), reverse=True)[:3]
    est_real, act_real = sum(r["estimate"] for r in real), sum(r["actual"] for r in real)
    return {
        "weeks": weeks,
        "missing": [w for w, v in weeks.items() if v["rows"] == 0 and w <= course_week(date.today())],
        "total_estimate": sum(r["estimate"] for r in rows),
        "total_actual": sum(r["actual"] for r in rows),
        "rows": len(rows),
        "real_rows": len(real),
        "copied_rows": len(rows) - len(real),
        "real_estimate": est_real,
        "real_actual": act_real,
        "multiplier": (act_real / est_real) if est_real else None,
        "by_hat": dict(by_hat),
        "worst": worst,
    }


def render(result):
    lines = ["# Hours: estimate versus actual", "",
             "Written by `python tools/hours_report.py --write` from `docs/hours-log.csv`; the numbers are copied from the log, not typed. "
             "The sample row that came with the course template is left out. What the numbers mean is written by the author in `docs/retrospective.md`.", "",
             "## By course week", "", "| Week | Rows | Planned (h) | Actual (h) | Actual minus planned | Rows whose estimate equals the actual |", "|---:|---:|---:|---:|---:|---:|"]
    for week, v in result["weeks"].items():
        if v["rows"]:
            lines.append(f"| {week} | {v['rows']} | {v['estimate']:.1f} | {v['actual']:.1f} | {v['actual'] - v['estimate']:+.1f} | {v['copied']} |")
        else:
            lines.append(f"| {week} | 0 | - | - | - | **no hours logged for this week**{' (the week has not happened yet)' if week > course_week(date.today()) else ''} |")
    lines += ["", f"**Totals:** {result['rows']} rows, planned {result['total_estimate']:.1f} h, actual {result['total_actual']:.1f} h.", ""]
    if result["missing"]:
        lines += [f"**Weeks with no rows in the log: {', '.join(str(w) for w in result['missing'])}.** The log is not complete for sixteen weeks until those weeks have rows from the author's own record.", ""]
    lines += ["## How good the estimates were", "",
              f"{result['copied_rows']} of {result['rows']} rows carry an estimate that equals the actual (in many of them the log's own note says the estimate was not recorded and was set equal to the actual), so they are left out of the accuracy figures, because a copied number says nothing about estimating. "
              f"The {result['real_rows']} rows with a genuine estimate add up to planned {result['real_estimate']:.1f} h against actual {result['real_actual']:.1f} h"
              + (f", a multiplier of {result['multiplier']:.2f} (actual divided by planned)." if result["multiplier"] else "."), "",
              "### By role (genuine estimates only)", "", "| Role | Rows | Planned (h) | Actual (h) | Multiplier |", "|---|---:|---:|---:|---:|"]
    for hat, (e, a, n) in sorted(result["by_hat"].items(), key=lambda kv: -kv[1][2]):
        lines.append(f"| {hat or '(none)'} | {n} | {e:.1f} | {a:.1f} | {a / e:.2f} |" if e else f"| {hat or '(none)'} | {n} | {e:.1f} | {a:.1f} | - |")
    lines += ["", "### The three largest estimate misses (genuine estimates)", "", "| Date | Task | Planned (h) | Actual (h) | Miss (h) |", "|---|---|---:|---:|---:|"]
    for r in result["worst"]:
        lines.append(f"| {r['date']} | {r['task']} | {r['estimate']:.1f} | {r['actual']:.1f} | {r['actual'] - r['estimate']:+.1f} |")
    return "\n".join(lines) + "\n"


def main(argv):
    result = analyse(load())
    text = render(result)
    print(text)
    if "--write" in argv:
        OUT.write_text(text, encoding="utf-8")
        print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
