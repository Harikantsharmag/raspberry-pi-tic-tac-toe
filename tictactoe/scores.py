"""Where results are saved.

Every result goes into a CSV file on the Pi first. If a Google Sheet is set up, the new
rows are then copied to it in the background. When the network is down they wait in the
file and are sent after a later game, so a lost connection never stops play.
"""

from __future__ import annotations

import csv
import logging
import os
import threading
from collections.abc import Callable
from datetime import datetime
from pathlib import Path

COLUMNS = ("Time", "Player", "Result", "Level")
RESULTS = ("Won", "Lost", "Draw")
TIMEOUT = 15  # seconds to wait for Google
log = logging.getLogger(__name__)

SendRows = Callable[[list[list[str]]], object]


class Scores:
    def __init__(self, path: str | Path = "scores.csv", connect: Callable[[], SendRows] | None = None):
        self.path = Path(path)
        self._sent_file = self.path.with_suffix(".sent")  # how many rows the sheet has
        self._connect = connect
        self._send: SendRows | None = None
        self._syncing = threading.Lock()

    def add(self, player: str, result: str, level: str) -> None:
        if result not in RESULTS:
            raise ValueError(f"unknown result: {result}")
        now = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M")
        with self.path.open("a", newline="", encoding="utf-8") as file:
            csv.writer(file).writerow([now, player, result, level])

    def all(self) -> list[list[str]]:
        if not self.path.exists():
            return []
        with self.path.open(newline="", encoding="utf-8") as file:
            return list(csv.reader(file))

    def waiting(self) -> int:
        """How many results have not reached the Google Sheet yet."""
        rows = self.all()
        return len(rows) - self._sent(rows) if self._connect else 0

    def sync(self) -> bool:
        """Copy new rows to the Google Sheet. Returns False if they are still waiting."""
        if self._connect is None:
            return True
        with self._syncing:
            rows = self.all()
            sent = self._sent(rows)
            if len(rows) == sent:
                return True
            try:
                self._send = self._send or self._connect()
                self._send(rows[sent:])
            except Exception as error:  # noqa: BLE001  whatever went wrong, keep the rows
                self._send = None
                log.warning("Scores not sent, will try again: %s", error or type(error).__name__)
                return False
            self._sent_file.write_text(str(len(rows)))
            return True

    def sync_in_background(self) -> threading.Thread:
        thread = threading.Thread(target=self.sync, daemon=True)
        thread.start()
        return thread

    def _sent(self, rows: list[list[str]]) -> int:
        try:
            sent = int(self._sent_file.read_text())
        except (FileNotFoundError, ValueError):
            return 0
        return sent if sent <= len(rows) else 0  # the scores file was started again


def connect_to_sheet(key_file: str, sheet_name: str) -> SendRows:
    import gspread  # only needed for the cloud scoreboard

    client = gspread.service_account(filename=key_file)
    client.set_timeout(TIMEOUT)
    return client.open(sheet_name).sheet1.append_rows


def open_scores() -> Scores:
    """Copy scores to a Google Sheet when GOOGLE_KEY_FILE is set, else keep them on the Pi."""
    path = os.environ.get("SCORES_FILE", "scores.csv")
    key_file = os.environ.get("GOOGLE_KEY_FILE")
    if not key_file:
        return Scores(path)
    sheet_name = os.environ.get("SHEET_NAME", "tic-tac-toe-scores")
    return Scores(path, lambda: connect_to_sheet(key_file, sheet_name))
