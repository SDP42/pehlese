// The rope between two phones: a small verlet simulation with five knots, one for each check.
class Rope {
  constructor(cv, labels, anchor) {
    this.cv = cv; this.x = cv.getContext('2d'); this.labels = labels; this.anchor = anchor; this.N = 61; this.K = [10, 20, 30, 40, 50];
    this.p = null; this.state = ['untested', 'untested', 'untested', 'untested', 'untested']; this.mode = 'tied'; this.t = 0; this.mx = -999; this.my = -999; this.pvx = 0; this.pvy = 0; this.flash = [0, 0, 0, 0, 0];
    this.calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
    this.move = e => { const r = cv.getBoundingClientRect(), nx = e.clientX - r.left, ny = e.clientY - r.top; this.pvx = nx - this.mx; this.pvy = ny - this.my; this.mx = nx; this.my = ny; };
    addEventListener('pointermove', this.move); this.loop = this.loop.bind(this); this.raf = requestAnimationFrame(this.loop);
  }
  stop() { cancelAnimationFrame(this.raf); removeEventListener('pointermove', this.move); }
  set(states, mode) { states.forEach((s, i) => { if (s !== this.state[i]) this.flash[i] = 1; }); this.state = states; this.mode = mode; }
  ends() {
    const c = this.cv.getBoundingClientRect(), a = document.getElementById('ph-ramesh')?.getBoundingClientRect(), b = document.getElementById('ph-sunita')?.getBoundingClientRect();
    if (!a || !b) return null; const stacked = b.top > a.top + 50 || a.left < c.left - 5 || innerWidth <= 1180, w = c.width, y = stacked ? 205 : a.top - c.top + a.height * .37;
    const L = stacked ? [w * .04, y] : [a.right - c.left - 4, y], R = stacked ? [w * .96, y] : [b.left - c.left + 4, y];
    if (this.mode !== 'tied') return [[(L[0] * .72 + R[0] * .28), y - 26], R]; return [L, R];
  }
  loop() {
    this.raf = requestAnimationFrame(this.loop); const c = this.cv, d = Math.min(devicePixelRatio || 1, 2), w = c.clientWidth, h = c.clientHeight; if (!w) return;
    if (c.width !== Math.round(w * d) || c.height !== Math.round(h * d)) { c.width = Math.round(w * d); c.height = Math.round(h * d); }
    const E = this.ends(); if (!E) return; const [A, B] = E, N = this.N; this.t += 1 / 60;
    if (!this.p) this.p = Array.from({ length: N }, (_, i) => { const f = i / (N - 1), x = A[0] + (B[0] - A[0]) * f, y = A[1]; return { x, y, ox: x, oy: y }; });
    const p = this.p, span = Math.hypot(B[0] - A[0], B[1] - A[1]), faults = this.state.filter(s => s === 'fault').length, oks = this.state.filter(s => s === 'ok').length;
    const slack = 1.05 + faults * .022 - oks * .008, rest = span * slack / (N - 1), wind = this.calm ? 0 : .012;
    if (!this.ax) this.ax = [...A]; this.ax[0] += (A[0] - this.ax[0]) * .07; this.ax[1] += (A[1] - this.ax[1]) * .07;
    for (let i = 1; i < N - 1; i++) { const q = p[i]; let vx = (q.x - q.ox) * .965, vy = (q.y - q.oy) * .965; q.ox = q.x; q.oy = q.y; q.x += vx + Math.sin(this.t * .9 + i * .12) * wind; q.y += vy + .16;
      const dx = q.x - this.mx, dy = q.y - this.my; if (dx * dx + dy * dy < 900) { q.x += Math.max(-9, Math.min(9, this.pvx)) * .22; q.y += Math.max(-9, Math.min(9, this.pvy)) * .22; } }
    this.pvx *= .6; this.pvy *= .6;
    for (let k = 0; k < 34; k++) { p[0].x = this.ax[0]; p[0].y = this.ax[1]; p[N - 1].x = B[0]; p[N - 1].y = B[1];
      for (let i = 0; i < N - 1; i++) { const a = p[i], b = p[i + 1], dx = b.x - a.x, dy = b.y - a.y, l = Math.hypot(dx, dy) || 1, f = (l - rest) / l * .5; if (i) { a.x += dx * f; a.y += dy * f; } if (i < N - 2) { b.x -= dx * f; b.y -= dy * f; } } }
    this.draw(d); this.place();
  }
  draw(d) {
    const x = this.x, p = this.p, N = this.N, css = getComputedStyle(document.body), onSun = document.body.dataset.mood === 'ready';
    x.setTransform(d, 0, 0, d, 0, 0); x.clearRect(0, 0, this.cv.clientWidth, this.cv.clientHeight);
    const col = onSun ? ['#07382B', '#0B5B45', '#2E8B6C'] : document.body.dataset.mood === 'dawn' ? ['#C98A00', '#FFC633', '#E9A800'] : ['#E9A800', '#FFC633', '#FFE08A'];
    const nrm = i => { const a = p[Math.max(0, i - 1)], b = p[Math.min(N - 1, i + 1)], l = Math.hypot(b.x - a.x, b.y - a.y) || 1; return [-(b.y - a.y) / l, (b.x - a.x) / l]; };
    const bad = i => { let m = 0; this.K.forEach((k, j) => { if (this.state[j] === 'fault') m = Math.max(m, 1 - Math.abs(i - k) / 4.5); }); return Math.max(0, m); };
    const S = 4; x.lineCap = 'round'; x.lineJoin = 'round';
    // three twisted strands; near a fault they spread apart, thin out and turn red
    for (let s = 0; s < 3; s++) for (let i = 0; i < N - 1; i++) { const n0 = nrm(i), n1 = nrm(i + 1), b0 = bad(i), b1 = bad(i + 1); x.beginPath();
      for (let k = 0; k <= S; k++) { const f = k / S, u = i + f, b = b0 + (b1 - b0) * f, a = 5.6 + b * 15, ph = u * (1.15 - b * .55) + s * 2.094, o = Math.sin(ph) * a, nx = n0[0] + (n1[0] - n0[0]) * f, ny = n0[1] + (n1[1] - n0[1]) * f, X = p[i].x + (p[i + 1].x - p[i].x) * f + nx * o, Y = p[i].y + (p[i + 1].y - p[i].y) * f + ny * o; k ? x.lineTo(X, Y) : x.moveTo(X, Y); }
      x.lineWidth = 8.6 - Math.max(b0, b1) * 6.2; x.strokeStyle = Math.max(b0, b1) > .25 ? ['#FF7A55', '#E9532C', '#FFB199'][s] : col[s]; x.stroke(); }
    this.K.forEach((k, j) => { const q = p[k], st = this.state[j], f = this.flash[j]; if (f > .01) { x.beginPath(); x.arc(q.x, q.y, 14 + (1 - f) * 46, 0, 7); x.strokeStyle = st === 'fault' ? `rgba(233,83,44,${f})` : `rgba(${onSun ? '7,56,43' : '255,198,51'},${f})`; x.lineWidth = 4 * f; x.stroke(); this.flash[j] *= .955; }
      if (st === 'untested') { x.beginPath(); x.arc(q.x, q.y, 14, 0, 7); x.fillStyle = css.getPropertyValue('--stage'); x.fill(); x.lineWidth = 4; x.strokeStyle = col[1]; x.stroke(); }
      if (st === 'ok') { const n = nrm(k), a = Math.atan2(n[1], n[0]); x.save(); x.translate(q.x, q.y); x.rotate(a); for (let s = 0; s < 3; s++) { x.beginPath(); x.ellipse(0, (s - 1) * 8, 20, 8.5, .35, 0, 7); x.fillStyle = col[s]; x.fill(); x.lineWidth = 1.6; x.strokeStyle = onSun ? '#FFC633' : '#07382B'; x.stroke(); } x.restore(); } });
    if (this.mode === 'pay') for (let i = 0; i < 5; i++) { const u = ((this.t * .22 + i / 5) % 1) * (N - 2), a = p[u | 0], b = p[(u | 0) + 1], f = u % 1, X = a.x + (b.x - a.x) * f, Y = a.y + (b.y - a.y) * f; x.beginPath(); x.arc(X, Y, 14, 0, 7); x.fillStyle = '#07382B'; x.fill(); x.fillStyle = '#FFC633'; x.font = '800 17px "Anek Latin",sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('₹', X, Y + 1); }
  }
  place() {
    const o = this.cv.parentElement.getBoundingClientRect();
    this.K.forEach((k, j) => { const q = this.p[k], l = this.labels[j]; if (l) l.style.transform = `translate(${j === 4 ? Math.min(q.x + 34, this.p[this.N - 1].x - 88) : q.x - (j ? 0 : 34)}px,${q.y + [44, -76, 40, -76, 44][j]}px) translateX(-50%)`; });
    if (this.anchor) { this.anchor.style.display = this.mode === 'held' || this.mode === 'pay' ? 'block' : 'none'; this.anchor.style.transform = `translate(${this.p[0].x}px,${this.p[0].y - 30}px) translate(-50%,-50%)`; }
  }
}
