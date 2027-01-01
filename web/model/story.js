// The story. T is the place in it: 0 start, 1 your turn, 2 the bug, 3 every game, 4 the Wi-Fi, 5 the real one.
import { MathUtils } from 'three';
const { smootherstep: sss, lerp, degToRad } = MathUtils;
export const END = 5;

/** The camera. A box (w, h) around `at` always fits in the free part of the window. */
const VIEW = {
  wide: [
    { at: [0, 4.55, 0], az: 22, el: 10, w: 12.9, h: 9.8, area: [0.43, 0.06, 0.985, 0.985] },
    { at: [0, 4.6, 0], az: 6, el: 6, w: 12.6, h: 9.6, area: [0.43, 0.07, 0.985, 0.985] },
    { at: [0, 4.6, 0], az: -14, el: 9, w: 12.8, h: 9.8, area: [0.43, 0.07, 0.985, 0.985] },
    { at: [0, 4.6, 0], az: 7, el: 6, w: 12.8, h: 9.8, area: [0.43, 0.07, 0.985, 0.985] },
    { at: [0, 4.2, 0.6], az: -5, el: 15, w: 20.4, h: 11, area: [0.41, 0.07, 0.99, 0.985] },
    { at: [-1.9, 4.5, 0], az: 17, el: 11, w: 17.4, h: 10.6, area: [0.47, 0.06, 0.99, 0.985] },
  ],
  tall: [
    { at: [0, 4.55, 0], az: 17, el: 10, w: 13, h: 10, area: [0, 0.075, 1, 0.52] },
    { at: [0, 4.6, 0], az: 3, el: 6, w: 12.4, h: 9.7, area: [0, 0.075, 1, 0.52] },
    { at: [0, 4.6, 0], az: -10, el: 9, w: 12.8, h: 9.9, area: [0, 0.075, 1, 0.52] },
    { at: [0, 4.6, 0], az: 3, el: 6, w: 12.5, h: 9.8, area: [0, 0.075, 1, 0.52] },
    { at: [0, 4.2, 0.6], az: -4, el: 17, w: 20.6, h: 11, area: [0, 0.075, 1, 0.52] },
    { at: [-1.3, 4.5, 0], az: 16, el: 11, w: 16.4, h: 10.4, area: [0, 0.075, 1, 0.52] },
  ],
};
/** `tops`: on a phone, how far down the text of each part starts. The device stays above it. */
export function views(width, height, fov, tops) {
  const wide = width / height > 0.95, tan = Math.tan(degToRad(fov / 2));
  return VIEW[wide ? 'wide' : 'tall'].map((v, n) => {
    const [x0, y0, x1, last] = v.area, y1 = wide || !tops ? last : Math.min(0.64, Math.max(0.28, tops[n] - 0.01));
    const perPixel = Math.max(v.w / ((x1 - x0) * width), v.h / ((y1 - y0) * height));
    return { x: v.at[0], y: v.at[1], z: v.at[2], az: v.az, el: v.el, d: (perPixel * height) / (2 * tan), sx: (x0 + x1) / 2 - 0.5, sy: (y0 + y1) / 2 - 0.5 };
  });
}
export function between(t) {
  const i = Math.min(END - 1, Math.max(0, Math.floor(t + 0.15)));
  return [i, i + 1, sss(t, i + 0.16, i + 0.86)];
}
function track(keys, t) {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) if (t < keys[i][0]) return lerp(keys[i - 1][1], keys[i][1], sss(t, keys[i - 1][0], keys[i][0]));
  return keys[keys.length - 1][1];
}
const KEYS = {
  spin: [[2.3, 0], [2.88, 1], [3.16, 1], [3.72, 2]], // to the back with the 521 lamps, and round to the front
  pair: [[3.3, 0], [3.84, 1], [4.2, 1], [4.66, 0]],  // the scoreboard slides in
  open: [[4.6, 0], [5, 1]],                          // the cover opens
  day: [[4.58, 0], [5, 1]],
};
export const at = (name, t) => track(KEYS[name], t);
