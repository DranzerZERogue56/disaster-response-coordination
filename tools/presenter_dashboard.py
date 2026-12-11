#!/usr/bin/env python3
"""presenter_dashboard.py - the presenter "backboard" for rehearsing the 30-minute talk (Milestone 15).

    python tools/presenter_dashboard.py            # serves http://127.0.0.1:8765 until you press Ctrl+C
    python tools/presenter_dashboard.py --port 8770

The page shows your real deck on a stage (the slides built from docs/presentation/deck-src/) with a notes panel beside it: the
key line for the section, what the slide says, what to cover, drafted talking points (docs/presentation/talking-points.md) and the
sources. Space moves to the next slide, Backspace to the previous one. A pass times each section against the run sheet (the slide
time is the section's time split evenly), warns when you run over and shows the run sheet's cut order.
Start a pass and the browser (Chrome) records ONLY the slide stage, like a presenter view, plus your voice; the notes panel stays
out of the recording. At the end the real section times are appended to docs/presentation/rehearsal-log.csv
(pass,section,planned_min,actual_min,note) and the recording is saved to docs/presentation/rehearsals/ and to
~/Videos/Capstone Rehearsals/ (the repository copies are git-ignored: they are large; commit one only if it is under 100 MB).
It listens on this machine only (127.0.0.1) and refuses requests whose Host header is not localhost.
"""
import csv
import json
import re
import sys
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PRES = ROOT / "docs" / "presentation"
DECK = PRES / "deck-src"
LOG = PRES / "rehearsal-log.csv"
REC_REPO = PRES / "rehearsals"
REC_LOCAL = Path.home() / "Videos" / "Capstone Rehearsals"
PAGE_FILE = Path(__file__).resolve().parent / "presenter_dashboard.html"
DEMO_VIDEO = PRES / "demo-fallback.mp4"
DEMO_CAPTIONS = PRES / "demo-fallback.srt"
HEADER = ["pass", "section", "planned_min", "actual_min", "note"]
ALLOWED_HOSTS = {"127.0.0.1", "localhost"}
MAX_RECORDING_BYTES = 600 * 1024 * 1024
LAST_PASS_SLIDE = 14  # slides 1 to 14 are the timed talk; 15 to 18 are back-pocket


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def table_rows(text, first_cell=r"\d+"):
    return [cells(line) for line in text.splitlines() if re.match(rf"\|\s*{first_cell}\s*\|", line)]


def talking_points(pres=PRES):
    path = pres / "talking-points.md"
    points, current = {}, None
    if not path.exists():
        return points
    for line in path.read_text(encoding="utf-8").splitlines():
        heading = re.match(r"## Slide (\d+)", line)
        if heading:
            current = int(heading.group(1))
            points[current] = []
        elif current and line.startswith("- "):
            points[current].append(line[2:].strip())
    return points


def build_plan(pres=PRES):
    run = (pres / "run-sheet.md").read_text(encoding="utf-8")
    outline = (pres / "deck-outline.md").read_text(encoding="utf-8")
    demo = (pres / "demo-script.md").read_text(encoding="utf-8")
    qa = (pres / "qa-prep.md").read_text(encoding="utf-8")
    points = talking_points(pres)
    sections = []
    for row in table_rows(run):
        number, name, minutes, cumulative, slides, key, behind = row[:7]
        sections.append({"n": int(number), "name": name, "planned": float(minutes), "cum": cumulative, "slides": slides, "key": key, "behind": behind, "cover": [], "steps": [], "qa": []})
    by_number = {s["n"]: s for s in sections}
    slides = []
    for row in table_rows(outline):
        slide, section, says, source, words = row[:5]
        match = re.match(r"(\d+)\s", section)
        number = int(slide)
        entry = {"n": number, "section": int(match.group(1)) if match else None, "says": says, "words": words, "source": source, "points": points.get(number, []), "plannedSec": 0}
        slides.append(entry)
        if match and int(match.group(1)) in by_number:
            by_number[int(match.group(1))]["cover"].append(entry)
    for section in sections:
        mine = [s for s in slides if s["section"] == section["n"]]
        for entry in mine:
            entry["plannedSec"] = round(section["planned"] * 60 / len(mine))
    step_part = demo.split("## Step table", 1)[-1].split("## The failure protocol", 1)[0]
    for row in table_rows(step_part):
        if 1 <= int(row[0]) <= 7 and len(row) >= 6 and 6 in by_number:
            by_number[6]["steps"].append({"n": row[0], "do": row[1], "expect": row[2], "sec": row[3], "req": row[4], "fail": row[5]})
    for row in table_rows(qa):
        if 10 in by_number and len(row) >= 4:
            by_number[10]["qa"].append({"n": row[0], "q": row[1], "a": row[2], "pointer": row[3]})
    cut_text = run.split("## If running behind, cut in this order", 1)[-1].split("## Status", 1)[0]
    cut = [re.sub(r"^\d\.\s*", "", line.strip()) for line in cut_text.splitlines() if re.match(r"\d\.", line.strip())]
    return {"sections": sections, "slides": slides, "demo": demo_info(by_number.get(6, {}).get("steps", []), pres), "cutOrder": cut, "totalPlanned": round(sum(s["planned"] for s in sections), 2), "nextPass": next_pass(LOG), "lastPassSlide": LAST_PASS_SLIDE}


def demo_info(steps, pres=PRES):
    """The recorded demo: is the file there, and where does each step start (the first m:ss in the step's failure column)."""
    found = []
    for step in steps:
        match = re.search(r"(\d+):(\d{2})", step.get("fail", ""))
        if match:
            found.append({"n": int(step["n"]), "start": int(match.group(1)) * 60 + int(match.group(2))})
    notes_path = pres / "demo-annotations.json"
    annotations = json.loads(notes_path.read_text(encoding="utf-8")) if notes_path.is_file() else []
    return {"available": (pres / "demo-fallback.mp4").is_file(), "steps": found, "annotations": annotations}


def srt_to_vtt(text):
    """The captions file the recording was made with, as WebVTT (a browser's <track> needs that form)."""
    body = re.sub(r"(\d\d:\d\d:\d\d),(\d{3})", r"\1.\2", text.replace("\r\n", "\n"))
    return "WEBVTT\n\n" + body


def byte_range(header, size):
    """Parse one `Range: bytes=a-b` header into (start, end), or None when it is absent, malformed or outside the file."""
    match = re.fullmatch(r"bytes=(\d*)-(\d*)", (header or "").strip())
    if not match or not (match.group(1) or match.group(2)):
        return None
    if match.group(1):
        start = int(match.group(1))
        end = int(match.group(2)) if match.group(2) else size - 1
    else:  # the last N bytes
        start, end = max(0, size - int(match.group(2))), size - 1
    end = min(end, size - 1)
    return (start, end) if 0 <= start <= end else None


def next_pass(path=None):
    path = LOG if path is None else path
    if not Path(path).exists():
        return 1
    passes = [int(r[0]) for r in csv.reader(Path(path).open(encoding="utf-8")) if r and r[0].isdigit()]
    return max(passes, default=0) + 1


def append_pass(payload, path=None):
    path = LOG if path is None else path
    rows = []
    number = int(payload["pass"])
    for item in payload["rows"]:
        note = str(item.get("note", "")).replace(",", ";").replace("\n", " ")[:200]
        rows.append([number, str(item["section"]), float(item["planned"]), round(float(item["actual"]), 2), note])
    path = Path(path)
    new = not path.exists() or path.stat().st_size == 0
    with path.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        if new:
            writer.writerow(HEADER)
        writer.writerows(rows)
    return {"ok": True, "pass": number, "rows": len(rows), "file": str(path)}


def save_recording(data, number, seconds, repo_dir=None, local_dir=None, now=None):
    """Write the recording to the repository folder and to the local folder; list it in rehearsals/recordings.md."""
    repo_dir = REC_REPO if repo_dir is None else Path(repo_dir)
    local_dir = REC_LOCAL if local_dir is None else Path(local_dir)
    stamp = (now or datetime.now()).strftime("%Y%m%d-%H%M%S")
    name = f"rehearsal-pass-{int(number)}-{stamp}.webm"
    saved = []
    for folder in (repo_dir, local_dir):
        folder.mkdir(parents=True, exist_ok=True)
        (folder / name).write_bytes(data)
        saved.append(str(folder / name))
    index = repo_dir / "recordings.md"
    if not index.exists():
        index.write_text("# Rehearsal recordings\n\nWritten by `tools/presenter_dashboard.py`. The video files are git-ignored (they are large); the copies are in this folder and in `~/Videos/Capstone Rehearsals/`.\n\n| Pass | File | Length (s) | Size (MB) | Local copy |\n|---|---|---:|---:|---|\n", encoding="utf-8")
    with index.open("a", encoding="utf-8") as handle:
        handle.write(f"| {int(number)} | `{name}` | {int(seconds)} | {len(data) / 1048576:.1f} | `{local_dir / name}` |\n")
    return {"ok": True, "pass": int(number), "files": saved, "megabytes": round(len(data) / 1048576, 1)}


def filled_deck():
    html = (DECK / "slides.html").read_text(encoding="utf-8")
    numbers = json.loads((DECK / "numbers.json").read_text(encoding="utf-8"))
    for key, value in numbers.items():
        html = html.replace("{{" + key + "}}", str(value))
    return html.replace('src="img/', 'src="/deck/img/')


def slide_html(number):
    sections = re.findall(r'<section class="slide".*?</section>', filled_deck(), flags=re.S)
    if not 1 <= number <= len(sections):
        return None
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8"><link rel="stylesheet" href="/deck/style.css">'
            "<style>html,body{margin:0;background:#0b1220;overflow:hidden}.slide{page-break-after:auto}</style></head><body>" + sections[number - 1] + "</body></html>")


def deck_asset(path):
    """Only style.css and files directly inside deck-src/img/ are served; nothing else, no path tricks."""
    if path == "/deck/style.css":
        return DECK / "style.css", "text/css"
    match = re.fullmatch(r"/deck/img/([A-Za-z0-9._-]+\.(png|jpg|svg))", path)
    if match and (DECK / "img" / match.group(1)).is_file():
        return DECK / "img" / match.group(1), {"png": "image/png", "jpg": "image/jpeg", "svg": "image/svg+xml"}[match.group(2)]
    return None


class Handler(BaseHTTPRequestHandler):
    def _host_ok(self):
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0].strip("[]")
        return host in ALLOWED_HOSTS

    def _send(self, status, body, content_type):
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)

    def _send_video(self, path):
        """The recording, with Range support so the browser can seek to a step. Only this one file is ever served from here."""
        size = path.stat().st_size
        wanted = byte_range(self.headers.get("Range"), size)
        start, end = wanted if wanted else (0, size - 1)
        with path.open("rb") as handle:
            handle.seek(start)
            data = handle.read(end - start + 1)
        self.send_response(206 if wanted else 200)
        self.send_header("Content-Type", "video/mp4")
        self.send_header("Accept-Ranges", "bytes")
        if wanted:
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):  # noqa: N802
        if not self._host_ok():
            return self._send(400, "bad host", "text/plain")
        path = self.path.split("?", 1)[0]
        if path in ("/", "/index.html"):
            return self._send(200, PAGE_FILE.read_text(encoding="utf-8"), "text/html; charset=utf-8")
        if path == "/api/plan":
            return self._send(200, json.dumps(build_plan()), "application/json")
        match = re.fullmatch(r"/slide/(\d+)", path)
        if match:
            html = slide_html(int(match.group(1)))
            return self._send(200, html, "text/html; charset=utf-8") if html else self._send(404, "no such slide", "text/plain")
        if path == "/demo/demo-fallback.mp4" and DEMO_VIDEO.is_file():
            return self._send_video(DEMO_VIDEO)
        if path == "/demo/demo-fallback.vtt" and DEMO_CAPTIONS.is_file():
            return self._send(200, srt_to_vtt(DEMO_CAPTIONS.read_text(encoding="utf-8")), "text/vtt; charset=utf-8")
        asset = deck_asset(path)
        if asset:
            return self._send(200, asset[0].read_bytes(), asset[1])
        return self._send(404, "not found", "text/plain")

    def do_POST(self):  # noqa: N802
        if not self._host_ok():
            return self._send(400, "bad request", "text/plain")
        path, _, query = self.path.partition("?")
        length = int(self.headers.get("Content-Length") or 0)
        ctype = self.headers.get("Content-Type") or ""
        try:
            if path == "/api/pass" and "application/json" in ctype and length <= 100_000:
                return self._send(200, json.dumps(append_pass(json.loads(self.rfile.read(length)), LOG)), "application/json")
            if path == "/api/recording" and ctype.startswith("video/webm"):
                if length > MAX_RECORDING_BYTES:
                    return self._send(413, "too large", "text/plain")
                params = dict(part.split("=", 1) for part in query.split("&") if "=" in part)
                result = save_recording(self.rfile.read(length), int(params.get("pass", "0")), float(params.get("seconds", "0")))
                return self._send(200, json.dumps(result), "application/json")
        except (ValueError, KeyError, TypeError):
            pass
        return self._send(400, "bad request", "text/plain")

    def log_message(self, *args):
        pass


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    port = int(argv[argv.index("--port") + 1]) if "--port" in argv else 8765
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"Presenter dashboard: http://127.0.0.1:{port}   (Ctrl+C stops it; nothing leaves this machine)", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
