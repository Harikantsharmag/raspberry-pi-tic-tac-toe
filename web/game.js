import { COMPUTER, EMPTY, PLAYER, computerMove, freeSquares, isOver, render, winner } from "./engine.js";

const $ = (id) => document.getElementById(id);
const NAMES = { [EMPTY]: "empty", [PLAYER]: "you", [COMPUTER]: "computer" };
let board, cursor, busy, round = 0;

const lights = Array.from({ length: 64 }, () => $("leds").appendChild(document.createElement("i")));
const squares = Array.from({ length: 9 }, (_, square) => {
  const button = document.createElement("button");
  button.type = "button";
  button.tabIndex = -1;
  button.style.left = `${4.5 + (square % 3) * 32.2}%`;
  button.style.top = `${4.5 + Math.floor(square / 3) * 32.2}%`;
  button.onclick = () => { cursor = square; place(); };
  return $("leds").appendChild(button);
});

function draw(showCursor = true) {
  render(board, showCursor ? cursor : -1).forEach((colour, i) => {
    lights[i].className = colour ? "on" : "";
    if (colour) lights[i].style.setProperty("--c", colour);
  });
  squares.forEach((button, s) => button.setAttribute("aria-label",
    `Row ${Math.floor(s / 3) + 1}, column ${(s % 3) + 1}: ${NAMES[board[s]]}`));
}

function start() {
  round += 1;
  board = Array(9).fill(EMPTY);
  cursor = 4;
  busy = false;
  $("message").textContent = "Your turn";
  draw();
}

function place() {
  if (busy) return isOver(board) ? start() : undefined;
  if (board[cursor] !== EMPTY) return draw();
  board[cursor] = PLAYER;
  busy = true;
  draw(false);
  if (isOver(board)) return finish();
  $("message").textContent = "Computer's turn";
  const current = round;
  setTimeout(() => {
    if (current !== round) return;
    board[computerMove(board, $("level").value)] = COMPUTER;
    if (isOver(board)) return finish();
    busy = false;
    cursor = freeSquares(board)[0]; // never cover a piece
    $("message").textContent = "Your turn";
    draw();
  }, 450);
}

function finish() {
  draw(false);
  const side = winner(board);
  $("message").textContent = side === PLAYER ? "You win" : side === COMPUTER ? "Computer wins" : "Draw";
  if (!side) return;
  const names = side === PLAYER ? ["You", "Computer"] : ["Computer", "You"];
  const row = document.createElement("tr");
  for (const text of [new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }), ...names]) {
    row.appendChild(document.createElement("td")).textContent = text;
  }
  if ($("scores").querySelector("[colspan]")) $("scores").replaceChildren();
  $("scores").prepend(row);
  while ($("scores").children.length > 5) $("scores").lastChild.remove();
}

function go(direction) {
  if (direction === "middle") return place();
  if (busy) return;
  let row = Math.floor(cursor / 3), column = cursor % 3;
  if (direction === "up") row = Math.max(row - 1, 0);
  if (direction === "down") row = Math.min(row + 1, 2);
  if (direction === "left") column = Math.max(column - 1, 0);
  if (direction === "right") column = Math.min(column + 1, 2);
  cursor = row * 3 + column;
  draw();
}

$("stick").onclick = (event) => event.target.dataset.go && go(event.target.dataset.go);
$("again").onclick = start;
document.addEventListener("keydown", (event) => {
  if (event.target.closest("select, a, button")) return;
  const key = { ArrowUp: "up", ArrowDown: "down", ArrowLeft: "left", ArrowRight: "right", Enter: "middle", " ": "middle" }[event.key];
  if (!key) return;
  event.preventDefault();
  go(key);
});
start();
