"""The offline Demo-Slides page (tools/build_demo_slides.py): one file, every slide inside it, nothing fetched."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import build_demo_slides as bds


def built(tmp_path):
    path, count = bds.build(tmp_path)
    return path.read_text(encoding="utf-8"), count


def test_the_page_holds_every_slide_and_the_notes(tmp_path):
    page, count = built(tmp_path)
    assert count == 18
    slides = json.loads(re.search(r'<script id="slidehtml" type="application/json">(.*?)</script>', page, re.S).group(1))
    plan = json.loads(re.search(r'<script id="plan" type="application/json">(.*?)</script>', page, re.S).group(1))
    assert sorted(slides, key=int) == [str(n) for n in range(1, 19)]
    assert [s["n"] for s in plan["slides"]] == list(range(1, 19))
    assert len(plan["sections"]) == 10 and plan["sections"][0]["key"]
    assert "Diagram" in slides["5"] or "<svg" in slides["5"]


def test_the_page_needs_no_server_and_no_network(tmp_path):
    page, _ = built(tmp_path)
    assert "fetch(" not in page and "XMLHttpRequest" not in page
    assert not re.search(r"""(?:src|href)=["']https?://""", page)
    assert "url(http" not in page and "@import" not in page
    assert "/deck/" not in page and "/api/" not in page
    slides = json.loads(re.search(r'<script id="slidehtml" type="application/json">(.*?)</script>', page, re.S).group(1))
    assert all("<style>" in html and 'href="/deck/style.css"' not in html for html in slides.values())
    assert "data:image/png;base64," in slides["8"]


def test_a_slide_cannot_close_the_script_block_it_is_stored_in(tmp_path):
    page, _ = built(tmp_path)
    inside = re.search(r'<script id="slidehtml" type="application/json">(.*?)</script>', page, re.S).group(1)
    assert "</script" not in inside and "<!--" not in inside


def test_the_readme_says_how_to_open_it(tmp_path):
    built(tmp_path)
    readme = (tmp_path / "README.md").read_text(encoding="utf-8")
    assert "index.html" in readme and "python tools/build_demo_slides.py" in readme
