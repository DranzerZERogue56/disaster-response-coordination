"""The deck's figures come from one file: every {{placeholder}} in slides.html has a real value in numbers.json."""
import json
import re
from pathlib import Path

SRC = Path(__file__).resolve().parents[2] / "docs" / "presentation" / "deck-src"


def test_every_placeholder_in_the_slides_has_a_value():
    html = (SRC / "slides.html").read_text(encoding="utf-8")
    numbers = json.loads((SRC / "numbers.json").read_text(encoding="utf-8"))
    assert set(re.findall(r"\{\{(\w+)\}\}", html)) <= set(numbers)


def test_no_figure_is_still_pending():
    numbers = json.loads((SRC / "numbers.json").read_text(encoding="utf-8"))
    assert [key for key, value in numbers.items() if str(value).strip().upper() in ("", "PENDING")] == []


def test_the_deck_has_at_most_22_slides_and_every_slide_has_a_number():
    html = (SRC / "slides.html").read_text(encoding="utf-8")
    slides = re.findall(r'<section class="slide"', html)
    assert 1 <= len(slides) <= 22
    assert len(re.findall(r'<div class="num">', html)) == len(slides)
