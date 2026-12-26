from types import SimpleNamespace

import pytest

from tictactoe import display, engine
from tictactoe.play import play_round
from tictactoe.scores import CsvScores
from tictactoe.server import create_app

E, P, C = engine.EMPTY, engine.PLAYER, engine.COMPUTER


@pytest.mark.parametrize("line", engine.LINES)
def test_every_line_wins(line):
    board = [P if square in line else E for square in range(9)]
    assert engine.winner(board) == P


def test_normal_wins_before_it_blocks():
    assert engine.computer_move([C, C, E, P, P, E, E, E, E]) == 2


@pytest.mark.parametrize("line", engine.LINES)
@pytest.mark.parametrize("gap", range(3))
def test_normal_blocks_every_line(line, gap):
    board = [E] * 9
    for position, square in enumerate(line):
        if position != gap:
            board[square] = P
    assert engine.computer_move(board) == line[gap]


def results(board, level):
    """Every result the player can reach against the computer."""
    if engine.is_over(board):
        return {engine.winner(board)}
    found = set()
    for square in engine.free_squares(board):
        after = board.copy()
        after[square] = P
        if not engine.is_over(after):
            after[engine.computer_move(after, level)] = C
        found |= results(after, level)
    return found


def test_hard_never_loses():
    assert P not in results([E] * 9, "hard")


def test_normal_can_be_beaten():
    assert P in results([E] * 9, "normal")


def test_render_draws_each_piece():
    pixels = display.render([P, C, E, E, E, E, E, E, E], cursor=8)
    assert len(pixels) == 64
    assert pixels[0] == pixels[9] == display.BLUE
    assert pixels[4] == pixels[11] == display.RED
    assert pixels[63] == display.YELLOW
    assert pixels[2] == display.GRID


def test_cursor_stops_at_the_edges():
    assert display.move_cursor(0, "up") == display.move_cursor(0, "left") == 0
    assert display.move_cursor(8, "down") == display.move_cursor(8, "right") == 8
    assert display.move_cursor(4, "right") == 5


def test_full_round_on_a_simulated_sense_hat():
    presses = iter(["middle", "left", "middle", "right", "right", "middle", "up", "middle",
                    "left", "middle", "down", "down", "middle", "left", "middle", "right",
                    "right", "middle"] * 5)
    frames = []
    sense = SimpleNamespace(
        set_pixels=frames.append,
        stick=SimpleNamespace(wait_for_event=lambda: SimpleNamespace(
            action="pressed", direction=next(presses))))
    result = play_round(sense, "hard", pause=lambda seconds: None)
    assert result in (E, C)
    assert all(len(frame) == 64 for frame in frames)


def test_scoreboard_page_lists_results_and_escapes_names(tmp_path):
    scores = CsvScores(tmp_path / "scores.csv")
    client = create_app(scores).test_client()
    assert "No results yet" in client.get("/").text
    scores.add("<b>Sam</b>", "Computer")
    page = client.get("/").text
    assert "&lt;b&gt;Sam" in page and "<b>Sam" not in page
