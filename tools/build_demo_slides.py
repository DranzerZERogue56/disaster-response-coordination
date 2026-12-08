#!/usr/bin/env python3
"""build_demo_slides.py - write docs/presentation/Demo-Slides/index.html, an offline copy of the presenter dashboard.

    python tools/build_demo_slides.py            # (re)write the folder
    python tools/build_demo_slides.py OUTDIR     # write somewhere else (the tests do)

The page shows the 18 real slides on a stage with the presenter's notes beside them (the key line, what to cover, the
talking points, the demo steps, the ten questions). It is ONE file: the slides, the style sheet and the images are inside
it, so it opens by double-click with no server and no network (it is a recording-safe copy for the room machine, and for a
grader). It has no timers and no recorder: those need the live dashboard (`python tools/presenter_dashboard.py`).
Space or the right arrow moves to the next slide; Backspace or the left arrow goes back.
"""
import base64
import json
import re
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import presenter_dashboard as pd  # noqa: E402

ROOT = pd.ROOT
OUT_DEFAULT = ROOT / "docs" / "presentation" / "Demo-Slides"
MIME = {"png": "image/png", "jpg": "image/jpeg", "svg": "image/svg+xml"}


def inline_slide(number):
    """One slide as a complete HTML document with its style sheet and images inside it."""
    html = pd.slide_html(number)
    if html is None:
        raise ValueError(f"no slide {number}")
    css = (pd.DECK / "style.css").read_text(encoding="utf-8")
    html = html.replace('<link rel="stylesheet" href="/deck/style.css">', "<style>" + css + "</style>")

    def to_data_uri(match):
        name = match.group(1)
        data = base64.b64encode((pd.DECK / "img" / name).read_bytes()).decode("ascii")
        return f'src="data:{MIME[name.rsplit(".", 1)[1]]};base64,{data}"'

    return re.sub(r'src="/deck/img/([A-Za-z0-9._-]+)"', to_data_uri, html)


PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Demo-Slides: the presenter dashboard, offline copy</title>
<style>
 :root { color-scheme: dark; }
 * { box-sizing: border-box; }
 body { margin:0; font-family: "Segoe UI", Arial, sans-serif; background:#0b1220; color:#e8eef7; }
 header { display:flex; gap:16px; align-items:center; padding:8px 16px; background:#101a2e; border-bottom:1px solid #263349; flex-wrap:wrap; }
 header h1 { font-size:18px; margin:0; color:#7dd3fc; }
 .muted { color:#9fb0c7; }
 main { display:grid; grid-template-columns: minmax(0, 1.25fr) minmax(360px, 1fr); gap:14px; padding:12px 14px; height: calc(100vh - 50px); }
 #left { min-width:0; display:flex; flex-direction:column; gap:8px; }
 #stage { position:relative; width:100%; background:#000; border:1px solid #263349; border-radius:6px; overflow:hidden; flex:0 0 auto; }
 #frame { position:absolute; left:0; top:0; width:1280px; height:720px; border:0; transform-origin: 0 0; background:#0b1220; }
 #strip { display:flex; gap:4px; flex-wrap:wrap; }
 button { font:inherit; padding:3px 9px; font-size:13px; border-radius:8px; border:1px solid #38bdf8; background:#0f2740; color:#e8eef7; cursor:pointer; }
 #strip button.cur { background:#0369a1; border-color:#e8eef7; }
 #strip button.bp { border-style:dashed; }
 #notes { overflow:auto; padding-right:6px; }
 #notes h2 { font-size:19px; margin:0 0 6px 0; color:#7dd3fc; }
 #notes h3 { font-size:14px; margin:12px 0 4px 0; color:#9fb0c7; text-transform:uppercase; letter-spacing:.04em; }
 .key { font-size:21px; line-height:1.3; color:#fff; background:#12223a; border-left:5px solid #7dd3fc; padding:10px 14px; border-radius:6px; }
 .tag { display:inline-block; padding:0 8px; border-radius:10px; font-size:12px; border:1px solid #38bdf8; margin-left:6px; }
 ul { margin:4px 0; padding-left:20px; } li { margin-bottom:5px; font-size:16px; }
 table { border-collapse:collapse; width:100%; font-size:14px; } th,td { text-align:left; padding:4px 6px; border-bottom:1px solid #263349; vertical-align:top; } th { color:#7dd3fc; }
 .reveal { color:#7dd3fc; cursor:pointer; } .answer { display:none; } .answer.show { display:table-row; }
 .src { font-size:13px; color:#9fb0c7; }
</style></head><body>
<header>
  <h1>Demo-Slides</h1>
  <span class="muted">Offline copy of the presenter dashboard, built __BUILT__ from the repository's talk files. No server, no network. Space or Right arrow: next &middot; Backspace or Left arrow: back.</span>
</header>
<main>
  <div id="left">
    <div id="stage"><iframe id="frame" title="slide" sandbox="" srcdoc=""></iframe></div>
    <div id="strip"></div>
  </div>
  <div id="notes"></div>
</main>
<script id="plan" type="application/json">__PLAN__</script>
<script id="slidehtml" type="application/json">__SLIDES__</script>
<script>
const $ = (id) => document.getElementById(id);
const esc = (t) => String(t == null ? '' : t).replace(/\*\*/g, '').replace(/`/g, '').replace(/[&<>]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
const fmt = (s) => { s = Math.max(0, s); return `${Math.floor(s/60)}:${String(Math.floor(s%60)).padStart(2,'0')}`; };
const plan = JSON.parse($('plan').textContent);
const html = JSON.parse($('slidehtml').textContent);
const slides = plan.slides.slice().sort((a, b) => a.n - b.n);
let idx = 0;
const secOf = (n) => plan.sections.find(s => s.n === n);
function fit() { const w = $('stage').clientWidth; $('frame').style.transform = `scale(${w/1280})`; $('stage').style.height = (w*9/16) + 'px'; }
window.addEventListener('resize', fit);
function show(i) {
  if (i < 0 || i >= slides.length) return;
  idx = i; $('frame').srcdoc = html[String(slides[i].n)];
  renderStrip(); renderNotes();
}
function renderStrip() {
  $('strip').innerHTML = slides.map((s, i) => `<button data-i="${i}" class="${i===idx?'cur':''} ${s.n>plan.lastPassSlide?'bp':''}" title="${esc(s.says)}">${s.n>plan.lastPassSlide?'BP '+s.n:s.n}</button>`).join('');
  document.querySelectorAll('#strip button').forEach(b => b.onclick = () => show(+b.dataset.i));
}
function renderNotes() {
  const s = slides[idx], sec = secOf(s.section) || secOf(10);
  let h = `<h2>Slide ${s.n}: ${esc(sec ? sec.n + '. ' + sec.name : 'Back-pocket')}<span class="tag">${sec ? sec.planned + ' min' : ''}</span><span class="tag">${s.plannedSec ? 'slide target ' + fmt(s.plannedSec) : 'back-pocket'}</span></h2>`;
  if (sec) h += `<div class="muted">Say this even if you are behind:</div><div class="key">${esc(sec.key)}</div>`;
  h += `<h3>On this slide</h3><div>${esc(s.says)}</div><h3>What to cover</h3><div>${esc(s.words)}</div>`;
  h += `<h3>Extra details to talk about</h3>` + (s.points.length ? `<ul>${s.points.map(p => `<li>${esc(p)}</li>`).join('')}</ul>` : `<div class="muted">No talking points written for this slide.</div>`);
  h += `<div class="src">Source: ${esc(s.source)}</div>`;
  if (s.n === 8 && sec && sec.steps.length) h += `<h3>The six demo steps</h3><table><tr><th>#</th><th>Do</th><th>Expect</th><th>Sec</th><th>For</th></tr>${sec.steps.map(t => `<tr><td>${esc(t.n)}</td><td>${esc(t.do)}</td><td>${esc(t.expect)}</td><td>${esc(t.sec)}</td><td>${esc(t.req)}</td></tr>`).join('')}</table>`;
  if (s.n === 14 && sec && sec.qa.length) h += `<h3>The ten questions (click one for the draft answer)</h3><table>${sec.qa.map((q, i) => `<tr class="q" data-q="${i}"><td>${esc(q.n)}</td><td class="reveal">${esc(q.q)}</td><td>${esc(q.pointer)}</td></tr><tr class="answer" id="a${i}"><td></td><td colspan="2"><b>Answer:</b> ${esc(q.a)}</td></tr>`).join('')}</table>`;
  const nxt = slides[idx + 1];
  if (nxt) h += `<h3>Next</h3><div class="muted">Slide ${nxt.n}: ${esc(nxt.says)}</div>`;
  $('notes').innerHTML = h;
  document.querySelectorAll('tr.q').forEach(el => el.onclick = () => $('a' + el.dataset.q).classList.toggle('show'));
}
document.addEventListener('keydown', (e) => {
  if (e.code === 'Space' || e.key === 'ArrowRight') { e.preventDefault(); show(idx + 1); }
  else if (e.key === 'Backspace' || e.key === 'ArrowLeft') { e.preventDefault(); show(idx - 1); }
});
show(0); fit();
</script></body></html>
"""


def safe_json(obj):
    """JSON for a <script type=application/json> block: nothing in it can close the tag or start a comment."""
    return json.dumps(obj, ensure_ascii=True).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")


def build(out_dir=None):
    out = Path(out_dir) if out_dir else OUT_DEFAULT
    out.mkdir(parents=True, exist_ok=True)
    plan = pd.build_plan()
    plan["nextPass"] = 0  # a rehearsal counter means nothing in the offline copy
    count = len(plan["slides"])
    slides = {str(n): inline_slide(n) for n in range(1, count + 1)}
    page = PAGE.replace("__BUILT__", date.today().isoformat()).replace("__PLAN__", safe_json(plan)).replace("__SLIDES__", safe_json(slides))
    (out / "index.html").write_text(page, encoding="utf-8")
    (out / "README.md").write_text(
        "# Demo-Slides\n\n"
        "An offline copy of the presenter dashboard (`tools/presenter_dashboard.py`): the 18 real slides with the presenter's notes beside them. "
        "Open `index.html` by double-click; it needs no server and no network. Space or the right arrow moves to the next slide, Backspace or the left arrow goes back.\n\n"
        "It is generated, not typed: `python tools/build_demo_slides.py` rewrites it from `docs/presentation/deck-src/`, `run-sheet.md`, `deck-outline.md`, `demo-script.md`, `qa-prep.md` and `talking-points.md`, so rebuild it after any of those change. "
        "It has no timers and no recorder; those are in the live dashboard (`python tools/presenter_dashboard.py`).\n",
        encoding="utf-8",
    )
    return out / "index.html", count


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else None
    path, n = build(target)
    print(f"wrote {path} ({path.stat().st_size // 1024} KB, {n} slides)")
