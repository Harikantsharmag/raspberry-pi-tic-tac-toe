"""Run the game on a Raspberry Pi with a Sense HAT: python -m tictactoe.play"""

from __future__ import annotations

import argparse
import logging
import time

from . import engine
from .display import BLUE, GRID, RED, YELLOW, move_cursor, render
from .scores import open_scores

LEVEL_COLOURS = {"easy": GRID, "normal": YELLOW, "hard": RED}
OUTCOMES = {
    engine.PLAYER: ("Won", "You win", BLUE),
    engine.COMPUTER: ("Lost", "Computer wins", RED),
    engine.EMPTY: ("Draw", "Draw", YELLOW),
}


def next_press(sense) -> str:
    """Wait for the joystick and return its direction."""
    while True:
        event = sense.stick.wait_for_event()
        if event.action == "pressed":
            return event.direction


def choose_level(sense, level: str = "normal") -> str:
    """Show E, N or H. Left and right change the level, and a press picks it."""
    sense.stick.get_events()
    while True:
        sense.show_letter(level[0].upper(), text_colour=list(LEVEL_COLOURS[level]))
        direction = next_press(sense)
        if direction == "middle":
            return level
        step = {"left": -1, "right": 1}.get(direction, 0)
        level = engine.LEVELS[(engine.LEVELS.index(level) + step) % len(engine.LEVELS)]


def play_round(sense, level: str, pause=time.sleep) -> int:
    """Play one game and return the winning side, or 0 for a draw."""
    board = [engine.EMPTY] * 9
    cursor = 4
    while True:
        sense.set_pixels(render(board, cursor))
        direction = next_press(sense)
        if direction != "middle":
            cursor = move_cursor(cursor, direction)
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
            flash_line(sense, board, pause)
            return engine.winner(board)
        pause(0.4)
        cursor = engine.free_squares(board)[0]  # start the next turn on a free square
        sense.stick.get_events()  # forget presses made while the computer was playing


def flash_line(sense, board: list[int], pause=time.sleep) -> None:
    """Blink the winning three so the player can see why the game ended."""
    line = engine.winning_line(board)
    if line is None:
        pause(1.5)
        return
    without = [engine.EMPTY if square in line else side for square, side in enumerate(board)]
    for _ in range(3):
        sense.set_pixels(render(without))
        pause(0.25)
        sense.set_pixels(render(board))
        pause(0.35)


def play_forever(sense, scores, name: str, level: str | None = None) -> None:
    scores.sync_in_background()  # send anything left from last time
    picked = level or "normal"
    while True:
        picked = level or choose_level(sense, picked)
        result, message, colour = OUTCOMES[play_round(sense, picked)]
        scores.add(name, result, picked)
        scores.sync_in_background()
        sense.show_message(message, text_colour=list(colour))


def main() -> None:
    parser = argparse.ArgumentParser(description="Tic-tac-toe on the Sense HAT")
    parser.add_argument("--name", default="Player", help="name saved on the scoreboard")
    parser.add_argument("--level", choices=engine.LEVELS, help="skip the level menu")
    parser.add_argument("--emulator", action="store_true",
                        help="use the Sense HAT emulator window instead of the real board")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")

    if args.emulator:
        from sense_emu import SenseHat
    else:
        from sense_hat import SenseHat  # only installed on the Pi

    sense, scores = SenseHat(), open_scores()
    try:
        play_forever(sense, scores, args.name, args.level)
    except KeyboardInterrupt:
        pass
    finally:
        sense.clear()
        scores.sync_in_background().join(timeout=5)
        if scores.waiting():
            print(f"{scores.waiting()} results are saved here and will be sent next time.")


if __name__ == "__main__":
    main()
