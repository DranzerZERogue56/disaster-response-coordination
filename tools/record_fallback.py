#!/usr/bin/env python3
"""record_fallback.py - record the six-step demo (docs/presentation/demo-script.md) as docs/presentation/demo-fallback.mp4.

    python tools/record_fallback.py

Optional tool (needs Playwright with Chromium, ffmpeg on PATH, and Windows speech for the voice). It builds a throwaway database,
starts a LOCAL copy of the real app on port 8099 with the sign-in on, and drives a headless browser through the six steps with the
same seed (tools/demo_seed.py), recording the screen. Each step is paced to its budget in the script (50, 70, 50, 50, 60, 60 s).
A narrated voice track (Windows System.Speech) and a caption file are added, and the start time of every step is printed so the
"If it fails" column of the script can name the right place to cut to. It is a recording of a local run of the same software, not
of the hosted site; say so if asked. Output: demo-fallback.mp4 and demo-fallback.srt in docs/presentation/.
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
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from exe import path_of  # noqa: E402

OUT_DIR = ROOT / "docs" / "presentation"
PORT = 8099
BASE = f"http://127.0.0.1:{PORT}"
INTRO_SECONDS = 12
STEP_SECONDS = [50, 70, 50, 50, 60, 60]
NARRATION = [
    "This is the recorded fallback for the six step demo. It runs a local copy of the same software with the same seeded data.",
    "Step one. Sign in with the username, the password, and the six digit code from the phone. The dispatcher console opens.",
    "Step two. The seed command has just loaded four reports. Three are waiting for a person. The flood report was approved automatically, because its confidence was high and it is not severe.",
    "Step three. Incident two is Severe, at ninety five percent confidence. It still waits for a person, because a Severe report always does.",
    "Step four. Approve proposal one. The banner says the proposal is approved and unit one is notified, and the incident moves to assignments in force.",
    "Step five. Try to send unit one to proposal three. The system refuses: unit one is already assigned.",
    "Step six. Override incident one with a new unit and a reason. A reason is required, and the override is logged.",
]


def project_python():
    for candidate in (ROOT / ".venv" / "Scripts" / "python.exe", ROOT / ".venv" / "bin" / "python"):
        if candidate.exists():
            return str(candidate)
    sys.exit("run ./script/setup first: the project's virtual environment (.venv) does not exist")


def run_py(py, code):
    return subprocess.run([py, "-c", code], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()  # noqa: S603


def speak(text, wav_path):
    script = ("$ErrorActionPreference='Stop'; Add-Type -AssemblyName System.Speech; $s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
              "$s.SetOutputToWaveFile($env:OUTWAV); $s.Speak($env:NARRATION); $s.Dispose()")
    env = {**os.environ, "OUTWAV": str(wav_path), "NARRATION": text}
    subprocess.run([path_of("powershell"), "-NoProfile", "-Command", script], env=env, check=True, capture_output=True)  # noqa: S603
    with wave.open(str(wav_path)) as handle:
        return handle.getnframes() / handle.getframerate()


def stamp(seconds):
    return f"{int(seconds // 60)}:{int(seconds % 60):02d}"


def srt_time(seconds):
    millis = int(round(seconds * 1000))
    return f"{millis // 3600000:02d}:{millis // 60000 % 60:02d}:{millis // 1000 % 60:02d},{millis % 1000:03d}"


CARD = ("<html><body style='margin:0;background:#0b1220;color:#e8eef7;font-family:Segoe UI,Arial,sans-serif;display:flex;"
        "align-items:center;justify-content:center;height:100vh'><div style='width:1100px'>{body}</div></body></html>")


def main():
    from playwright.sync_api import sync_playwright

    ffmpeg = path_of("ffmpeg")
    py = project_python()
    tmp = Path(tempfile.mkdtemp(prefix="fallback-"))
    wavs, durations = [], []
    for index, text in enumerate(NARRATION):
        wav = tmp / f"n{index}.wav"
        durations.append(speak(text, wav))
        wavs.append(wav)
    print("narration lengths (s):", [round(d, 1) for d in durations])
    limits = [INTRO_SECONDS] + STEP_SECONDS
    if any(d > limit - 2 for d, limit in zip(durations, limits, strict=True)):
        sys.exit("a narration is longer than its step: shorten the text or lengthen the step")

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
    starts = []
    video = None
    try:
        for _ in range(60):
            try:
                urllib.request.urlopen(f"{BASE}/healthz", timeout=2)  # noqa: S310
                break
            except OSError:
                time.sleep(0.3)
        with sync_playwright() as p:
            browser = p.chromium.launch()
            context = browser.new_context(viewport={"width": 1280, "height": 720}, record_video_dir=str(tmp / "video"), record_video_size={"width": 1280, "height": 720})
            page = context.new_page()
            t0 = time.monotonic()

            def at():
                return time.monotonic() - t0

            def hold_until(offset):
                remaining = offset - at()
                if remaining > 0:
                    page.wait_for_timeout(int(remaining * 1000))

            def mark(selector):
                page.evaluate("(s) => { const e = document.querySelector(s); if (e) { e.scrollIntoView({block: 'center'}); e.style.outline = '4px solid #fbbf24'; e.style.outlineOffset = '4px'; } }", selector)

            # intro
            starts.append(at())
            page.set_content(CARD.format(body="<h1 style='font-size:44px'>Fallback recording</h1><p style='font-size:30px'>The six-step demo, run on a local copy of the same software with the same seeded data.</p>"))
            hold_until(INTRO_SECONDS)

            # step 1: sign in
            starts.append(at())
            otp = run_py(py, f"import sys,time;sys.path.insert(0,'.');from src.auth.totp import code_at,step_for;print(code_at('{account['s']}',step_for(time.time())))")
            page.goto(f"{BASE}/login")
            page.wait_for_timeout(2500)
            page.type("#username", "demo-dispatcher", delay=60)
            page.type("#password", account["p"], delay=40)
            page.type("#code", otp, delay=120)
            page.wait_for_timeout(1500)
            page.click("button[type=submit]")
            page.wait_for_load_state()
            hold_until(INTRO_SECONDS + STEP_SECONDS[0])

            # step 2: the seed command, then the console
            starts.append(at())
            seed_out = subprocess.run([py, str(ROOT / "tools" / "demo_seed.py"), str(db)], env=env, cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
            card = "<p style='font-size:26px;color:#9fb0c7'>seed command</p><pre style='font-size:28px;white-space:pre-wrap'>$ python tools/demo_seed.py\n" + seed_out.replace("<", "&lt;") + "</pre>"
            page.set_content(CARD.format(body=card))
            page.wait_for_timeout(9000)
            page.goto(f"{BASE}/dispatcher")
            page.wait_for_timeout(3000)
            mark("#proposals")
            page.wait_for_timeout(8000)
            mark("#assignments")
            hold_until(INTRO_SECONDS + sum(STEP_SECONDS[:2]))

            # step 3: the Severe proposal
            starts.append(at())
            incidents = page.locator("#proposals article.incident")
            severe = None
            for i in range(incidents.count()):
                if "Severe" in incidents.nth(i).inner_text():
                    severe = incidents.nth(i).get_attribute("data-proposal-id")
            page.wait_for_timeout(2000)
            mark(f'article[data-proposal-id="{severe}"]')
            hold_until(INTRO_SECONDS + sum(STEP_SECONDS[:3]))

            # step 4: approve proposal 1
            starts.append(at())
            first = incidents.first.get_attribute("data-proposal-id")
            page.wait_for_timeout(3000)
            page.click(f"text=Approve proposal {first}")
            page.wait_for_load_state()
            page.wait_for_timeout(1500)
            mark(".notice")
            hold_until(INTRO_SECONDS + sum(STEP_SECONDS[:4]))

            # step 5: try to double-book unit 1
            starts.append(at())
            waiting = page.locator("#proposals article.incident")
            target = waiting.nth(waiting.count() - 1).get_attribute("data-proposal-id")
            page.wait_for_timeout(3000)
            mark(f'article[data-proposal-id="{target}"]')
            page.type(f"#modify-unit-{target}", "1", delay=200)
            page.wait_for_timeout(1500)
            page.click(f"text=Modify proposal {target}")
            page.wait_for_load_state()
            page.wait_for_timeout(1500)
            mark(".notice")
            hold_until(INTRO_SECONDS + sum(STEP_SECONDS[:5]))

            # step 6: override with a reason
            starts.append(at())
            page.wait_for_timeout(3000)
            mark("#assignments form")
            page.type("#assignments form >> nth=0 >> input[name=new_unit_id]", "4", delay=200)
            page.type("#assignments form >> nth=0 >> input[name=reason]", "closest crew was on another call", delay=50)
            page.wait_for_timeout(1500)
            page.click("text=Override assignment 1")
            page.wait_for_load_state()
            page.wait_for_timeout(1500)
            mark(".notice")
            hold_until(INTRO_SECONDS + sum(STEP_SECONDS))

            total = at()
            video = page.video
            page.close()
            context.close()
            video_path = Path(video.path())
            browser.close()
    finally:
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(server.pid)], capture_output=True, check=False) if sys.platform == "win32" else server.terminate()  # noqa: S603, S607

    inputs, filters = ["-i", str(video_path)], []
    for index, wav in enumerate(wavs):
        inputs += ["-i", str(wav)]
        delay = int(starts[index] * 1000) + 300
        filters.append(f"[{index + 1}:a]adelay={delay}|{delay}[a{index}]")
    mix = "".join(f"[a{i}]" for i in range(len(wavs))) + f"amix=inputs={len(wavs)}:normalize=0[aout]"
    mp4 = OUT_DIR / "demo-fallback.mp4"
    subprocess.run([ffmpeg, "-y", *inputs, "-filter_complex", ";".join(filters) + ";" + mix, "-map", "0:v", "-map", "[aout]", "-c:v", "libx264", "-crf", "30", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k", "-t", str(round(total, 2)), str(mp4)], check=True, capture_output=True)  # noqa: S603
    cues = []
    for index, text in enumerate(NARRATION):
        begin = starts[index] + 0.3
        cues.append(f"{index + 1}\n{srt_time(begin)} --> {srt_time(begin + durations[index])}\n{text}\n")
    (OUT_DIR / "demo-fallback.srt").write_text("\n".join(cues), encoding="utf-8")
    print(f"wrote {mp4} ({mp4.stat().st_size // 1024} KB, {stamp(total)} long)")
    print("step start times (for the 'If it fails' column):")
    for index in range(1, 7):
        print(f"  step {index}: {stamp(starts[index])}")


if __name__ == "__main__":
    main()
