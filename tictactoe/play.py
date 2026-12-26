"""Run the game on a Raspberry Pi with a Sense HAT: python -m tictactoe.play"""

from __future__ import annotations

import argparse
import time

from . import engine
from .display import move_cursor, render
from .scores import open_scores


def play_round(sense, level: str, pause=time.sleep) -> int:
    """Play one game and return the winning side, or 0 for a draw."""
    board = [engine.EMPTY] * 9
    cursor = 4
    sense.set_pixels(render(board, cursor))
    while True:
        event = sense.stick.wait_for_event()
        if event.action != "pressed":
            continue
        if event.direction != "middle":
            cursor = move_cursor(cursor, event.direction)
            sense.set_pixels(render(board, cursor))
            continue
        if board[cursor] != engine.EMPTY:
            continue

        board[cursor] = engine.PLAYER
        sense.set_pixels(render(board))
        if not engine.is_over(board):
            pause(0.6)
            board[engine.computer_move(board, level)] = engine.COMPUTER
            sense.set_pixels(render(board))
        if engine.is_over(board):
            pause(1.5)
            return engine.winner(board)
        pause(0.4)
        cursor = engine.free_squares(board)[0]  # never cover a piece
        sense.set_pixels(render(board, cursor))


def main() -> None:
    parser = argparse.ArgumentParser(description="Tic-tac-toe on the Sense HAT")
    parser.add_argument("--name", default="Player", help="name saved on the scoreboard")
    parser.add_argument("--level", choices=engine.LEVELS, default="normal")
    args = parser.parse_args()

    from sense_hat import SenseHat  # only installed on the Pi

    sense, scores = SenseHat(), open_scores()
    try:
        while True:
            result = play_round(sense, args.level)
            if result == engine.PLAYER:
                scores.add(args.name, "Computer")
                sense.show_message("You win")
            elif result == engine.COMPUTER:
                scores.add("Computer", args.name)
                sense.show_message("Computer wins")
            else:
                sense.show_message("Draw")
    except KeyboardInterrupt:
        sense.clear()


if __name__ == "__main__":
    main()
