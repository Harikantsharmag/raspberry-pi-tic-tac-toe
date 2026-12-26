"""Draw the board on the Sense HAT's 8x8 LED matrix.

Each square is 2x2 LEDs, and the grid lines take up rows and columns 2 and 5.
The player is a blue diagonal, the computer is a red one and the cursor is a
solid yellow block.
"""

from __future__ import annotations

from .engine import COMPUTER, PLAYER

Colour = tuple[int, int, int]
OFF: Colour = (0, 0, 0)
GRID: Colour = (0, 204, 0)
BLUE: Colour = (0, 0, 224)
RED: Colour = (204, 0, 0)
YELLOW: Colour = (255, 255, 0)


def render(board: list[int], cursor: int | None = None) -> list[Colour]:
    """Return 64 colours, row by row, ready for SenseHat.set_pixels()."""
    pixels = [OFF] * 64
    for i in range(8):
        for line in (2, 5):
            pixels[line * 8 + i] = GRID
            pixels[i * 8 + line] = GRID
    for square, side in enumerate(board):
        top, left = square // 3 * 3, square % 3 * 3
        for row in range(2):
            for column in range(2):
                index = (top + row) * 8 + left + column
                if square == cursor:
                    pixels[index] = YELLOW
                elif side == PLAYER and row == column:
                    pixels[index] = BLUE
                elif side == COMPUTER and row != column:
                    pixels[index] = RED
    return pixels


def move_cursor(cursor: int, direction: str) -> int:
    """Move one square, stopping at the edge of the board."""
    row, column = divmod(cursor, 3)
    if direction == "up":
        row = max(row - 1, 0)
    elif direction == "down":
        row = min(row + 1, 2)
    elif direction == "left":
        column = max(column - 1, 0)
    elif direction == "right":
        column = min(column + 1, 2)
    return row * 3 + column
