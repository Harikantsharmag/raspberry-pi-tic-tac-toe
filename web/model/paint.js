// Everything that is printed on the device: its name, the small screen, the labels on the back.
import * as T from 'three';

const FONT = '"Mona Sans Variable", "Mona Sans", system-ui, sans-serif', INK = '#15181c';
let sharpness = 1;
export const setSharpness = (k) => { sharpness = k; };

export function sheet(w, h, ppu, draw) {
  const k = ppu * sharpness, c = document.createElement('canvas');
  c.width = Math.round(w * k); c.height = Math.round(h * k);
  const g = c.getContext('2d'), t = new T.CanvasTexture(c);
  g.scale(k, k);
  t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8;
  const redraw = (...args) => { g.save(); g.clearRect(0, 0, w, h); draw(g, w, h, ...args); g.restore(); t.needsUpdate = true; };
  redraw();
  return { texture: t, redraw };
}
export function write(g, text, x, y, size, { weight = 600, stretch = 'normal', align = 'left', fill = INK, gap = 0, fit = 0 } = {}) {
  g.save(); g.translate(x, y); g.scale(size / 100, size / 100); // sizes on the model are tiny, so text is set at 100 times
  g.font = `${weight} 100px ${FONT}`;
  if ('fontStretch' in g) g.fontStretch = stretch;
  if ('letterSpacing' in g) g.letterSpacing = `${gap}px`;
  g.textAlign = align; g.textBaseline = 'alphabetic'; g.fillStyle = fill;
  if (fit) { const k = Math.min(1, (fit * 100) / size / g.measureText(text).width); g.scale(k, k); }
  g.fillText(text, 0, 0);
  g.restore();
}
const BOLD = { weight: 780, stretch: 'semi-expanded', gap: -1.5 };

export const name = (g, w, h) => {
  g.fillStyle = '#e2432a'; g.beginPath(); g.roundRect(0.02, 0.06, 0.13, h - 0.12, 0.05); g.fill();
  write(g, 'Raspberry Pi', 0.34, 0.5, 0.47, { ...BOLD, fit: w - 0.36 }); write(g, 'Tic-Tac-Toe', 0.34, 1.02, 0.47, { ...BOLD, fit: w - 0.36 });
};
export const text = (words, size, align = 'left', fill = INK) => (g, w, h) => write(g, words, align === 'left' ? 0.02 : w / 2, h / 2 + size * 0.35, size, { ...BOLD, align, fill, fit: w });
export const boxName = (g, w, h) => {
  g.fillStyle = '#e2432a'; g.beginPath(); g.roundRect(0.02, 0.08, 0.12, h - 0.16, 0.05); g.fill();
  write(g, 'Scoreboard', 0.32, h / 2 + 0.17, 0.48, { ...BOLD, fit: w - 0.34 });
};

/** The small screen: one big line and up to two small ones. */
export function screen(g, w, h, big = '', small = '', tone = '#fff', last = '') {
  g.fillStyle = '#0a0504'; g.fillRect(0, 0, w, h);
  write(g, big, 0.24, h * (last ? 0.4 : 0.52), 0.68, { weight: 760, stretch: 'semi-expanded', gap: -2, fill: tone, fit: w - 0.46 });
  write(g, small, 0.26, h * (last ? 0.66 : 0.82), 0.34, { weight: 580, fill: 'rgba(255,255,255,.88)', fit: w - 0.5 });
  if (last) write(g, last, 0.26, h * 0.88, 0.34, { weight: 580, fill: 'rgba(255,255,255,.88)', fit: w - 0.5 });
}
export function glow(g, w, h) {
  const r = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
  for (let i = 0; i <= 10; i++) { const k = i / 10; r.addColorStop(k, `rgba(255,255,255,${(Math.exp(-k * k * 5) * (1 - k)).toFixed(4)})`); }
  g.fillStyle = '#000'; g.fillRect(0, 0, w, h); g.fillStyle = r; g.fillRect(0, 0, w, h);
}
export function shade(g, w, h) {
  const r = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
  r.addColorStop(0, 'rgba(0,0,0,.9)'); r.addColorStop(0.55, 'rgba(0,0,0,.6)'); r.addColorStop(1, 'rgba(0,0,0,0)');
  g.fillStyle = r; g.fillRect(0, 0, w, h);
}
