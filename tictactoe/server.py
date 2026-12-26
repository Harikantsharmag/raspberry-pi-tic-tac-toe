"""Scoreboard web page: python -m tictactoe.server"""

from __future__ import annotations

from collections import Counter

from flask import Flask, render_template_string

from .scores import COLUMNS, RESULTS, open_scores

PAGE = """<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="refresh" content="15">
<title>Tic-tac-toe scoreboard</title>
<style>
  :root { color-scheme: light dark; }
  body { font: 18px/1.5 system-ui, sans-serif; max-width: 40rem; margin: 2rem auto; padding: 0 1rem; }
  table { width: 100%; border-collapse: collapse; }
  th, td { text-align: left; padding: .5rem; border-bottom: 1px solid #8888; }
</style>
<h1>Tic-tac-toe scoreboard</h1>
{% if rows %}
<p>{{ totals.Won }} won, {{ totals.Lost }} lost, {{ totals.Draw }} drawn</p>
<table>
  <tr>{% for name in columns %}<th>{{ name }}</th>{% endfor %}</tr>
  {% for row in rows %}
  <tr>{% for cell in row %}<td>{{ cell }}</td>{% endfor %}</tr>
  {% endfor %}
</table>
{% if waiting %}<p>{{ waiting }} not in the Google Sheet yet. They will be sent after the next game.</p>{% endif %}
{% else %}
<p>No results yet. Finish a game and it will appear here.</p>
{% endif %}
</html>"""


def create_app(scores=None) -> Flask:
    app = Flask(__name__)
    scores = scores or open_scores()

    @app.get("/")
    def index():
        rows = scores.all()
        found = Counter(row[2] for row in rows if len(row) == len(COLUMNS))
        return render_template_string(
            PAGE, rows=rows[::-1], columns=COLUMNS, waiting=scores.waiting(),
            totals={result: found[result] for result in RESULTS})

    return app


if __name__ == "__main__":
    # Flask's own server is enough for a home network. Don't put it on the internet.
    create_app().run(host="0.0.0.0", port=5000)
