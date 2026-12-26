"""The browser game must behave exactly like the Python one."""

import json
import shutil
import subprocess
from pathlib import Path

import pytest

from tictactoe import display, engine

ENGINE_JS = Path(__file__).parent.parent / "web" / "engine.js"
SCRIPT = """
import { computerMove, render, winner } from "%s";
let text = "";
for await (const part of process.stdin) text += part;
console.log(JSON.stringify(JSON.parse(text).map((b) => [
  winner(b), b.includes(0) && !winner(b) ? ["normal", "hard"].map((l) => computerMove(b, l)) : null,
  render(b, 4).map(Boolean)])));
"""


def boards(board=(0,) * 9, found=None):
    """Every position where it can be the computer's turn, and every finished one."""
    found = set() if found is None else found
    side = engine.PLAYER if board.count(1) == board.count(2) else engine.COMPUTER
    if board in found:
        return found
    found.add(board)
    if not engine.is_over(board):
        for square in engine.free_squares(board):
            boards(board[:square] + (side,) + board[square + 1:], found)
    return found


@pytest.mark.skipif(not shutil.which("node"), reason="needs Node.js")
def test_browser_game_matches_python():
    positions = [board for board in sorted(boards())
                 if engine.is_over(board) or board.count(1) > board.count(2)]
    assert len(positions) > 2000
    run = subprocess.run(["node", "--input-type=module", "-e", SCRIPT % ENGINE_JS.as_uri()],
                         input=json.dumps(positions), capture_output=True, text=True, check=True)
    expected = [[engine.winner(b),
                 None if engine.is_over(b) else [engine.computer_move(b, level)
                                                 for level in ("normal", "hard")],
                 [pixel != display.OFF for pixel in display.render(b, 4)]] for b in positions]
    assert json.loads(run.stdout) == expected
