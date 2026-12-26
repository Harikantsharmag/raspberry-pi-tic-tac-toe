"""Checks on the website."""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
PAGE = (ROOT / "index.html").read_text(encoding="utf-8")
sys.path.insert(0, str(ROOT / "web" / "src"))


def test_page_is_built_from_the_current_sources():
    import build

    assert build.build() == PAGE, "run: python web/src/build.py"


def test_every_local_file_exists():
    css = (ROOT / "web" / "site.css").read_text(encoding="utf-8")
    links = re.findall(r'(?:href|src)="(web/[^"?]+)', PAGE)
    links += [f"web/{path}" for path in re.findall(r"url\(([^)#]+)\)", css)]
    assert len(links) > 8
    assert [link for link in links if not (ROOT / link).exists()] == []


def test_every_drawing_reference_exists():
    ids = re.findall(r'id="([^"]+)"', PAGE)
    assert len(ids) == len(set(ids))
    assert set(re.findall(r'(?:href="|url\()#([\w-]+)', PAGE)) <= set(ids)


def test_search_engines_can_read_the_page():
    assert '<link rel="canonical" href="https://harikantsharmag.github.io/raspberry-pi-tic-tac-toe/">' in PAGE
    assert "noindex" not in PAGE
    data = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', PAGE, re.DOTALL)[1])
    assert data["@graph"][0]["name"] == "Harikant Sharma"
    assert PAGE.count("<h1>") == 1
    assert "https://harikantsharmag.github.io/raspberry-pi-tic-tac-toe/" in (ROOT / "sitemap.xml").read_text()
