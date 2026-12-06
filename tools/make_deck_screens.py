#!/usr/bin/env python3
"""make_deck_screens.py - take the console screenshots used in the Milestone 15 deck from a freshly seeded local app.

    python tools/make_deck_screens.py

Optional tool: it needs Playwright with Chromium (not in requirements*.txt), like tools/make_demo_gif.py. It builds a
throwaway database in a temp folder, creates a throwaway account, runs tools/demo_seed.py, starts the real app on
port 8099 with the sign-in on, signs in, takes the screenshots, and stops the app. Output: docs/presentation/deck-src/img/.
"""
import glob
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "presentation" / "deck-src" / "img"
PORT = 8099
BASE = f"http://127.0.0.1:{PORT}"


def project_python():
    for candidate in (ROOT / ".venv" / "Scripts" / "python.exe", ROOT / ".venv" / "bin" / "python"):
        if candidate.exists():
            return str(candidate)
    sys.exit("run ./script/setup first: the project's virtual environment (.venv) does not exist")


def run_py(py, code):
    return subprocess.run([py, "-c", code], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()  # noqa: S603


def main():
    from playwright.sync_api import sync_playwright

    py = project_python()
    tmp = Path(tempfile.mkdtemp(prefix="deck-screens-"))
    db = tmp / "demo.sqlite"
    conn = sqlite3.connect(db)
    for migration in sorted(glob.glob(str(ROOT / "migrations" / "*.sql"))):
        conn.executescript(Path(migration).read_text(encoding="utf-8"))
    conn.executescript((ROOT / "seed" / "iteration-1.sql").read_text(encoding="utf-8"))
    conn.close()
    account = json.loads(run_py(py, (
        "import json, sqlite3, sys; sys.path.insert(0, '.'); from src.auth.service import enrol; "
        f"c = sqlite3.connect(r'{db}'); c.row_factory = sqlite3.Row; a = enrol(c, 'demo-dispatcher', 'dispatcher'); "
        "print(json.dumps({'p': a['password'], 's': a['totp_secret']}))")).splitlines()[-1])
    env = {**os.environ, "DB_PATH": str(db), "AUTH_ENFORCED": "1", "PYTHONPATH": str(ROOT)}
    server = subprocess.Popen([py, "-m", "flask", "--app", "src.web_ui.app", "run", "--host", "127.0.0.1", "--port", str(PORT)], env=env, cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)  # noqa: S603
    OUT.mkdir(parents=True, exist_ok=True)
    try:
        for _ in range(60):
            try:
                urllib.request.urlopen(f"{BASE}/healthz", timeout=2)  # noqa: S310
                break
            except OSError:
                time.sleep(0.3)
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 1280, "height": 760})
            otp = run_py(py, f"import sys,time;sys.path.insert(0,'.');from src.auth.totp import code_at,step_for;print(code_at('{account['s']}',step_for(time.time())))")
            page.goto(f"{BASE}/login")
            page.fill("#username", "demo-dispatcher")
            page.fill("#password", account["p"])
            page.fill("#code", otp)
            page.click("button[type=submit]")
            page.wait_for_load_state()
            subprocess.run([py, str(ROOT / "tools" / "demo_seed.py"), str(db)], env=env, cwd=ROOT, check=True, capture_output=True)  # noqa: S603
            page.goto(f"{BASE}/dispatcher")
            page.screenshot(path=str(OUT / "console-waiting.png"))
            page.click("text=Approve proposal 1")
            page.wait_for_load_state()
            ids = page.locator("#proposals article.incident")
            target = ids.nth(ids.count() - 1).get_attribute("data-proposal-id")
            page.fill(f"#modify-unit-{target}", "1")
            page.click(f"text=Modify proposal {target}")
            page.wait_for_load_state()
            page.screenshot(path=str(OUT / "console-refused.png"))
            browser.close()
    finally:
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(server.pid)], capture_output=True, check=False) if sys.platform == "win32" else server.terminate()  # noqa: S603, S607
    print(f"wrote {OUT / 'console-waiting.png'} and {OUT / 'console-refused.png'}")


if __name__ == "__main__":
    main()
