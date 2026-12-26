# Raspberry Pi Tic-Tac-Toe

[![Live preview](https://img.shields.io/badge/Live_preview-Play_in_your_browser-2ea44f?style=for-the-badge)](https://harikantsharmag.github.io/raspberry-pi-tic-tac-toe/)

An IoT engineering project by **Harikant Sharma** and **Aastha Mistry**: a tic-tac-toe game in Python for the Raspberry Pi Sense HAT, with a scoreboard stored in Google Sheets and shown on a Flask web page.

[![Tic-tac-toe on a simulated 8x8 Sense HAT LED matrix](web/preview.png)](https://harikantsharmag.github.io/raspberry-pi-tic-tac-toe/)

The original game running on the Sense HAT in April 2024:

![A Raspberry Pi Sense HAT held in one hand, with a tic-tac-toe game lit up on its LED matrix](web/raspberry-pi-2024.jpg)

## Features

- **LED matrix display.** The board, pieces and cursor are drawn on the Sense HAT's 8x8 LEDs.
- **Joystick control.** Move with the joystick and press it to place a piece.
- **Three computer levels.** Pick one with the joystick. Easy is random, normal wins or blocks when it can, and hard searches every possible game so it never loses.
- **Cloud scoreboard.** Each result is saved on the Pi, then copied to Google Sheets through its API. If the network drops, the game carries on and the results are sent later.
- **Web page.** A Flask server on the Pi lists the results for any device on the same network.

## How it works

```mermaid
flowchart LR
    J[Sense HAT joystick] --> P[play.py]
    P --> E[engine.py<br>rules and computer player]
    P --> D[display.py<br>8x8 LED matrix]
    P --> S[scores.py]
    S --> C[(CSV file on the Pi)]
    C --> F[server.py<br>Flask web page]
    C -. when online .-> G[(Google Sheets)]
```

## Technologies

Python, Raspberry Pi, Sense HAT, Flask, Google Sheets API (gspread), JavaScript, pytest, GitHub Actions

## Run it on a Raspberry Pi

```bash
git clone https://github.com/Harikantsharmag/raspberry-pi-tic-tac-toe.git
cd raspberry-pi-tic-tac-toe
sudo apt install sense-hat
python -m venv --system-site-packages .venv && source .venv/bin/activate
pip install -r requirements.txt

python -m tictactoe.play --name Harikant
python -m tictactoe.server          # scoreboard at http://<pi-address>:5000
```

No Raspberry Pi? Install the [Sense HAT emulator](https://sense-emu.readthedocs.io/) and add `--emulator`.

To use Google Sheets, create a service account key, share your sheet with the account's email address, and set two variables. Never commit the key.

```bash
export GOOGLE_KEY_FILE=/home/pi/keys/sheets.json
export SHEET_NAME=tic-tac-toe-scores
```

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

The tests play every possible game against the hard level to confirm it never loses. They also play whole games on the Raspberry Pi Foundation's Sense HAT emulator, switch the network off in the middle of saving scores, and check that the browser version makes the same moves as the Python one.

## Background

This began in 2024 as coursework for Communications Engineering (IENG 2530) at Humber Polytechnic, and ran on a Raspberry Pi. This repository is a 2026 rewrite. Playing every possible game against the 2024 code showed that it never counted three in a row along the bottom, so the rewrite tests every line. The rewrite has been tested on the official Sense HAT emulator, and not yet on the physical board.

## Authors

**Harikant Sharma**, Information Systems Engineering student at Humber Polytechnic, Toronto: [GitHub](https://github.com/Harikantsharmag), [LinkedIn](https://www.linkedin.com/in/harikant-sharma-a05b2a240/), [portfolio](https://harikant.net)

**Aastha Mistry**, original course project partner

## License

[MIT](LICENSE)
