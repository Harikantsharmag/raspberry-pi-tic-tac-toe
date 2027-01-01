"""Checks on the website."""

import json
import re
from pathlib import Path

from tictactoe import engine

ROOT = Path(__file__).parent.parent
PAGE = (ROOT / "index.html").read_text(encoding="utf-8")


def test_521_lamps_are_the_521_games():
    """The lamps on the website are in the order in which the games are found."""
    lamps = re.search(r"GAMES = '([01]+)'", (ROOT / "web/model/games.js").read_text())[1]

    def play(board):
        for square in sorted(engine.free_squares(board)):
            after = list(board)
            after[square] = engine.PLAYER
            if not engine.is_over(after):
                after[engine.computer_move(after, "hard")] = engine.COMPUTER
                if not engine.is_over(after):
                    yield from play(after)
                    continue
            yield {engine.COMPUTER: "1", engine.EMPTY: "0", None: "0"}[engine.winner(after)]

    games = "".join(play([engine.EMPTY] * 9))
    assert games == lamps
    assert (len(games), games.count("1"), games.count("0")) == (521, 368, 153)
    for number in ("521 different games", "368 the computer won", "153 were draws"):
        assert number in PAGE


def test_both_makers_are_named():
    assert "Built by Harikant Sharma and Aastha Mistry" in PAGE


def test_every_local_file_exists():
    css = (ROOT / "web" / "site.css").read_text(encoding="utf-8")
    links = re.findall(r'(?:href|src|srcset)="(web/[^"?]+)', PAGE)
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


def test_title_and_description_fit_in_a_search_result():
    title = re.search("<title>(.*?)</title>", PAGE)[1]
    description = re.search(r'name="description" content="(.*?)"', PAGE)[1]
    assert len(title) <= 65
    assert "Harikant Sharma" in title
    assert 120 <= len(description) <= 180
    assert "Humber Polytechnic" in description
