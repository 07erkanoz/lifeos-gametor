// Giriş: dokunmatik topuz ve pedallar, klavye, oyun kolu. Hepsi aynı {x, y, a, b} değerine iner.
import { clamp } from './math.js';
export class Controls {
  // extra: {ad: {el, keys: ['Space'], mouse: true (sol), mouse2: true (sağ)}} başka düğmeler (zıpla, ateş); look: sürükleyince bakış veren öğe (masaüstünde fare kilidi)
  // stick: {area, track, knob, axes: 'x' | 'xy', serbest: parmağın değdiği yerde belirir ve peşinden gelir}; a, b: basılı tutulan düğme öğeleri (ör. gaz, fren)
  constructor({ stick, a, b, curve = 1.35, extra = {}, look }) {
    this.keys = {}; this.t = { x: 0, y: 0, a: 0, b: 0 }; this.curve = curve; this.st = stick; if (stick) this.stick(stick); if (a) this.hold(a, 'a'); if (b) this.hold(b, 'b'); this.extra = extra; this.dx = this.dy = 0; for (const [k, e] of Object.entries(extra)) { this.t[k] = 0; if (e.el) { this.hold(e.el, k); if (e.look) this.lookArea(e.el); } } if (look) this.lookArea(look);
    addEventListener('keydown', (e) => (this.keys[e.code] = 1)); addEventListener('keyup', (e) => (this.keys[e.code] = 0)); addEventListener('blur', () => (this.keys = {})); addEventListener('contextmenu', (e) => e.preventDefault());
  }
  stick({ area, track, knob, axes = 'x', serbest }) {
    let id = null, x0 = 0, y0 = 0; const yer = () => { const r = area.getBoundingClientRect(), w = track.offsetWidth / 2; track.style.left = x0 - r.left - w + 'px'; track.style.top = y0 - r.top - w + 'px'; }; const two = axes === 'xy', half = () => (track.clientWidth - knob.offsetWidth) / 2; const mv = (e) => { if (e.pointerId !== id) return; let x = (e.clientX - x0) / half(), y = two ? (e.clientY - y0) / half() : 0; const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; if (serbest) { x0 = e.clientX - x * half(); y0 = e.clientY - y * half(); yer(); } } this.t.x = x; this.t.y = y; this.draw(); };
    area.addEventListener('pointerdown', (e) => { if (serbest) { if (id !== null) return; id = e.pointerId; area.setPointerCapture(id); x0 = e.clientX; y0 = e.clientY; track.classList.add('on'); yer(); mv(e); return; } id = e.pointerId; area.setPointerCapture(id); const r = track.getBoundingClientRect(), on = e.clientX > r.left - 20 && e.clientX < r.right + 20 && e.clientY > r.top - 30; x0 = on ? r.left + r.width / 2 : e.clientX; y0 = on ? r.top + r.height / 2 : e.clientY; mv(e); }); area.addEventListener('pointermove', mv); const up = (e) => { if (e.pointerId === id) { id = null; this.t.x = this.t.y = 0; track.classList.remove('on'); this.draw(); } }; area.addEventListener('pointerup', up); area.addEventListener('pointercancel', up);
  }
  lookArea(el) {
    let id = null, x = 0, y = 0; el.addEventListener('pointerdown', (e) => { if (e.pointerType === 'mouse') { if (document.pointerLockElement !== el) el.requestPointerLock?.()?.catch?.(() => {}); return; } id = e.pointerId; x = e.clientX; y = e.clientY; el.setPointerCapture(id); }); el.addEventListener('pointermove', (e) => { if (e.pointerId !== id) return; this.dx += (e.clientX - x) * 1.35; this.dy += (e.clientY - y) * 1.35; x = e.clientX; y = e.clientY; }); for (const n of ['pointerup', 'pointercancel']) el.addEventListener(n, (e) => { if (e.pointerId === id) id = null; });
    const fare = (v) => (e) => { if (v && document.pointerLockElement !== el) return; if (e.button === 0) this.mouse = v; if (e.button === 2) this.mouse2 = v; }; el.addEventListener('mousedown', fare(1)); addEventListener('mouseup', fare(0));
    addEventListener('mousemove', (e) => { if (document.pointerLockElement === el) { this.dx += e.movementX * .55; this.dy += e.movementY * .55; } });
  }
  look() { const d = [this.dx, this.dy], p = navigator.getGamepads?.()[0]; this.dx = this.dy = 0; if (p) { if (Math.abs(p.axes[2]) > .12) d[0] += p.axes[2] * 14; if (Math.abs(p.axes[3]) > .12) d[1] += p.axes[3] * 10; } return d; }
  hold(el, k) { el.addEventListener('pointerdown', (e) => { el.setPointerCapture(e.pointerId); this.t[k] = 1; el.classList.add('on'); }); for (const n of ['pointerup', 'pointercancel']) el.addEventListener(n, () => { this.t[k] = 0; el.classList.remove('on'); }); }
  draw() { if (!this.st) return; const { track, knob, axes } = this.st, w = (track.clientWidth - knob.offsetWidth) / 2; knob.style.left = w + this.t.x * w + 'px'; if (axes === 'xy') knob.style.top = w + this.t.y * w + 'px'; }
  reset() { for (const k in this.t) this.t[k] = 0; this.mouse = this.mouse2 = 0; this.draw(); }
  read() { // x: sağ +, y: aşağı +
    const k = this.keys, K = (...c) => (c.some((n) => k[n]) ? 1 : 0); let x = K('ArrowRight', 'KeyD') - K('ArrowLeft', 'KeyA'), y = K('ArrowDown', 'KeyS') - K('ArrowUp', 'KeyW'), a = K('ArrowUp', 'KeyW'), b = K('ArrowDown', 'KeyS', 'Space'); const p = navigator.getGamepads?.()[0]; if (p) { if (Math.abs(p.axes[0]) > .1) x = p.axes[0]; if (Math.abs(p.axes[1]) > .1) y = p.axes[1]; a = Math.max(a, p.buttons[7]?.value || 0); b = Math.max(b, p.buttons[6]?.value || 0); }
    const c = (v) => (Math.abs(v) > .04 ? Math.sign(v) * Math.abs(v) ** this.curve : 0), t = this.t, X = {}; for (const [n, e] of Object.entries(this.extra)) X[n] = Math.max(t[n], K(...(e.keys || [])), (e.mouse && this.mouse) || (e.mouse2 && this.mouse2) ? 1 : 0); return { ...X, x: clamp(x + c(t.x), -1, 1), y: clamp(y + c(t.y), -1, 1), a: Math.max(a, t.a), b: Math.max(b, t.b) };
  }
}
