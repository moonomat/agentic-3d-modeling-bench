import * as THREE from 'three';
export const D2R = Math.PI / 180;
export const lerp = (a, b, t) => a + (b - a) * t;
export function table(tab, x, k = 1) { // piecewise linear lookup
  if (x <= tab[0][0]) return tab[0][k];
  for (let i = 1; i < tab.length; i++) if (x <= tab[i][0]) return lerp(tab[i - 1][k], tab[i][k], (x - tab[i - 1][0]) / (tab[i][0] - tab[i - 1][0]));
  return tab[tab.length - 1][k];
}
export function spline(pts, n) { // Catmull-Rom through 2D points
  const c = new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(p[0], p[1], 0)), false, 'centripetal'); const out = [];
  for (let i = 0; i < pts.length - 1; i++) for (let k = 0; k < n; k++) { const v = c.getPoint((i + k / n) / (pts.length - 1)); out.push([v.x, v.y]); }
  out.push(pts[pts.length - 1].slice(0, 2)); return out;
}
// Polyline with optional corner radius as third component -> arcs
export function fillet(pts, closed = false, step = 18) {
  const out = [], n = pts.length;
  for (let i = 0; i < n; i++) {
    const p = pts[i], R = p[2] || 0;
    if (!R || (!closed && (i === 0 || i === n - 1))) { out.push([p[0], p[1]]); continue; }
    const a = pts[(i + n - 1) % n], b = pts[(i + 1) % n];
    let ux = a[0] - p[0], uy = a[1] - p[1], vx = b[0] - p[0], vy = b[1] - p[1];
    const lu = Math.hypot(ux, uy), lv = Math.hypot(vx, vy); ux /= lu; uy /= lu; vx /= lv; vy /= lv;
    const ang = Math.acos(THREE.MathUtils.clamp(ux * vx + uy * vy, -1, 1)); if (ang > 3.1) { out.push([p[0], p[1]]); continue; }
    let d = R / Math.tan(ang / 2); const dm = Math.min(d, lu * .48, lv * .48), r = R * dm / d; d = dm;
    const bx = ux + vx, by = uy + vy, bl = Math.hypot(bx, by), h = r / Math.sin(ang / 2), cx = p[0] + bx / bl * h, cy = p[1] + by / bl * h;
    const a0 = Math.atan2(p[1] + uy * d - cy, p[0] + ux * d - cx); let a1 = Math.atan2(p[1] + vy * d - cy, p[0] + vx * d - cx) - a0;
    while (a1 > Math.PI) a1 -= 2 * Math.PI; while (a1 < -Math.PI) a1 += 2 * Math.PI;
    const m = Math.max(2, Math.ceil(Math.abs(a1) / D2R / step));
    for (let k = 0; k <= m; k++) out.push([cx + r * Math.cos(a0 + a1 * k / m), cy + r * Math.sin(a0 + a1 * k / m)]);
  }
  return out;
}
export const polar = (r, a, z) => [r * Math.cos(a), r * Math.sin(a), z];

// Triangle collector: millimetres in, metres out; crease-aware smooth normals; indexed output.
export class Soup {
  constructor() { this.p = []; this.uv = []; this.c = []; }
  tri(a, b, c, ua = [0, 0], ub = [0, 0], uc = [0, 0], ca, cb, cc) {
    const x1 = b[0] - a[0], y1 = b[1] - a[1], z1 = b[2] - a[2], x2 = c[0] - a[0], y2 = c[1] - a[1], z2 = c[2] - a[2];
    if (Math.hypot(y1 * z2 - z1 * y2, z1 * x2 - x1 * z2, x1 * y2 - y1 * x2) < 1e-7) return;
    this.p.push(...a, ...b, ...c); this.uv.push(...ua, ...ub, ...uc); if (ca) this.c.push(...ca, ...cb, ...cc);
  }
  quad(a, b, c, d, ua, ub, uc, ud, ca, cb, cc, cd) { // split along the shorter diagonal
    const l = (p, q) => (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 + (p[2] - q[2]) ** 2;
    if (l(a, c) <= l(b, d)) { this.tri(a, b, c, ua, ub, uc, ca, cb, cc); this.tri(a, c, d, ua, uc, ud, ca, cc, cd); }
    else { this.tri(a, b, d, ua, ub, ud, ca, cb, cd); this.tri(b, c, d, ub, uc, ud, cb, cc, cd); }
  }
  // rows[i][j] points; optional uv(i,j), col(i,j)
  grid(rows, { uv = () => [0, 0], col = null, flip = false } = {}) {
    for (let i = 0; i < rows.length - 1; i++) for (let j = 0; j < rows[i].length - 1; j++) {
      let q = [[i, j], [i, j + 1], [i + 1, j + 1], [i + 1, j]]; if (flip) q = [q[0], q[3], q[2], q[1]];
      const P = q.map(([a, b]) => rows[a][b]), U = q.map(([a, b]) => uv(a, b)), C = col ? q.map(([a, b]) => col(a, b)) : [];
      this.quad(...P, ...U, ...C);
    }
    return this;
  }
  // profile [[z,r,fillet]...]: increasing z = outward-facing surface
  revolve(profile, { segs = 96, a0 = 0, a1 = 360, tile = 60, step = 18, caps = false } = {}) {
    const pr = fillet(profile, false, step), full = Math.abs(a1 - a0) >= 360, rmax = Math.max(...pr.map(p => p[1]));
    const nU = full ? Math.max(1, Math.round(2 * Math.PI * rmax / tile)) : 2 * Math.PI * rmax * (a1 - a0) / 360 / tile;
    let s = 0; const S = pr.map((p, i) => i ? s += Math.hypot(p[0] - pr[i - 1][0], p[1] - pr[i - 1][1]) : 0);
    const rows = pr.map(p => Array.from({ length: segs + 1 }, (_, j) => polar(p[1], lerp(a0, a1, (full ? j % segs : j) / segs) * D2R, p[0])));
    this.grid(rows, { uv: (i, j) => [j / segs * nU, S[i] / tile] });
    if (caps) for (const [j, f] of [[0, 1], [segs, 0]]) { const c = [0, 1, 2].map(k => rows.reduce((t, r) => t + r[j][k], 0) / rows.length); for (let i = 0; i < rows.length; i++) { const a = rows[i][j], b = rows[(i + 1) % rows.length][j]; f ? this.tri(c, a, b) : this.tri(c, b, a); } }
    return this;
  }
  // tube of varying radius along points
  sweep(path, radii, sides = 12, tile = 30, cap = true, shift = 0) { // shift: texture offset so repeats differ
    const V = path.map(p => new THREE.Vector3(...p)), T = V.map((v, i) => V[Math.min(i + 1, V.length - 1)].clone().sub(V[Math.max(i - 1, 0)]).normalize());
    let n = new THREE.Vector3(Math.abs(T[0].z) < .9 ? 0 : 1, 0, Math.abs(T[0].z) < .9 ? 1 : 0); let s = 0; const S = [];
    const rows = V.map((v, i) => { n = n.clone().addScaledVector(T[i], -n.dot(T[i])).normalize(); const b = T[i].clone().cross(n); if (i) s += v.distanceTo(V[i - 1]); S.push(s);
      return Array.from({ length: sides + 1 }, (_, j) => { const a = (j % sides) / sides * 2 * Math.PI; return v.clone().addScaledVector(n, radii[i] * Math.cos(a)).addScaledVector(b, radii[i] * Math.sin(a)).toArray(); }); });
    this.grid(rows, { uv: (i, j) => [j / sides + shift * 1.7, S[i] / tile + shift] });
    if (cap) { const e = rows.length - 1; for (let j = 0; j < sides; j++) { this.tri(path[0], rows[0][j + 1], rows[0][j]); this.tri(path[e], rows[e][j], rows[e][j + 1]); } }
    return this;
  }
  // three.js geometry (mm), optional matrix
  add(geo, { matrix = null, tile = 60 } = {}) {
    const g = geo.index ? geo.toNonIndexed() : geo.clone(); if (matrix) g.applyMatrix4(matrix); const P = g.attributes.position.array;
    for (let i = 0; i < P.length; i += 9) { const v = [0, 3, 6].map(k => [P[i + k], P[i + k + 1], P[i + k + 2]]);
      const e1 = v[1].map((x, k) => x - v[0][k]), e2 = v[2].map((x, k) => x - v[0][k]), n = [Math.abs(e1[1] * e2[2] - e1[2] * e2[1]), Math.abs(e1[2] * e2[0] - e1[0] * e2[2]), Math.abs(e1[0] * e2[1] - e1[1] * e2[0])];
      const m = n.indexOf(Math.max(...n)), u = v.map(p => (m === 2 ? [p[0], p[1]] : m === 1 ? [p[0], p[2]] : [p[1], p[2]]).map(x => x / tile)); this.tri(...v, ...u); }
    return this;
  }
  build(crease = 35) {
    const n = this.p.length / 9, P = this.p, fn = new Float64Array(n * 3), map = new Map(), cos = Math.cos(crease * D2R), corner = new Array(n * 3);
    const key = i => Math.round(P[i] * 2000) + '_' + Math.round(P[i + 1] * 2000) + '_' + Math.round(P[i + 2] * 2000);
    for (let t = 0; t < n; t++) { const o = t * 9, a = [P[o + 3] - P[o], P[o + 4] - P[o + 1], P[o + 5] - P[o + 2]], b = [P[o + 6] - P[o], P[o + 7] - P[o + 1], P[o + 8] - P[o + 2]];
      fn[t * 3] = a[1] * b[2] - a[2] * b[1]; fn[t * 3 + 1] = a[2] * b[0] - a[0] * b[2]; fn[t * 3 + 2] = a[0] * b[1] - a[1] * b[0];
      for (let k = 0; k < 3; k++) { const q = key(o + k * 3); let id = map.get(q); if (!id) map.set(q, id = []); id.push(t); corner[t * 3 + k] = id; } }
    const len = i => Math.hypot(fn[i * 3], fn[i * 3 + 1], fn[i * 3 + 2]), L = Float64Array.from({ length: n }, (_, i) => len(i));
    const pos = [], nor = [], uv = [], col = [], idx = [], seen = new Map(), hasC = this.c.length > 0;
    for (let t = 0; t < n; t++) for (let k = 0; k < 3; k++) {
      let x = 0, y = 0, z = 0; for (const f of corner[t * 3 + k]) { const d = (fn[f * 3] * fn[t * 3] + fn[f * 3 + 1] * fn[t * 3 + 1] + fn[f * 3 + 2] * fn[t * 3 + 2]) / (L[f] * L[t]); if (d >= cos) { x += fn[f * 3]; y += fn[f * 3 + 1]; z += fn[f * 3 + 2]; } }
      const l = Math.hypot(x, y, z) || 1; x /= l; y /= l; z /= l; const o = t * 9 + k * 3, u = t * 6 + k * 2;
      const q = key(o) + '|' + Math.round(x * 500) + '_' + Math.round(y * 500) + '_' + Math.round(z * 500) + '|' + Math.round(this.uv[u] * 1e4) + '_' + Math.round(this.uv[u + 1] * 1e4);
      let i = seen.get(q); if (i === undefined) { i = pos.length / 3; seen.set(q, i); pos.push(P[o] / 1000, P[o + 1] / 1000, P[o + 2] / 1000); nor.push(x, y, z); uv.push(this.uv[u], this.uv[u + 1]); if (hasC) col.push(this.c[o], this.c[o + 1], this.c[o + 2]); }
      idx.push(i);
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    if (hasC) g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setIndex(idx); return g;
  }
}
