// Parametric spoked motorcycle rear wheel (three.js).
// All dimensions in PARAMS are millimetres / degrees, geometry is baked to metres.
// Local frames: Z = wheel axis (+Z = sprocket side), X/Y = wheel plane.
import * as THREE from 'three';
import { mergeVertices, mergeGeometries, toCreasedNormals } from 'three/addons/utils/BufferGeometryUtils.js';

export const PARAMS = {
  // pose of the two rigid groups in the world (metres / unit axis). The rim runs slightly out of true to the hub.
  hubPose: { axis: [-0.0166, 0.0289, 0.99945], origin: [0.00436, -0.0003, 0] },
  rimPose: { axis: [-0.0154, 0.032, 0.99937], origin: [0.00474, -0.00043, 0] },
  tyre: {
    midZ: -30, crownR: 265, pitches: 46,            // section is described in polar form about (crownR, midZ)
    // [section angle, section radius] of the outer rubber surface (0 = tread centre, 124 = bead)
    section: [[0, 49.3], [5, 49.4], [10, 49.85], [15, 50.4], [20, 51.2], [25, 52], [30, 52.9], [35, 54.1], [40, 55], [45, 55.5], [50, 55.7], [55, 55.75], [60, 55.8], [62.5, 56.1], [64.3, 56.2], [65.5, 55.3], [67, 54], [70, 52], [75, 49.9], [80, 48.1], [85, 46.6], [90, 45.1], [95, 43.8], [100, 42.5], [105, 41.6], [110, 40.8], [115, 39.9], [118, 39.1], [121, 38.1], [124, 37], [128, 34.8]],
    sideOffset: [[0, 0], [45, 0], [60, 0.3], [75, 0.8], [90, 0.85], [100, 0.75], [110, 0.6], [115, 0.45], [120, 0.25], [124, 0], [128, 0]], // sprocket side fuller, drum side flatter
    centreGroove: { depth: 1.3, halfWidth: 3, offset: 0.9, wave: 0.3 },
    ribGroove: { floorR: 49.6, // trapezoid wave: angles for the wide (A) and narrow (B) plateaus, phase break points
      A: { innerTop: 24.2, innerFloor: 27.2, outerFloor: 28.8, outerTop: 31.2 }, B: { innerTop: 15.2, innerFloor: 17, outerFloor: 18.4, outerTop: 21.8 },
      inner: [0.14, 0.64, 0.765, 1.015], outer: [0.09, 0.69, 0.80, 0.98] },
    zigzag: { floorR: 50.1, tipPhase: 0.885, tip: { innerTop: 41.2, innerFloor: 43.8, outerFloor: 46.8, outerTop: 49.6 }, base: { innerTop: 50.4, innerFloor: 53.4, outerFloor: 56.6, outerTop: 60 } },
    shoulderSlot: { phase: 0.39, halfTop: 0.165, halfFloor: 0.105, floorR: 50.6 },
    blockPanel: { ledge: 1.7, lift: 0.5 },
    wearBars: { pitches: [9, 21, 32, 44], from: 0.2, to: 0.58, below: 0.5 },
    // as-mounted deformation, harmonics [cos, sin, cos2, sin2] in mm (set to 0 for a perfectly round tyre)
    runout: { radial: [-0.24, -0.56, 0.4, -0.85], lateral: [-0.9, -0.5, 0, 0], patternRoll: [-0.8, -0.23, 0, 0], bulge: [0.16, 0.18, -0.28, 0.55], beadR: 244.5, fullR: 300 },
  },
  rim: {
    midZ: -30, segments: 216,
    // half section [radius, distance from mid plane, fillet]
    half: [[244.6, 28.6, 0], [243.2, 30.9, 1], [241.8, 33.4, 1.5], [239.6, 35, 2], [236, 35.4, 3], [230, 35.5, 4], [228.1, 31.5, 9], [226.6, 19, 14], [224.8, 14.6, 10], [220.6, 6.3, 9], [218.7, 0, 0]],
    boss: { radius: 6.8, height: 3.2, baseR: 219.6 },
  },
  spokes: {
    perSet: 9, radius: 1.88, hubR: 100, rimR: 212, elbow: 6,
    // hubAng/hubZ at hubR, sweep = angle gained on the way to the rim, hole = flange hole angle
    sets: [
      { name: 'sprocket_outer', hubAng: 17.65, hubZ: 0.4, sweep: -34.9, rimZ: -25.2, hole: 21.5, startZ: -3.4 },
      { name: 'sprocket_inner', hubAng: 6.65, hubZ: -10.9, sweep: 34.7, rimZ: -26.0, hole: 1.5, startZ: -5 },
      { name: 'drum_inner', hubAng: 7.1, hubZ: -50.7, sweep: -34.4, rimZ: -33.9, hole: 11.9, startZ: -56 },
      { name: 'drum_outer', hubAng: 35.8, hubZ: -61.8, sweep: 35.1, rimZ: -34.0, hole: 32.1, startZ: -58 },
    ],
    nipple: { from: 205, to: 219.5, radius: 3.3, neck: 2.1, taper: 4.5 },
  },
  weight: { set: 0, index: 7, from: 196, to: 216, radius: 7.6 },     // balance weight clamped on one spoke
  valve: { angle: 206.7, z: -29.8, stemR: 3.7, tipR: 199, nutAF: 11.6, nutFrom: 212.5, nutTo: 217.5, baseR: 220 },
  hub: {
    segments: 180, flangeR: 107.3,
    holes: { count: 18, radius: 95, dia: 7.1, depth: 3.7, topPhase: 1.5, drumPhase: 11.9 },
    flangeFace: { inner: 90.4, outer: 99.7, topZ: [0.75, -1.35], drumZ: [-62.1, -60] }, // z at inner/outer radius
    barrelRidges: { z: [-20.5, -30.7, -41], peakR: 93, valleyR: 88.6 },
    axialRibs: { angles: [56.2, 146.2, 236.2, 326.2], radius: 92.7, width: 4.4 },
    drumR: 80.2, crownR: 69.6, crownZ: 42.6,
    floor: { z: 10, inner: 33.6, outer: 68 },
    pocket: { depthZ: 39, corner: 5, // half outline [radius, angle from pocket centre]
      half: [[34, 0], [34, 28], [38.2, 30.6], [48.5, 23.1], [54, 21.8], [64.2, 29.6], [67.7, 26], [67.7, 0]],
      steps: [[0, 10], [0.5, 30], [1.4, 35], [2.6, 37.4], [4.2, 38.7]] },
    pocketWall: { radius: 52.6, endZ: 21.8, midZ: 28.8, half: 23 },
    ribs: { top: [[31, -61.5], [33.5, -60.4], [34.6, -52], [36, -40.4], [38, -33], [40, -29.3], [44, -24.5], [48, -21.5], [54, -18.9], [60, -18.1], [66, -18.8], [72, -20.6], [76, -23.7], [78, -26], [80.4, -26.8]], halfTop: 2.0, halfBase: 2.8 },
    boss: { r0: 31.5, z0: -62, r1: 33.55, z1: 11, noseR: 30.5, noseZ: -71 },
    boltAngle: 57.0, boltCircle: 52.85,
    bore: 8.4,
  },
  sprocket: {
    teeth: 38, phase: 7.03, topZ: 56, botZ: 44, seatZ: 42.7, padR: 12, inner: 42, ringR: 89.3,
    tooth: [[0, 99.85], [0.45, 99.6], [0.95, 98.8], [1.42, 96.7], [1.89, 94.6], [2.37, 93.45], [2.84, 92.75], [3.32, 92.25], [3.79, 91.95], [4.737, 91.7]], // [deg from tip, radius]
    chamferTop: [[89.3, 56], [91.5, 56], [94, 55.5], [96, 55], [98, 54.4], [99.2, 53.4], [100, 52.4]],
    chamferBot: [[89.3, 44], [91.5, 45], [94, 45.9], [96, 46.8], [98, 48], [99.2, 49], [100, 49.8]],
    holes: { circle: 65.1, radius: 15.55, offset: 26.85 },     // two holes per bolt at +-offset
    nut: { height: 6.9, acrossFlats: 17.8, studR: 4.9, studZ: 64.9, phases: [16.5, 18, 3, 15], tabs: [2, 184, 188, 8] },
    lockPlate: { inner: 43.4, outer: 53.7, thickness: 1, spans: [[45, 159], [225, 339]] },
  },
  carrier: {
    step: [[43.8, 55.9], [42.8, 57.6], [41.5, 58.2], [34.8, 58.3]],
    retainer: [[35.1, 58.2, 0], [35, 65.1, 0.8], [28.2, 65.1, 1.5], [26, 62.9, 1.5], [15, 62.9, 0]],
    circlip: { inner: 35.2, outer: 39.4, lugOuter: 40.6, z0: 58.2, z1: 60.2, gap: [-5, 9.5], lug: 14 },
    spacer: { radius: 15.3, top: 78.6 },
  },
};

const D = Math.PI / 180, TAU = Math.PI * 2;
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const pol = (r, a, z) => V(r * Math.cos(a * D), r * Math.sin(a * D), z);
const mix = (a, b, t) => a + (b - a) * t;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const smooth = t => { t = clamp(t); return t * t * (3 - 2 * t); };
const table = (tb, x) => { let i = 0; while (i < tb.length - 2 && x > tb[i + 1][0]) i++; const [a, b] = [tb[i], tb[i + 1]]; return mix(a[1], b[1], clamp((x - a[0]) / (b[0] - a[0]))); };

// ---------- generic operations ----------
/** polyline [[x,y,fillet]] -> [[x,y]] with rounded corners */
function fillet(pts, closed = false, step = 18) {
  const out = [], n = pts.length;
  pts.forEach((p, i) => {
    const r = p[2] || 0; if (!r || (!closed && (i === 0 || i === n - 1))) { out.push([p[0], p[1]]); return; }
    const a = pts[(i + n - 1) % n], b = pts[(i + 1) % n];
    let u = [a[0] - p[0], a[1] - p[1]], w = [b[0] - p[0], b[1] - p[1]]; const lu = Math.hypot(...u), lw = Math.hypot(...w);
    u = u.map(v => v / lu); w = w.map(v => v / lw);
    const ang = Math.acos(clamp(u[0] * w[0] + u[1] * w[1], -1, 1)); if (Math.PI - ang < 0.02) { out.push([p[0], p[1]]); return; }
    const t = Math.min(r / Math.tan(ang / 2), lu * 0.499, lw * 0.499), rr = t * Math.tan(ang / 2);
    const bis = [u[0] + w[0], u[1] + w[1]], lb = Math.hypot(...bis), h = rr / Math.sin(ang / 2), c = [p[0] + bis[0] / lb * h, p[1] + bis[1] / lb * h];
    const a0 = Math.atan2(p[1] + u[1] * t - c[1], p[0] + u[0] * t - c[0]); let da = Math.atan2(p[1] + w[1] * t - c[1], p[0] + w[0] * t - c[0]) - a0;
    if (da > Math.PI) da -= TAU; if (da < -Math.PI) da += TAU; const k = Math.max(1, Math.ceil(Math.abs(da) / D / step));
    for (let j = 0; j <= k; j++) out.push([c[0] + rr * Math.cos(a0 + da * j / k), c[1] + rr * Math.sin(a0 + da * j / k)]);
  });
  return out;
}
/** rows[i][j] points -> surface; normal = (d/dj) x (d/di) */
function grid(rows, { closeJ = false, closeI = false, flip = false, colors = null } = {}) {
  const m = rows.length, n = rows[0].length, pos = [], idx = [], g = new THREE.BufferGeometry();
  for (const r of rows) for (const p of r) pos.push(p.x, p.y, p.z);
  for (let i = 0; i < (closeI ? m : m - 1); i++) for (let j = 0; j < (closeJ ? n : n - 1); j++) {
    const a = i * n + j, b = i * n + (j + 1) % n, c = ((i + 1) % m) * n + (j + 1) % n, d = ((i + 1) % m) * n + j;
    flip ? idx.push(a, d, b, b, d, c) : idx.push(a, b, d, b, c, d);
  }
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); if (colors) g.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));
  g.setIndex(idx); return g;
}
/** revolve section [[r,z]] about Z. Traverse with the material on the left. */
const lathe = (sec, seg = 96, a0 = 0) => grid(sec.map(([r, z]) => Array.from({ length: seg }, (_, j) => pol(r, a0 + 360 * j / seg, z))), { closeJ: true });
const place = (g, m) => { g.applyMatrix4(m); return g; };
const shift = (g, x, y, z = 0) => place(g, new THREE.Matrix4().makeTranslation(x, y, z));
/** matrix taking local Z to dir, at point p */
const along = (p, dir) => new THREE.Matrix4().compose(p, new THREE.Quaternion().setFromUnitVectors(V(0, 0, 1), dir.clone().normalize()), V(1, 1, 1));
const circle = (r, n, cx = 0, cy = 0, a0 = 0) => Array.from({ length: n }, (_, i) => [cx + r * Math.cos(a0 * D + TAU * i / n), cy + r * Math.sin(a0 * D + TAU * i / n)]);
/** planar face with holes; zf(x,y) gives height; up = +Z facing */
function face(outer, holes, zf, up = true) {
  const v2 = l => l.map(p => new THREE.Vector2(p[0], p[1])), sh = new THREE.Shape(v2(outer)); sh.holes = holes.map(h => new THREE.Path(v2(h)));
  const g = new THREE.ShapeGeometry(sh), p = g.attributes.position; g.deleteAttribute('uv'); g.deleteAttribute('normal');
  for (let i = 0; i < p.count; i++) p.setZ(i, typeof zf === 'number' ? zf : zf(p.getX(i), p.getY(i)));
  if (!up) { const ix = g.index.array; for (let i = 0; i < ix.length; i += 3) [ix[i], ix[i + 1]] = [ix[i + 1], ix[i]]; }
  return g;
}
const area = l => l.reduce((s, p, i) => { const q = l[(i + 1) % l.length]; return s + p[0] * q[1] - q[0] * p[1]; }, 0) / 2;
/** offset a dense closed CCW outline inwards */
const inset = (l, d) => l.map((p, i) => { const n = l.length, a = l[(i + n - 1) % n], b = l[(i + 1) % n], t = [b[0] - a[0], b[1] - a[1]], k = Math.hypot(...t) || 1; return [p[0] - t[1] / k * d, p[1] + t[0] / k * d]; });
/** wall through outlines at heights: rings [[outline, z], ...] going up; outward facing for CCW outline */
const wall = (rings, inward = false) => grid(rings.map(([l, z]) => l.map(p => V(p[0], p[1], typeof z === 'number' ? z : z(p[0], p[1])))), { closeJ: true, flip: inward });
/** solid plate with chamfered top edge */
function plate(outline, z0, z1, ch = 0.4, bottom = false) {
  if (area(outline) < 0) outline = outline.slice().reverse(); const top = inset(outline, ch);
  const g = [face(top, [], z1), wall([[outline, z0], [outline, z1 - ch], [top, z1]])]; if (bottom) g.push(face(outline, [], z0, false)); return merge(g);
}
const merge = l => { l = l.map(g => { if (!g.index) return g; const h = g.toNonIndexed(); return h; }); l.forEach(g => { for (const k of Object.keys(g.attributes)) if (k !== 'position' && k !== 'color') g.deleteAttribute(k); }); return mergeGeometries(l); };
const sector = (r0, r1, a0, a1, st = 3) => { const n = Math.max(2, Math.ceil(Math.abs(a1 - a0) / st)), o = []; for (let i = 0; i <= n; i++) o.push([r1, mix(a0, a1, i / n)]); for (let i = n; i >= 0; i--) o.push([r0, mix(a0, a1, i / n)]); return o.map(([r, a]) => [r * Math.cos(a * D), r * Math.sin(a * D)]); };

/** `section` maps a ring-shaped part by angle around its section centre (no seams). */
/** final step for every part: creased normals, real-scale UVs (one texture tile = `tile` mm), mm -> m, indexed */
function finish(g, { crease = 32, tile = 60, section = null } = {}) {
  if (g.index) g = g.toNonIndexed(); g = toCreasedNormals(g, crease * D);
  const p = g.attributes.position, n = g.attributes.normal, uv = new Float32Array(p.count * 2), a = V(), b = V(), c = V();
  for (let i = 0; i < p.count; i += 3) {
    a.fromBufferAttribute(p, i); b.fromBufferAttribute(p, i + 1); c.fromBufferAttribute(p, i + 2);
    const fn = b.clone().sub(a).cross(c.clone().sub(a)).normalize(), r = Math.hypot((a.x + b.x + c.x) / 3, (a.y + b.y + c.y) / 3), flat = Math.abs(fn.z) > 0.7 || r < 3;
    const reps = Math.max(1, Math.round(TAU * r / tile)), q = [a, b, c], t0 = Math.atan2(a.y, a.x), blade = !flat && Math.abs(fn.x * -Math.sin(t0) + fn.y * Math.cos(t0)) > 0.75;
    q.forEach((v, k) => { let u, w; if (section) { let t = Math.atan2(v.y, v.x); if (t - t0 > Math.PI) t -= TAU; if (t - t0 < -Math.PI) t += TAU; const { r: r0, z: z0, dir, size } = section; u = t / TAU * Math.round(TAU * r0 / tile); w = Math.atan2(v.z - z0, dir * (Math.hypot(v.x, v.y) - r0)) * size / tile; } else if (flat) { u = v.x / tile; w = v.y / tile; } else if (blade) { u = Math.hypot(v.x, v.y) / tile; w = v.z / tile; } else { let t = Math.atan2(v.y, v.x); if (t - t0 > Math.PI) t -= TAU; if (t - t0 < -Math.PI) t += TAU; u = t / TAU * reps; w = v.z / tile; } uv[2 * (i + k)] = u; uv[2 * (i + k) + 1] = w; });
  }
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g = mergeVertices(g, 1e-4); g.scale(0.001, 0.001, 0.001); return g;
}

// ---------- procedural textures (computed, no image files) ----------
function rng(seed) { return () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; }; }
function fbm(size, seed, base = 4, oct = 5, gain = 0.55) { // tileable value noise, 0..1
  const out = new Float32Array(size * size); let amp = 1, sum = 0;
  for (let o = 0; o < oct; o++) {
    const n = base << o, R = rng(seed + o * 77), L = Float32Array.from({ length: n * n }, R);
    for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
      const fx = x / size * n, fy = y / size * n, ix = Math.floor(fx), iy = Math.floor(fy), u = smooth(fx - ix), v = smooth(fy - iy), i1 = (ix + 1) % n, j1 = (iy + 1) % n;
      out[y * size + x] += amp * mix(mix(L[(iy % n) * n + ix % n], L[(iy % n) * n + i1], u), mix(L[j1 * n + ix % n], L[j1 * n + i1], u), v);
    } sum += amp; amp *= gain;
  }
  for (let i = 0; i < out.length; i++) out[i] = clamp((out[i] / sum - 0.5) * 1.7 + 0.5); return out;
}
function texture(size, fn, srgb) {
  const cv = document.createElement('canvas'); cv.width = cv.height = size; const cx = cv.getContext('2d'), im = cx.createImageData(size, size);
  for (let i = 0; i < size * size; i++) { const c = fn(i); for (let k = 0; k < 3; k++) im.data[4 * i + k] = clamp(c[k]) * 255; im.data[4 * i + 3] = 255; }
  cx.putImageData(im, 0, 0); const t = new THREE.CanvasTexture(cv); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; return t;
}
function normalTex(size, h, k) { return texture(size, i => { const x = i % size, y = (i / size) | 0, H = (a, b) => h[((b + size) % size) * size + (a + size) % size], dx = (H(x + 1, y) - H(x - 1, y)) * k, dy = (H(x, y - 1) - H(x, y + 1)) * k, l = Math.hypot(dx, dy, 1); return [0.5 - dx / l / 2, 0.5 - dy / l / 2, 0.5 + 0.5 / l]; }, false); }
/** colour + stain map, roughness/metalness map */
function surface(name, { color, stain, stainAmount = 0.35, vary = 0.12, rough, roughVary = 0.12, metal = 0, seed = 1, normal = null, normalScale = 0.4, vertexColors = false, size = 256 }) {
  const a = fbm(size, seed, 3, 6), b = fbm(size, seed + 500, 5, 5), c0 = new THREE.Color(color).convertLinearToSRGB(), c1 = new THREE.Color(stain ?? color).convertLinearToSRGB();
  const s = i => smooth((b[i] - (0.95 - stainAmount)) / 0.7) * 0.7;
  const map = texture(size, i => { const k = 1 + (a[i] - 0.5) * 2 * vary, t = s(i) * 0.8; return [mix(c0.r, c1.r, t) * k, mix(c0.g, c1.g, t) * k, mix(c0.b, c1.b, t) * k]; }, true);
  const orm = texture(size, i => [1, rough + (a[i] - 0.5) * 2 * roughVary + s(i) * 0.15, metal * (1 - 0.6 * s(i))], false);
  const m = new THREE.MeshStandardMaterial({ name, map, roughnessMap: orm, metalnessMap: orm, roughness: 1, metalness: 1, vertexColors });
  if (normal) { m.normalMap = normal; m.normalScale.set(normalScale, normalScale); } return m;
}
function materials() {
  const cast = normalTex(256, fbm(256, 9, 24, 3, 0.7), 0.7), fine = normalTex(256, fbm(256, 21, 32, 3, 0.8), 0.7);
  return {
    rubber: surface('tyre_rubber', { color: '#42403c', stain: '#5e5344', stainAmount: 0.45, vary: 0.14, rough: 0.6, seed: 11, normal: fine, normalScale: 0.16, vertexColors: true }),
    chrome: surface('rim_chromed_steel', { color: '#8a8780', stain: '#75685a', stainAmount: 0.24, vary: 0.07, rough: 0.33, roughVary: 0.08, metal: 0.7, seed: 23 }),
    spoke: surface('spoke_rusty_steel', { color: '#6f6150', stain: '#604633', stainAmount: 0.5, vary: 0.14, rough: 0.55, metal: 0.5, seed: 31, normal: fine, normalScale: 0.2 }),
    nipple: surface('nipple_plated_steel', { color: '#97907f', stain: '#75644f', vary: 0.1, rough: 0.42, metal: 0.65, seed: 37 }),
    aluminium: surface('hub_cast_aluminium', { color: '#7f766a', stain: '#6e6456', stainAmount: 0.42, vary: 0.1, rough: 0.52, metal: 0.35, seed: 41, normal: cast, normalScale: 0.18 }),
    drum: surface('drum_inside_aluminium', { color: '#6c645a', stain: '#554b3e', stainAmount: 0.42, vary: 0.1, rough: 0.48, metal: 0.55, seed: 47, normal: cast, normalScale: 0.12 }),
    sprocket: surface('sprocket_steel', { color: '#544b41', stain: '#4e4236', stainAmount: 0.4, vary: 0.12, rough: 0.58, metal: 0.25, seed: 53, normal: fine, normalScale: 0.12 }),
    teeth: surface('sprocket_teeth_steel', { color: '#584a3a', stain: '#523f2f', stainAmount: 0.5, vary: 0.14, rough: 0.52, metal: 0.35, seed: 59, normal: fine, normalScale: 0.12 }),
    greasy: surface('greasy_dark_steel', { color: '#3f382d', stain: '#2b2620', stainAmount: 0.4, vary: 0.15, rough: 0.36, metal: 0.45, seed: 61, normal: cast, normalScale: 0.18 }),
    fastener: surface('fastener_steel', { color: '#655a4b', stain: '#54412f', vary: 0.12, rough: 0.5, metal: 0.35, seed: 67, normal: fine, normalScale: 0.2 }),
    brownSteel: surface('spoke_head_rusty', { color: '#7a6653', stain: '#69452f', stainAmount: 0.55, vary: 0.15, rough: 0.65, metal: 0.35, seed: 71 }),
    seal: surface('seal_rubber', { color: '#3a3936', stain: '#4c463c', vary: 0.1, rough: 0.6, seed: 73 }),
    race: surface('bearing_housing_steel', { color: '#857560', stain: '#6e4f33', stainAmount: 0.45, vary: 0.12, rough: 0.5, metal: 0.55, seed: 79 }),
    brass: surface('valve_brass', { color: '#80705a', stain: '#66563f', vary: 0.1, rough: 0.48, metal: 0.45, seed: 83 }),
    lead: surface('balance_weight', { color: '#77746d', stain: '#625c50', vary: 0.1, rough: 0.55, metal: 0.4, seed: 89 }),
  };
}

// ---------- tyre ----------
function buildTyre(T) {
  const land = phi => table(T.section, phi), G = T.ribGroove, Z = T.zigzag, S = T.shoulderSlot, P = T.blockPanel, C = T.centreGroove;
  const wrap = x => ((x % 1) + 1) % 1, dist = (u, c) => Math.abs(wrap(u - c + 0.5) - 0.5);
  const trap = (u, br, a, b) => { // plateau a in [br0,br1], plateau b in [br2,br3], linear flanks
    u = wrap(u - br[0]) + br[0]; if (u <= br[1]) return a; if (u < br[2]) return mix(a, b, (u - br[1]) / (br[2] - br[1])); if (u <= br[3]) return b; return mix(b, a, (u - br[3]) / (br[0] + 1 - br[3])); };
  // column phases inside one pitch: every groove edge gets its own mesh line; both halves are shifted by half a pitch
  const half = [S.phase - S.halfTop - 0.035, S.phase - S.halfTop - 0.022, S.phase - S.halfTop, S.phase - S.halfFloor, S.phase, S.phase + S.halfFloor, S.phase + S.halfTop, S.phase + S.halfTop + 0.022, S.phase + S.halfTop + 0.035, Z.tipPhase, ...G.inner, ...G.outer];
  const cols = [...new Set(half.flatMap(u => [wrap(u), wrap(u + 0.5)]).map(u => +u.toFixed(4)))].sort((a, b) => a - b).filter((u, i, l) => !i || u - l[i - 1] > 0.003);
  const RO = T.runout, harm = (k, t) => k[0] * Math.cos(t) + k[1] * Math.sin(t) + k[2] * Math.cos(2 * t) + k[3] * Math.sin(2 * t);
  const deform = (r, y, t) => { const w = clamp((r - RO.beadR) / (RO.fullR - RO.beadR)); return [r + smooth(w) * harm(RO.radial, t), y + smooth(w) * harm(RO.lateral, t) + Math.sign(y) * Math.sin(Math.PI * w) * harm(RO.bulge, t)]; };
  const colour = (dep, phi) => { const d = smooth(dep / 4), s = mix(1.05, 0.95, smooth((phi - 60) / 25)); return [mix(s, 1.42, d), mix(s, 1.27, d), mix(s, 1.05, d)]; };
  const SW = [78.5, 83, 88, 93, 98, 103, 108, 113, 118, 121, 124, 128], parts = []; // sidewall stations down to the bead
  for (const side of [1, -1]) {
    const point = (phi, R, t) => { R += side * table(T.sideOffset, phi); const [r, y] = deform(T.crownR + R * Math.cos(phi * D), side * R * Math.sin(phi * D), t); return V(r * Math.cos(t), r * Math.sin(t), T.midZ + y); };
    const profiles = [], th = [];
    for (let k = 0; k < T.pitches; k++) for (const uc of cols) {
      const u = side > 0 ? uc : wrap(uc + 0.5), bar = T.wearBars.pitches.includes(k) && uc > T.wearBars.from && uc < T.wearBars.to; th.push((k + uc) / T.pitches * TAU);
      const zz = e => mix(Z.tip[e], Z.base[e], dist(u, Z.tipPhase) / 0.5), rg = (e, br) => trap(u, br, G.A[e], G.B[e]);
      const c0 = side * (C.offset + C.wave * Math.cos((uc - S.phase) * TAU)), dU = dist(u, S.phase);
      const it = rg('innerTop', G.inner), il = rg('innerFloor', G.inner), ol = rg('outerFloor', G.outer), ot = rg('outerTop', G.outer);
      const zi = zz('innerTop'), zf = zz('innerFloor'), zo = zz('outerFloor'), zt = zz('outerTop');
      const slotR = dU <= S.halfFloor + 1e-4 ? S.floorR : dU < S.halfTop - 1e-4 ? mix(S.floorR, 57, (dU - S.halfFloor) / (S.halfTop - S.halfFloor)) : 99;
      const panel = dU > S.halfTop + 0.03 ? P.lift : 0, cg = d => bar ? 0 : d, L = (phi, up = 0) => [phi, phi > zt ? Math.min(land(phi) + up, slotR) : land(phi), land(phi)];
      const ribFloor = bar ? null : G.floorR, rf = phi => [phi, ribFloor === null ? land(phi) - T.wearBars.below : Math.min(ribFloor, land(phi)), land(phi)], zfR = phi => [phi, Z.floorR, land(phi)];
      const cen = (d, dep) => { const phi = c0 * (1 - d / 12) + d; return [phi, land(Math.abs(phi)) - cg(dep), land(Math.abs(phi))]; };
      const pt = [cen(0, C.depth), cen(C.halfWidth * 0.5, C.depth * 0.45), cen(C.halfWidth, 0), L(Math.max(9, 11)), L(it), rf(il), rf(ol), L(ot), L(mix(ot, zi, 0.5)), L(zi), zfR(zf), zfR(zo)];
      const e1 = Math.min(zt + P.ledge, 61), e2 = Math.min(zt + P.ledge + 0.5, 61.4); // block: ledge, then raised panel up to the shoulder edge
      pt.push([zt, Math.min(land(zt), slotR), land(zt)], L(e1), L(e2, panel), L(62.6, panel), L(64.3, panel), L(65.6, panel * 0.5), L(67.2), L(69), L(71), L(73), L(75.5), ...SW.map(p => L(p)));
      profiles.push(pt);
    }
    // tread pattern wanders around the carcass (degrees), fading out at the shoulder
    profiles.forEach((pr, j) => pr.forEach(q => { const f = side * harm(RO.patternRoll, th[j]) * (1 - smooth((q[0] - 40) / 22)); const l = land(Math.abs(q[0] + f)); q[1] += l - q[2]; q[2] = l; q[0] += f; }));
    const n = profiles[0].length, rows = [], col = [];
    for (let i = 0; i < n; i++) rows.push(profiles.map((pr, j) => { const [phi, R, ld] = pr[i]; col.push(...colour(Math.max(0, ld - R), phi)); return point(phi, R, th[j]); }));
    parts.push(grid(rows, { closeJ: true, flip: side < 0, colors: col }));
  }
  return merge(parts);
}

// ---------- assembly ----------
export function buildWheel(P = PARAMS) {
  const M = materials(), root = new THREE.Group(); root.name = 'motorcycle_rear_wheel';
  const pose = ({ axis, origin }, name) => { const a = V(...axis).normalize(), x = V(1, 0, 0).addScaledVector(a, -a.x).normalize(), g = new THREE.Group(); g.name = name; const m = new THREE.Matrix4().makeBasis(x, a.clone().cross(x), a).setPosition(...origin); m.decompose(g.position, g.quaternion, g.scale); g.updateMatrix(); root.add(g); return g; };
  const hub = pose(P.hubPose, 'hub_group'), rim = pose(P.rimPose, 'rim_group');
  const add = (grp, name, geo, mat, opt) => { const m = new THREE.Mesh(finish(geo, opt), mat); m.name = name; grp.add(m); return m; };
  const H = P.hub, S = P.sprocket, N = H.segments;

  // tyre + rim
  add(rim, 'tyre', buildTyre(P.tyre), M.rubber, { crease: 28, tile: 90, section: { r: P.tyre.crownR, z: P.tyre.midZ, dir: 1, size: 50 } });
  const hs = P.rim.half, sec = [...hs.map(([r, y, f]) => [r, P.rim.midZ + y, f]), ...hs.slice(0, -1).reverse().map(([r, y, f]) => [r, P.rim.midZ - y, f])]; sec[hs.length - 1][2] = 7;
  add(rim, 'rim', lathe(fillet(sec, false, 6), P.rim.segments), M.chrome, { crease: 60, tile: 150, section: { r: 250, z: P.rim.midZ, dir: -1, size: 40 } });

  // spokes, nipples and pressed rim seats
  const K = P.spokes, toRim = rim.matrix.clone().invert().multiply(hub.matrix), toHub = toRim.clone().invert();
  const seats = [], nips = [], heads = [], boss = P.rim.boss;
  K.sets.forEach((s, si) => {
    const tubes = [];
    for (let i = 0; i < K.perSet; i++) {
      const o = 360 / K.perSet * i, a = pol(K.hubR, s.hubAng + o, s.hubZ), b = pol(K.rimR, s.hubAng + s.sweep + o, s.rimZ).multiplyScalar(0.001).applyMatrix4(toHub).multiplyScalar(1000), d = b.clone().sub(a).normalize();
      const atR = R => { const q = d.x * d.x + d.y * d.y, w = a.x * d.x + a.y * d.y, c = a.x * a.x + a.y * a.y - R * R; return a.clone().addScaledVector(d, (-w + Math.sqrt(Math.max(0, w * w - q * c))) / q); };
      const hole = pol(H.holes.radius, s.hole + o, 0), up = V(hole.x, hole.y, s.startZ), st = a.clone().addScaledVector(d, K.elbow - 4), bend = V(hole.x, hole.y, s.hubZ).lerp(a.clone().addScaledVector(d, -4), 0.35), pts = [up];
      for (let k = 0; k <= 7; k++) { const t = k / 7, q0 = up.clone().lerp(bend, 0.45); pts.push(q0.multiplyScalar((1 - t) ** 2).addScaledVector(bend, 2 * t * (1 - t)).addScaledVector(st, t * t)); }
      pts.push(atR(155), atR(K.nipple.from + 3));
      const ns = 10, rings = pts.map((p, k) => { const t = (pts[k + 1] ?? p).clone().sub(pts[k - 1] ?? p).normalize(), e1 = V(0, 0, 1).cross(d).normalize().addScaledVector(t, 0); e1.addScaledVector(t, -e1.dot(t)).normalize(); const e2 = t.clone().cross(e1); return Array.from({ length: ns }, (_, j) => p.clone().addScaledVector(e1, K.radius * Math.cos(TAU * j / ns)).addScaledVector(e2, K.radius * Math.sin(TAU * j / ns))); });
      tubes.push(grid(rings, { closeJ: true }));
      const q = K.nipple, n0 = atR(q.from), len = atR(q.to).distanceTo(n0);
      nips.push(place(lathe([[K.radius - 0.3, 0], [q.neck, 0.1], [q.radius - 0.5, q.taper * 0.75], [q.radius, q.taper], [q.radius, len]], 14), along(n0, d)));
      const e = atR(boss.baseR).multiplyScalar(0.001).applyMatrix4(toRim).multiplyScalar(1000), dr = d.clone().negate().transformDirection(toRim).lerp(V(-e.x, -e.y, 0).normalize(), 0.5).normalize(), h = boss.height, w = boss.radius;
      seats.push(place(lathe([[w * 1.12, -1.2], [w * 0.98, 0.3], [w * 0.82, h * 0.5], [w * 0.66, h * 0.83], [w * 0.52, h], [w * 0.4, h * 0.97]], 20), along(e, dr)));
      if (P.weight.set === si && P.weight.index === i) { const g = P.weight, w0 = atR(g.from), l = atR(g.to).distanceTo(w0), r = g.radius;
        add(hub, 'balance_weight', place(lathe(fillet([[0, 0, 0], [r * 0.55, 0, 2], [r * 0.8, l * 0.25, 6], [r, l * 0.55, 6], [r * 0.92, l, 1.5], [K.radius, l, 0]]), 28), along(w0, d)), M.lead, { crease: 40 }); }
    }
    add(hub, 'spokes_' + s.name, merge(tubes), M.spoke, { crease: 60, tile: 40 });
  });
  add(hub, 'spoke_nipples', merge(nips), M.nipple, { tile: 40 }); add(rim, 'rim_nipple_seats', merge(seats), M.chrome, { crease: 60, tile: 150 });

  // valve
  { const v = P.valve, dir = pol(1, v.angle, 0).negate(), p = R => pol(R, v.angle, v.z), stem = lathe(fillet([[v.stemR, v.nutFrom - v.nutTo - 4], [v.stemR, v.nutTo - v.tipR, 0.8], [1.4, v.nutTo - v.tipR, 0], [1.2, v.nutTo - v.tipR - 1.5, 0], [0, v.nutTo - v.tipR - 1.5, 0]]), 20);
    const hexo = circle(v.nutAF / 2 / Math.cos(30 * D), 6), nut = shift(plate(hexo, v.nutTo - v.baseR, v.nutTo - v.nutFrom, 0.8), 0, 0);
    add(rim, 'valve_stem', merge([place(stem, along(p(v.nutTo), dir)), place(nut, along(p(v.nutTo), dir))]), M.brass, { tile: 30 }); }

  // ----- hub body -----
  const F = H.flangeFace, hl = H.holes, R = H.flangeR, br = H.barrelRidges;
  const ridge = br.z.slice().reverse().flatMap((z, i, l) => [[br.valleyR + 0.3, z - 3, 1.2], [br.peakR, z, 1.1], [br.valleyR + 0.3, z + 3, 1.2]].map(p => (i === l.length - 1 && p[1] > z ? [87, z + 2.3, 1.5] : p)));
  add(hub, 'hub_shell', merge([
    lathe(fillet([[F.outer, F.drumZ[1], 0], [105.5, -58.7, 3], [R, -57.1, 2.5], [R, -53, 2.5], [104.5, -52.2, 2], [91, -51.9, 3], [br.valleyR, -49.5, 2.5], ...ridge, [84.6, -16.5, 3], [84.6, -11.5, 3], [88, -9.4, 3], [104.5, -9, 2], [R, -8, 2.5], [R, -4.2, 2.5], [105.3, -2.8, 3], [F.outer, F.topZ[1], 0]], false, 15), N),
    lathe(fillet([[F.inner, F.topZ[0], 0], [84, 1.8, 6], [79.5, 2.6, 6], [74.5, 5.6, 9], [70.8, 11.5, 9], [H.crownR + 0.2, 20, 12], [H.crownR - 0.4, H.crownZ - 0.1, 3.4], [42, H.crownZ + 0.1, 0]], false, 12), N),
  ]), M.aluminium, { crease: 40 });
  // drilled flange faces with counterbored spoke holes
  const drilled = (z, phase, up) => { const zf = (x, y) => mix(z[0], z[1], (Math.hypot(x, y) - F.inner) / (F.outer - F.inner)), hs = [], g = [];
    for (let i = 0; i < hl.count; i++) { const a = phase + 360 / hl.count * i, c = pol(hl.radius, a, 0), l = circle(hl.dia / 2, 20, c.x, c.y), l1 = circle(hl.dia / 2 + 0.35, 20, c.x, c.y), s = up ? 1 : -1, bot = zf(c.x, c.y) - s * hl.depth; hs.push(l1);
      g.push(wall([[l, bot], [l, (x, y) => zf(x, y) - s * 0.35], [l1, zf]], up)); 
      heads.push(shift(lathe(fillet([[hl.dia / 2, 0, 0], [2.2, 0.55, 2], [0, 0.6, 0]]), 20), c.x, c.y)); const hg = heads[heads.length - 1]; if (!up) place(hg, new THREE.Matrix4().makeRotationX(Math.PI).setPosition(0, 2 * c.y, 0)); shift(hg, 0, 0, bot); }
    g.push(face(circle(F.outer, N), [circle(F.inner, N).reverse(), ...hs.map(h => h.reverse())], zf, up)); return merge(g); };
  const conical = (mesh, z, s) => { const k = (z[1] - z[0]) / (F.outer - F.inner), p = mesh.geometry.attributes.position, n = mesh.geometry.attributes.normal, v = V(); // exact cone normals on the large face
    for (let i = 0; i < p.count; i++) if (n.getZ(i) * s > 0.93) { const r = Math.hypot(p.getX(i), p.getY(i)); v.set(-k * p.getX(i) / r * s, -k * p.getY(i) / r * s, s).normalize(); n.setXYZ(i, v.x, v.y, v.z); } };
  conical(add(hub, 'flange_face_sprocket_side', drilled(F.topZ, hl.topPhase, true), M.aluminium, { crease: 20 }), F.topZ, 1);
  conical(add(hub, 'flange_face_drum_side', drilled(F.drumZ, hl.drumPhase, false), M.aluminium, { crease: 20 }), F.drumZ, -1);
  add(hub, 'spoke_heads', merge(heads), M.brownSteel, { tile: 30 });
  // axial strengthening ribs on the barrel
  { const A = H.axialRibs, w = A.width / 2; add(hub, 'barrel_ribs', merge(A.angles.map(a => { const g = grid([-52.3, -9.1].map(z => [[82, w + 0.8], [A.radius - 1.2, w], [A.radius, w - 1], [A.radius, -w + 1], [A.radius - 1.2, -w], [82, -w - 0.8]].reverse().map(([x, y]) => V(x, y, z)))); return place(g, new THREE.Matrix4().makeRotationZ(a * D)); })), M.aluminium); }
  // brake drum: bore, stepped lip
  add(hub, 'brake_drum', lathe(fillet([[H.floor.outer, H.floor.z, 0], [68.2, 10.2, 1], [70, 6.2, 4], [73, 2.3, 8], [76.5, -0.7, 3], [78, -9, 3], [78.8, -26, 0.5], [H.drumR, -27.2, 0.8], [H.drumR, -62.3, 0], [83.2, -62.3, 1], [84, -66.9, 0.5], [85.6, -67.2, 0.8], [85.6, -70.6, 0.6], [84.7, -72, 0.4], [84.7, -73.1, 0.5], [87.8, -73.1, 1.2], [88.7, -63, 1.6], [F.inner, F.drumZ[0], 0]], false, 15), N), M.drum, { crease: 35 });
  // drum floor with four pockets and bolt recesses
  { const Q = H.pocket, fl = H.floor, holes = [], g = [], walls = [], mid = H.boltAngle + 45, dense = l => { const o = []; l.forEach((p, i) => { const q = l[(i + 1) % l.length], k = Math.max(1, Math.round(Math.hypot(q[0] - p[0], q[1] - p[1]) / 2.5)); for (let j = 0; j < k; j++) o.push([mix(p[0], q[0], j / k), mix(p[1], q[1], j / k)]); }); return o; };
    for (let q = 0; q < 4; q++) {
      const c = mid + 90 * q, hp = Q.half, arc = (r, a0, a1) => Array.from({ length: 9 }, (_, i) => [r, mix(a0, a1, (i + 1) / 10), 0]);
      const cr = [0, 4.5, 4.5, 3, 3.5, 4.5, 4.5, 0], one = hp.map((p, i) => [p[0], p[1], cr[i]]), half = [...arc(one[0][0], 0, one[1][1]), ...one.slice(1, 7), ...arc(one[6][0], one[6][1], 0)];
      const pts = [[one[0][0], 0, 0], ...half, [one[7][0], 0, 0], ...half.slice().reverse().map(([r, a, f]) => [r, -a, f])].map(([r, a, f]) => { const v = pol(r, c + a, 0); return [v.x, v.y, f]; });
      let out = dense(fillet(pts, true, 20)); if (area(out) < 0) out.reverse(); holes.push(out);
      const rings = Q.steps.map(([d, z]) => [inset(out, d), z]); g.push(wall(rings, true)); g.push(face(rings[rings.length - 1][0], [], Q.depthZ, false));
      const W = H.pocketWall, sct = [[-3.6, 39], [-2.4, 37.6], [-1.8, 31], [-1.2, 28.2], [0, 27.2], [1.2, 28.2], [1.8, 31], [2.4, 37.6], [3.6, 39]], n = 14;
      walls.push(grid(sct.map(([dr, z]) => Array.from({ length: n + 1 }, (_, i) => { const a = mix(-W.half, W.half, i / n), dz = mix(W.midZ, W.endZ, (a / W.half) ** 2) - 27.2; return pol(W.radius + dr, c + a, z < 37 ? z + dz : z); }))));
      const bc = pol(H.boltCircle, H.boltAngle + 90 * q, 0), rec = circle(11.4, 32, bc.x, bc.y); holes.push(rec);
      const cup = lathe([[0, 11.4], [7.2, 11.4], [7.6, 13.2], [9.6, 13.3], [10.6, 11.6], [11.4, 10]], 32); walls.push(shift(cup, bc.x, bc.y));
      // blade rib across the bolt
      const B = H.ribs; const fl_ = r => 1 + 0.9 * smooth((37 - r) / 6) + 1.6 * smooth((r - 74) / 5); const base = r => table([[67, fl.z + 4], [68, 11.5], [70, 7.5], [73, 3.5], [76.5, 0.5], [78, -7], [78.8, -24], [80.4, -26]], r); walls.push(place(grid(B.top.map(([r, z]) => [[-B.halfBase, base(r)], [-B.halfTop - 0.25, Math.min(z + 4, fl.z, base(r))], [-B.halfTop, Math.min(z + 1.4, base(r))], [-B.halfTop * 0.6, z + 0.25], [0, z], [B.halfTop * 0.6, z + 0.25], [B.halfTop, Math.min(z + 1.4, base(r))], [B.halfTop + 0.25, Math.min(z + 4, fl.z, base(r))], [B.halfBase, base(r)]].map(([y, zz]) => V(r, y * fl_(r), zz)))), new THREE.Matrix4().makeRotationZ((H.boltAngle + 90 * q + 0.1) * D)));
    }
    g.push(face(circle(fl.outer, N), [circle(fl.inner, N).reverse(), ...holes.map(h => h.slice().reverse())], fl.z, false));
    add(hub, 'drum_floor', merge([...g, ...walls]), M.drum, { crease: 34 });
    // central bearing boss
    const b = H.boss, s = b.noseZ; add(hub, 'bearing_boss', lathe([[b.noseR - 0.9, s], [b.noseR, s + 0.9], [b.noseR, b.z0 - 4], [b.noseR + 0.6, b.z0 - 2.2], [b.r0, b.z0], [b.r1, b.z1], [b.r1, 39]], 96), M.drum, { crease: 40 });
    add(hub, 'bearing_housing_ring', lathe([[23.2, s + 0.5], [23.6, s + 0.05], [b.noseR - 0.9, s]], 96), M.race);
    add(hub, 'bearing_seal', lathe([[23.2, s + 0.5], [21.5, s + 0.25], [19.5, s + 0.35], [19, s + 0.75], [17.4, s + 0.75], [16.8, s + 0.25], [13, s + 0.15], [12.5, s + 0.6], [11.2, s + 0.6]].reverse(), 96), M.seal, { crease: 50 });
    add(hub, 'axle_sleeve', lathe([[11.2, s + 0.6], [11, s], [9.2, s], [H.bore, s + 0.8], [H.bore, P.carrier.spacer.top - 0.8]].reverse(), 48), M.fastener);
  }

  // ----- sprocket -----
  { const bolts = [0, 1, 2, 3].map(i => H.boltAngle + 90 * i), h = S.holes, hc = bolts.flatMap(b => [b - h.offset, b + h.offset]).map(a => pol(h.circle, a, 0)), ch = 0.5, n = 40, seg = S.teeth * 6;
    const hole = (c, r) => circle(r, n, c.x, c.y), g = [
      face(circle(S.ringR, seg, 0, 0, S.phase), [circle(S.inner, 72).reverse(), ...hc.map(c => hole(c, h.radius + ch).reverse())], S.topZ),
      face(circle(S.ringR, seg, 0, 0, S.phase), [circle(S.inner, 72).reverse(), ...hc.map(c => hole(c, h.radius + 1.2).reverse())], S.botZ, false),
      ...bolts.map(a => { const c = pol(H.boltCircle, a, 0); return shift(lathe([[S.padR, S.seatZ - 0.2], [S.padR, S.botZ + 0.1]], 32), c.x, c.y); })];
    hc.forEach(c => g.push(wall([[hole(c, h.radius + 1.2), S.botZ], [hole(c, h.radius), S.botZ + 1.4], [hole(c, h.radius), S.topZ - ch], [hole(c, h.radius + ch), S.topZ]], true)));
    add(hub, 'sprocket_plate', merge(g), M.sprocket);
    // tooth ring: one radial section per angular station, ending at the tooth outline
    const cols = [], tb = S.tooth, st = [...tb.map(t => t[0]).slice(1, -1).reverse().map(a => -a), ...tb.map(t => t[0])], pitch = 360 / S.teeth, fr = [0, 0.3, 0.6, 0.85, 1];
    for (let k = 0; k < S.teeth; k++) for (const u of st) { const e = table(tb, Math.abs(u)), a = S.phase + k * pitch + u, r = f => mix(S.ringR, e, f); cols.push([...fr.map(f => pol(r(f), a, table(S.chamferTop, r(f)))), ...fr.slice().reverse().map(f => pol(r(f), a, table(S.chamferBot, r(f))))]); }
    const rws = cols[0].map((_, i) => cols.map(c => c[i])), nf = fr.length;
    add(hub, 'sprocket_tooth_faces', merge([grid(rws.slice(0, nf), { closeJ: true, flip: true }), grid(rws.slice(nf), { closeJ: true, flip: true })]), M.sprocket, { crease: 38 });
    add(hub, 'sprocket_tooth_flanks', grid(rws.slice(nf - 1, nf + 1), { closeJ: true, flip: true }), M.teeth, { crease: 38 });
    // nuts, studs, bent locking tabs, lock plates
    const nt = S.nut, z = S.topZ, ng = [], pg = [], Rn = nt.acrossFlats / 2 / Math.cos(30 * D);
    bolts.forEach((a, i) => { const c = pol(H.boltCircle, a, 0), hx = circle(Rn, 6, 0, 0, nt.phases[i]);
      // hexagon with 30 degree corner chamfer: chamfer cone limits the height at each radius
      const dn = 36, ring = Array.from({ length: dn }, (_, k) => { const t = 360 * k / dn + nt.phases[i], rel = ((t - nt.phases[i]) % 60) - 30; return [nt.acrossFlats / 2 / Math.cos(rel * D), t]; }), top = z + nt.height, rf = nt.acrossFlats / 2 - 0.3, xy = (r, t) => { const v = pol(r, t, 0); return V(v.x, v.y, 0); };
      const row = (f, zz) => ring.map(([r, t]) => { const v = xy(f(r), t); v.z = zz(r); return v; });
      ng.push(shift(grid([row(r => r, () => z), row(r => r, r => top - (r - rf) * 0.55), row(() => rf, () => top), row(() => nt.studR + 0.2, () => top)], { closeJ: true }), c.x, c.y));
      ng.push(shift(lathe(fillet([[nt.studR, top - 0.5, 0], [nt.studR, nt.studZ, 0.9], [0, nt.studZ, 0]]), 24), c.x, c.y));
      const tab = fillet([[8.8, -4.1, 0.3], [10.4, -4.1, 0.6], [10.4, 4.1, 0.6], [8.8, 4.1, 0.3]], true); pg.push(shift(place(plate(tab, z, z + 4.8, 0.5), new THREE.Matrix4().makeRotationZ(nt.tabs[i] * D)), c.x, c.y)); pg.push(shift(plate(circle(11, 32), z, z + S.lockPlate.thickness, 0.25), c.x, c.y)); });
    S.lockPlate.spans.forEach(([a, b]) => pg.push(plate(sector(S.lockPlate.inner, S.lockPlate.outer, a, b), z, z + S.lockPlate.thickness, 0.3, true)));
    add(hub, 'sprocket_nuts', merge(ng), M.fastener, { tile: 30 }); add(hub, 'lock_plates', merge(pg), M.sprocket);
  }
  // ----- carrier, circlip, spacer -----
  { const c = P.carrier, k = c.circlip; add(hub, 'carrier_step', merge([lathe(c.step, 96), lathe([[42, 42.7], [42, 56]].reverse(), 96)]), M.greasy);
    add(hub, 'bearing_retainer', lathe(fillet(c.retainer, false, 20), 96), M.greasy, { crease: 40 });
    const [g0, g1] = k.gap, end = g0 + 360, o = []; for (let a = g1; a <= end + 1e-6; a += (end - g1) / 90) { const lug = a < g1 + k.lug || a > end - k.lug * 0.75; o.push([lug ? k.lugOuter : k.outer, a]); }
    const out = [...o, ...o.slice().reverse().map(([, a]) => [k.inner, a])].map(([r, a]) => { const v = pol(r, a, 0); return [v.x, v.y]; });
    add(hub, 'circlip', plate(out, k.z0, k.z1, 0.3), M.greasy, { crease: 30 });
    const s = c.spacer; add(hub, 'axle_spacer', lathe(fillet([[s.radius + 0.5, 62.8, 0], [s.radius, 63.8, 0], [s.radius, s.top, 0.7], [H.bore + 0.8, s.top, 0], [H.bore, s.top - 0.8, 0]]), 64), M.greasy);
  }
  root.updateMatrixWorld(true); return root;
}
