#!/usr/bin/env python3
"""demo_seed.py - load the fixed set of reports used in the live demo, so nothing is typed on stage.

    python tools/demo_seed.py [database-path]        default: $DB_PATH or data/dev.sqlite

It makes sure enough units exist, then files four reports through the real intake route:
  1. a vague report (confidence 40): held for a person;
  2. "man collapsed, chest pain, not breathing well": Severe at confidence 95, STILL held for a person (the safety rule);
  3. a second vague report (confidence 40): held, used to show a double-booking being refused;
  4. a flood-shelter report (confidence 95, not Severe): approved automatically, to show the contrast.
Each held proposal reserves a unit for FOUR MINUTES (FR-RES-02); after that the unit is released and the proposal
times out. Run this command as the demo starts, not earlier. The app can be running while you do this. Running it again adds
three more waiting proposals (it tops up the units first).
"""
import json
import os
import sqlite3
import sys
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORTS = [
    ("Warehouse district", "caller hung up, no details, something at the warehouse"),
    ("Station Road", "man collapsed, chest pain, not breathing well"),
    ("Market Square", "report of noise and shouting at the market, nothing else known"),
    ("Riverside gym", "family displaced by flooding needs shelter tonight"),
]
NEEDED_AVAILABLE = {"Medical": 4, "Shelter": 1}  # free before the reports are filed: three Medical go to the held proposals, one stays spare for the override step


def top_up_units(db_path):
    conn = sqlite3.connect(db_path)
    try:
        run = conn.execute("SELECT id FROM scenario_runs ORDER BY id LIMIT 1").fetchone()
        node = conn.execute("SELECT id FROM agent_nodes ORDER BY id LIMIT 1").fetchone()
        if run is None or node is None:
            sys.exit(f"the database {db_path} has no scenario run or node; run ./script/seed first")
        for unit_type, needed in NEEDED_AVAILABLE.items():
            free = conn.execute("SELECT COUNT(*) FROM units WHERE unit_type = ? AND status = 'available'", (unit_type,)).fetchone()[0]
            for _ in range(max(0, needed - free)):
                conn.execute("INSERT INTO units (scenario_run_id, unit_type, agent_node_id, status) VALUES (?, ?, ?, 'available')", (run[0], unit_type, node[0]))
        conn.commit()
    finally:
        conn.close()


def seed(db_path):
    path = Path(db_path)
    if not path.is_file():
        sys.exit(f"the database {db_path} does not exist; run ./script/seed first")
    top_up_units(str(path))
    saved = {name: os.environ.get(name) for name in ("DB_PATH", "AUTH_ENFORCED")}
    os.environ["DB_PATH"] = str(path.resolve())
    os.environ["AUTH_ENFORCED"] = "0"  # this process only: it files reports directly, it is not a web caller
    sys.path.insert(0, str(ROOT))
    waiting, auto_approved = [], []
    try:
        from src.web_ui.app import create_app

        with create_app().test_client() as client:
            for place, text in REPORTS:
                body = {"location": place, "severity_raw": text, "timestamp_reported": datetime.now(UTC).isoformat(), "reporting_unit": "demo seed"}
                response = client.post("/reports", data=json.dumps(body), content_type="application/json")
                result = response.get_json() or {}
                decision = result.get("decision") or {}
                if response.status_code != 201 or not decision.get("proposal_id"):
                    sys.exit(f"a demo report was not filed (HTTP {response.status_code}): {json.dumps(result)[:200]}")
                (waiting if decision.get("held_for_human") else auto_approved).append(decision["proposal_id"])
    finally:
        for name, value in saved.items():
            if value is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = value
    return {"waiting": waiting, "auto_approved": auto_approved}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    db_path = argv[0] if argv else os.environ.get("DB_PATH", "data/dev.sqlite")
    result = seed(db_path)
    print(f"Waiting for a person: proposals {', '.join(map(str, result['waiting']))}. Approved automatically: {', '.join(map(str, result['auto_approved']))}.")
    print("Each waiting proposal holds its unit for 4 minutes. Open the dispatcher console and start the demo now.")


if __name__ == "__main__":
    main()
