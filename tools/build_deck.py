#!/usr/bin/env python3
"""build_deck.py - build docs/presentation/deck.pdf from the HTML slides in docs/presentation/deck-src/.

    python tools/build_deck.py            # fill the numbers, check the rules, write deck.pdf

Optional tool: it needs Playwright with Chromium (not in requirements*.txt), like tools/make_demo_gif.py.
Numbers marked {{LIKE_THIS}} in slides.html come from deck-src/numbers.json, so every figure on a slide has one source.
Checks (the Milestone 15 deck rules): at most 22 slides; no text smaller than 24 pt except the slide number; no slide whose
content overflows its page. The tool exits 1 and lists every problem if a rule fails.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "docs" / "presentation" / "deck-src"
OUT = ROOT / "docs" / "presentation" / "deck.pdf"
MAX_SLIDES = 22
MIN_PX = 32  # 24 pt at 96 dpi


def filled_html():
    html = (SRC / "slides.html").read_text(encoding="utf-8")
    numbers = json.loads((SRC / "numbers.json").read_text(encoding="utf-8"))
    for key, value in numbers.items():
        html = html.replace("{{" + key + "}}", str(value))
    left = sorted(set(re.findall(r"\{\{(\w+)\}\}", html)) | {k for k, v in numbers.items() if str(v).upper() == "PENDING"})
    return html, left


def main():
    from playwright.sync_api import sync_playwright

    html, left = filled_html()
    problems = [f"number not filled in: {{{{{name}}}}} (add it to numbers.json)" for name in left]
    built = SRC / "_built.html"
    built.write_text(html, encoding="utf-8")
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 1280, "height": 720})
            page.goto(built.as_uri())
            page.wait_for_load_state("networkidle")
            count = page.locator(".slide").count()
            if count > MAX_SLIDES:
                problems.append(f"{count} slides; the limit is {MAX_SLIDES}")
            small = page.evaluate(
                """(min) => {
                    const out = [];
                    document.querySelectorAll('.slide').forEach((slide, i) => {
                        slide.querySelectorAll('*').forEach((el) => {
                            const own = Array.from(el.childNodes).filter((n) => n.nodeType === 3 && n.textContent.trim()).length;
                            if (!own || el.closest('.num') || el.closest('svg') || ['STYLE', 'SCRIPT', 'TITLE'].includes(el.tagName)) return;
                            const px = parseFloat(getComputedStyle(el).fontSize);
                            if (px < min) out.push(`slide ${i + 1}: '${el.textContent.trim().slice(0, 40)}' is ${(px * 0.75).toFixed(1)} pt`);
                        });
                    });
                    return out;
                }""",
                MIN_PX - 0.5,
            )
            problems += small
            overflow = page.evaluate(
                """() => Array.from(document.querySelectorAll('.slide')).map((s, i) => [i + 1, s.scrollHeight - s.clientHeight, s.scrollWidth - s.clientWidth]).filter((x) => x[1] > 2 || x[2] > 2)"""
            )
            problems += [f"slide {n}: content overflows the page (by {h}px tall, {w}px wide)" for n, h, w in overflow]
            page.pdf(path=str(OUT), prefer_css_page_size=True, print_background=True)
            browser.close()
    finally:
        built.unlink(missing_ok=True)
    pages = len(re.findall(rb"/Type\s*/Page[^s]", OUT.read_bytes()))
    print(f"wrote {OUT} ({OUT.stat().st_size // 1024} KB, {pages} pages, {count} slides)")
    for problem in problems:
        print("PROBLEM:", problem)
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
