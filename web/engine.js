// Browser version of tictactoe/engine.py and tictactoe/display.py. Same rules, same colours.
export const EMPTY = 0, PLAYER = 1, COMPUTER = 2;
const LINES = [[0, 1, 2], [3, 4, 5], [6, 7, 8], [0, 3, 6], [1, 4, 7], [2, 5, 8], [0, 4, 8], [2, 4, 6]];
const PREFERENCE = [4, 0, 2, 6, 8, 1, 3, 5, 7];
const GRID = "0 204 0", BLUE = "40 90 255", RED = "255 40 30", YELLOW = "255 230 0";

export const winningLine = (b) => LINES.find(([x, y, z]) => b[x] && b[x] === b[y] && b[y] === b[z]) ?? null;
export const winner = (b) => (winningLine(b) ? b[winningLine(b)[0]] : EMPTY);
export const isOver = (b) => Boolean(winner(b)) || !b.includes(EMPTY);
export const freeSquares = (b) => PREFERENCE.filter((s) => b[s] === EMPTY);

export function completingSquare(b, side) {
  for (const line of LINES) {
    const values = line.map((s) => b[s]);
    if (values.filter((v) => v === side).length === 2 && values.includes(EMPTY)) {
      return line[values.indexOf(EMPTY)];
    }
  }
  return null;
}

function score(board, square, side) {
  const b = [...board];
  b[square] = side;
  const left = b.filter((v) => v === EMPTY).length;
  if (winner(b)) return side === COMPUTER ? left + 1 : -(left + 1);
  if (!left) return 0;
  const other = side === COMPUTER ? PLAYER : COMPUTER;
  const scores = freeSquares(b).map((s) => score(b, s, other));
  return other === COMPUTER ? Math.max(...scores) : Math.min(...scores);
}

export function computerMove(b, level) {
  const free = freeSquares(b);
  if (level === "easy") return free[Math.floor(Math.random() * free.length)];
  if (level === "normal") return completingSquare(b, COMPUTER) ?? completingSquare(b, PLAYER) ?? free[0];
  const scores = free.map((s) => score(b, s, COMPUTER));
  return free[scores.indexOf(Math.max(...scores))];
}

export function render(b, cursor) {
  return Array.from({ length: 64 }, (_, i) => {
    const y = i >> 3, x = i & 7;
    if (x === 2 || x === 5 || y === 2 || y === 5) return GRID;
    const square = Math.floor(y / 3) * 3 + Math.floor(x / 3);
    const diagonal = y % 3 === x % 3;
    if (b[square] === PLAYER && diagonal) return BLUE;
    if (b[square] === COMPUTER && !diagonal) return RED;
    if (square === cursor) return YELLOW;
    return null;
  });
}
