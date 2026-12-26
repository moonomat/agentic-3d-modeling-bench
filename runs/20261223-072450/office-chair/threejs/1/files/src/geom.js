import * as THREE from 'three';
export const V = (x, y, z) => new THREE.Vector3(x, y, z);
export const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
export const smooth = (a, b, v) => { const t = clamp((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };

// monotone cubic through [[x,y],...]
export function table(pts) {
  const p = [...pts].sort((a, b) => a[0] - b[0]), n = p.length;
  const d = [], m = [];
  for (let i = 0; i < n - 1; i++) d.push((p[i + 1][1] - p[i][1]) / (p[i + 1][0] - p[i][0]));
  for (let i = 0; i < n; i++) m.push(i === 0 ? d[0] : i === n - 1 ? d[n - 2] : d[i - 1] * d[i] <= 0 ? 0 : 2 * d[i - 1] * d[i] / (d[i - 1] + d[i]));
  return (x) => {
    if (x <= p[0][0]) return p[0][1]; if (x >= p[n - 1][0]) return p[n - 1][1];
    let i = 0; while (x > p[i + 1][0]) i++;
    const h = p[i + 1][0] - p[i][0], t = (x - p[i][0]) / h, t2 = t * t, t3 = t2 * t;
    return (2 * t3 - 3 * t2 + 1) * p[i][1] + (t3 - 2 * t2 + t) * h * m[i] + (-2 * t3 + 3 * t2) * p[i + 1][1] + (t3 - t2) * h * m[i + 1];
  };
}
// evenly spaced values -> function on 0..1
export const spread = (vals) => table(vals.map((v, i) => [i / (vals.length - 1), v]));
export function curve2(pts, closed = false) {
  const c = new THREE.CatmullRomCurve3(pts.map(([z, y]) => V(0, y, z)), closed, 'centripetal');
  c.arcLengthDivisions = 400; return c;
}

// ---- tileable-free value noise
const hash = (x, y, z) => { let h = Math.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453; return h - Math.floor(h); };
export function noise(x, y = 0, z = 0) {
  const X = Math.floor(x), Y = Math.floor(y), Z = Math.floor(z), f = (t) => t * t * (3 - 2 * t);
  const u = f(x - X), v = f(y - Y), w = f(z - Z), L = (a, b, t) => a + (b - a) * t;
  const h = (i, j, k) => hash(X + i, Y + j, Z + k) * 2 - 1;
  return L(L(L(h(0,0,0), h(1,0,0), u), L(h(0,1,0), h(1,1,0), u), v), L(L(h(0,0,1), h(1,0,1), u), L(h(0,1,1), h(1,1,1), u), v), w);
}

// ---- meshes from point grids; volume sign fixes the winding of closed solids
export function grid(rows, { closeCols = false, closeRows = false, capStart = false, capEnd = false, solid = false, flip = false } = {}) {
  const R = rows.length, C = rows[0].length, pos = [], idx = [];
  for (const r of rows) for (const p of r) pos.push(p.x, p.y, p.z);
  for (let i = 0; i < (closeRows ? R : R - 1); i++) for (let j = 0; j < (closeCols ? C : C - 1); j++) {
    const a = i * C + j, b = i * C + (j + 1) % C, c = ((i + 1) % R) * C + j, d = ((i + 1) % R) * C + (j + 1) % C;
    idx.push(a, b, c, b, d, c);
  }
  const cap = (row, rev) => {
    const ctr = rows[row].reduce((s, p) => s.add(p), V(0, 0, 0)).multiplyScalar(1 / C), k = pos.length / 3; pos.push(ctr.x, ctr.y, ctr.z);
    for (let j = 0; j < C; j++) { const a = row * C + j, b = row * C + (j + 1) % C; rev ? idx.push(k, a, b) : idx.push(k, b, a); }
  };
  if (capStart) cap(0, false); if (capEnd) cap(R - 1, true);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx);
  if (solid ? volume(g) < 0 : flip) flipGeo(g);
  return dropDegenerate(g);
}
function dropDegenerate(g) {
  const p = g.attributes.position, id = g.index.array, out = [], a = V(), b = V(), c = V();
  for (let i = 0; i < id.length; i += 3) {
    a.fromBufferAttribute(p, id[i]); b.fromBufferAttribute(p, id[i + 1]); c.fromBufferAttribute(p, id[i + 2]);
    if (b.sub(a).cross(c.sub(a)).lengthSq() > 1e-14) out.push(id[i], id[i + 1], id[i + 2]);
  }
  g.setIndex(out); g.computeVertexNormals(); return g;
}
export function volume(g) {
  const p = g.attributes.position, id = g.index.array; let v = 0; const a = V(), b = V(), c = V();
  for (let i = 0; i < id.length; i += 3) { a.fromBufferAttribute(p, id[i]); b.fromBufferAttribute(p, id[i + 1]); c.fromBufferAttribute(p, id[i + 2]); v += a.dot(b.cross(c)); }
  return v;
}
function flipGeo(g) { const a = g.index.array; for (let i = 0; i < a.length; i += 3) { const t = a[i]; a[i] = a[i + 1]; a[i + 1] = t; } }

// surface of revolution about Y from [[r,y],...]; small chamfers come from the profile itself
export function lathe(prof, seg = 48, rfn = null) {
  const rows = prof.map(([r, y]) => Array.from({ length: seg }, (_, j) => {
    const a = j / seg * Math.PI * 2, q = rfn ? rfn(r, y, a) : r; return V(q * Math.sin(a), y, q * Math.cos(a));
  }));
  return grid(rows, { closeCols: true, capStart: prof[0][0] > 0, capEnd: prof.at(-1)[0] > 0, solid: true });
}
export const bevelCyl = (r0, r1, y0, y1, b = 0.1, seg = 48) =>
  lathe([[r0 - 2 * b, y0], [r0 - b, y0], [r0 - .3 * b, y0 + .3 * b], [r0, y0 + b], [r0, y0 + 2 * b], [r1, y1 - 2 * b], [r1, y1 - b], [r1 - .3 * b, y1 - .3 * b], [r1 - b, y1], [r1 - 2 * b, y1]], seg);

// rounded rectangle section, CCW, in local (u,v) with half sizes
export function roundRect(hu, hv, r, n = 4, sub = 2) {
  r = Math.min(r, hu * .98, hv * .98); const pts = [];
  [[1, 1, 0], [-1, 1, 90], [-1, -1, 180], [1, -1, 270]].forEach(([su, sv, a0], k, arr) => {
    for (let i = 0; i <= n; i++) { const a = (a0 + 90 * i / n) * Math.PI / 180; pts.push([su * (hu - r) + r * Math.cos(a), sv * (hv - r) + r * Math.sin(a)]); }
    const nx = arr[(k + 1) % 4], a = pts.at(-1), e = (a0 + 90) * Math.PI / 180, b = [nx[0] * (hu - r) + r * Math.cos(e), nx[1] * (hv - r) + r * Math.sin(e)];
    for (let i = 1; i <= sub; i++) { const t = i / (sub + 1); pts.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]); }
  });
  return pts;
}
export function tube(pts, r, seg = 12) {
  const c = new THREE.CatmullRomCurve3(pts, false, 'centripetal'), n = pts.length * 4, f = c.computeFrenetFrames(n, false), rows = [];
  for (let i = 0; i <= n; i++) { const p = c.getPointAt(i / n); rows.push(Array.from({ length: seg }, (_, j) => { const a = j / seg * 2 * Math.PI; return p.clone().addScaledVector(f.normals[i], r * Math.cos(a)).addScaledVector(f.binormals[i], r * Math.sin(a)); })); }
  return grid(rows, { closeCols: true, capStart: true, capEnd: true, solid: true });
}

// Solid from a closed 2-D outline: rings walk over the edge, cap rings shrink to the centre.
// place(a, b, ringIndex, inset) -> Vector3
export function outlineNormals(pts) {
  const n = pts.length; let area = 0;
  for (let i = 0; i < n; i++) { const p = pts[i], q = pts[(i + 1) % n]; area += p[0] * q[1] - q[0] * p[1]; }
  const s = Math.sign(area);
  return pts.map((_, i) => { const p = pts[(i + n - 1) % n], q = pts[(i + 1) % n], dx = q[0] - p[0], dy = q[1] - p[1], l = Math.hypot(dx, dy) || 1; return [s * dy / l, -s * dx / l]; });
}
export function insetOutline(pts, d, nrm = outlineNormals(pts)) { return pts.map((p, i) => [p[0] - nrm[i][0] * d, p[1] - nrm[i][1] * d]); }

// flat extrusion of an outline along X with bevelled edges and triangulated faces
export function plateX(outline, x0, x1, bevel) {
  const nrm = outlineNormals(outline), lay = [[bevel, x0], [bevel * .3, x0 + bevel * .3], [0, x0 + bevel], [0, x1 - bevel], [bevel * .3, x1 - bevel * .3], [bevel, x1]];
  const rows = lay.map(([d, x]) => insetOutline(outline, d, nrm).map(([z, y]) => V(x, y, z)));
  const side = grid(rows, { closeCols: true });
  const tri = THREE.ShapeUtils.triangulateShape(rows[0].map((p) => new THREE.Vector2(p.z, p.y)), []);
  const n = outline.length, id = [...side.index.array], K0 = (lay.length - 1) * n, last = lay.length * n, K = K0;
  // faces get their own vertices so they shade flat against the bevel
  const detach = (g) => { const p = [...g.attributes.position.array], a = g.index.array, nf = tri.length * 6, st = a.length - nf; for (let k = 0; k < n; k++) p.push(p[k * 3], p[k * 3 + 1], p[k * 3 + 2]); for (let k = 0; k < n; k++) p.push(p[(K0 + k) * 3], p[(K0 + k) * 3 + 1], p[(K0 + k) * 3 + 2]); for (let i = st; i < a.length; i++) a[i] = a[i] < n ? last + a[i] : last + n + a[i] - K0; g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.deleteAttribute('normal'); return g; };
  // match face winding to side winding through the volume sign
  const mk = (rev) => { const g = side.clone(), a = id.slice(); for (const [p, q, r] of tri) { rev ? a.push(p, r, q, K + p, K + q, K + r) : a.push(p, q, r, K + p, K + r, K + q); } g.setIndex(a); return g; };
  const consistent = (g) => { const e = new Set(), a = g.index.array; for (let i = 0; i < a.length; i += 3) for (let k = 0; k < 3; k++) { const s = a[i + k] + '_' + a[i + (k + 1) % 3]; if (e.has(s)) return false; e.add(s); } return true; };
  let g = mk(false); if (!consistent(g)) g = mk(true);
  if (volume(g) < 0) flipGeo(g); detach(g); g.computeVertexNormals(); return g;
}

// ---- world-scale box-projected UVs (vertices are split where the projection axis changes)
export function boxUV(g, tile) {
  const P = g.attributes.position, N = g.attributes.normal, id = g.index.array, map = new Map(), pos = [], nor = [], uv = [], out = [];
  const e = V(), a = V(), b = V(), c = V();
  for (let i = 0; i < id.length; i += 3) {
    a.fromBufferAttribute(P, id[i]); b.fromBufferAttribute(P, id[i + 1]); c.fromBufferAttribute(P, id[i + 2]);
    e.copy(b).sub(a).cross(c.clone().sub(a)); const x = Math.abs(e.x), y = Math.abs(e.y), z = Math.abs(e.z), ax = z >= x && z >= y ? 2 : y >= x ? 1 : 0;
    const s = Math.sign(ax === 2 ? e.z : ax === 1 ? e.y : e.x) || 1;
    for (let k = 0; k < 3; k++) {
      const v = id[i + k], key = v * 6 + ax * 2 + (s > 0 ? 1 : 0); let m = map.get(key);
      if (m === undefined) {
        m = pos.length / 3; map.set(key, m); const px = P.getX(v), py = P.getY(v), pz = P.getZ(v);
        pos.push(px, py, pz); nor.push(N.getX(v), N.getY(v), N.getZ(v));
        ax === 2 ? uv.push(s * px / tile, py / tile) : ax === 1 ? uv.push(px / tile, -s * pz / tile) : uv.push(-s * pz / tile, py / tile);
      }
      out.push(m);
    }
  }
  const o = new THREE.BufferGeometry();
  o.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); o.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); o.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); o.setIndex(out);
  return o;
}

// ---- stitches: small bars along a polyline, `up(i)` gives the surface normal
export function stitches(path, ups, { pitch, length, r }) {
  const L = [0]; for (let i = 1; i < path.length; i++) L.push(L[i - 1] + path[i].distanceTo(path[i - 1]));
  const n = Math.floor(L.at(-1) / pitch), pos = [], idx = []; let k = 0;
  const at = (s) => { while (k < path.length - 2 && L[k + 1] < s) k++; const t = clamp((s - L[k]) / (L[k + 1] - L[k] || 1), 0, 1); return [path[k].clone().lerp(path[k + 1], t), ups[k].clone().lerp(ups[k + 1], t).normalize()]; };
  for (let i = 0; i < n; i++) {
    const [p, u] = at(i * pitch + .1), [q] = at(i * pitch + .1 + length), d = q.clone().sub(p); if (d.lengthSq() < 1e-6) continue; d.normalize();
    const w = d.clone().cross(u).normalize(), b = pos.length / 3;
    for (const e of [p, q]) for (const [a, c] of [[-1, -.6], [1, -.6], [.6, .8], [-.6, .8]]) { const v = e.clone().addScaledVector(w, a * r).addScaledVector(u, c * r); pos.push(v.x, v.y, v.z); }
    idx.push(b, b + 4, b + 1, b + 1, b + 4, b + 5, b + 1, b + 5, b + 2, b + 2, b + 5, b + 6, b + 2, b + 6, b + 3, b + 3, b + 6, b + 7, b + 3, b + 7, b, b, b + 7, b + 4, b, b + 1, b + 2, b, b + 2, b + 3, b + 4, b + 6, b + 5, b + 4, b + 7, b + 6);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx);
  if (volume(g) < 0) flipGeo(g); g.computeVertexNormals(); return g;
}
