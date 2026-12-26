"""Where results are saved: a Google Sheet, or a local CSV file."""

from __future__ import annotations

import csv
import os
from datetime import datetime
from pathlib import Path


class CsvScores:
    def __init__(self, path: str | Path = "scores.csv"):
        self.path = Path(path)

    def add(self, winner: str, loser: str) -> None:
        with self.path.open("a", newline="", encoding="utf-8") as file:
            csv.writer(file).writerow([_now(), winner, loser])

    def all(self) -> list[list[str]]:
        if not self.path.exists():
            return []
        with self.path.open(newline="", encoding="utf-8") as file:
            return list(csv.reader(file))


class SheetScores:
    def __init__(self, key_file: str, sheet_name: str):
        import gspread  # only needed for the cloud scoreboard

        self.sheet = gspread.service_account(filename=key_file).open(sheet_name).sheet1

    def add(self, winner: str, loser: str) -> None:
        self.sheet.append_row([_now(), winner, loser])

    def all(self) -> list[list[str]]:
        return self.sheet.get_all_values()


def _now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def open_scores() -> CsvScores | SheetScores:
    """Use Google Sheets when GOOGLE_KEY_FILE is set, and a CSV file otherwise."""
    key_file = os.environ.get("GOOGLE_KEY_FILE")
    if key_file:
        return SheetScores(key_file, os.environ.get("SHEET_NAME", "tic-tac-toe-scores"))
    return CsvScores(os.environ.get("SCORES_FILE", "scores.csv"))
