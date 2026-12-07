"""tools/presenter_dashboard.py: the localhost backboard reads the real presentation files, serves the real slides and logs real times."""
import csv
import http.client
import json
import sys
import threading
from datetime import datetime
from http.server import ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import presenter_dashboard as dash


def test_the_plan_is_built_from_the_real_files():
    plan = dash.build_plan()
    sections, slides = plan["sections"], plan["slides"]
    assert len(sections) == 10 and abs(plan["totalPlanned"] - 29.0) < 1e-9
    assert all(s["key"] for s in sections)
    assert len(sections[5]["steps"]) == 6 and len(sections[9]["qa"]) == 10
    assert [s["n"] for s in slides] == list(range(1, 19))
    assert all(s["points"] for s in slides), "every slide has drafted talking points"
    timed = [s for s in slides if s["n"] <= plan["lastPassSlide"]]
    assert abs(sum(s["plannedSec"] for s in timed) - 29 * 60) <= len(timed)  # even split, rounding only
    assert all(s["plannedSec"] == 0 for s in slides if s["n"] > plan["lastPassSlide"])
    assert len(plan["cutOrder"]) >= 2


def test_a_finished_pass_is_appended_under_a_header_and_the_next_pass_number_follows(tmp_path):
    log = tmp_path / "rehearsal-log.csv"
    assert dash.next_pass(log) == 1
    payload = {"pass": 1, "rows": [{"section": "Hook + what it is", "planned": 1.5, "actual": 2.1234, "note": "told the, name story"}]}
    assert dash.append_pass(payload, log)["rows"] == 1
    rows = list(csv.reader(log.open(encoding="utf-8")))
    assert rows[0] == ["pass", "section", "planned_min", "actual_min", "note"]
    assert rows[1] == ["1", "Hook + what it is", "1.5", "2.12", "told the; name story"]
    assert dash.next_pass(log) == 2


def test_a_recording_is_saved_in_both_folders_and_listed(tmp_path):
    repo, local = tmp_path / "repo", tmp_path / "local"
    result = dash.save_recording(b"webm-bytes", 2, 1750, repo, local, now=datetime(2026, 12, 6, 21, 30, 0))
    name = "rehearsal-pass-2-20261206-213000.webm"
    assert (repo / name).read_bytes() == b"webm-bytes" and (local / name).read_bytes() == b"webm-bytes"
    assert result["ok"] and len(result["files"]) == 2
    index = (repo / "recordings.md").read_text(encoding="utf-8")
    assert name in index and "| 2 |" in index


def test_the_slides_are_served_one_at_a_time_and_nothing_else_is():
    assert "Architecture" in dash.slide_html(5) and dash.slide_html(0) is None and dash.slide_html(99) is None
    assert 'src="/deck/img/' in dash.slide_html(8)
    assert dash.deck_asset("/deck/style.css") and dash.deck_asset("/deck/img/console-waiting.png")
    for bad in ("/deck/img/../slides.html", "/deck/img/..%2f..%2fREADME.md", "/deck/slides.html", "/deck/img/missing.png", "/deck/numbers.json"):
        assert dash.deck_asset(bad) is None


def test_the_server_answers_localhost_only_serves_slides_and_saves_a_pass_and_a_recording(tmp_path, monkeypatch):
    monkeypatch.setattr(dash, "LOG", tmp_path / "log.csv")
    monkeypatch.setattr(dash, "REC_REPO", tmp_path / "repo")
    monkeypatch.setattr(dash, "REC_LOCAL", tmp_path / "local")
    server = ThreadingHTTPServer(("127.0.0.1", 0), dash.Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    port = server.server_address[1]
    try:
        def call(method, path, body=None, host="127.0.0.1", ctype="application/json"):
            conn = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
            data = json.dumps(body) if isinstance(body, (dict, list)) else body
            conn.request(method, path, body=data, headers={"Host": f"{host}:{port}", "Content-Type": ctype})
            response = conn.getresponse()
            return response.status, response.read()

        assert call("GET", "/")[0] == 200
        assert call("GET", "/", host="evil.example")[0] == 400
        assert call("GET", "/api/plan")[0] == 200
        assert call("GET", "/slide/5")[0] == 200 and call("GET", "/slide/99")[0] == 404
        assert call("GET", "/deck/style.css")[0] == 200 and call("GET", "/deck/img/../slides.html")[0] == 404
        assert call("POST", "/api/pass", {"pass": 1, "rows": [{"section": "A", "planned": 1, "actual": 1.5, "note": ""}]})[0] == 200
        assert (tmp_path / "log.csv").exists()
        assert call("POST", "/api/pass", {"nonsense": True})[0] == 400
        assert call("POST", "/api/recording?pass=1&seconds=60", b"abc", ctype="video/webm")[0] == 200
        assert list((tmp_path / "local").glob("*.webm")) and list((tmp_path / "repo").glob("*.webm"))
        assert call("POST", "/api/recording?pass=1", b"abc", ctype="text/plain")[0] == 400
        assert call("POST", "/other", {})[0] == 400
    finally:
        server.shutdown()
        server.server_close()
