"""Scoreboard web page: python -m tictactoe.server"""

from __future__ import annotations

from flask import Flask, render_template_string

from .scores import open_scores

PAGE = """<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Tic-tac-toe scoreboard</title>
<style>
  body { font: 18px/1.5 system-ui, sans-serif; max-width: 40rem; margin: 2rem auto; padding: 0 1rem; }
  table { width: 100%; border-collapse: collapse; }
  th, td { text-align: left; padding: .5rem; border-bottom: 1px solid #ccc; }
</style>
<h1>Tic-tac-toe scoreboard</h1>
{% if rows %}
<table>
  <tr><th>Time</th><th>Winner</th><th>Opponent</th></tr>
  {% for row in rows %}
  <tr>{% for cell in row[:3] %}<td>{{ cell }}</td>{% endfor %}</tr>
  {% endfor %}
</table>
{% else %}
<p>No results yet. Finish a game and reload this page.</p>
{% endif %}
</html>"""


def create_app(scores=None) -> Flask:
    app = Flask(__name__)
    scores = scores or open_scores()

    @app.get("/")
    def index():
        return render_template_string(PAGE, rows=scores.all()[::-1])

    return app


if __name__ == "__main__":
    create_app().run(host="0.0.0.0", port=5000)
