import pytest

from tictactoe import display, engine

E, P, C = engine.EMPTY, engine.PLAYER, engine.COMPUTER


@pytest.mark.parametrize("side", [P, C])
@pytest.mark.parametrize("line", engine.LINES)
def test_every_line_wins(line, side):
    # The 2024 version of this game missed the bottom row.
    board = [side if square in line else E for square in range(9)]
    assert engine.winner(board) == side
    assert engine.winning_line(board) == line


def test_there_are_eight_different_lines():
    assert len({frozenset(line) for line in engine.LINES}) == 8


def test_a_mixed_line_does_not_win():
    assert engine.winner([P, P, C, C, C, P, P, C, P]) == E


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


def test_unknown_level_is_an_error():
    with pytest.raises(ValueError):
        engine.computer_move([E] * 9, "expert")


def results(board, level):
    """Every result the player can reach against the computer."""
    if engine.is_over(board):
        return {engine.winner(board)}
    found = set()
    for square in engine.free_squares(board):
        after = board.copy()
        after[square] = P
        moves = [None]
        if not engine.is_over(after):
            moves = engine.free_squares(after) if level == "easy" else [
                engine.computer_move(after, level)]
        for move in moves:
            answered = after.copy()
            if move is not None:
                answered[move] = C
            found |= results(answered, level)
    return found


def test_hard_never_loses():
    assert P not in results([E] * 9, "hard")


@pytest.mark.parametrize("level", ["easy", "normal"])
def test_easier_levels_can_be_beaten(level):
    assert P in results([E] * 9, level)


def test_easy_only_picks_free_squares():
    board = [P, C, P, C, P, C, E, E, C]
    assert {engine.computer_move(board, "easy") for _ in range(200)} == {6, 7}


def test_render_draws_each_piece():
    pixels = display.render([P, C, E, E, E, E, E, E, E], cursor=8)
    assert len(pixels) == 64
    assert pixels[0] == pixels[9] == display.BLUE
    assert pixels[4] == pixels[11] == display.RED
    assert pixels[63] == display.YELLOW
    assert pixels[2] == display.GRID


def test_cursor_never_hides_a_piece():
    pixels = display.render([P, C, E, E, E, E, E, E, E], cursor=0)
    assert pixels[0] == pixels[9] == display.BLUE
    assert pixels[1] == pixels[8] == display.YELLOW
    pixels = display.render([P, C, E, E, E, E, E, E, E], cursor=1)
    assert pixels[4] == pixels[11] == display.RED
    assert pixels[3] == pixels[12] == display.YELLOW


def test_cursor_stops_at_the_edges():
    assert display.move_cursor(0, "up") == display.move_cursor(0, "left") == 0
    assert display.move_cursor(8, "down") == display.move_cursor(8, "right") == 8
    assert display.move_cursor(4, "right") == 5
