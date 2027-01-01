// The game and its buttons. This part also works without 3D; the 3D device only listens to it.
import { COMPUTER, EMPTY, PLAYER, completingSquare, computerMove, freeSquares, isOver, winner, winningLine } from './engine.js?v=1';

const root = document.documentElement, $ = (s) => document.querySelector(s), $$ = (s) => [...document.querySelectorAll(s)];
const wait = (ms) => new Promise((done) => setTimeout(done, ms));
const keys = $$('.board button'), NAMES = { [EMPTY]: 'empty', [PLAYER]: 'you', [COMPUTER]: 'computer' }, tip = $('#tip'), show = $('#show'), levels = $$('.levels button');
const score = { you: 0, computer: 0 };
let board = Array(9).fill(EMPTY), cursor = 4, state = 'player', turn = 0, level = 'normal', sign = ['Your turn', 'you'];

function tell(big, tone, words) { sign = [big, tone]; if (words) tip.textContent = words; draw(); }
function draw() {
  const line = winningLine(board), mine = state === 'player' || state === 'demo';
  keys.forEach((key, s) => {
    key.setAttribute('aria-label', `Row ${Math.floor(s / 3) + 1}, column ${(s % 3) + 1}: ${NAMES[board[s]]}`);
    key.tabIndex = s === cursor ? 0 : -1; key.className = ['', 'o', 'x'][board[s]] + (line?.includes(s) ? ' win' : '') + (s === cursor && mine ? ' here' : '');
  });
  window.game.now = { board: [...board], cursor: mine ? cursor : -1, line: line && (winner(board) === PLAYER || state === 'over') ? line : null, big: sign[0], tone: sign[1], small: `You ${score.you}`, last: `Computer ${score.computer}` };
  document.dispatchEvent(new CustomEvent('game', { detail: window.game.now }));
}
function start() {
  turn += 1; board = Array(9).fill(EMPTY); cursor = 4; state = 'player'; show.textContent = 'Show me';
  tell('Your turn', 'you', 'You are the blue O. The computer is the red X. Tap a square. Three in a row wins.');
}
function finish(mine) {
  state = 'over'; const side = winner(board);
  if (mine && side === PLAYER) score.you += 1; if (mine && side === COMPUTER) score.computer += 1;
  if (side === PLAYER) tell('You win', 'win', mine ? (level === 'easy' ? 'You beat it. Try Normal, or tap the board to play again.' : 'You beat it. Now try Hard, or tap the board to play again.') : 'That’s how to win. Tap the board and try it yourself.');
  else if (side === COMPUTER) tell('It wins', 'computer', 'The computer got three in a row. Tap the board to try again.');
  else tell('Draw', '', level === 'hard' ? 'A draw. That’s the best anyone can do on Hard. Tap the board to play again.' : 'A draw. Nobody got three in a row. Tap the board to play again.');
}
async function reply(mine) {
  const now = turn; state = 'busy';
  if (isOver(board)) { finish(mine); return false; }
  tell('Thinking', 'computer'); await wait(650); if (now !== turn) return false;
  board[computerMove(board, level)] = COMPUTER;
  if (isOver(board)) { finish(mine); return false; }
  cursor = freeSquares(board)[0]; return true;
}
async function place(s) {
  if (state === 'demo' || state === 'over') return start();
  if (state !== 'player') return undefined;
  cursor = s; if (board[s] !== EMPTY) return tell('Your turn', 'you', 'That square is taken. Pick an empty one.');
  board[s] = PLAYER;
  if (!(await reply(true))) return undefined;
  state = 'player';
  return tell('Your turn', 'you', completingSquare(board, PLAYER) !== null ? 'Look closely. You can win with this move.' : completingSquare(board, COMPUTER) !== null ? 'Careful. The computer can finish a row. Block it.'
    : level === 'hard' ? 'Hard never loses, so aim for a draw.' : 'Your turn. Get two in a row.');
}

// "Show me" plays the best moves against the chosen level
const known = new Map();
function value(b) { // how good this position is for the player, who has just moved
  if (isOver(b)) return winner(b) === PLAYER ? 1 + b.filter((v) => !v).length / 20 : 0;
  const key = b.join('') + level; if (known.has(key)) return known.get(key);
  const answers = level === 'easy' ? freeSquares(b) : [computerMove(b, level)];
  const total = answers.reduce((sum, s) => { const next = [...b]; next[s] = COMPUTER; return sum + (winner(next) ? -1 : isOver(next) ? 0 : best(next)[0]); }, 0) / answers.length;
  known.set(key, total); return total;
}
function best(b) { return freeSquares(b).map((s) => { const next = [...b]; next[s] = PLAYER; return [value(next), s]; }).reduce((x, y) => (y[0] > x[0] ? y : x)); }
async function demo() {
  if (show.textContent === 'Stop') return start();
  start(); const now = turn; state = 'demo'; show.textContent = 'Stop'; tell('Watch', 'you', `Blue plays for you against the ${level} level.`);
  while (!isOver(board)) {
    cursor = best(board)[1]; state = 'demo'; draw(); await wait(900); if (now !== turn) return undefined;
    board[cursor] = PLAYER; if (!(await reply(false))) break;
  }
  if (now === turn) show.textContent = 'Show me'; return undefined;
}

window.game = { now: null, place, point(s) { if (state === 'player' && s !== cursor) { cursor = s; draw(); } } };
keys.forEach((key, s) => { key.addEventListener('click', () => place(s)); key.addEventListener('focus', () => window.game.point(s)); });
$('.board').addEventListener('keydown', (e) => {
  const r = Math.floor(cursor / 3), c = cursor % 3, to = { ArrowUp: [Math.max(r - 1, 0), c], ArrowDown: [Math.min(r + 1, 2), c], ArrowLeft: [r, Math.max(c - 1, 0)], ArrowRight: [r, Math.min(c + 1, 2)] }[e.key];
  if (!to) return; e.preventDefault(); cursor = to[0] * 3 + to[1]; draw(); keys[cursor].focus({ preventScroll: true });
});
$('#again').addEventListener('click', start); show.addEventListener('click', demo);
levels.forEach((b) => b.addEventListener('click', () => { level = b.dataset.level; levels.forEach((o) => o.setAttribute('aria-pressed', o === b)); start(); }));
root.classList.add('ready'); start();
