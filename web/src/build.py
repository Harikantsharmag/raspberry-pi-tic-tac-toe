"""Builds index.html from page.html and the drawings: python web/src/build.py"""

import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))

import art
import scenes


def squares():
    names = {0: "empty", 1: "you", 2: "computer"}
    return "".join(
        f'<button type="button" tabindex="{0 if s == 1 else -1}" aria-label="Row {s // 3 + 1}, column {s % 3 + 1}: {names[side]}"></button>'
        for s, side in enumerate(scenes.HERO)
    )


def awning(a, b):
    return f'<div class="awn" style="--a:{a};--b:{b}" aria-hidden="true"></div>'


def build():
    back, front = scenes.hero_slim()
    parts = {
        "defs": art.DEFS,
        "hero_wide": scenes.hero_wide(),
        "hero_slim": back,
        "hero_front": front,
        "machine": art.machine(scenes.HERO, 1, live=True),
        "squares": squares(),
        "awning_red": awning(art.RED, art.WHITE),
        "awning_blue": awning(art.BLUE, art.WHITE),
        "shrink": scenes.shrink(),
        "ducks": scenes.ducks(),
        "board": art.board(scenes.ALMOST),
        "wall": scenes.wall("wide", 31) + scenes.wall("slim", 22),
        "plug": scenes.plug(),
        "signpost": scenes.signpost(),
        "goodbye": scenes.goodbye(),
    }
    return re.sub(r"\{\{(\w+)\}\}", lambda m: parts[m[1]], (HERE / "page.html").read_text("utf-8"))


if __name__ == "__main__":
    (HERE.parent.parent / "index.html").write_text(build(), "utf-8")
