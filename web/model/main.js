// Connects the page to the device. The game itself is in page.js, because it also works without 3D.
import { createScene } from './scene.js';
import { END } from './story.js';

const root = document.documentElement, $ = (s, el = document) => el.querySelector(s), $$ = (s, el = document) => [...el.querySelectorAll(s)];
if (root.classList.contains('live')) start().catch((error) => { console.error(error); still(); });

/** Fall back to the pictures. */
function still() { root.classList.remove('live', 'loading', 'day', 'past', 'pointing'); }

async function start() {
  const canvas = $('.stage canvas'), holder = $('.stage'), parts = $$('.part'), copies = parts.map((p) => $('.copy', p)), menu = $$('.steps a');
  const phone = matchMedia('(max-width: 820px), (pointer: coarse)').matches, pin = new URLSearchParams(location.search).has('pin');
  const level = { shadow: phone ? 1024 : 2048, sharp: phone ? 0.7 : 1 };
  let ratio = Math.min(devicePixelRatio || 1, 1.5), paused = false, last = 0, map = [], recent = [], day = false, visible = true, seenT = -1, seenGoal = -1;

  const scene = await createScene(canvas, { level, onFrame: frame });
  let sized = '';
  const size = () => {
    const w = holder.clientWidth, h = holder.clientHeight;
    const tops = copies.map((c, i) => ($('.hold', parts[i]).offsetHeight - c.offsetHeight) / h), now = [w, h, ratio, ...tops].join();
    if (now !== sized) { sized = now; scene.resize(w, h, ratio, tops); }
    measure(); scene.wake();
  };

  // ---- Where the page is, turned into where the story is ----
  function measure() {
    const vh = innerHeight;
    map = [];
    parts.forEach((p, i) => {
      const top = p.offsetTop, end = top + p.offsetHeight - $('.hold', p).offsetHeight;
      map.push([i ? top : 0, i ? i - 0.14 : 0], [i === END ? top + vh * 0.3 : end, i === 0 ? 0.1 : i === END ? END : i + 0.16]);
    });
    follow();
  }
  function follow(now = false) {
    const y = scrollY;
    let t = map[map.length - 1][1];
    for (let i = 1; i < map.length; i++) if (y < map[i][0]) { const [a, p] = map[i - 1], [b, q] = map[i]; t = p + ((q - p) * (y - a)) / Math.max(1, b - a); break; }
    scene.go(Math.max(0, t), now);
    root.classList.toggle('past', y > $('.deep').offsetTop - innerHeight * 0.55);
    visible = root.classList.contains('live') && y < $('.deep').offsetTop;
    if (!chosen && t > 2.08 && t < 2.4 && scene.year === 2024 && scene.chapter === 2) year(2026); // people who only scroll see the fix too
    if (t > 4.08 && t < 4.4 && pulled && scene.online.waiting === 3) wifi(true);
  }

  function frame({ t }) {
    if (Math.abs(t - seenT) < 0.0005 && scene.goal === seenGoal) return;
    seenT = t; seenGoal = scene.goal;
    copies.forEach((c, i) => {
      const far = Math.max(Math.abs(t - i), Math.abs(seenGoal - i)) - (i === 0 ? 0.1 : 0.17), show = Math.max(0, Math.min(1, 1 - far / 0.25));
      c.style.setProperty('--show', i === END && t > END - 0.2 ? 1 : show.toFixed(3));
      c.classList.toggle('away', show < 0.35);
    });
    const here = Math.round(t);
    menu.forEach((a) => (Number(a.dataset.at) === here ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current')));
    if (here !== 2 && (chosen || scene.year === 2026)) { chosen = false; year(2024); }
    if (here !== 4 && !pulled) { pulled = true; cable.textContent = 'Plug it back in'; net.textContent = 'No connection. The game goes on, and the scores wait on the device.'; }
    if (day !== t > END - 0.07) { day = !day; root.classList.toggle('day', day); }
  }

  // ---- The game ----
  const play = (e) => { scene.play(e.detail); scene.wake(); };
  document.addEventListener('game', play);
  if (window.game) scene.play(window.game.now);

  // ---- The bug: the 2024 game and the 2026 game ----
  const old = $('#old'), fresh = $('#fresh'), bug = $('#bugsay');
  let chosen = false;
  function year(n) {
    scene.version(n); scene.wake(); old.ariaPressed = n === 2024; fresh.ariaPressed = n === 2026;
    bug.textContent = n === 2024 ? 'The old game checks seven ways. The bottom row is full, and it says nothing.' : 'The new game checks all eight. It sees the bottom row, and you win.';
  }
  old.addEventListener('click', () => { chosen = true; year(2024); });
  fresh.addEventListener('click', () => { chosen = true; year(2026); });
  year(2024);

  // ---- The Wi-Fi ----
  const cable = $('#cable'), net = $('#netsay');
  let pulled = true;
  function wifi(on) {
    pulled = !on; scene.plug(on); scene.wake(); cable.textContent = on ? 'Pull the cable out' : 'Plug it back in';
    net.textContent = on ? 'Connected again. The saved scores are sent, and nothing is lost.' : 'No connection. The game goes on, and the scores wait on the device.';
  }
  cable.addEventListener('click', () => wifi(pulled));

  // ---- The mouse ----
  const free = (e) => !e.target.closest?.('a, button, .copy *') && scene.chapter === 1 && Math.abs(scene.t - 1) < 0.3;
  addEventListener('pointermove', (e) => {
    if (e.pointerType === 'touch') return;
    if (!paused) { scene.lean((e.clientX / innerWidth) * 2 - 1, (e.clientY / innerHeight) * 2 - 1); scene.wake(); }
    const i = free(e) ? scene.square(e.clientX, e.clientY) : -1;
    root.classList.toggle('pointing', i >= 0); if (i >= 0) window.game?.point(i);
  }, { passive: true });
  addEventListener('click', (e) => { const i = free(e) ? scene.square(e.clientX, e.clientY) : -1; if (i >= 0) window.game?.place(i); });

  // ---- The loop: it only draws when something moves ----
  let lastWake = 0;
  function loop(now) {
    requestAnimationFrame(loop);
    if (!visible || document.hidden) { last = now; return; }
    const dt = Math.min(0.1, (now - last) / 1000);
    if (!scene.busy && scene.t === scene.goal && now - lastWake < 120) return;
    const busy = scene.busy; last = now; lastWake = now;
    if (paused && !busy) return;
    scene.draw(dt);
    if (busy && dt < 0.09 && recent.push(dt) === 41) { recent.sort((a, b) => a - b); pace(recent[20]); recent.length = 0; }
  }
  // ---- Speed: a slower graphics card gets fewer dots, so movement stays smooth ----
  const pixel = new Uint8Array(4), gl = scene.stage.renderer.getContext();
  function timed(n) {
    const wait = () => gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, pixel);
    scene.draw(0); wait();
    const from = performance.now();
    for (let i = 0; i < n; i++) { scene.draw(0); wait(); }
    return (performance.now() - from) / n;
  }
  function choose() { for (const next of [1.25, 1, 0.8]) { if (timed(4) < 40 || ratio <= next) return; ratio = next; size(); } }
  let before = 1, done = false;
  function pace(usual) {
    if (usual < 0.02 || done) return;
    if (usual > before * 0.93 && usual < 0.05) { done = true; return; } // some screens only show 30 pictures a second
    if (ratio <= 0.62) { done = true; return; }
    before = usual; ratio = Math.max(0.62, ratio * 0.8); size();
  }

  const motion = $('#motion');
  motion.addEventListener('click', () => { paused = !paused; motion.setAttribute('aria-pressed', paused); motion.textContent = paused ? 'Resume motion' : 'Pause motion'; if (paused) scene.lean(0, 0); });

  size();
  addEventListener('resize', size);
  addEventListener('scroll', () => { follow(); scene.wake(); }, { passive: true });
  canvas.addEventListener('webglcontextlost', (e) => { e.preventDefault(); still(); });
  follow(true);
  await scene.stage.renderer.compileAsync(scene.stage.scene, scene.stage.camera).catch(() => {});
  let step = 0;
  await scene.warm(() => (++step % 3 ? null : new Promise((next) => setTimeout(next))));
  if (!pin) choose();
  follow(true); scene.draw(0);
  root.classList.remove('loading');
  if (pin) { window.scene = scene; return; } // for checking the page picture by picture
  last = performance.now();
  requestAnimationFrame(loop);
}
