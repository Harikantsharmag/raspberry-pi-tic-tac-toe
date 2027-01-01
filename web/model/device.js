// The game in your hand: a white case with the board on the left and the joystick on the right, like the real one.
// The cover with the nine squares opens like a door. Under it are the 64 small lights of the real device.
// On the back is one lamp for each of the 521 possible games. Beside it stands the online scoreboard.
import * as T from 'three';
import { plate, box, rod, merge, rrect } from './geo.js';
import { sheet, name, text, boxName, screen, glow, shade } from './paint.js';
import { createCable } from './cable.js';
import { GAMES } from './games.js';
import { render } from '../engine.js';

export const WIDE = 11.9, HIGH = 8.5, MID = 4.75;
const DEEP = 1.9, FACE = DEEP / 2, BOARD = { x: -2.12, y: 0, size: 7.1 }, STEP = 2.27;
export const spot = (i) => [((i % 3) - 1) * STEP, (1 - Math.floor(i / 3)) * STEP]; // the middle of a square on the board

const std = (o) => new T.MeshStandardMaterial(o), phys = (o) => new T.MeshPhysicalMaterial(o);
const mats = {
  enamel: phys({ color: '#eceff1', roughness: 0.48, clearcoat: 0.4, clearcoatRoughness: 0.32 }),
  frame: phys({ color: '#23272c', roughness: 0.42, metalness: 0.6, clearcoat: 0.3, clearcoatRoughness: 0.4 }),
  glass: phys({ color: '#0d0a0b', roughness: 0.3, metalness: 0.1, clearcoat: 0.5, clearcoatRoughness: 0.25 }),
  tile: phys({ color: '#1e1b1f', roughness: 0.42, clearcoat: 0.35, clearcoatRoughness: 0.4 }),
  dark: std({ color: '#08070a', roughness: 0.7 }),
  steel: std({ color: '#b9bdc1', roughness: 0.3, metalness: 1 }),
  pcb: phys({ color: '#0e4a33', roughness: 0.5, clearcoat: 0.4 }),
  plug: phys({ color: '#ee4f38', roughness: 0.38, clearcoat: 0.5 }),
};
const add = (parent, geometry, material, shadow = true) => {
  const mesh = new T.Mesh(geometry, material); mesh.castShadow = mesh.receiveShadow = shadow; parent.add(mesh); return mesh;
};
const print = (parent, s, w, h, lit = false) => {
  const m = lit ? new T.MeshBasicMaterial({ map: s.texture }) : std({ map: s.texture, transparent: true, roughness: 0.6, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  const mesh = new T.Mesh(new T.PlaneGeometry(w, h), m); mesh.receiveShadow = !lit; parent.add(mesh); return mesh;
};
const halo = (() => { let s; return () => (s ??= sheet(1, 1, 64, glow).texture); })();
export const COLOURS = { you: new T.Color('#2f86ff'), computer: new T.Color('#ff3a1e'), win: new T.Color('#2fe58c'), off: new T.Color('#000') };

/** One square: a dark key with an O and an X in it. Only one of them is lit. */
function square(parent, i) {
  const g = new T.Group(), [x, y] = spot(i); g.position.set(x, y, 0); parent.add(g);
  add(g, plate(2.14, 2.14, 0.3, { r: 0.24, bevel: 0.06 }), mats.tile).position.z = 0.1;
  const ring = new T.Mesh(new T.ShapeGeometry((() => { const s = rrect(new T.Shape(), 2.06, 2.06, 0.22); s.holes = [rrect(new T.Path(), 1.9, 1.9, 0.16)]; return s; })()), new T.MeshBasicMaterial({ color: '#ffe3c2', transparent: true, opacity: 0 }));
  ring.position.z = 0.108; g.add(ring);
  const mark = (geometry) => {
    const m = std({ color: '#222', roughness: 0.35, emissive: '#000' }), mesh = add(g, geometry, m, false); mesh.position.z = 0.24; mesh.visible = false;
    return { mesh, m };
  };
  const arm = (a) => new T.CapsuleGeometry(0.19, 1.42, 6, 14).rotateZ(a);
  const marks = [null, mark(new T.TorusGeometry(0.64, 0.185, 14, 44)), mark(merge([arm(Math.PI / 4), arm(-Math.PI / 4)]))];
  const shine = new T.Mesh(new T.PlaneGeometry(3.3, 3.3), new T.MeshBasicMaterial({ map: halo(), blending: T.AdditiveBlending, transparent: true, depthWrite: false, color: '#000' }));
  shine.position.z = 0.13; g.add(shine);
  return { g, ring, marks, shine, side: 0, k: 0, to: 0, tint: new T.Color(), want: new T.Color(), ghost: 0 };
}

export function createDevice() {
  const root = new T.Group(), body = new T.Group(); body.position.y = MID; root.add(body);
  // ---- The case ----
  const opening = rrect(new T.Path(), BOARD.size, BOARD.size, 0.3, BOARD.x, BOARD.y);
  add(body, plate(WIDE, HIGH, 0.34, { r: 0.55, bevel: 0.1, segs: 12, holes: [opening] }), mats.enamel).position.z = FACE;
  add(body, plate(WIDE - 0.14, HIGH - 0.14, DEEP - 0.66, { r: 0.5, bevel: 0.02, segs: 12 }), mats.frame).position.z = FACE - 0.34;
  const back = new T.Group(); back.rotation.y = Math.PI; body.add(back);
  add(back, plate(WIDE, HIGH, 0.34, { r: 0.55, bevel: 0.1, segs: 12 }), mats.enamel).position.z = FACE;
  add(root, merge([-3.6, 3.6].map((x) => plate(1.5, 0.52, 2.6, { r: 0.18, bevel: 0.06 }).translate(x, 0.3, 1.3))), mats.frame);

  // ---- The right side: name, screen, joystick ----
  const SIDE = 3.72;
  print(body, sheet(3.3, 1.2, 150, name), 3.3, 1.2).position.set(SIDE + 0.02, 2.95, FACE + 0.004);
  add(body, plate(3.56, 2.2, 0.14, { r: 0.14, bevel: 0.04 }).translate(SIDE, 0.72, 0.07), mats.frame).position.z = FACE;
  const show = sheet(3.26, 1.9, 190, screen); print(body, show, 3.26, 1.9, true).position.set(SIDE, 0.72, FACE + 0.076);
  add(body, merge([rod(1.14, 0.12, SIDE, -2.35, 0.02, 48)]), mats.frame).position.z = FACE;
  add(body, new T.TorusGeometry(1.1, 0.06, 10, 56).translate(SIDE, -2.35, 0.08), mats.steel).position.z = FACE;
  const stick = new T.Group(); stick.position.set(SIDE, -2.35, FACE); body.add(stick);
  add(stick, merge([rod(0.2, 0.7, 0, 0, 0.35), rod(0.5, 0.26, 0, 0, 0.74, 36), new T.SphereGeometry(0.5, 32, 12, 0, 7, 0, 1.2).rotateX(Math.PI / 2).scale(1, 1, 0.34).translate(0, 0, 0.86)]), mats.plug);
  add(body, merge([[-5.6, 3.9], [5.6, 3.9], [-5.6, -3.9], [5.6, -3.9]].map(([x, y]) => rod(0.11, 0.06, x, y, FACE + 0.005, 20))), mats.steel);

  // ---- Under the cover: the 64 lights of the real one ----
  const board = new T.Group(); board.position.set(BOARD.x, BOARD.y, FACE - 0.34); body.add(board);
  add(board, plate(BOARD.size - 0.04, BOARD.size - 0.04, 0.1, { r: 0.28, bevel: 0.01 }), mats.pcb);
  const pixels = new T.InstancedMesh(plate(0.52, 0.52, 0.14, { r: 0.06, bevel: 0.03 }).translate(0, 0, 0.14), std({ color: '#fff', roughness: 0.5 }), 64), m4 = new T.Matrix4(), c = new T.Color();
  const halos = new T.InstancedMesh(new T.PlaneGeometry(1.5, 1.5), new T.MeshBasicMaterial({ map: halo(), blending: T.AdditiveBlending, transparent: true, depthWrite: false }), 64);
  const glows = new T.InstancedBufferAttribute(new Float32Array(192), 3); pixels.geometry.setAttribute('aGlow', glows);
  pixels.material.onBeforeCompile = (s) => {
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 aGlow; varying vec3 vGlow;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvGlow = aGlow;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vGlow;').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += vGlow;');
  };
  for (let i = 0; i < 64; i++) { m4.makeTranslation(((i & 7) - 3.5) * 0.82, (3.5 - (i >> 3)) * 0.82, 0); pixels.setMatrixAt(i, m4); m4.setPosition(((i & 7) - 3.5) * 0.82, (3.5 - (i >> 3)) * 0.82, 0.17); halos.setMatrixAt(i, m4); }
  function light(squares) {
    render(squares, -1).forEach((rgb, i) => {
      const [r, g, b] = rgb ? rgb.split(' ').map((n) => (n / 255) ** 2.2) : [0, 0, 0];
      pixels.setColorAt(i, rgb ? c.setRGB(r, g, b) : c.set('#9aa09c')); glows.setXYZ(i, r * 1.1, g * 1.1, b * 1.1); halos.setColorAt(i, c.setRGB(r, g, b).multiplyScalar(0.5));
    });
    pixels.instanceColor.needsUpdate = halos.instanceColor.needsUpdate = glows.needsUpdate = true;
  }
  light(Array(9).fill(0)); pixels.receiveShadow = true; board.add(pixels, halos);

  // ---- The cover with the nine squares. It turns around its left edge ----
  const cover = new T.Group(); cover.position.set(BOARD.x - BOARD.size / 2 + 0.04, BOARD.y, FACE - 0.08); body.add(cover);
  const lid = new T.Group(); lid.position.x = BOARD.size / 2 - 0.04; cover.add(lid);
  add(lid, plate(BOARD.size - 0.1, BOARD.size - 0.1, 0.14, { r: 0.27, bevel: 0.02 }), mats.glass).position.z = -0.08;
  const squares = [...Array(9).keys()].map((i) => square(lid, i));
  const strike = add(lid, new T.CapsuleGeometry(0.1, 1, 6, 12).rotateZ(Math.PI / 2), std({ color: '#bfffe0', emissive: '#2fe58c', emissiveIntensity: 1.6 }), false); strike.position.z = 0.52; strike.visible = false;
  const touch = squares.map((s, i) => { const t = new T.Mesh(new T.PlaneGeometry(STEP, STEP), new T.MeshBasicMaterial({ visible: false })); t.position.z = 0.15; t.userData.square = i; s.g.add(t); return t; });

  // ---- The back: 521 games ----
  const COLS = 29, PITCH = 0.376, rows = Math.ceil(GAMES.length / COLS);
  add(back, plate(WIDE - 0.5, rows * PITCH + 0.34, 0.06, { r: 0.2, bevel: 0.015 }).translate(0, -0.52, 0.03), mats.glass).position.z = FACE;
  print(back, sheet(10.6, 0.9, 130, text('521 games against the hard level', 0.56)), 10.6, 0.9).position.set(-0.22, 3.52, FACE + 0.004);
  const bulbs = new T.InstancedMesh(new T.SphereGeometry(0.125, 12, 8).scale(1, 1, 0.5), std({ color: '#fff', roughness: 0.4 }), GAMES.length), bulbGlow = new T.InstancedBufferAttribute(new Float32Array(GAMES.length * 3), 3);
  bulbs.geometry.setAttribute('aGlow', bulbGlow); bulbs.material.onBeforeCompile = pixels.material.onBeforeCompile;
  const WON = new T.Color('#ff3a1e'), DRAW = new T.Color('#ffe9d2');
  for (let i = 0; i < GAMES.length; i++) bulbs.setMatrixAt(i, m4.makeTranslation(((i % COLS) - (COLS - 1) / 2) * PITCH, (rows / 2 - 0.5 - Math.floor(i / COLS)) * PITCH - 0.52, FACE + 0.05));
  let lit = -1;
  function games(n) {
    n = Math.round(n); if (n === lit) return; lit = n;
    for (let i = 0; i < GAMES.length; i++) {
      const on = i < n, t = GAMES[i] === '1' ? WON : DRAW;
      bulbs.setColorAt(i, on ? t : c.set('#3c3436')); bulbGlow.setXYZ(i, on ? t.r * 0.9 : 0, on ? t.g * 0.9 : 0, on ? t.b * 0.9 : 0);
    }
    bulbs.instanceColor.needsUpdate = bulbGlow.needsUpdate = true;
  }
  games(0); back.add(bulbs);
  const under = new T.Mesh(new T.PlaneGeometry(17, 7).rotateX(-Math.PI / 2), new T.MeshBasicMaterial({ map: sheet(4, 4, 32, shade).texture, transparent: true, depthWrite: false, opacity: 0.6 }));
  under.position.y = 0.01; under.renderOrder = -40; root.add(under);

  // ---- The online scoreboard, and the cable that stands for the Wi-Fi ----
  const other = new T.Group();
  add(other, plate(5.6, 4.6, 0.3, { r: 0.4, bevel: 0.08, segs: 10 }), mats.enamel).position.set(0, 3.1, 0.75);
  add(other, plate(5.46, 4.46, 1.2, { r: 0.36, bevel: 0.02, segs: 10 }), mats.frame).position.set(0, 3.1, 0.45);
  add(other, merge([-1.6, 1.6].map((x) => plate(1.1, 0.8, 1.9, { r: 0.16, bevel: 0.05 }).translate(x, 0.44, 1))), mats.frame);
  print(other, sheet(3.4, 0.74, 140, boxName), 3.4, 0.74).position.set(-0.78, 4.72, 0.754);
  add(other, plate(4.8, 2.1, 0.12, { r: 0.13, bevel: 0.035 }), mats.frame).position.set(0, 3.1, 0.81);
  const tally = sheet(4.5, 1.8, 150, screen); print(other, tally, 4.5, 1.8, true).position.set(0, 3.1, 0.816);
  const cable = createCable({ color: '#ee4f38', radius: 0.15, glow: new T.Color('#fff2e6'), ref: [0, 0, 1], segments: 90 }), sockets = merge([new T.TorusGeometry(0.28, 0.06, 10, 28)]);
  add(other, sockets, mats.steel).position.set(-1.9, 1.42, 0.76);
  const plug = add(root, merge([new T.CylinderGeometry(0.24, 0.24, 0.6, 22).rotateX(Math.PI / 2).translate(0, 0, 0.3), new T.CylinderGeometry(0.15, 0.22, 0.28, 20).rotateX(Math.PI / 2).translate(0, 0, 0.72)]), mats.plug);
  root.add(other, cable.mesh);

  return {
    root, body, cover, under, other, squares, touch, stick, cable, plug, strike, light, games, say: show.redraw, count: tally.redraw,
    /** k: 1 plugged in, 0 lying on the floor. `x` is where the scoreboard stands. */
    wire(x, from, k) {
      other.position.x = x;
      const home = [x - 1.9, 1.42, 0.78], loose = [x - 3.9, 0.3, 3.6], lift = Math.sin(k * Math.PI) * 0.9;
      const end = home.map((v, i) => loose[i] + (v - loose[i]) * k); end[1] += lift * 0.5; end[2] += lift;
      plug.position.set(...end); plug.rotation.set(0, (1 - k) * -1.9, 0);
      const out = new T.Vector3(0, 0, 1.05).applyEuler(plug.rotation), p = cable.points, s = [from + 5.75, 1.2, 0];
      const set = (i, a, b, d) => p[i].set(a, b, d), ex = end[0] + out.x * 0.75, ey = end[1], ez = end[2] + out.z * 0.75;
      set(0, ...s); set(1, s[0] + 0.55, s[1] - 0.1, 0.3); set(2, s[0] + 0.95, 0.5, 0.9); set(3, s[0] + 1.0, 0.16, 1.9);
      set(4, (s[0] + 1 + ex) / 2, 0.16, 3.0 + (1 - k) * 0.5); set(5, ex + out.x * 1.1, 0.18 + k * 0.2, ez + out.z * 1.3); set(6, ex + out.x * 0.5, ey - 0.12 * k, ez + out.z * 0.45); set(7, ex, ey, ez);
    },
  };
}
