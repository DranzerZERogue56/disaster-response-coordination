#!/usr/bin/env python3
"""presenter_dashboard.py - a localhost dashboard for rehearsing the 30-minute talk (Milestone 15).

    python tools/presenter_dashboard.py            # serves http://127.0.0.1:8765 until you press Ctrl+C
    python tools/presenter_dashboard.py --port 8770

It shows, section by section, what you must cover: the key line, the slides, what each slide says and what to say about it
(from docs/presentation/run-sheet.md and deck-outline.md), the six demo steps (demo-script.md) and the ten questions with their
one-sentence answers (qa-prep.md). A stopwatch times each section against its planned minutes; when a pass ends, the real times are
appended to docs/presentation/rehearsal-log.csv (pass,section,planned_min,actual_min,note), the same file tools/rehearse.py and
tools/pace.py use. Nothing is recorded but the clock: no microphone, no camera. It listens on this machine only (127.0.0.1) and
refuses requests whose Host header is not localhost.
"""
import csv
import json
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PRES = ROOT / "docs" / "presentation"
LOG = PRES / "rehearsal-log.csv"
HEADER = ["pass", "section", "planned_min", "actual_min", "note"]
ALLOWED_HOSTS = {"127.0.0.1", "localhost"}


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def table_rows(text, first_cell=r"\d+"):
    return [cells(line) for line in text.splitlines() if re.match(rf"\|\s*{first_cell}\s*\|", line)]


def build_plan(pres=PRES):
    run = (pres / "run-sheet.md").read_text(encoding="utf-8")
    outline = (pres / "deck-outline.md").read_text(encoding="utf-8")
    demo = (pres / "demo-script.md").read_text(encoding="utf-8")
    qa = (pres / "qa-prep.md").read_text(encoding="utf-8")
    sections = []
    for row in table_rows(run):
        number, name, minutes, cumulative, slides, key, behind = row[:7]
        sections.append({"n": int(number), "name": name, "planned": float(minutes), "cum": cumulative, "slides": slides, "key": key, "behind": behind, "cover": [], "steps": [], "qa": []})
    by_number = {s["n"]: s for s in sections}
    for row in table_rows(outline):
        slide, section, says, source, words = row[:5]
        match = re.match(r"(\d+)\s", section)
        if match and int(match.group(1)) in by_number:
            by_number[int(match.group(1))]["cover"].append({"slide": slide, "says": says, "words": words, "source": source})
    back = [{"slide": r[0], "says": r[2], "words": r[4], "source": r[3]} for r in table_rows(outline) if r[1].lower().startswith("back-pocket")]
    step_part = demo.split("## Step table", 1)[-1].split("## The failure protocol", 1)[0]
    for row in table_rows(step_part):
        if 1 <= int(row[0]) <= 7 and len(row) >= 6 and 6 in by_number:
            by_number[6]["steps"].append({"n": row[0], "do": row[1], "expect": row[2], "sec": row[3], "req": row[4], "fail": row[5]})
    for row in table_rows(qa):
        if 10 in by_number and len(row) >= 4:
            by_number[10]["qa"].append({"n": row[0], "q": row[1], "a": row[2], "pointer": row[3]})
    return {"sections": sections, "backpocket": back, "totalPlanned": round(sum(s["planned"] for s in sections), 2), "nextPass": next_pass(LOG)}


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


PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Presenter dashboard</title>
<style>
 :root { color-scheme: dark; }
 body { margin:0; font-family: "Segoe UI", Arial, sans-serif; background:#0b1220; color:#e8eef7; }
 header { display:flex; gap:24px; align-items:center; padding:12px 20px; background:#101a2e; border-bottom:1px solid #263349; flex-wrap:wrap; }
 header h1 { font-size:20px; margin:0; color:#7dd3fc; }
 .clock { font-size:30px; font-variant-numeric:tabular-nums; }
 .muted { color:#9fb0c7; }
 button { font:inherit; padding:8px 16px; border-radius:8px; border:1px solid #38bdf8; background:#0f2740; color:#e8eef7; cursor:pointer; }
 button.primary { background:#0369a1; }
 button:disabled { opacity:.4; cursor:default; }
 main { display:grid; grid-template-columns: 330px 1fr; min-height: calc(100vh - 70px); }
 nav { border-right:1px solid #263349; padding:10px; overflow:auto; }
 .item { padding:8px 10px; border-radius:8px; margin-bottom:6px; border:1px solid transparent; cursor:pointer; }
 .item.current { border-color:#7dd3fc; background:#12223a; }
 .item.done { opacity:.75; }
 .item .t { display:flex; justify-content:space-between; font-size:15px; }
 .ok { color:#86efac; } .warn { color:#fbbf24; } .bad { color:#f87171; }
 section.panel { padding:20px 28px; overflow:auto; }
 .key { font-size:30px; line-height:1.3; color:#fff; background:#12223a; border-left:6px solid #7dd3fc; padding:14px 18px; border-radius:8px; margin:10px 0 18px; }
 table { border-collapse:collapse; width:100%; margin-bottom:18px; }
 th, td { text-align:left; padding:8px 10px; border-bottom:1px solid #263349; vertical-align:top; font-size:16px; }
 th { color:#7dd3fc; }
 .tag { display:inline-block; padding:1px 8px; border-radius:10px; font-size:13px; border:1px solid #38bdf8; margin-left:8px; }
 .reveal { color:#7dd3fc; cursor:pointer; }
 .answer { display:none; }
 .answer.show { display:table-row; }
 textarea, input[type=text] { width:100%; background:#0f1a2e; color:#e8eef7; border:1px solid #263349; border-radius:6px; padding:6px; font:inherit; }
 .big { font-size:20px; }
</style></head><body>
<header>
  <h1>Presenter dashboard</h1>
  <div><span class="muted">Pass</span> <span id="passNo" class="big">1</span></div>
  <div><span class="muted">Total</span> <span id="total" class="clock">0:00</span> <span class="muted">/ <span id="planTotal"></span></span></div>
  <div><span class="muted">Section</span> <span id="secClock" class="clock">0:00</span> <span class="muted">/ <span id="secPlan"></span></span></div>
  <button id="start" class="primary">Start pass (S)</button>
  <button id="next" disabled>Next section (Space)</button>
  <button id="abort" disabled>Abort (Esc)</button>
  <span id="msg" class="muted"></span>
</header>
<main>
  <nav id="nav"></nav>
  <section class="panel" id="panel"></section>
</main>
<script>
let plan, run = null, viewIdx = 0, timer = null;
const $ = (id) => document.getElementById(id);
const fmt = (s) => `${Math.floor(s/60)}:${String(Math.floor(s%60)).padStart(2,'0')}`;
const esc = (t) => String(t).replace(/\*\*/g, '').replace(/`/g, '').replace(/[&<>]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
async function load() {
  plan = await (await fetch('/api/plan')).json();
  $('passNo').textContent = plan.nextPass; $('planTotal').textContent = fmt(plan.totalPlanned*60);
  render();
}
function render() {
  const cur = run ? run.idx : viewIdx;
  $('nav').innerHTML = plan.sections.map((s, i) => {
    let state = '', time = `${s.planned} min`;
    if (run && i < run.idx) { const a = run.rows[i].actual; const over = a/60 > s.planned*1.25; state = 'done'; time = `<span class="${over?'bad':a/60>s.planned?'warn':'ok'}">${fmt(a)}</span> / ${s.planned} min`; }
    return `<div class="item ${i===cur?'current':''} ${state}" data-i="${i}"><div class="t"><b>${s.n}. ${esc(s.name)}</b><span>${time}</span></div><div class="muted" style="font-size:13px">slides ${esc(s.slides)} &middot; ${esc(s.behind)}</div></div>`;
  }).join('');
  document.querySelectorAll('.item').forEach(el => el.onclick = () => { if (!run) { viewIdx = +el.dataset.i; render(); } });
  const s = plan.sections[cur];
  let h = `<h2>${s.n}. ${esc(s.name)} <span class="tag">${s.planned} min</span><span class="tag">slides ${esc(s.slides)}</span><span class="tag">${esc(s.behind)} if behind</span></h2>`;
  h += `<div class="muted">Say this even if you are behind:</div><div class="key">${esc(s.key)}</div>`;
  if (s.cover.length) {
    h += `<h3>What each slide says, and what to cover</h3><table><tr><th>Slide</th><th>On the slide</th><th>Cover</th></tr>` + s.cover.map(c => `<tr><td>${esc(c.slide)}</td><td>${esc(c.says)}</td><td>${esc(c.words)}<div class="muted" style="font-size:13px">Source: ${esc(c.source)}</div></td></tr>`).join('') + `</table>`;
  }
  if (s.steps.length) {
    h += `<h3>The six demo steps</h3><table><tr><th>#</th><th>Do exactly this</th><th>Expect exactly this</th><th>Sec</th><th>Satisfies</th></tr>` + s.steps.map(t => `<tr><td>${esc(t.n)}</td><td>${esc(t.do)}</td><td>${esc(t.expect)}</td><td>${esc(t.sec)}</td><td>${esc(t.req)}</td></tr>`).join('') + `</table><p class="muted">If a step fails: one retry, then the recording at the written timestamp. Never debug on stage.</p>`;
  }
  if (s.qa.length) {
    h += `<h3>The ten questions (click a question to show the one-sentence answer)</h3><table><tr><th>#</th><th>Question</th><th>Evidence</th></tr>` + s.qa.map((q, i) => `<tr class="q" data-q="${i}"><td>${esc(q.n)}</td><td class="reveal">${esc(q.q)}</td><td>${esc(q.pointer)}</td></tr><tr class="answer" id="a${i}"><td></td><td colspan="2"><b>Answer (draft):</b> ${esc(q.a)}</td></tr>`).join('') + `</table>`;
  }
  if (s.n === 10) {
    h += `<h3>Back-pocket slides (15 to 18)</h3><table><tr><th>Slide</th><th>On the slide</th><th>For</th></tr>` + plan.backpocket.map(b => `<tr><td>${esc(b.slide)}</td><td>${esc(b.says)}</td><td>${esc(b.words)}</td></tr>`).join('') + `</table>`;
  }
  if (run && run.finished) {
    h = `<h2>Pass ${run.pass} finished</h2><p>Total ${fmt(run.rows.reduce((a, r) => a + r.actual, 0))} against ${fmt(plan.totalPlanned*60)} planned. Add a one-line note per section if you want, then save.</p><table><tr><th>Section</th><th>Planned</th><th>Actual</th><th>Note</th></tr>` + run.rows.map((r, i) => { const over = r.actual/60 > r.planned*1.25; return `<tr><td>${esc(r.section)}</td><td>${r.planned} min</td><td class="${over?'bad':r.actual/60>r.planned?'warn':'ok'}">${fmt(r.actual)}</td><td><input type="text" id="note${i}" placeholder="what happened, what to cut"></td></tr>`; }).join('') + `</table><button class="primary" id="save">Save to rehearsal-log.csv</button> <button id="discard">Discard</button>`;
  }
  $('panel').innerHTML = h;
  document.querySelectorAll('tr.q').forEach(el => el.onclick = () => $('a'+el.dataset.q).classList.toggle('show'));
  if ($('save')) { $('save').onclick = save; $('discard').onclick = () => { run = null; $('start').disabled = false; render(); }; }
}
function tick() {
  if (!run || run.finished) return;
  const now = performance.now()/1000;
  $('total').textContent = fmt(now - run.t0);
  const sec = now - run.tSec; $('secClock').textContent = fmt(sec);
  const s = plan.sections[run.idx]; $('secPlan').textContent = fmt(s.planned*60);
  $('secClock').className = 'clock ' + (sec/60 > s.planned*1.25 ? 'bad' : sec/60 > s.planned ? 'warn' : 'ok');
}
function start() {
  const now = performance.now()/1000;
  run = { pass: plan.nextPass, idx: 0, t0: now, tSec: now, rows: [], finished: false };
  $('start').disabled = true; $('next').disabled = false; $('abort').disabled = false; $('msg').textContent = 'Running. Press Space at the end of each section.';
  clearInterval(timer); timer = setInterval(tick, 250); render();
}
function next() {
  if (!run || run.finished) return;
  const now = performance.now()/1000; const s = plan.sections[run.idx];
  run.rows.push({ section: s.name, planned: s.planned, actual: now - run.tSec });
  run.tSec = now; run.idx += 1;
  if (run.idx >= plan.sections.length) { run.finished = true; clearInterval(timer); $('next').disabled = true; $('abort').disabled = true; $('msg').textContent = 'Pass finished.'; }
  render();
}
function abort() { run = null; clearInterval(timer); $('start').disabled = false; $('next').disabled = true; $('abort').disabled = true; $('msg').textContent = 'Pass discarded.'; $('total').textContent = '0:00'; $('secClock').textContent = '0:00'; render(); }
async function save() {
  const rows = run.rows.map((r, i) => ({ ...r, actual: r.actual/60, note: $('note'+i).value }));
  const res = await (await fetch('/api/pass', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ pass: run.pass, rows }) })).json();
  $('msg').textContent = res.ok ? `Saved pass ${res.pass} (${res.rows} rows) to rehearsal-log.csv` : 'Save failed';
  run = null; $('start').disabled = false; await load();
}
$('start').onclick = start; $('next').onclick = next; $('abort').onclick = abort;
document.addEventListener('keydown', (e) => {
  if (e.target.tagName === 'INPUT') return;
  if (e.code === 'Space') { e.preventDefault(); if (run && !run.finished) next(); }
  if (e.key === 's' && !run) start();
  if (e.key === 'Escape' && run) abort();
});
load();
</script></body></html>
"""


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

    def do_GET(self):  # noqa: N802
        if not self._host_ok():
            return self._send(400, "bad host", "text/plain")
        if self.path in ("/", "/index.html"):
            return self._send(200, PAGE, "text/html; charset=utf-8")
        if self.path == "/api/plan":
            return self._send(200, json.dumps(build_plan()), "application/json")
        return self._send(404, "not found", "text/plain")

    def do_POST(self):  # noqa: N802
        if not self._host_ok() or self.path != "/api/pass" or "application/json" not in (self.headers.get("Content-Type") or ""):
            return self._send(400, "bad request", "text/plain")
        length = int(self.headers.get("Content-Length") or 0)
        if length > 100_000:
            return self._send(413, "too large", "text/plain")
        try:
            return self._send(200, json.dumps(append_pass(json.loads(self.rfile.read(length)), LOG)), "application/json")
        except (ValueError, KeyError, TypeError):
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
