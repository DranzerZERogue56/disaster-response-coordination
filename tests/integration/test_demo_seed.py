"""tools/demo_seed.py: a fixed set of reports for the live demo, so nothing is typed on stage."""
import glob
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import demo_seed


def make_db(path):
    conn = sqlite3.connect(path)
    for migration in sorted(glob.glob("migrations/*.sql")):
        conn.executescript(Path(migration).read_text(encoding="utf-8"))
    conn.executescript(Path("seed/iteration-1.sql").read_text(encoding="utf-8"))
    conn.commit()
    conn.close()


def waiting(db):
    conn = sqlite3.connect(db)
    rows = conn.execute(
        "SELECT p.id, r.severity, p.confidence FROM agent_proposals p JOIN incident_reports r ON r.id = p.report_id "
        "WHERE p.final_status IS NULL ORDER BY p.id"
    ).fetchall()
    conn.close()
    return rows


def test_it_leaves_three_proposals_waiting_one_of_them_severe_and_one_report_already_approved(tmp_path, monkeypatch):
    db = tmp_path / "demo.sqlite"
    make_db(db)
    monkeypatch.delenv("AUTH_ENFORCED", raising=False)
    result = demo_seed.seed(str(db))
    rows = waiting(db)
    assert len(rows) == 3 and result["waiting"] == [row[0] for row in rows]
    assert [row[1] for row in rows].count("Severe") == 1
    severe = next(row for row in rows if row[1] == "Severe")
    assert severe[2] >= 90  # a Severe report waits for a person even at high confidence
    conn = sqlite3.connect(db)
    assert conn.execute("SELECT COUNT(*) FROM agent_proposals WHERE final_status = 'approved'").fetchone()[0] == 1
    conn.close()
    assert result["auto_approved"] and len(result["auto_approved"]) == 1


def test_it_tops_up_units_so_every_proposal_has_one_and_can_run_twice(tmp_path, monkeypatch):
    db = tmp_path / "demo.sqlite"
    make_db(db)
    monkeypatch.delenv("AUTH_ENFORCED", raising=False)
    demo_seed.seed(str(db))
    second = demo_seed.seed(str(db))
    assert len(second["waiting"]) == 3
    assert len(waiting(db)) == 6


def test_it_leaves_the_callers_environment_as_it_found_it(tmp_path, monkeypatch):
    import os

    db = tmp_path / "demo.sqlite"
    make_db(db)
    monkeypatch.delenv("AUTH_ENFORCED", raising=False)
    monkeypatch.delenv("DB_PATH", raising=False)
    demo_seed.seed(str(db))
    assert "AUTH_ENFORCED" not in os.environ and "DB_PATH" not in os.environ


def test_a_missing_database_stops_with_a_clear_message(tmp_path):
    try:
        demo_seed.seed(str(tmp_path / "missing" / "nope.sqlite"))
    except SystemExit as exc:
        assert "database" in str(exc.code)
    else:
        raise AssertionError("a missing database must stop with a clear message")
