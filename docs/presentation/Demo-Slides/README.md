# Demo-Slides

An offline copy of the presenter dashboard (`tools/presenter_dashboard.py`): the 18 real slides with the presenter's notes beside them. Open `index.html` by double-click; it needs no server and no network. Space or the right arrow moves to the next slide, Backspace or the left arrow goes back.

It is generated, not typed: `python tools/build_demo_slides.py` rewrites it from `docs/presentation/deck-src/`, `run-sheet.md`, `deck-outline.md`, `demo-script.md`, `qa-prep.md` and `talking-points.md`, so rebuild it after any of those change. It has no timers and no recorder; those are in the live dashboard (`python tools/presenter_dashboard.py`).
