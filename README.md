# Raspberry Pi Tic-Tac-Toe

**A tic-tac-toe machine that fits in one hand.** You play against the computer on a Raspberry Pi, a computer the size of a bank card. The board is 64 small lights, you move with a tiny joystick, and every result goes to an online scoreboard.

**[Play it in your browser](https://harikantsharmag.github.io/raspberry-pi-tic-tac-toe/)**

[![A white handheld game with a large glowing tic-tac-toe board. Three blue circles fill the bottom row, but the small screen asks: no winner?](web/preview.png)](https://harikantsharmag.github.io/raspberry-pi-tic-tac-toe/)

By **Harikant Sharma** and **Aastha Mistry**, for Communications Engineering (IENG 2530) at Humber Polytechnic in Toronto.

| The 2024 game on a real Raspberry Pi |
|---|
| <img src="web/raspberry-pi-2024.jpg" width="320" alt="A Raspberry Pi with a Sense HAT held in one hand, with a tic-tac-toe game glowing on its 64 lights"> |

## What it does

- **Three levels.** Pick one with the joystick. Easy plays at random, normal wins or blocks when it can, and hard never loses.
- **Scores that survive a lost connection.** Each result is saved on the Pi first, then copied to Google Sheets. If the network drops, the game carries on and the scores are sent later.
- **A scoreboard page.** Any phone or laptop on the same network can open it.

## How it works

```mermaid
flowchart LR
    J[Joystick] --> P[play.py]
    P --> E[engine.py<br>rules and computer player]
    P --> D[display.py<br>64 lights]
    P --> S[scores.py]
    S --> C[(CSV file on the Pi)]
    C --> F[server.py<br>scoreboard page]
    C -. when online .-> G[(Google Sheets)]
```

Built with Python, Raspberry Pi, Sense HAT, Flask, the Google Sheets API (gspread), pytest and GitHub Actions.

## Run it on a Raspberry Pi

You need a Raspberry Pi with a [Sense HAT](https://www.raspberrypi.com/products/sense-hat/), an add-on board with the lights and joystick.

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

- Every possible game against the hard level: the computer wins 368, draws 153 and loses none.
- Whole games on the Raspberry Pi Foundation's Sense HAT emulator, played by a test that reads the lights and moves the joystick.
- The network switched off while scores are being saved.
- The browser game compared with the Python one in 3,055 positions.

## What we learned

- **Test every case.** Playing every possible game against the 2024 code showed that it never counted three in a row along the bottom. Seven of the eight winning lines worked, so it looked fine.
- **Plan for the network to fail.** The 2024 game stopped with an error if the Wi-Fi was down. Saving locally first fixed that.
- **Keep the rules apart from the hardware.** The rules can then be tested on any computer, and reused in the browser.

## Who did what

Harikant Sharma and Aastha Mistry built the 2024 game together, and it ran on a real Raspberry Pi. In 2026 Harikant relaunched it with new code and a website. The new version has been tested on the official Sense HAT emulator, not on a physical board.

**Harikant Sharma** is a Bachelor of Engineering (Honours) student in Information Systems Engineering at Humber Polytechnic: [GitHub](https://github.com/Harikantsharmag), [LinkedIn](https://www.linkedin.com/in/harikant-sharma-a05b2a240/), [portfolio](https://harikant.net/)

The website is [index.html](index.html), with the 3D scene in [web/model](web/model). Build the scene with `npm install` and `npm run build` in the `web` folder.

## History

The original game was built and shown in 2024. This version was first released on 26 December 2026. The project moved to a new repository on 29 December 2026, so the repository looks newer than the work in it. Every change keeps its original date.

## License

[MIT](LICENSE). The website font, Mona Sans, uses the [SIL Open Font License](web/fonts/LICENSES.txt), and the 3D scene uses [three.js](web/LIBRARIES.txt) (MIT).
