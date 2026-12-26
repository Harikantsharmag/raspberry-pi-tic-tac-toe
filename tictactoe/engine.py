"""Game rules and the computer player. No hardware code, so it is easy to test.

The board is a list of nine squares, numbered 0 to 8 from the top left.
"""

from __future__ import annotations

import random
from collections.abc import Sequence
from functools import cache

EMPTY, PLAYER, COMPUTER = 0, 1, 2
Board = Sequence[int]
LINES = (
    (0, 1, 2), (3, 4, 5), (6, 7, 8),
    (0, 3, 6), (1, 4, 7), (2, 5, 8),
    (0, 4, 8), (2, 4, 6),
)
PREFERENCE = (4, 0, 2, 6, 8, 1, 3, 5, 7)  # centre, corners, edges
LEVELS = ("easy", "normal", "hard")


def winning_line(board: Board) -> tuple[int, int, int] | None:
    for a, b, c in LINES:
        if board[a] and board[a] == board[b] == board[c]:
            return a, b, c
    return None


def winner(board: Board) -> int:
    line = winning_line(board)
    return board[line[0]] if line else EMPTY


def is_over(board: Board) -> bool:
    return bool(winner(board)) or EMPTY not in board


def free_squares(board: Board) -> list[int]:
    return [square for square in PREFERENCE if board[square] == EMPTY]


def completing_square(board: Board, side: int) -> int | None:
    """The square that gives `side` three in a row, if there is one."""
    for line in LINES:
        values = [board[square] for square in line]
        if values.count(side) == 2 and values.count(EMPTY) == 1:
            return line[values.index(EMPTY)]
    return None


def computer_move(board: Board, level: str = "normal") -> int:
    """Pick a square for the computer.

    easy    a random free square
    normal  win if possible, block if needed, then centre, corner, edge
    hard    full search of the game tree, so it never loses
    """
    if level == "easy":
        return random.choice(free_squares(board))
    if level == "normal":
        for side in (COMPUTER, PLAYER):
            square = completing_square(board, side)
            if square is not None:
                return square
        return free_squares(board)[0]
    if level == "hard":
        return max(free_squares(board), key=lambda square: _score(tuple(board), square, COMPUTER))
    raise ValueError(f"unknown level: {level}")


@cache  # the Pi is small, so work out each position only once
def _score(board: tuple[int, ...], square: int, side: int) -> int:
    """Value of a move for the computer. Faster wins and slower losses rank higher."""
    board = board[:square] + (side,) + board[square + 1:]
    if winner(board):
        remaining = board.count(EMPTY) + 1
        return remaining if side == COMPUTER else -remaining
    if EMPTY not in board:
        return 0
    other = PLAYER if side == COMPUTER else COMPUTER
    scores = [_score(board, move, other) for move in free_squares(board)]
    return max(scores) if other == COMPUTER else min(scores)
