import csv

import pytest

from tictactoe.scores import Scores
from tictactoe.server import create_app


class FakeSheet:
    """Stands in for Google Sheets, and can be switched off like a network."""

    def __init__(self):
        self.rows, self.online = [], True

    def connect(self):
        if not self.online:
            raise ConnectionError("no network")
        return self.append_rows

    def append_rows(self, rows):
        if not self.online:
            raise ConnectionError("no network")
        self.rows += rows


@pytest.fixture
def sheet():
    return FakeSheet()


@pytest.fixture
def scores(tmp_path, sheet):
    return Scores(tmp_path / "scores.csv", sheet.connect)


def test_results_are_kept_on_the_pi(scores):
    scores.add("Sam", "Won", "easy")
    scores.add("Sam", "Draw", "hard")
    assert [row[1:] for row in scores.all()] == [["Sam", "Won", "easy"], ["Sam", "Draw", "hard"]]


def test_unknown_result_is_an_error(scores):
    with pytest.raises(ValueError):
        scores.add("Sam", "win", "easy")


def test_each_result_is_sent_once(scores, sheet):
    scores.add("Sam", "Won", "easy")
    assert scores.sync() and scores.sync()
    scores.add("Sam", "Lost", "hard")
    assert scores.waiting() == 1
    assert scores.sync()
    assert [row[2] for row in sheet.rows] == ["Won", "Lost"]
    assert scores.waiting() == 0


@pytest.mark.parametrize("connected_first", [True, False])
def test_results_wait_when_the_network_is_down(scores, sheet, connected_first):
    if connected_first:
        scores.add("Sam", "Won", "easy")
        scores.sync()
    already = len(sheet.rows)
    sheet.online = False
    scores.add("Sam", "Lost", "hard")
    scores.add("Sam", "Draw", "hard")
    assert scores.sync() is False
    assert scores.waiting() == 2
    sheet.online = True
    assert scores.sync()
    assert [row[2] for row in sheet.rows[already:]] == ["Lost", "Draw"]


def test_waiting_results_survive_a_restart(tmp_path, scores, sheet):
    sheet.online = False
    scores.add("Sam", "Lost", "hard")
    scores.sync()
    sheet.online = True
    assert Scores(tmp_path / "scores.csv", sheet.connect).sync()
    assert len(sheet.rows) == 1


def test_a_new_scores_file_starts_sending_again(scores, sheet):
    for _ in range(3):
        scores.add("Sam", "Lost", "hard")
    scores.sync()
    scores.path.unlink()
    scores.add("Sam", "Won", "easy")
    assert scores.sync()
    assert len(sheet.rows) == 4


def test_without_a_sheet_nothing_waits(tmp_path):
    scores = Scores(tmp_path / "scores.csv")
    scores.add("Sam", "Won", "easy")
    assert scores.sync()
    assert scores.waiting() == 0


def test_scoreboard_page(scores, sheet):
    client = create_app(scores).test_client()
    assert "No results yet" in client.get("/").text
    scores.add("<b>Sam</b>", "Won", "easy")
    scores.add("Sam", "Draw", "hard")
    page = client.get("/").text
    assert "1 won, 0 lost, 1 drawn" in page
    assert "2 not in the Google Sheet yet" in page
    assert "&lt;b&gt;Sam" in page and "<b>Sam" not in page
    assert page.index("Draw</td>") < page.index("Won</td>")  # newest first


def test_page_survives_a_damaged_row(scores):
    with scores.path.open("w", newline="") as file:
        csv.writer(file).writerow(["2024-04-09 17:22", "Sam"])
    assert create_app(scores).test_client().get("/").status_code == 200
