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


def test_the_plan_knows_the_recorded_demo_and_where_each_step_starts():
    demo = dash.build_plan()["demo"]
    assert demo["available"] is True
    assert [s["n"] for s in demo["steps"]] == [1, 2, 3, 4, 5, 6]
    assert [s["start"] for s in demo["steps"]] == sorted(s["start"] for s in demo["steps"])  # the cut points only go forward


def test_a_byte_range_is_read_safely():
    assert dash.byte_range("bytes=0-99", 1000) == (0, 99)
    assert dash.byte_range("bytes=900-", 1000) == (900, 999)
    assert dash.byte_range("bytes=-100", 1000) == (900, 999)
    assert dash.byte_range("bytes=0-99999", 1000) == (0, 999)
    for bad in (None, "", "bytes=", "bytes=-", "bytes=2000-", "bytes=50-10", "items=0-1", "bytes=0-1,5-9", "bytes=a-b"):
        assert dash.byte_range(bad, 1000) is None


def test_the_captions_are_served_as_webvtt():
    vtt = dash.srt_to_vtt("1\r\n00:00:00,000 --> 00:00:03,500\r\nHello\r\n")
    assert vtt.startswith("WEBVTT\n\n") and "00:00:00.000 --> 00:00:03.500" in vtt and "," not in vtt.split("\n")[3]


def test_the_server_plays_the_recording_with_ranges_and_serves_nothing_else_from_demo(tmp_path, monkeypatch):
    video = tmp_path / "demo.mp4"
    video.write_bytes(bytes(range(256)) * 4)
    monkeypatch.setattr(dash, "DEMO_VIDEO", video)
    monkeypatch.setattr(dash, "DEMO_CAPTIONS", tmp_path / "demo.srt")
    (tmp_path / "demo.srt").write_text("1\n00:00:00,000 --> 00:00:01,000\nHi\n", encoding="utf-8")
    server = ThreadingHTTPServer(("127.0.0.1", 0), dash.Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    port = server.server_address[1]
    try:
        def get(path, headers=None, host="127.0.0.1"):
            conn = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
            conn.request("GET", path, headers={"Host": f"{host}:{port}", **(headers or {})})
            response = conn.getresponse()
            return response.status, dict(response.getheaders()), response.read()

        status, headers, body = get("/demo/demo-fallback.mp4")
        assert status == 200 and headers["Content-Type"] == "video/mp4" and headers["Accept-Ranges"] == "bytes" and len(body) == 1024
        status, headers, body = get("/demo/demo-fallback.mp4", {"Range": "bytes=10-19"})
        assert status == 206 and headers["Content-Range"] == "bytes 10-19/1024" and body == bytes(range(10, 20))
        assert get("/demo/demo-fallback.mp4", host="evil.example")[0] == 400
        assert get("/demo/demo-fallback.vtt")[2].startswith(b"WEBVTT")
        for other in ("/demo/other.mp4", "/demo/../README.md", "/demo/"):
            assert get(other)[0] == 404
    finally:
        server.shutdown()
        server.server_close()


def test_the_page_has_a_play_demo_button_that_plays_inside_the_stage():
    page = dash.PAGE_FILE.read_text(encoding="utf-8")
    assert 'id="demoBtn"' in page and 'id="demoLayer"' in page and "/demo/demo-fallback.vtt" in page
    stage = page[page.index('<div id="stage">'):page.index('<div id="strip">')]
    assert 'id="demoLayer"' in stage, "the player must be inside the stage, or a stage-only recording would not show it"


def annotations():
    return json.loads((dash.PRES / "demo-annotations.json").read_text(encoding="utf-8"))


def test_the_demo_annotations_are_in_the_plan_and_cover_all_six_steps_in_order():
    plan_notes = dash.build_plan()["demo"]["annotations"]
    assert plan_notes == annotations() and len(plan_notes) >= 6
    assert sorted({a["step"] for a in plan_notes}) == [1, 2, 3, 4, 5, 6]
    starts = [a["t0"] for a in plan_notes]
    assert starts == sorted(starts)
    for before, after in zip(plan_notes, plan_notes[1:], strict=False):
        assert before["t1"] <= after["t0"], "two annotations must not be on screen at once"


def test_every_annotation_points_at_a_place_inside_the_picture_and_names_real_requirements():
    requirements = (dash.ROOT / "docs" / "requirements.md").read_text(encoding="utf-8")
    for a in annotations():
        assert 0 <= a["t0"] < a["t1"] <= 351, a  # the recording is 350.5 seconds long
        box = a["box"]
        assert 0 <= box["x"] and 0 <= box["y"] and box["w"] > 0 and box["h"] > 0
        assert box["x"] + box["w"] <= 100 and box["y"] + box["h"] <= 100, a
        assert a["title"].strip() and a["text"].strip()
        for requirement in [r.strip() for r in a["req"].split(",")]:
            assert f"{requirement}" in requirements, (a["step"], requirement)


def test_the_annotations_follow_the_step_times_written_in_the_demo_script():
    steps = {s["n"]: s["start"] for s in dash.build_plan()["demo"]["steps"]}
    for a in annotations():
        assert a["t0"] >= steps[a["step"]] - 1, a  # an annotation never appears before its own step starts
        later = [start for n, start in steps.items() if n > a["step"]]
        assert not later or a["t1"] <= min(later), a  # and never runs into the next step


def test_the_notes_panel_stays_out_of_the_stage_and_the_recording_shows_no_helper_controls():
    page = dash.PAGE_FILE.read_text(encoding="utf-8")
    stage = page[page.index('<div id="stage">'):page.index('<div id="strip">')]
    for needed in ('id="demoNotes"', 'id="demoSide"', 'id="demoVideoWrap"'):
        assert needed in stage, needed + " must be inside the stage, which is the only thing the recording captures"
    assert 'id="notes"' not in stage, "the presenter's own notes must never be inside the recorded stage"
    assert "body.recording #demoSteps" in page and "-webkit-media-controls" in page
    assert "CropTarget.fromElement($('stage'))" in page, "the recording is cropped to the stage element"
