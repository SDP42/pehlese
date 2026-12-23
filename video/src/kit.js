// Building blocks: renderer look, materials, people, rope, phones and props. Everything is procedural.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
export { THREE };
export const V = (x, y, z) => new THREE.Vector3(x, y, z);
export const C = { deep: '#07382B', green: '#0B5B45', leaf: '#5DA98A', mint: '#DDEFE7', gold: '#FFC633', red: '#D9441F', ink: '#13251F', night: '#0B141C', cream: '#FFF6DF' };
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const mix = (a, b, k) => a + (b - a) * k;
export const lin = (t, a, b) => clamp((t - a) / (b - a));
export const ease = k => k * k * (3 - 2 * k);
export const s = (t, a, b) => ease(lin(t, a, b));                       // smooth ramp
export const out = (t, a, d = .6) => 1 - Math.pow(1 - lin(t, a, a + d), 3); // fast in, soft landing
export const pop = (t, a, d = .7) => { const k = lin(t, a, a + d); return k <= 0 ? 0 : k >= 1 ? 1 : 1 + 2.2 * Math.pow(k - 1, 3) + 1.2 * Math.pow(k - 1, 2); };
export const hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
export const wob = (t, f = 1, p = 0) => Math.sin(t * f + p) * .6 + Math.sin(t * f * 1.73 + p * 2.1) * .4;
export const keys = (t, ks) => { // camera and value keyframes: [[time, [..]], ...]
  if (t <= ks[0][0]) return ks[0][1]; for (let i = 1; i < ks.length; i++) if (t < ks[i][0]) { const k = ease((t - ks[i - 1][0]) / (ks[i][0] - ks[i - 1][0])); return ks[i][1].map((b, j) => mix(ks[i - 1][1][j], b, k)); } return ks[ks.length - 1][1]; };
export const mat = (color, o = {}) => new THREE.MeshPhysicalMaterial({ color, roughness: .62, clearcoat: .12, clearcoatRoughness: .5, ...o });
export const glow = (color, k = 1) => new THREE.MeshBasicMaterial({ color: new THREE.Color(color).multiplyScalar(k), toneMapped: true });
export function mesh(g, m, x = 0, y = 0, z = 0, p) { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; p?.add(o); return o; }
export const rbox = (w, h, d, r = .04) => new RoundedBoxGeometry(w, h, d, 4, Math.min(r, w / 2.01, h / 2.01, d / 2.01));
export const ball = (r, a = 32) => new THREE.SphereGeometry(r, a, Math.round(a * .7));
export const cyl = (a, b, h, n = 36) => new THREE.CylinderGeometry(a, b, h, n);
export const cap = (r, l) => new THREE.CapsuleGeometry(r, l, 8, 20);

// ---------- textures ----------
export function canvasTex(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); draw(g, w, h); const x = new THREE.CanvasTexture(c); x.colorSpace = THREE.SRGBColorSpace; x.anisotropy = 8; return x; }
export const font = (px, w = 700, wd = 100) => `${w} ${px}px "Anek Latin","Anek Devanagari",sans-serif`;
const loads = [], cache = {};
export function img(name) { return cache[name] ??= (() => { const x = new THREE.Texture(); x.colorSpace = THREE.SRGBColorSpace; x.anisotropy = 8; loads.push(new Promise((ok, no) => { const i = new Image(); i.onload = () => { x.image = i; x.needsUpdate = true; ok(); }; i.onerror = () => no(new Error(name)); i.src = 'img/' + name; })); return x; })(); }
export const loaded = () => Promise.all(loads);
const grain = canvasTex(256, 256, (g, w, h) => { const d = g.createImageData(w, h); for (let i = 0; i < w * h; i++) { const v = 118 + hash(i) * 26 + ((i % 3) + (Math.floor(i / w) % 3)) * 5; d.data.set([v, v, v, 255], i * 4); } g.putImageData(d, 0, 0); }); grain.wrapS = grain.wrapT = THREE.RepeatWrapping; grain.repeat.set(5, 5); grain.colorSpace = THREE.NoColorSpace;
export const cloth = (c, o = {}) => mat(c, { roughness: .88, bumpMap: grain, bumpScale: .7, sheen: .5, sheenRoughness: .6, sheenColor: new THREE.Color(c).lerp(new THREE.Color('#fff'), .4), clearcoat: 0, ...o });
export const goldM = () => new THREE.MeshPhysicalMaterial({ color: '#FFBE2E', metalness: .85, roughness: .26, clearcoat: .5, emissive: '#5a3200', emissiveIntensity: .35 });

// ---------- rope: three twisted strands that can fray and change colour ----------
const fibre = canvasTex(64, 64, (g, w, h) => { g.fillStyle = '#777'; g.fillRect(0, 0, w, h); g.strokeStyle = '#eee'; g.lineWidth = 9; for (let i = -64; i < 128; i += 21) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i + 40, 64); g.stroke(); } }); fibre.wrapS = fibre.wrapT = THREE.RepeatWrapping; fibre.colorSpace = THREE.NoColorSpace;
export function makeRope({ seg = 260, r = .05, R = .062, turns = 16, strands = 3 } = {}) {
  const K = 9, n = seg + 1, N = n * K * strands, P = new Float32Array(N * 3), Q = new Float32Array(N * 3), Cc = new Float32Array(N * 3), U = new Float32Array(N * 2), I = [];
  for (let st = 0; st < strands; st++) for (let i = 0; i < n; i++) for (let k = 0; k < K; k++) { const v = (st * n + i) * K + k; U[v * 2] = i / seg * turns * 9; U[v * 2 + 1] = k / (K - 1) * 2; if (i < seg && k < K - 1) I.push(v, v + K, v + 1, v + 1, v + K, v + K + 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(Q, 3)); g.setAttribute('color', new THREE.BufferAttribute(Cc, 3)); g.setAttribute('uv', new THREE.BufferAttribute(U, 2)); g.setIndex(I);
  const m = new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: .5, bumpMap: fibre, bumpScale: 2.4, sheen: .4, sheenColor: '#fff0c0', emissive: '#ffffff', emissiveIntensity: 0, side: THREE.DoubleSide });
  m.onBeforeCompile = q => { q.fragmentShader = q.fragmentShader.replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance *= vColor.rgb;'); };
  const o = new THREE.Mesh(g, m); o.castShadow = true; o.frustumCulled = false; const col = new THREE.Color(), A = new THREE.Color(C.gold), B = new THREE.Color(C.red), up = V(0, 1, 0), T = V(), Nn = V(), Bn = V(), c = V(), c2 = V(), T2 = V(), e1 = V(), e2 = V();
  // path(u) -> Vector3; fray(u) 0..1; a,b = drawn part of the rope
  o.draw = (path, { a = 0, b = 1, fray = () => 0, time = 0, light = 0, size = 1 } = {}) => {
    m.emissiveIntensity = light; o.visible = b > a + .0005; if (!o.visible) return;
    const centre = (u, st, w) => { const p = path(u), q = path(u > .99 ? u - .002 : u + .002); T.copy(q).sub(p).multiplyScalar(u > .99 ? -1 : 1).normalize(); Nn.crossVectors(T, up).normalize(); Bn.crossVectors(Nn, T); const f = fray(u), an = u * turns * 6.283 + st / strands * 6.283 + f * wob(u * 40, 1, st * 3) * 1.2, d = R * size * (1 + f * (1.7 + 1.5 * wob(u * 55 + st * 9, 1, st) + .25 * wob(time * 3 + u * 30, 1, st))); return w.copy(p).addScaledVector(Nn, Math.cos(an) * d).addScaledVector(Bn, Math.sin(an) * d); };
    for (let st = 0; st < strands; st++) for (let i = 0; i < n; i++) {
      const u = mix(a, b, i / seg); centre(u, st, c); centre(u + .0015, st, c2); T2.copy(c2).sub(c).normalize(); e1.crossVectors(T2, up).normalize(); e2.crossVectors(e1, T2);
      const f = fray(u), rr = r * size * (1 - .5 * f) * Math.sqrt(clamp(Math.min(i, seg - i) / 3, .02, 1)); col.copy(A).lerp(B, clamp(f * 1.5)); if (st === 1) col.multiplyScalar(.86);
      for (let k = 0; k < K; k++) { const th = k / (K - 1) * 6.283, x = Math.cos(th), y = Math.sin(th), v = ((st * n + i) * K + k) * 3; for (const [j, ax] of [[0, 'x'], [1, 'y'], [2, 'z']]) { const q = e1[ax] * x + e2[ax] * y; Q[v + j] = q; P[v + j] = c[ax] + q * rr; } Cc[v] = col.r; Cc[v + 1] = col.g; Cc[v + 2] = col.b; }
    }
    for (const k of ['position', 'normal', 'color']) g.attributes[k].needsUpdate = true;
  }; return o;
}

// ---------- people ----------
const lathe = (pts, n = 48) => new THREE.LatheGeometry(new THREE.CatmullRomCurve3(pts.map(p => V(p[0], p[1], 0))).getPoints(40).map(p => new THREE.Vector2(Math.max(.001, p.x), p.y)), n);
const Y = V(0, 1, 0);
function limb(m, a, b, r) { const d = b.clone().sub(a), l = d.length(); m.position.copy(a).addScaledVector(d, .5); m.quaternion.setFromUnitVectors(Y, d.normalize()); m.scale.set(1, l, 1); }
export function person(kind) {
  const F = kind === 'sunita' || kind === 'girl' || kind === 'meera', kid = kind === 'boy' || kind === 'girl', g = new THREE.Group(), skin = mat(({ ramesh: '#A9683F', sunita: '#B87648', boy: '#B06F43', girl: '#BB7A4C', meera: '#C08050' })[kind], { roughness: .58, sheen: .25, sheenColor: new THREE.Color('#ffb08a'), sheenRoughness: .45 }), hair = mat(kind === 'ramesh' ? '#1c1512' : '#17100e', { roughness: .72, clearcoat: .06 });
  const main = cloth(({ ramesh: '#2F7F9E', sunita: '#C22A56', boy: '#E8A02A', girl: '#8C4BB5', meera: '#0B5B45' })[kind]), low = cloth(({ ramesh: '#3b3f4d', sunita: '#C22A56', boy: '#31557f', girl: '#8C4BB5', meera: '#18332b' })[kind]), trim = goldM();
  const body = new THREE.Group(); g.add(body);
  if (kind === 'sunita' || kind === 'girl') { // long skirt with pleats
    const sk = lathe([[.001, .03], [.31, .03], [.29, .25], [.24, .6], [.17, .86], [.155, .98]]), p = sk.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), th = Math.atan2(x, z), k = 1 + .05 * Math.sin(th * 14) * clamp((.95 - y) * 1.4) * (y > .035 ? 1 : 0); p.setXYZ(i, x * k, y, z * k); } sk.computeVertexNormals(); mesh(sk, low, 0, 0, 0, body);
    const hem = mesh(new THREE.TorusGeometry(.306, .014, 8, 60), trim, 0, .06, 0, body); hem.rotation.x = Math.PI / 2;
  } else for (const x of [-.095, .095]) { mesh(cap(.082, .66), low, x, .48, 0, body); mesh(rbox(.13, .09, .27, .045), mat('#2a1d16'), x, .05, .045, body); }
  const top = F ? [[.155, .9], [.16, 1], [.19, 1.12], [.2, 1.22], [.15, 1.32], [.06, 1.37], [.001, 1.375]] : [[.001, .76], [.2, .77], [.205, .95], [.215, 1.1], [.225, 1.22], [.165, 1.33], [.07, 1.385], [.001, 1.39]];
  const tor = mesh(lathe(top), kind === 'sunita' ? cloth('#E9A93B') : main, 0, 0, 0, body); tor.scale.z = .78;
  if (kind === 'sunita') { // the pallu crosses the chest and falls behind the shoulder
    const a = new THREE.CatmullRomCurve3([V(-.18, .86, .1), V(-.1, 1.0, .185), V(.05, 1.14, .195), V(.16, 1.3, .12), V(.2, 1.36, -.02), V(.19, 1.2, -.18), V(.17, .8, -.25), V(.16, .5, -.29)]), b = new THREE.CatmullRomCurve3([V(-.13, .74, .19), V(.02, .88, .215), V(.17, 1.02, .165), V(.235, 1.2, .1), V(.245, 1.29, -.02), V(.03, 1.18, -.2), V(-.03, .8, -.26), V(-.04, .5, -.3)]), nU = 60, nV = 10, P = [], I = [], U = [];
    for (let i = 0; i <= nU; i++) { const p = a.getPoint(i / nU), q = b.getPoint(i / nU); for (let j = 0; j <= nV; j++) { const w = p.clone().lerp(q, j / nV), o = .012 + .018 * Math.sin(j / nV * Math.PI) + .006 * Math.sin(j * 2.6); w.z += w.z > 0 ? o : -o; P.push(w.x, w.y, w.z); U.push(i / nU, j / nV); if (i < nU && j < nV) { const v = i * (nV + 1) + j; I.push(v, v + 1, v + nV + 1, v + 1, v + nV + 2, v + nV + 1); } } }
    const q = new THREE.BufferGeometry(); q.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); q.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); q.setIndex(I); q.computeVertexNormals(); const m = main.clone(); m.side = THREE.DoubleSide; mesh(q, m, 0, 0, 0, body); mesh(new THREE.TubeGeometry(b, 60, .009, 6), trim, 0, 0, .004, body);
  }
  if (kind === 'ramesh') { mesh(rbox(.09, .1, .02, .01), main, .1, 1.13, .165, body).rotation.x = -.08; for (let i = 0; i < 4; i++) mesh(ball(.011, 10), mat('#eef'), 0, 1.22 - i * .11, .172 - (i ? 0 : .012), body); for (const k of [-1, 1]) { const c = mesh(rbox(.1, .035, .07, .015), main, k * .055, 1.365, .07, body); c.rotation.set(.5, k * -.4, k * -.5); } }
  if (kind === 'meera') { mesh(rbox(.1, .055, .012, .01), mat('#fff'), .1, 1.15, .16, body); }
  mesh(cyl(.058, .066, .16), skin, 0, 1.4, 0, body);
  // head
  const h = new THREE.Group(); h.position.set(0, 1.44, 0); g.add(h); const H = new THREE.Group(); H.position.y = .17; if (kid) H.scale.setScalar(1.22), H.position.y = .2; h.add(H);
  mesh(ball(.2, 40), skin, 0, 0, 0, H).scale.set(.93, 1.08, .94); mesh(ball(.12), skin, 0, -.1, .06, H).scale.set(1, .85, .9);
  for (const k of [-1, 1]) { mesh(ball(.042, 16), skin, k * .188, -.01, -.005, H).scale.set(.5, 1, .8); mesh(ball(.045, 16), mat('#E07A62', { transparent: true, opacity: .28 }), k * .105, -.055, .147, H).scale.set(1, .7, .25); }
  mesh(ball(.03, 16), skin, 0, -.03, .192, H).scale.set(.95, .85, .9);
  const eyes = [], brows = []; for (const k of [-1, 1]) {
    const e = new THREE.Group(); e.position.set(k * .072, .022, .166); e.rotation.y = k * .32; H.add(e); eyes.push(e); mesh(ball(.034, 24), mat('#fff', { roughness: .2, clearcoat: 1 }), 0, 0, 0, e).scale.set(1, 1.18, .5); const ir = new THREE.Group(); e.add(ir); mesh(ball(.022, 20), mat('#2b170e', { roughness: .08, clearcoat: 1 }), 0, 0, .009, ir).scale.set(1, 1.15, .5); mesh(ball(.0062, 10), glow('#fff', 1.4), .007, .01, .0215, ir); e.ir = ir;
    if (F) { const l = mesh(new THREE.TorusGeometry(.036, .0045, 6, 20, 2.3), hair, 0, .004, .008, e); l.rotation.z = .42; l.scale.y = 1.15; }
    const b = mesh(cap(.0085, .048), hair, k * .074, .088, .178, H); b.rotation.set(0, k * .3, Math.PI / 2); brows.push(b);
  }
  const mouth = new THREE.Group(); mouth.position.set(0, -.098, .172); mouth.rotation.x = .16; H.add(mouth); const mo = mesh(new THREE.TorusGeometry(.04, .0065, 8, 24, 2.2), mat('#7c2a24'), 0, .035, 0, mouth); mo.rotation.z = -Math.PI / 2 - 1.1;
  // hair
  const hc = mesh(new THREE.SphereGeometry(.213, 40, 24, 0, 6.283, 0, 1.75), hair, 0, .022, -.022, H); hc.scale.set(.97, 1.07, .99); hc.rotation.x = -.42;
  if (kind === 'ramesh') { for (const k of [-1, 1]) { const m = mesh(cap(.0165, .05), hair, k * .034, -.064, .19, H); m.rotation.set(0, k * .3, Math.PI / 2 + k * .32); } for (let i = 0; i < 9; i++) mesh(ball(.055, 14), hair, -.13 + i * .033, .172 + .035 * Math.sin(i / 8 * 3.14), .075 + .02 * Math.sin(i * 2), H).scale.set(1, .75, 1); }
  if (kind === 'boy') for (let i = 0; i < 7; i++) { const m = mesh(new THREE.ConeGeometry(.035, .1, 10), hair, -.1 + i * .034, .17 + .02 * Math.sin(i), .1, H); m.rotation.set(1.9, 0, (i - 3) * .14); }
  if (F) { for (const k of [-1, 1]) { const m = mesh(ball(.115, 24), hair, k * .088, .125, .066, H); m.scale.set(1, .62, .95); m.rotation.z = k * -.62; mesh(ball(.014, 12), trim, k * .19, -.062, .012, H); }
    if (kind === 'girl') for (const k of [-1, 1]) { mesh(ball(.07), hair, k * .22, -.03, -.05, H).scale.set(.8, 1.5, .8); mesh(ball(.03), mat('#ff7a9a'), k * .2, .06, -.04, H); } else { mesh(ball(.095), hair, 0, .02, -.225, H); }
    if (kind !== 'girl') mesh(ball(.0125, 12), mat('#c3132e'), 0, .068, .191, H).scale.z = .5; }
  if (kind === 'meera') { const b = mesh(new THREE.TorusGeometry(.222, .011, 8, 40, 3.14), mat('#20242a'), 0, .02, 0, H); mesh(rbox(.04, .085, .075, .02), mat('#20242a'), .212, -.005, 0, H); mesh(rbox(.04, .085, .075, .02), mat('#20242a'), -.212, -.005, 0, H); const q = mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V(.215, -.03, .02), V(.2, -.11, .1), V(.1, -.135, .19)]), 16, .006, 6), mat('#20242a'), 0, 0, 0, H); mesh(ball(.016, 12), mat('#20242a'), .095, -.135, .193, H); }
  // arms with two-bone reach
  const arms = [-1, 1].map(k => { const sl = kind === 'sunita' ? cloth('#E9A93B') : main, a = { k, S: V(k * (F ? .19 : .225), F ? 1.25 : 1.26, 0), up: mesh(cyl(.05, .062, 1, 20), sl, 0, 0, 0, g), lo: mesh(cyl(.036, .048, 1, 20), skin, 0, 0, 0, g), el: mesh(ball(.05, 20), kind === 'ramesh' || kid ? skin : sl, 0, 0, 0, g), sh: mesh(ball(.066, 24), sl, 0, 0, 0, g), ha: new THREE.Group() }; g.add(a.ha); mesh(ball(.05, 20), skin, 0, .03, 0, a.ha).scale.set(.85, 1.2, .5); const th = mesh(cap(.014, .04), skin, k * -.04, .03, .015, a.ha); th.rotation.z = k * .6; for (let i = 0; i < 4; i++) mesh(cap(.0125, .045), skin, (i - 1.5) * .021, .095 - Math.abs(i - 1.4) * .006, .008, a.ha).rotation.x = .28; if (F) for (let i = 0; i < 3; i++) { const b = mesh(new THREE.TorusGeometry(.043, .005, 6, 24), i === 1 ? mat('#c3132e') : trim, 0, -.02 - i * .014, 0, a.ha); b.rotation.x = Math.PI / 2; } return a; });
  g.reach = (i, x, y, z, bend = [.6, -.5, -.5]) => { const a = arms[i], T = V(x, y, z), L = .285, d = T.clone().sub(a.S), l = Math.min(d.length(), L * 1.985); d.normalize(); T.copy(a.S).addScaledVector(d, l); const pole = V(a.k * bend[0], bend[1], bend[2]); pole.addScaledVector(d, -pole.dot(d)).normalize(); const E = a.S.clone().addScaledVector(d, l / 2).addScaledVector(pole, Math.sqrt(Math.max(0, L * L - l * l / 4))); limb(a.up, a.S, E); limb(a.lo, E, T); a.el.position.copy(E); a.sh.position.copy(a.S); a.ha.position.copy(T); a.ha.quaternion.setFromUnitVectors(Y, T.clone().sub(E).normalize()); return a.ha; };
  g.rest = i => g.reach(i, (i ? 1 : -1) * .29, .72, .07);
  g.face = (t, { yaw = 0, pitch = 0, roll = 0, smile = 1, brow = 0, look = 0, down = 0, wide = 1 } = {}) => { h.rotation.set(pitch + .012 * wob(t, 1.3), yaw + .02 * wob(t, .9, 2), roll + .012 * wob(t, .8, 4)); body.scale.y = 1 + .004 * Math.sin(t * 2.2); const seed = kind.length * 1.7, p = (t + seed) % 3.4, bl = p < .16 ? Math.abs(p - .08) / .08 : 1; eyes.forEach(e => { e.scale.y = Math.max(.08, bl * wide * (1 - .55 * down)); e.ir.position.set(look * .011, -down * .009, 0); }); brows.forEach((b, i) => { b.position.y = .088 + .012 * brow; b.rotation.z = Math.PI / 2 + (i ? -1 : 1) * -.38 * Math.min(0, brow) * -1; }); mo.scale.set(mix(.75, 1.05, clamp(smile)), smile, 1); mo.position.y = smile > 0 ? .035 * smile : -.035 * -smile; };
  g.rest(0); g.rest(1); g.face(0); g.skin = skin; return g;
}

// ---------- props ----------
export const rr = (w, h, r) => { const q = new THREE.Shape(), x = -w / 2, y = -h / 2; q.moveTo(x + r, y); q.lineTo(x + w - r, y); q.absarc(x + w - r, y + r, r, -Math.PI / 2, 0); q.lineTo(x + w, y + h - r); q.absarc(x + w - r, y + h - r, r, 0, Math.PI / 2); q.lineTo(x + r, y + h); q.absarc(x + r, y + h - r, r, Math.PI / 2, Math.PI); q.lineTo(x, y + r); q.absarc(x + r, y + r, r, Math.PI, Math.PI * 1.5); return q; };
export function panel(w, h, r, tex, z = 0) { const g = new THREE.ShapeGeometry(rr(w, h, r), 12), p = g.attributes.position, u = g.attributes.uv; for (let i = 0; i < p.count; i++) u.setXY(i, p.getX(i) / w + .5, p.getY(i) / h + .5); const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ map: tex, toneMapped: false })); m.position.z = z; return m; }
export function phone(names = []) { // 1 unit tall; show(name, next, k) crossfades screens
  const g = new THREE.Group(), w = .476, b = mesh(rbox(w + .03, 1.03, .052, .026), mat('#0c1512', { metalness: .6, roughness: .28 }), 0, 0, 0, g); const T = Object.fromEntries(names.map(n => [n, img(n + '.png')])), black = canvasTex(4, 4, (c) => { c.fillStyle = '#050b09'; c.fillRect(0, 0, 4, 4); });
  const A = panel(w, 1, .062, black, .0275), B = panel(w, 1, .062, black, .0282); B.material.transparent = true; g.add(A, B);
  g.show = (a, b2, k = 0) => { A.material.map = T[a] || black; B.material.map = T[b2] || T[a] || black; B.material.opacity = k; B.visible = k > 0; }; g.show(); return g; }
export function shieldMesh() { const q = new THREE.Shape(); q.moveTo(0, .5); q.bezierCurveTo(.2, .42, .3, .4, .42, .38); q.bezierCurveTo(.44, 0, .34, -.32, 0, -.52); q.bezierCurveTo(-.34, -.32, -.44, 0, -.42, .38); q.bezierCurveTo(-.3, .4, -.2, .42, 0, .5); const E = (d, z) => new THREE.ExtrudeGeometry(q, { depth: d, bevelEnabled: true, bevelSize: .035, bevelThickness: .035, bevelSegments: 5, curveSegments: 24 }); const g = new THREE.Group(); mesh(E(.07), goldM(), 0, 0, -.05, g); const i = mesh(E(.03), mat(C.green, { clearcoat: .8, roughness: .3 }), 0, 0, .045, g); i.scale.set(.8, .8, 1); const tk = new THREE.Shape([[-.2, .02], [-.12, .1], [-.04, .01], [.15, .2], [.23, .12], [-.04, -.16]].map(p => new THREE.Vector2(...p))); mesh(new THREE.ExtrudeGeometry(tk, { depth: .04, bevelSize: .01, bevelThickness: .01 }), goldM(), 0, 0, .11, g); return g; }
const coinFace = canvasTex(256, 256, (g) => { g.fillStyle = '#ffce4a'; g.fillRect(0, 0, 256, 256); g.strokeStyle = '#a86a08'; g.lineWidth = 9; g.beginPath(); g.arc(128, 128, 104, 0, 7); g.stroke(); g.fillStyle = '#9a5e05'; g.font = font(150, 800); g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('₹', 128, 138); });
export function coin(r = .5, d = .1) { const e = goldM(), f = new THREE.MeshPhysicalMaterial({ map: coinFace, metalness: .55, roughness: .3, clearcoat: .6 }); const g = new THREE.Group(), m = mesh(cyl(r, r, d, 64), [e, f, f], 0, 0, 0, g); const a = mesh(new THREE.TorusGeometry(r * .97, d * .25, 10, 64), e, 0, d / 2, 0, g); a.rotation.x = Math.PI / 2; const b = a.clone(); b.position.y = -d / 2; g.add(b); return g; }
export function card(w, h, draw, d = .05, res = 420) { const g = new THREE.Group(); mesh(rbox(w, h, d, .03), mat('#fff'), 0, 0, 0, g); const p = panel(w * .985, h * .985, .05, canvasTex(Math.round(w * res), Math.round(h * res), draw), d / 2 + .002); p.material = new THREE.MeshPhysicalMaterial({ map: p.material.map, roughness: .5, clearcoat: .3 }); p.receiveShadow = true; g.add(p); return g; }
export function label(str, { size = .3, color = '#fff', weight = 800, k = 1 } = {}) { const c = document.createElement('canvas').getContext('2d'); c.font = font(200, weight); const w = Math.ceil(c.measureText(str).width) + 40, x = canvasTex(w, 270, (g) => { g.font = font(200, weight); g.fillStyle = color; g.textBaseline = 'middle'; g.fillText(str, 20, 145); }), m = new THREE.Mesh(new THREE.PlaneGeometry(size * w / 200, size * 270 / 200), new THREE.MeshBasicMaterial({ map: x, transparent: true, depthWrite: false, toneMapped: false })); m.material.color.setScalar(k); return m; }
export function particles(n, color, size = .05, additive = true) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); const x = canvasTex(64, 64, c => { const q = c.createRadialGradient(32, 32, 0, 32, 32, 32); q.addColorStop(0, '#fff'); q.addColorStop(.35, 'rgba(255,255,255,.7)'); q.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = q; c.fillRect(0, 0, 64, 64); }), o = new THREE.Points(g, new THREE.PointsMaterial({ map: x, color, size, transparent: true, depthWrite: false, blending: additive ? THREE.AdditiveBlending : THREE.NormalBlending })); o.frustumCulled = false; o.set = f => { const p = g.attributes.position; for (let i = 0; i < n; i++) { const q = f(i); p.setXYZ(i, q[0], q[1], q[2]); } p.needsUpdate = true; }; return o; }
export const burst = (P, t, at, [x, y, z], sp = 2, life = 1.1) => { const d = t - at; P.visible = d > 0 && d < life; if (P.visible) { P.material.opacity = 1 - d / life; P.set(i => { const a = hash(i) * 6.283, b = hash(i + 99) * 2 - 1, v = sp * (.3 + hash(i + 7)), c = Math.sqrt(1 - b * b), k = (1 - Math.exp(-3 * d)) / 3; return [x + Math.cos(a) * c * v * k * 2, y + b * v * k * 2 - 1.2 * d * d, z + Math.sin(a) * c * v * k * 2]; }); } };

// ---------- stage: sky, floor, light ----------
export function stage({ floor = '#0a3d30', shadow = 9, floorRough = .75 } = {}) {
  const sc = new THREE.Scene(), top = new THREE.Color(), bot = new THREE.Color(), glowC = new THREE.Color();
  const sky = new THREE.Mesh(new THREE.SphereGeometry(70, 40, 24), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, toneMapped: false, uniforms: { a: { value: top }, b: { value: bot }, c: { value: glowC }, gx: { value: V(0, 0, -1) } }, vertexShader: 'varying vec3 d;void main(){d=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'uniform vec3 a,b,c,gx;varying vec3 d;void main(){vec3 n=normalize(d);vec3 q=mix(b,a,smoothstep(-.05,.55,n.y));q+=c*pow(max(0.,dot(n,normalize(gx))),5.);gl_FragColor=vec4(q,1.);}' })); sky.renderOrder = -9; sky.frustumCulled = false; sc.add(sky);
  const fl = mesh(new THREE.PlaneGeometry(120, 120), mat(floor, { roughness: floorRough, clearcoat: 0 }), 0, 0, 0, sc); fl.rotation.x = -Math.PI / 2; fl.castShadow = false;
  const hemi = new THREE.HemisphereLight('#fff', '#667', 1), key = new THREE.DirectionalLight('#fff', 2), rim = new THREE.DirectionalLight('#fff', 1); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); Object.assign(key.shadow.camera, { left: -shadow, right: shadow, top: shadow, bottom: -shadow, near: .5, far: 50 }); key.shadow.bias = -.0004; key.shadow.normalBias = .03; key.shadow.radius = 5; sc.add(hemi, key, key.target, rim); sc.fog = new THREE.Fog('#000', 15, 60);
  sc.mood = m => { top.set(m.top); bot.set(m.bot); glowC.set(m.glow || '#000').multiplyScalar(m.gk ?? .5); if (m.gx) sky.material.uniforms.gx.value.set(...m.gx); sc.fog.color.set(m.fog || m.bot); sc.fog.near = m.near ?? 16; sc.fog.far = m.far ?? 60; hemi.color.set(m.hemi || m.top); hemi.groundColor.set(m.ground || m.bot); hemi.intensity = m.hk ?? 1; key.color.set(m.key || '#fff'); key.intensity = m.kk ?? 2; key.position.set(...(m.kp || [-5, 9, 7])); rim.color.set(m.rim || '#fff'); rim.intensity = m.rk ?? 1; rim.position.set(...(m.rp || [5, 4, -7])); sc.environmentIntensity = m.env ?? .5; };
  sc.sky = sky; sc.floor = fl; sc.key = key; return sc;
}
