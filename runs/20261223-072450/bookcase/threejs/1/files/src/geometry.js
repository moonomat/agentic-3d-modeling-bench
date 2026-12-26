import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z);

class Soup {
  constructor() { this.p = []; this.n = []; }
  tri(a, b, c, na, nb, nc) {
    const g = b.clone().sub(a).cross(c.clone().sub(a));
    if (g.lengthSq() < 1e-14) return;
    this.p.push(...a, ...b, ...c); this.n.push(...na, ...nb, ...nc);
  }
  quad(a, b, c, d, na, nb, nc, nd) { this.tri(a, b, c, na, nb, nc); this.tri(a, c, d, na, nc, nd); }
  build() {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3));
    return g;
  }
}

/** Box given by min/max corners, with eased edges. */
export function box(x0, x1, y0, y1, z0, z1, r, seg = 2) {
  const g = new RoundedBoxGeometry(x1 - x0, y1 - y0, z1 - z0, seg, r);
  g.translate((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2);
  g.clearGroups(); g.deleteAttribute('uv');
  return g;
}

/** Straight prism over a simple CCW polygon [[u,v]..], w from w0 to w1, eased edges on both faces.
 *  U,V,W: right-handed basis. */
export function prism(poly, w0, w1, r, U, Vv, W, seg = 2) {
  const s = new Soup(), n = poly.length;
  const en = poly.map((p, i) => { const q = poly[(i + 1) % n]; const l = Math.hypot(q[0] - p[0], q[1] - p[1]);
    return [(q[1] - p[1]) / l, -(q[0] - p[0]) / l]; });
  const inset = d => poly.map((p, i) => { const a = en[(i + n - 1) % n], b = en[i];
    const k = d / (1 + a[0] * b[0] + a[1] * b[1]); return [p[0] - (a[0] + b[0]) * k, p[1] - (a[1] + b[1]) * k]; });
  const at = (p, w) => V(0, 0, 0).addScaledVector(U, p[0]).addScaledVector(Vv, p[1]).addScaledVector(W, w);
  const rings = [];
  for (let i = 0; i <= seg; i++) { const t = i / seg * Math.PI / 2;
    rings.push({ poly: inset(r * (1 - Math.sin(t))), w: w0 + r * (1 - Math.cos(t)), s: Math.sin(t), c: -Math.cos(t) }); }
  for (let i = seg; i >= 0; i--) { const t = i / seg * Math.PI / 2;
    rings.push({ poly: inset(r * (1 - Math.sin(t))), w: w1 - r * (1 - Math.cos(t)), s: Math.sin(t), c: Math.cos(t) }); }
  const nrm = (e, R) => V(0, 0, 0).addScaledVector(U, e[0] * R.s).addScaledVector(Vv, e[1] * R.s).addScaledVector(W, R.c);
  for (let k = 0; k + 1 < rings.length; k++) { const A = rings[k], B = rings[k + 1];
    for (let i = 0; i < n; i++) { const j = (i + 1) % n, na = nrm(en[i], A), nb = nrm(en[i], B);
      s.quad(at(A.poly[i], A.w), at(A.poly[j], A.w), at(B.poly[j], B.w), at(B.poly[i], B.w), na, na, nb, nb); } }
  const c2 = rings[0].poly.map(p => new THREE.Vector2(...p));
  const nW = W.clone(), nm = W.clone().negate();
  for (const [a, b, c] of THREE.ShapeUtils.triangulateShape(c2, [])) {
    const q = c2.map(p => [p.x, p.y]);
    s.tri(at(q[a], w1), at(q[b], w1), at(q[c], w1), nW, nW, nW);
    s.tri(at(q[a], w0), at(q[c], w0), at(q[b], w0), nm, nm, nm);
  }
  return s.build();
}

/** Closed outline from corner points (counter-clockwise seen from above, x right / z towards viewer),
 *  each [x, z, radius]. Returns [{x,z,nx,nz}] segments with exact flat-face normals. */
export function outline(corners, seg = 3) {
  const n = corners.length, pts = [];
  for (let i = 0; i < n; i++) {
    const p = corners[(i + n - 1) % n], c = corners[i], q = corners[(i + 1) % n], r = c[2] || 0;
    const d1 = norm(c[0] - p[0], c[1] - p[1]), d2 = norm(q[0] - c[0], q[1] - c[1]);
    const n1 = [-d1[1], d1[0]], n2 = [-d2[1], d2[0]];
    if (!r) { pts.push([c[0], c[1], ...n1], [c[0], c[1], ...n2]); continue; }
    const ox = c[0] - (n1[0] + n2[0]) * r, oz = c[1] - (n1[1] + n2[1]) * r;   // right-angle corners
    for (let k = 0; k <= seg; k++) { const t = k / seg * Math.PI / 2, a = Math.cos(t), b = Math.sin(t);
      const nx = n1[0] * a + n2[0] * b, nz = n1[1] * a + n2[1] * b;
      pts.push([ox + nx * r, oz + nz * r, nx, nz]); }
  }
  return pts;
}
const norm = (x, y) => { const l = Math.hypot(x, y); return [x / l, y / l]; };

/** Loft through horizontal outlines, levels = [{y, pts}] from top to bottom. */
export function loft(levels, { capTop = true, capBottom = true, smooth = 0.9 } = {}) {
  const s = new Soup(), m = levels[0].pts.length, L = levels.length;
  const fn = [];           // normal per interval and point
  for (let k = 0; k + 1 < L; k++) fn.push(levels[k].pts.map((a, i) => { const b = levels[k + 1].pts[i];
    const dy = levels[k].y - levels[k + 1].y, out = (b[0] - a[0]) * a[2] + (b[1] - a[1]) * a[3];
    return V(a[2] * dy, out, a[3] * dy).normalize(); }));
  const vn = (k, i, o) => { const a = fn[k][i], b = fn[o]?.[i];
    return b && a.dot(b) > smooth ? a.clone().add(b).normalize() : a; };
  const at = (k, i) => V(levels[k].pts[i][0], levels[k].y, levels[k].pts[i][1]);
  for (let k = 0; k + 1 < L; k++) for (let i = 0; i < m; i++) { const j = (i + 1) % m;
    s.quad(at(k + 1, i), at(k + 1, j), at(k, j), at(k, i), vn(k, i, k + 1), vn(k, j, k + 1), vn(k, j, k - 1), vn(k, i, k - 1)); }
  const cap = (k, up) => { const c = levels[k].pts.map(p => new THREE.Vector2(p[0], -p[1])), N = V(0, up ? 1 : -1, 0);
    const idx = c.map((_, i) => i).filter(i => c[i].distanceTo(c[(i + 1) % m]) > 1e-6);
    for (const t of THREE.ShapeUtils.triangulateShape(idx.map(i => c[i]), [])) {
      let [a, b, d] = t.map(i => idx[i]);
      const area = (c[b].x - c[a].x) * (c[d].y - c[a].y) - (c[b].y - c[a].y) * (c[d].x - c[a].x);
      if ((area > 0) !== up) [b, d] = [d, b];
      s.tri(at(k, a), at(k, b), at(k, d), N, N, N); } };
  if (capTop) cap(0, true);
  if (capBottom) cap(L - 1, false);
  return s.build();
}

/** Planar wood mapping: texture u follows the grain vector, one tile = size[0] x size[1] cm.
 *  `size[0]` along the grain. Edge glaze goes to vertex colours. */
export function woodMap(g, grain, offset, size, glaze = 1) {
  const p = g.attributes.position, n = g.attributes.normal, uv = new Float32Array(p.count * 2), col = new Float32Array(p.count * 3);
  const G = grain.clone().normalize();
  const A = Math.abs(G.x) > 0.9 ? V(0, 1, 0) : V(1, 0, 0), B = G.clone().cross(A);
  const a = V(), b = V(), c = V(), f = V();
  for (let i = 0; i < p.count; i += 3) {
    a.fromBufferAttribute(p, i); b.fromBufferAttribute(p, i + 1); c.fromBufferAttribute(p, i + 2);
    f.copy(b).sub(a).cross(V().copy(c).sub(a));
    const fg = Math.abs(f.dot(G)), fa = Math.abs(f.dot(A)), fb = Math.abs(f.dot(B));
    for (let k = 0; k < 3; k++) { const q = [a, b, c][k]; let u, v;
      if (fg > fa && fg > fb) { u = q.dot(A) * 0.15; v = q.dot(B) + 7; }  // end grain
      else if (fa >= fb) { u = q.dot(G); v = q.dot(B); }
      else { u = q.dot(G) + 31; v = q.dot(A) + 13; }
      uv[(i + k) * 2] = (u + offset[0]) / size[0]; uv[(i + k) * 2 + 1] = (v + offset[1]) / size[1];
      const N = f.set(n.getX(i + k), n.getY(i + k), n.getZ(i + k));
      const mx = Math.max(Math.abs(N.dot(G)), Math.abs(N.dot(A)), Math.abs(N.dot(B)));
      const e = Math.min(1, Math.max(0, (1 - mx) / 0.2)), t = 1 + (glaze - 1) * e;
      col[(i + k) * 3] = col[(i + k) * 3 + 1] = col[(i + k) * 3 + 2] = t;
    }
  }
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  if (glaze !== 1) g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  return g;
}

/** Splits a triangle soup into [horizontal faces, remaining faces]. */
export function splitHorizontal(g) {
  const n = g.attributes.normal, P = [[], []], N = [[], []];
  for (let i = 0; i < n.count; i += 3) {
    const flat = [0, 1, 2].every(k => Math.abs(n.getY(i + k)) > 0.99) ? 0 : 1;
    for (let k = i * 3; k < i * 3 + 9; k++) { P[flat].push(g.attributes.position.array[k]); N[flat].push(n.array[k]); }
  }
  return [0, 1].map(k => { const o = new THREE.BufferGeometry();
    o.setAttribute('position', new THREE.Float32BufferAttribute(P[k], 3));
    o.setAttribute('normal', new THREE.Float32BufferAttribute(N[k], 3)); return o; });
}
