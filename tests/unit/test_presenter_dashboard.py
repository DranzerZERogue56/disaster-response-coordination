"""tools/presenter_dashboard.py: the localhost rehearsal dashboard reads the real presentation files and logs real times."""
import csv
import http.client
import json
import sys
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import presenter_dashboard as dash


def test_the_plan_is_built_from_the_real_files():
    plan = dash.build_plan()
    sections = plan["sections"]
    assert len(sections) == 10 and abs(plan["totalPlanned"] - 29.0) < 1e-9
    assert all(s["key"] for s in sections)  # every section has a key line
    assert len(sections[5]["steps"]) == 6  # the six demo steps
    assert len(sections[9]["qa"]) == 10  # the ten questions
    assert len(plan["backpocket"]) == 4
    assert all(s["cover"] for s in sections)  # every section has slides to cover


def test_a_finished_pass_is_appended_under_a_header_and_the_next_pass_number_follows(tmp_path):
    log = tmp_path / "rehearsal-log.csv"
    assert dash.next_pass(log) == 1
    payload = {"pass": 1, "rows": [{"section": "Hook + what it is", "planned": 1.5, "actual": 2.1234, "note": "told the, name story"}]}
    assert dash.append_pass(payload, log)["rows"] == 1
    rows = list(csv.reader(log.open(encoding="utf-8")))
    assert rows[0] == ["pass", "section", "planned_min", "actual_min", "note"]
    assert rows[1] == ["1", "Hook + what it is", "1.5", "2.12", "told the; name story"]
    assert dash.next_pass(log) == 2


def test_the_server_answers_localhost_only_and_saves_a_pass(tmp_path, monkeypatch):
    monkeypatch.setattr(dash, "LOG", tmp_path / "log.csv")
    server = ThreadingHTTPServer(("127.0.0.1", 0), dash.Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    port = server.server_address[1]
    try:
        def call(method, path, body=None, host="127.0.0.1"):
            conn = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
            headers = {"Host": f"{host}:{port}", "Content-Type": "application/json"}
            conn.request(method, path, body=json.dumps(body) if body is not None else None, headers=headers)
            response = conn.getresponse()
            return response.status, response.read()

        assert call("GET", "/")[0] == 200
        assert call("GET", "/", host="evil.example")[0] == 400
        assert call("GET", "/api/plan")[0] == 200
        status, _ = call("POST", "/api/pass", {"pass": 1, "rows": [{"section": "A", "planned": 1, "actual": 1.5, "note": ""}]})
        assert status == 200 and (tmp_path / "log.csv").exists()
        assert call("POST", "/api/pass", {"nonsense": True})[0] == 400
        assert call("POST", "/other", {})[0] == 400
    finally:
        server.shutdown()
        server.server_close()
