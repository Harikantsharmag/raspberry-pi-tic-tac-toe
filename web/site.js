import { COMPUTER, EMPTY, PLAYER, completingSquare, computerMove, freeSquares, isOver, render, winner, winningLine } from "./engine.js?v=1";

const $ = (id) => document.getElementById(id);
const calm = matchMedia("(prefers-reduced-motion: reduce)");
const wait = (ms) => new Promise((done) => setTimeout(done, ms));
const LIGHT = { null: "#b0", "0 204 0": "#bg", "40 90 255": "#bb", "255 40 30": "#br", "255 230 0": "#by" };
const paint = (group, board, cursor) => render(board, cursor).forEach((colour, i) => {
  if (group.children[i].getAttribute("href") !== LIGHT[colour]) group.children[i].setAttribute("href", LIGHT[colour]);
});
/** Run once when an element scrolls into view. */
const onSight = (element, run, share = 0.35) => new IntersectionObserver((entries, watcher) => {
  if (entries.some((entry) => entry.isIntersecting)) { watcher.disconnect(); run(); }
}, { threshold: share }).observe(element);

/* ---------- the game ---------- */
const squares = [...document.querySelectorAll(".squares button")];
const NAMES = { [EMPTY]: "empty", [PLAYER]: "you", [COMPUTER]: "computer" };
const score = { human: 0, computer: 0 };
let board = [2, 0, 2, 0, 1, 0, 0, 0, 1], cursor = 1, state = "player", turn = 0; // the opening puzzle

const level = () => document.querySelector("[name=level]:checked").value;
const say = (sign, tip) => { $("msg").textContent = sign; if (tip) $("tip").innerHTML = tip; };

function draw(showCursor = state === "player" || state === "demo") {
  paint($("lights"), board, showCursor ? cursor : -1);
  squares.forEach((button, s) => {
    button.setAttribute("aria-label", `Row ${Math.floor(s / 3) + 1}, column ${(s % 3) + 1}: ${NAMES[board[s]]}`);
    button.tabIndex = s === cursor ? 0 : -1;
  });
}

function start() {
  turn += 1;
  board = Array(9).fill(EMPTY);
  cursor = 4;
  state = "player";
  $("show").textContent = "Show me";
  say("Your turn", "<strong>You are blue.</strong> Tap a square, or use the arrows and the yellow button. Three in a row wins.");
  draw();
}

async function finish(mine) {
  state = "over";
  const side = winner(board), line = winningLine(board), current = turn;
  if (mine && side === PLAYER) $("human").textContent = score.human += 1;
  if (mine && side === COMPUTER) $("computer").textContent = score.computer += 1;
  if (mine) {
    if (side === PLAYER) say("You win", `<strong>You beat the machine!</strong> ${level() === "hard" ? "" : "Try a harder level, or tap the board to play again."}`);
    else if (side === COMPUTER) say("It wins", "<strong>The machine got three in a row.</strong> Tap the board to try again.");
    else say("Draw", `<strong>A draw.</strong> ${level() === "hard" ? "That’s the best anyone can do on Hard." : "Nobody got three in a row."} Tap the board to play again.`);
  }
  draw(false);
  if (!line || calm.matches) return;
  const without = board.map((value, s) => (line.includes(s) ? EMPTY : value));
  for (let i = 0; i < 3; i += 1) {
    await wait(350);
    if (current !== turn) return;
    paint($("lights"), without, -1);
    await wait(250);
    if (current !== turn) return;
    draw(false);
  }
}

async function reply(mine) {
  const current = turn;
  state = "busy";
  draw(false);
  if (isOver(board)) { finish(mine); return false; }
  if (mine) say("Thinking");
  await wait(550);
  if (current !== turn) return false;
  board[computerMove(board, level())] = COMPUTER;
  if (isOver(board)) { finish(mine); return false; }
  cursor = freeSquares(board)[0];
  return true;
}

async function place(square) {
  if (state === "demo" || state === "over") return start();
  if (state !== "player") return undefined;
  cursor = square;
  if (board[square] !== EMPTY) { say("Taken", "That square is taken. Pick an empty one."); return draw(); }
  const blocked = completingSquare(board, COMPUTER) !== null;
  board[square] = PLAYER;
  const goodBlock = blocked && completingSquare(board, COMPUTER) === null && !winner(board);
  if (!(await reply(true))) return undefined;
  state = "player";
  const danger = completingSquare(board, COMPUTER) !== null, chance = completingSquare(board, PLAYER) !== null;
  say("Your turn", level() === "hard" ? "Your turn. Hard never loses, so aim for a draw."
    : chance ? "<strong>Look closely.</strong> You can win with this move."
      : danger ? "<strong>Careful.</strong> The computer can finish a row with its next move. Block it."
        : goodBlock ? "<strong>Good block.</strong> Now build your own row." : "Your turn. Get two in a row to threaten the machine.");
  return draw();
}

function move(direction) {
  if (state === "over" || state === "demo") return start();
  if (state !== "player") return undefined;
  if (direction === "middle") return place(cursor);
  const row = Math.floor(cursor / 3), column = cursor % 3;
  const [r, c] = { up: [Math.max(row - 1, 0), column], down: [Math.min(row + 1, 2), column], left: [row, Math.max(column - 1, 0)], right: [row, Math.min(column + 1, 2)] }[direction];
  cursor = r * 3 + c;
  return draw();
}

/* "Show me" plays the best moves against the chosen level */
const known = new Map();
function value(b, lv) { // how good this position is for the player, who has just moved
  if (isOver(b)) return winner(b) === PLAYER ? 1 + b.filter((v) => !v).length / 20 : 0;
  const key = b.join("") + lv;
  if (known.has(key)) return known.get(key);
  const replies = lv === "easy" ? freeSquares(b) : [computerMove(b, lv)];
  let total = 0;
  for (const s of replies) {
    const after = b.with ? b.with(s, COMPUTER) : Object.assign([...b], { [s]: COMPUTER });
    total += winner(after) ? -1 : isOver(after) ? 0 : best(after, lv)[0];
  }
  known.set(key, total / replies.length);
  return total / replies.length;
}
function best(b, lv) {
  return freeSquares(b).map((s) => [value(Object.assign([...b], { [s]: PLAYER }), lv), s]).reduce((x, y) => (y[0] > x[0] ? y : x));
}

async function show() {
  if (state === "demo" || (state === "busy" && $("show").textContent === "Stop")) return start();
  start();
  const current = turn;
  state = "demo";
  $("show").textContent = "Stop";
  say("Watch", `<strong>Watch.</strong> Blue is playing for you against the ${level()} level.`);
  while (!isOver(board)) {
    const target = best(board, level())[1];
    draw(true);
    await wait(500);
    while (cursor !== target) {
      if (current !== turn) return undefined;
      const row = Math.floor(cursor / 3), to = Math.floor(target / 3);
      cursor += row !== to ? Math.sign(to - row) * 3 : Math.sign((target % 3) - (cursor % 3));
      draw(true);
      await wait(280);
    }
    if (current !== turn) return undefined;
    board[target] = PLAYER;
    if (!(await reply(false))) break;
    state = "demo";
  }
  if (current !== turn) return undefined;
  const side = winner(board);
  $("show").textContent = "Show me";
  return say(side === PLAYER ? "Blue wins" : side ? "Red wins" : "Draw", side === PLAYER ? "<strong>Three in a row.</strong> Now you try. Tap the board to start."
    : side ? "<strong>Red got lucky.</strong> Tap the board to try it yourself." : "<strong>A draw.</strong> Nobody can beat the hard level. Tap the board to try.");
}

squares.forEach((button, s) => button.addEventListener("click", () => place(s)));
document.querySelector(".squares").addEventListener("keydown", (event) => {
  const way = { ArrowUp: "up", ArrowDown: "down", ArrowLeft: "left", ArrowRight: "right" }[event.key];
  if (!way) return;
  event.preventDefault();
  move(way);
  squares[cursor].focus();
});
document.querySelector(".pad").addEventListener("click", (event) => event.target.dataset.go && move(event.target.dataset.go));
$("again").addEventListener("click", start);
$("show").addEventListener("click", show);
document.querySelectorAll("[name=level]").forEach((radio) => radio.addEventListener("change", start));

/* ---------- the bottom row the 2024 code missed ---------- */
const BEFORE = [2, 1, 2, 0, 2, 0, 1, 0, 1], WIN = [2, 1, 2, 0, 2, 0, 1, 1, 1], AFTER = [2, 1, 2, 2, 2, 0, 1, 1, 1];
const old = $("old"), fresh = $("new");
const sign = (figure, text) => { figure.querySelector(".lampbox").textContent = text; };
let bugTurn = 0;
$("win").addEventListener("click", async () => {
  const current = bugTurn += 1;
  fresh.classList.remove("won");
  if ($("win").textContent !== "Play the winning move") {
    [old, fresh].forEach((figure) => { paint(figure.querySelector(".lights"), BEFORE, 7); sign(figure, "Your move"); });
    $("win").textContent = "Play the winning move";
    $("winsay").textContent = "";
    return;
  }
  $("win").textContent = "Reset the boards";
  [old, fresh].forEach((figure) => paint(figure.querySelector(".lights"), WIN, -1));
  fresh.classList.add("won");
  sign(fresh, "You win");
  sign(old, "Keep playing");
  $("winsay").textContent = "The 2026 game says you win. The 2024 game says nothing and lets the computer play on.";
  await wait(1100);
  if (current === bugTurn) paint(old.querySelector(".lights"), AFTER, -1); // what the old code really did next
});
[old, fresh].forEach((figure) => paint(figure.querySelector(".lights"), BEFORE, 7));

/* ---------- the Wi-Fi cable ---------- */
const net = $("net"), tickets = [1, 2, 3].map((n) => [...net.querySelectorAll(`.t${n}`)]);
const count = (n) => net.querySelectorAll(".count").forEach((text) => { text.textContent = n ? `${n} waiting` : "Empty"; });
let netTurn = 0;
$("cable").addEventListener("click", async () => {
  const current = netTurn += 1, plugIn = !net.classList.contains("on-line");
  net.classList.toggle("on-line", plugIn);
  $("cable").textContent = plugIn ? "Pull out the cable" : "Plug it back in";
  if (plugIn) {
    $("netsay").textContent = "Connected. Sending the scores…";
    for (const n of [3, 2, 1]) {
      tickets[n - 1].forEach((ticket) => { if (!ticket.matches(".gone,.up")) ticket.classList.add("sent"); });
      await wait(calm.matches ? 0 : 260);
      if (current !== netTurn) return;
    }
    count(0);
    await wait(calm.matches ? 0 : 700);
    if (current === netTurn) $("netsay").textContent = "All scores are safe on the online scoreboard.";
    return;
  }
  tickets.flat().forEach((ticket) => { ticket.classList.remove("sent"); ticket.classList.add("up"); });
  count(0);
  $("netsay").textContent = "No connection. The game keeps going.";
  for (const n of [1, 2, 3]) {
    await wait(calm.matches ? 150 : 650);
    if (current !== netTurn) return;
    tickets[n - 1].forEach((ticket) => ticket.classList.remove("up"));
    count(n);
  }
  $("netsay").textContent = "Three scores are waiting on the device.";
});

/* ---------- small movements while scrolling ---------- */
const shrink = document.querySelector(".shr"), pond = document.querySelector(".dk"), wall = document.querySelector(".wall");
if (!calm.matches && "IntersectionObserver" in window) {
  if (shrink.getBoundingClientRect().top > innerHeight * 0.7) {
    shrink.classList.add("wait");
    onSight(document.querySelector(".shrink"), () => shrink.classList.remove("wait"), 0.45);
  }
  onSight(document.querySelector(".ducks.wide").clientWidth ? document.querySelector(".ducks.wide") : document.querySelector(".ducks.slim"), () => pond.classList.add("float"));
  onSight(wall, () => wall.classList.add("lighting"), 0.3);
}
