"""Play whole games on the Raspberry Pi Foundation's Sense HAT emulator, without its window."""

import struct
import threading
import time

import pytest

from tictactoe import display, engine, play
from tictactoe.scores import Scores

sense_emu = pytest.importorskip("sense_emu")
KEYS = {"up": 103, "left": 105, "right": 106, "down": 108, "middle": 28}


class Emulator:
    """The emulator's screen and joystick, driven by the test."""

    def __init__(self):
        from sense_emu.lock import EmulatorLock
        from sense_emu.stick import SenseStick, StickServer

        self.lock = EmulatorLock("tests")
        self.lock.acquire()
        self.joystick = StickServer()
        self.format = SenseStick.EVENT_FORMAT
        self.sense = sense_emu.SenseHat()
        while not self.sense.stick.get_events():  # wait until the joystick is connected
            self.press("up")
            time.sleep(0.05)
        self.sense.stick.get_events()

    def press(self, *directions):
        for direction in directions:
            for state in (1, 0):  # pressed, then released
                self.joystick.send(struct.pack(self.format, 0, 0, 1, KEYS[direction], state))

    def close(self):
        self.sense.stick.close()
        self.joystick.close()
        self.lock.release()


@pytest.fixture
def emulator():
    emulator = Emulator()
    yield emulator
    emulator.close()


class Robot(threading.Thread):
    """Plays on the emulator like a person: reads the LEDs, then moves the joystick."""

    def __init__(self, emulator, prefer):
        super().__init__(daemon=True)
        self.emulator, self.prefer, self.done = emulator, prefer, False

    def lit(self, row, column):
        return any(channel > 100 for channel in self.emulator.sense.get_pixel(column, row))

    def yellow(self, row, column):
        red, green, _ = self.emulator.sense.get_pixel(column, row)
        return red > 200 and green > 200

    def run(self):
        while not self.done:
            time.sleep(0.03)
            corners = [(square // 3 * 3, square % 3 * 3) for square in range(9)]
            cursor = [s for s, (r, c) in enumerate(corners)
                      if self.yellow(r, c) or self.yellow(r, c + 1)]
            if len(cursor) != 1:
                continue
            free = [s for s, (r, c) in enumerate(corners)
                    if s == cursor[0] and self.yellow(r, c) and self.yellow(r, c + 1)
                    or not self.lit(r, c) and not self.lit(r, c + 1)]
            if not free:
                continue
            target = min(free, key=self.prefer.index)
            (row, column), (to_row, to_column) = divmod(cursor[0], 3), divmod(target, 3)
            self.emulator.press(*["down" if to_row > row else "up"] * abs(to_row - row),
                                *["right" if to_column > column else "left"] * abs(to_column - column),
                                "middle")
            time.sleep(0.25)


@pytest.mark.parametrize("prefer, level, expected", [
    ([0, 1, 2, 3, 4, 5, 6, 7, 8], "hard", {engine.COMPUTER, engine.EMPTY}),
    ([4, 6, 2, 1, 7, 3, 5, 0, 8], "hard", {engine.COMPUTER, engine.EMPTY}),
])
def test_a_whole_game_on_the_emulator(emulator, prefer, level, expected):
    robot = Robot(emulator, prefer)
    robot.start()
    try:
        result = play.play_round(emulator.sense, level, pause=lambda seconds: time.sleep(0.02))
    finally:
        robot.done = True
        robot.join()
    assert result in expected


def test_level_menu(emulator):
    picked = []
    thread = threading.Thread(target=lambda: picked.append(play.choose_level(emulator.sense)))
    thread.start()
    time.sleep(0.2)
    emulator.press("right", "right", "left", "middle")  # normal, hard, easy, hard
    thread.join(timeout=5)
    assert picked == ["hard"]


class Script:
    """A pretend Sense HAT that follows a list of presses and remembers what it showed."""

    def __init__(self, *presses):
        self.presses, self.frames, self.messages = list(presses), [], []
        self.stick = self
        self.set_pixels = self.frames.append

    def wait_for_event(self):
        if not self.presses:
            raise KeyboardInterrupt
        return type("Event", (), {"action": "pressed", "direction": self.presses.pop(0)})

    def get_events(self):
        return []

    def show_letter(self, letter, text_colour):
        self.messages.append(letter)

    def show_message(self, message, text_colour):
        self.messages.append(message)


def test_winning_line_flashes_and_the_result_is_saved(tmp_path, monkeypatch):
    monkeypatch.setattr(play.time, "sleep", lambda seconds: None)
    monkeypatch.setattr(engine, "computer_move", lambda board, level: board.index(engine.EMPTY))
    # The player takes the bottom row while the computer fills the top.
    sense = Script("left", "middle",            # menu: easy
                   "down", "middle",            # square 7
                   "down", "left", "middle",    # square 6
                   "down", "right", "middle")   # square 8
    scores = Scores(tmp_path / "scores.csv")
    with pytest.raises(KeyboardInterrupt):
        play.play_forever(sense, scores, "Sam")
    assert [row[1:] for row in scores.all()] == [["Sam", "Won", "easy"]]
    assert sense.messages[:3] == ["N", "E", "You win"]
    last, blink = sense.frames[-1], sense.frames[-2]
    assert last[56] != blink[56] or last[63] != blink[63]


def test_a_taken_square_cannot_be_used_again(monkeypatch):
    monkeypatch.setattr(engine, "computer_move", lambda board, level: board.index(engine.EMPTY))
    sense = Script("middle", "left", "left", "middle")  # the centre, then the computer's square 0
    with pytest.raises(KeyboardInterrupt):
        play.play_round(sense, "easy", pause=lambda seconds: None)
    pieces = [pixel for pixel in sense.frames[-1] if pixel == display.BLUE]
    assert len(pieces) == 2  # still one piece on the board
