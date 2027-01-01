// Puts the device in the studio and tells the story with it. The page only calls the functions at the bottom.
import * as T from 'three';
import { createStage } from './stage.js';
import { createDevice, spot, COLOURS, MID } from './device.js';
import { setSharpness } from './paint.js';
import { GAMES } from './games.js';
import { views, between, at, END } from './story.js';

const FOV = 19, { clamp, lerp, smoothstep: ss, degToRad } = T.MathUtils;
const DAY = new T.Color('#ffffff'), GEL = ['#d8371f', '#cf2f26', '#d8371f', '#c22a2a', '#d84a24', '#a9ded5'].map((c) => new T.Color(c));
const RED = '#ff7a68', GREEN = '#58f0a8', BLUE = '#8fc0ff';
const LINES = [[0, 1, 2], [3, 4, 5], [0, 3, 6], [1, 4, 7], [2, 5, 8], [0, 4, 8], [2, 4, 6], [6, 7, 8]]; // the bottom row comes last
const BEFORE = [2, 1, 2, 0, 2, 0, 1, 0, 1], MADE = [2, 1, 2, 0, 2, 0, 1, 1, 1], PHOTO = [1, 2, 1, 0, 2, 0, 0, 0, 0];

export async function createScene(canvas, { level, onFrame = () => {} }) {
  await Promise.all(['780 40px "Mona Sans Variable"', '580 40px "Mona Sans Variable"'].map((f) => document.fonts.load(f, 'Tic-Tac-Toe'))).catch(() => {});
  setSharpness(level.sharp);
  const stage = createStage(canvas, level), { camera, lights: lamps } = stage, d = createDevice();
  stage.scene.add(d.root);

  let width = 1, height = 1, list = [], T_ = 0, goal = 0, time = 0, chapter = -1, tasks = [], shape = '', counted = 0, countTo = 0, wire = 1, wireTo = 1, tilt = [0, 0], tiltTo = [0, 0];
  let game = { board: Array(9).fill(0), cursor: -1, line: null, big: 'Your turn', small: '', last: '', tone: '#fff' }, version = 2024, online = { waiting: 0, sent: 5, plugged: true };
  const lean = { x: 0, y: 0, tx: 0, ty: 0 }, after = (wait, act) => tasks.push([time + wait, act]);

  // ---- The board ----
  function put(board, line = null, cursor = -1) {
    d.squares.forEach((s, i) => {
      const side = board[i];
      if (side) { s.side = side; s.want.copy(line?.includes(i) ? COLOURS.win : side === 1 ? COLOURS.you : COLOURS.computer); if (!s.to) s.tint.copy(s.want); }
      s.to = side ? 1 : 0; s.ghost = i === cursor ? 1 : 0;
    });
  }
  const bar = { line: null, k: 0, to: 0 };
  function strike(line) {
    bar.to = line ? 1 : 0; if (!line) return;
    const [x0, y0] = spot(line[0]), [x1, y1] = spot(line[2]), long = Math.hypot(x1 - x0, y1 - y0) + 1.5;
    d.strike.position.set((x0 + x1) / 2, (y0 + y1) / 2, 0.52); d.strike.rotation.z = Math.atan2(y1 - y0, x1 - x0); bar.long = long; bar.k = 0;
  }

  // ---- The bug: both versions look at the same finished row ----
  function check() {
    tasks = []; strike(null); d.squares.forEach((s) => { s.alarm = false; }); put(BEFORE, null, 7); d.say('Checking', `${version} game`, '#fff', 'Who has won?');
    after(0.7, () => put(MADE));
    const n = version === 2024 ? 7 : 8;
    for (let i = 0; i < n; i++) after(1.3 + i * 0.36, () => { strike(LINES[i]); d.say(`${i + 1} of 8`, `${version} game`, '#fff', 'ways to win checked'); });
    after(1.3 + n * 0.36 + 0.1, result);
  }
  function result() {
    if (version === 2024) { strike(null); put(MADE); d.say('No winner', '2024 game', RED, 'It never checked this row'); d.squares.forEach((s, i) => { s.alarm = i > 5; }); } else { strike(LINES[7]); put(MADE, LINES[7]); d.say('You win', '2026 game', GREEN, 'All 8 ways checked'); }
  }

  // ---- The Wi-Fi ----
  function net() {
    const { waiting, sent, plugged } = online;
    if (plugged) d.say('Online', 'Scores are sent', GREEN, 'right away'); else d.say('No Wi-Fi', waiting ? `${waiting} ${waiting === 1 ? 'score' : 'scores'} saved here` : 'The game goes on', RED, 'Nothing is lost');
    d.count(`${sent} scores`, plugged ? 'Online' : 'Waiting for the device', plugged ? GREEN : '#fff');
  }
  function plug(on) {
    tasks = []; wireTo = on ? 1 : 0;
    if (on) after(0.9, () => { online.plugged = true; const n = online.waiting; net(); for (let i = 1; i <= n; i++) after(i * 0.5, () => { pulse = 0; after(0.42, () => { online.sent++; online.waiting--; net(); }); }); });
    else { online = { waiting: 0, sent: 5, plugged: false }; after(0.35, net); for (let i = 1; i <= 3; i++) after(0.7 + i * 0.65, () => { online.waiting = i; net(); }); }
  }
  let pulse = 9;

  function enter(c, quick) {
    chapter = c; tasks = []; strike(null); d.squares.forEach((s) => { s.alarm = false; });
    countTo = c === 3 ? GAMES.length : 0;
    if (c === 0) { put(MADE); d.say('No winner?', 'Look at the', RED, 'bottom row'); }
    if (c === 1) mirror();
    if (c === 2) { if (quick) { put(MADE); result(); } else check(); }
    if (c === 4) { put([0, 1, 2, 0, 2, 0, 1, 0, 1]); if (quick) { wireTo = 1; online = { waiting: 0, sent: 8, plugged: true }; net(); } else { online = { waiting: 0, sent: 5, plugged: true }; net(); after(1.5, () => plug(false)); } }
    if (c === 5) { put(PHOTO); d.light(PHOTO); d.say('64 lights', 'Under the cover', '#fff', 'of the real one'); }
  }
  function mirror() { if (chapter !== 1) return; put(game.board, game.line, game.cursor); strike(game.line); d.say(game.big, game.small, { you: BLUE, computer: RED, win: GREEN }[game.tone] || '#fff', game.last); }

  function resize(w, h, ratio, tops) { width = w; height = h; list = views(w, h, FOV, tops); stage.size(w, h, ratio); shape = ''; }

  // ---- Camera ----
  const eye = new T.Vector3(), aim = new T.Vector3();
  function look(t) {
    const [i, j, k] = between(t), a = list[i], b = list[j], v = {};
    for (const key of Object.keys(a)) v[key] = lerp(a[key], b[key], k);
    v.d += Math.sin(k * Math.PI) * 2.6;
    const rest = t - Math.round(t), az = degToRad(v.az + lean.x * 3 - rest * 8), el = degToRad(clamp(v.el - lean.y * 1.6 + rest * 2, 1, 80));
    aim.set(v.x, v.y, v.z);
    eye.set(Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el)).multiplyScalar(v.d).add(aim);
    camera.position.copy(eye); camera.lookAt(aim);
    camera.setViewOffset(width, height, -v.sx * width, -v.sy * height, width, height);
  }

  const gel = new T.Color(), tone = new T.Color(), glowing = new T.Color();
  let quiet = false, busyNow = true;
  function draw(dt, blind = false) {
    time += dt;
    T_ += (goal - T_) * (1 - Math.exp(-dt * 9)); if (Math.abs(goal - T_) < 0.0004) T_ = goal;
    const follow = 1 - Math.exp(-dt * 3.5); lean.x += (lean.tx - lean.x) * follow; lean.y += (lean.ty - lean.y) * follow;
    const here = clamp(Math.round(T_), 0, END);
    if (here !== chapter) enter(here, Math.abs(goal - T_) > 1.2);
    for (const task of tasks.filter(([when]) => when <= time)) { const n = tasks.indexOf(task); if (n < 0) continue; tasks.splice(n, 1); task[1](); }

    const spin = at('spin', T_), pair = at('pair', T_), open = at('open', T_), day = at('day', T_);
    let moving = false;
    d.body.rotation.y = spin * Math.PI; d.body.position.x = -3.9 * pair; d.under.position.x = -3.9 * pair;
    d.cover.rotation.y = -1.98 * open;
    d.other.visible = d.plug.visible = pair > 0.001;
    if (wire !== wireTo) { wire += clamp(wireTo - wire, -dt / 0.8, dt / 0.8); moving = true; }
    if (d.other.visible) d.wire(lerp(25, 7.1, pair), d.body.position.x, ss(wire, 0, 1));
    const thick = ss(pair, 0.8, 1) * 0.15; d.cable.uniforms.uR.value = thick; d.cable.mesh.visible = thick > 0.001; d.plug.visible = thick > 0.001; d.plug.scale.setScalar(Math.max(0.001, thick / 0.15));
    if (pulse < 1.3) { pulse += dt / 0.5; moving = true; } d.cable.uniforms.uPulse.value = pulse;

    const quick = 1 - Math.exp(-dt * 14);
    for (const s of d.squares) {
      if (Math.abs(s.k - s.to) > 0.002) { s.k += (s.to - s.k) * quick; moving = true; } else s.k = s.to;
      if (Math.abs(s.tint.g - s.want.g) + Math.abs(s.tint.r - s.want.r) > 0.004) { s.tint.lerp(s.want, quick); moving = true; }
      const pop = s.k * (1 + 0.35 * Math.sin(Math.min(1, s.k) * Math.PI));
      s.marks.forEach((m, side) => { if (!m) return; const on = side === s.side && s.k > 0.01; m.mesh.visible = on; if (on) { m.mesh.scale.setScalar(pop); m.m.color.copy(s.tint); m.m.emissive.copy(s.tint); m.m.emissiveIntensity = lerp(1.25, 0.8, day); } });
      const glow = s.alarm ? 1 : 0, ring = Math.max(s.ghost, glow);
      if (Math.abs(s.ring.material.opacity - ring) > 0.01) { s.ring.material.opacity += (ring - s.ring.material.opacity) * quick; moving = true; }
      s.ring.material.color.set(s.alarm ? '#ff5a46' : '#ffe3c2');
      s.shine.material.color.copy(glowing.copy(s.tint).multiplyScalar(s.k * lerp(0.34, 0.16, day))); s.shine.visible = s.k > 0.01;
    }
    if (Math.abs(bar.k - bar.to) > 0.002) { bar.k += (bar.to - bar.k) * quick; moving = true; } d.strike.visible = bar.k > 0.03; d.strike.scale.set(Math.max(0.001, bar.k * (bar.long || 1) * 0.84), bar.k * 1.7, bar.k * 1.7);
    if (chapter === 3) { if (counted < countTo) { counted = Math.min(countTo, counted + dt * 190); moving = true; } } else if (spin < 0.05 || spin > 1.95) counted = 0;
    d.games(counted);
    tilt = tilt.map((v, i) => { const n = v + (tiltTo[i] - v) * quick; if (Math.abs(n - tiltTo[i]) > 0.002) moving = true; return n; }); d.stick.rotation.set(-tilt[1] * 0.34, tilt[0] * 0.34, 0);
    if (Math.abs(tiltTo[0]) + Math.abs(tiltTo[1]) && Math.abs(tilt[0] - tiltTo[0]) + Math.abs(tilt[1] - tiltTo[1]) < 0.06) tiltTo = [0, 0];

    const [a, b, m] = between(T_), dip = 1 - 0.55 * Math.sin(m * Math.PI) ** 2 * (b === END ? 0.4 : 1);
    gel.copy(GEL[a]).lerp(GEL[b], ss(m, 0.3, 0.7)).multiplyScalar(dip);
    stage.roomU.uGel.value.copy(gel); stage.daylight(day); stage.roomU.uGlow.value = 1;
    lamps.rim.color.copy(tone.copy(gel).lerp(DAY, 0.18)).lerp(DAY, day); lamps.back.color.copy(lamps.rim.color);
    lamps.key.intensity = lerp(2300, 3200, day); lamps.rim.intensity = lerp(3900, 900, day); lamps.back.intensity = lerp(1500, 500, day);
    lamps.sky.intensity = day * 1.5; stage.scene.environmentIntensity = lerp(0.42, 0.9, day);
    stage.floor.material.opacity = lerp(0.36, 0.16, day); d.under.material.opacity = lerp(0.6, 0.2, day);
    look(T_);
    const now = [spin.toFixed(3), pair.toFixed(3), open.toFixed(3)].join(); if (now !== shape || moving) { shape = now; stage.renderer.shadowMap.needsUpdate = true; }
    busyNow = Boolean(moving || tasks.length || T_ !== goal || Math.abs(lean.tx - lean.x) > 0.002 || Math.abs(lean.ty - lean.y) > 0.002);
    if (blind) return;
    stage.render();
    if (!quiet) onFrame({ t: T_, day });
  }

  /** Draws every part once, unseen, so that nothing has to be prepared while the page moves. */
  async function warm(pause) {
    const back = [T_, goal]; quiet = true;
    for (const t of [0, 1, 2, 2.6, 3, 3.5, 4, 4.8, 5]) { T_ = goal = t; draw(0); await pause(); }
    [T_, goal] = back; quiet = false; chapter = -1; counted = 0; wire = wireTo = 1; d.squares.forEach((s) => { s.k = s.to = 0; });
  }

  const ray = new T.Raycaster(), spotAt = new T.Vector2();
  function square(px, py) {
    spotAt.set((px / width) * 2 - 1, 1 - (py / height) * 2); ray.setFromCamera(spotAt, camera);
    return ray.intersectObjects(d.touch)[0]?.object.userData.square ?? -1;
  }

  return {
    resize, draw, warm, stage, square, step: (dt) => draw(dt, true),
    go(t, now = false) { goal = t; if (now) T_ = t; },
    lean(x, y) { lean.tx = x; lean.ty = y; },
    play(next) { // the joystick leans towards the square that was chosen
      if (next.cursor >= 0 && game.cursor >= 0 && next.cursor !== game.cursor) tiltTo = [Math.sign((next.cursor % 3) - (game.cursor % 3)), Math.sign(Math.floor(game.cursor / 3) - Math.floor(next.cursor / 3))];
      game = next; mirror();
    },
    version(year) { version = year; if (chapter === 2) check(); }, get year() { return version; },
    plug(on) { if (chapter === 4) plug(on); }, get online() { return online; },
    get t() { return T_; }, get goal() { return goal; }, get busy() { return busyNow; }, wake() { busyNow = true; }, get chapter() { return chapter; },
  };
}
