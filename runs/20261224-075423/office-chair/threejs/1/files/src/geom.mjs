// Geometry helpers: curves, lofts, draped sheets, stitches. Units: metres.
import * as THREE from 'three';
import { mergeVertices, mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
export { mergeGeometries };
export const V = (x, y, z) => new THREE.Vector3(x, y, z);
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, t) => a + (b - a) * t;
export const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };

/** Smooth y(x) through a table [[x,y],...] (Catmull/Hermite, monotone-limited). */
export function table(pts) {
  const p = [...pts].sort((a, b) => a[0] - b[0]), n = p.length;
  const d = [], m = [];
  for (let i = 0; i < n - 1; i++) d.push((p[i + 1][1] - p[i][1]) / (p[i + 1][0] - p[i][0]));
  for (let i = 0; i < n; i++) {
    if (i === 0) m.push(d[0]); else if (i === n - 1) m.push(d[n - 2]);
    else m.push(d[i - 1] * d[i] <= 0 ? 0 : 2 * d[i - 1] * d[i] / (d[i - 1] + d[i]));
  }
  return x => {
    if (x <= p[0][0]) return p[0][1]; if (x >= p[n - 1][0]) return p[n - 1][1];
    let i = 0; while (x > p[i + 1][0]) i++;
    const h = p[i + 1][0] - p[i][0], t = (x - p[i][0]) / h, t2 = t * t, t3 = t2 * t;
    return (2 * t3 - 3 * t2 + 1) * p[i][1] + (t3 - 2 * t2 + t) * h * m[i] + (-2 * t3 + 3 * t2) * p[i + 1][1] + (t3 - t2) * h * m[i + 1];
  };
}
/** Smooth 2D path through points; returns n+1 arc-length-spaced [a,b] points. */
export function path2(pts, n, closed = false) {
  const c = new THREE.CatmullRomCurve3(pts.map(p => V(p[0], p[1], p[2] ?? 0)), closed, 'centripetal');
  c.arcLengthDivisions = 600;
  return c.getSpacedPoints(n).map(p => [p.x, p.y, p.z]);
}
/** Rounded polygon outline. pts: [a,b,radius?]. */
export function roundPoly(pts, defR = 0, seg = 6) {
  const out = [], n = pts.length;
  for (let i = 0; i < n; i++) {
    const P = pts[i], A = pts[(i + n - 1) % n], B = pts[(i + 1) % n], r0 = P[2] ?? defR;
    const a = new THREE.Vector2(A[0] - P[0], A[1] - P[1]), b = new THREE.Vector2(B[0] - P[0], B[1] - P[1]);
    const la = a.length(), lb = b.length(); a.normalize(); b.normalize();
    const ang = Math.acos(clamp(a.dot(b), -1, 1));
    if (r0 <= 0 || ang > 3.1) { out.push([P[0], P[1]]); continue; }
    const t = Math.min(r0 / Math.tan(ang / 2), la * .49, lb * .49);
    const s = [P[0] + a.x * t, P[1] + a.y * t], e = [P[0] + b.x * t, P[1] + b.y * t];
    for (let k = 0; k <= seg; k++) { // rational quadratic = true arc
      const u = k / seg, w = Math.sin(ang / 2), q = (1 - u) ** 2 + 2 * u * (1 - u) * w + u * u;
      out.push([0, 1].map(j => ((1 - u) ** 2 * s[j] + 2 * u * (1 - u) * w * P[j] + u * u * e[j]) / q));
    }
  }
  return out;
}

/** Recompute normals: faces sharing a position are smoothed if within crease angle. */
export function finish(geo, crease = 40) {
  const g = geo.index ? geo.toNonIndexed() : geo;
  const pos = g.attributes.position, n = pos.count, fn = [], cosc = Math.cos(crease * Math.PI / 180);
  const a = V(), b = V(), c = V(); const keep = [];
  for (let i = 0; i < n; i += 3) {
    a.fromBufferAttribute(pos, i); b.fromBufferAttribute(pos, i + 1); c.fromBufferAttribute(pos, i + 2);
    const N = b.clone().sub(a).cross(c.clone().sub(a)); if (N.length() > 1e-13) keep.push(i); fn[i / 3] = N;
  }
  const map = new Map(), key = i => `${Math.round(pos.getX(i) * 2e5)},${Math.round(pos.getY(i) * 2e5)},${Math.round(pos.getZ(i) * 2e5)}`;
  for (const i of keep) for (let k = 0; k < 3; k++) { const q = key(i + k); let l = map.get(q); if (!l) map.set(q, l = []); l.push(i / 3); }
  const P = [], N = [], U = [], uv = g.attributes.uv, unit = fn.map(f => f.clone().normalize());
  for (const i of keep) for (let k = 0; k < 3; k++) {
    const s = V(); for (const f of map.get(key(i + k))) if (unit[f].dot(unit[i / 3]) >= cosc) s.add(fn[f]);
    s.normalize(); P.push(pos.getX(i + k), pos.getY(i + k), pos.getZ(i + k)); N.push(s.x, s.y, s.z);
    U.push(uv ? uv.getX(i + k) : 0, uv ? uv.getY(i + k) : 0);
  }
  const o = new THREE.BufferGeometry();
  o.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
  o.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3));
  o.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2));
  return mergeVertices(o, 1e-6);
}
/** Loft closed rings (arrays of Vector3 of equal length). UV = arc length in metres. */
export function loft(rings, { cap0 = true, cap1 = true, crease = 40, flip = false, closed = false } = {}) {
  const R = closed ? [...rings, rings[0]] : rings, m = R[0].length, P = [], U = [], I = [];
  const mid = R[R.length >> 1]; const au = [0]; for (let j = 1; j <= m; j++) au.push(au[j - 1] + mid[j % m].distanceTo(mid[j - 1]));
  let v = 0;
  R.forEach((r, i) => {
    if (i) { let s = 0; for (let j = 0; j < m; j += 4) s = Math.max(s, r[j].distanceTo(R[i - 1][j])); v += s; }
    for (let j = 0; j <= m; j++) { const p = r[j % m]; P.push(p.x, p.y, p.z); U.push(au[j], v); }
  });
  const w = m + 1;
  for (let i = 0; i < R.length - 1; i++) for (let j = 0; j < m; j++) {
    const a = i * w + j, b = a + 1, c = a + w, d = c + 1; I.push(a, b, d, a, d, c);
  }
  const cap = (r, rev) => {
    const o = P.length / 3, c = r.reduce((s, p) => s.add(p), V()).multiplyScalar(1 / m); P.push(c.x, c.y, c.z); U.push(0, 0);
    const e1 = r[0].clone().sub(c).normalize(), e2 = V(), nn = V(); for (let j = 0; j < m; j++) nn.add(r[j].clone().sub(c).cross(r[(j + 1) % m].clone().sub(c))); e2.crossVectors(nn.normalize(), e1);
    for (const p of r) { P.push(p.x, p.y, p.z); const d = p.clone().sub(c); U.push(d.dot(e1), d.dot(e2)); }
    for (let j = 0; j < m; j++) { const a = o + 1 + j, b = o + 1 + (j + 1) % m; rev ? I.push(o, b, a) : I.push(o, a, b); }
  };
  if (!closed) { if (cap0) cap(R[0], true); if (cap1) cap(R[R.length - 1], false); }
  if (flip) for (let i = 0; i < I.length; i += 3) [I[i], I[i + 1]] = [I[i + 1], I[i]];
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I);
  return finish(orient(g), crease);
}
/** Make sure a closed mesh is wound outwards (positive signed volume). */
export function orient(g) {
  const p = g.attributes.position, I = g.index.array; let vol = 0; const a = V(), b = V(), c = V();
  for (let i = 0; i < I.length; i += 3) { a.fromBufferAttribute(p, I[i]); b.fromBufferAttribute(p, I[i + 1]); c.fromBufferAttribute(p, I[i + 2]); vol += a.dot(b.cross(c)); }
  if (!Number.isFinite(vol)) throw new Error('non-finite geometry');
  if (vol < 0) { const J = Array.from(I); for (let i = 0; i < J.length; i += 3) [J[i], J[i + 1]] = [J[i + 1], J[i]]; g.setIndex(J); }
  return g;
}
/** Lathe around +Y from [r,y] profile points (sharp corners kept by crease angle). */
export function lathe(prof, seg = 48, crease = 35) {
  return finish(orient(new THREE.LatheGeometry(prof.map(p => new THREE.Vector2(Math.max(p[0], 0), p[1])), seg)), crease);
}
/** Extrude a [z,y] outline along X from x0 to x1 with a rounded edge (bevel). holes optional. */
export function extrudeX(outline, x0, x1, bevel = .002, seg = 3, holes = [], crease = 40) {
  const S = new THREE.Shape(outline.map(p => new THREE.Vector2(p[0], p[1])));
  for (const h of holes) S.holes.push(new THREE.Path(h.map(p => new THREE.Vector2(p[0], p[1]))));
  const g = new THREE.ExtrudeGeometry(S, { depth: x1 - x0 - 2 * bevel, bevelEnabled: bevel > 0, bevelThickness: bevel, bevelSize: bevel, bevelOffset: -bevel, bevelSegments: seg, curveSegments: 12 });
  // shape (z,y,depth) -> world (x=depth, y, z) : proper rotation needs a mirror, so rewind
  const p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setXYZ(i, p.getZ(i) + x0 + bevel, p.getY(i), p.getX(i));
  g.setIndex([...Array(p.count).keys()]); return finish(orient(g), crease);
}
export function mirrorX(g) {
  const o = g.clone().scale(-1, 1, 1), I = o.index.array; for (let i = 0; i < I.length; i += 3) { const t = I[i]; I[i] = I[i + 1]; I[i + 1] = t; }
  return o; // BufferGeometry.scale already transforms the normals with the inverse-transpose
}
export function warp(g, fn, crease = 40) {
  const p = g.attributes.position, v = V(); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); fn(v); p.setXYZ(i, v.x, v.y, v.z); }
  return finish(g, crease);
}
export function tube(pts, r, seg = 8, closed = false, n = 0) {
  const c = new THREE.CatmullRomCurve3(pts, closed, 'centripetal'); n = n || pts.length * 2;
  const F = c.computeFrenetFrames(n, closed), rings = [];
  for (let i = 0; i <= (closed ? n - 1 : n); i++) { const o = c.getPointAt(i / n); rings.push([...Array(seg).keys()].map(j => { const a = j / seg * 2 * Math.PI; return o.clone().addScaledVector(F.normals[i], Math.cos(a) * r).addScaledVector(F.binormals[i], Math.sin(a) * r); })); }
  return loft(rings, { closed, crease: 80 });
}
/** Resample a polyline of {p,n} at a constant pitch. */
export function walk(line, pitch) {
  const out = []; let need = pitch / 2;
  for (let i = 1; i < line.length; i++) {
    const a = line[i - 1], b = line[i], L = a.p.distanceTo(b.p); let s = need;
    while (s <= L) { const t = s / L; out.push({ p: a.p.clone().lerp(b.p, t), n: a.n.clone().lerp(b.n, t).normalize(), t: b.p.clone().sub(a.p).normalize() }); s += pitch; }
    need = s - L;
  }
  return out;
}
/** Small elongated prisms laid along a line on a surface: thread stitches or zip teeth. */
export function beads(line, { pitch = .0042, len = .003, wid = .0007, hgt = .0004, lift = 0, tilt = 0, side = 0 } = {}) {
  const P = [], I = [], U = [];
  walk(line, pitch).forEach((q, k) => {
    const s = q.n.clone().cross(q.t).normalize(), t = q.t.clone().addScaledVector(s, tilt).normalize(), w = q.n.clone().cross(t).normalize();
    const c = q.p.clone().addScaledVector(q.n, lift).addScaledVector(s, side * (k % 2 ? 1 : -1)), o = P.length / 3;
    const add = (a, b, h) => { const v = c.clone().addScaledVector(t, a).addScaledVector(w, b).addScaledVector(q.n, h); P.push(v.x, v.y, v.z); U.push(0, 0); };
    const L = len / 2, W = wid / 2;
    add(-L, 0, -hgt); add(-L * .55, W, 0); add(-L * .55, 0, hgt); add(-L * .55, -W, 0); add(L * .55, W, 0); add(L * .55, 0, hgt); add(L * .55, -W, 0); add(L, 0, -hgt);
    for (const f of [[0, 2, 1], [0, 3, 2], [1, 2, 5], [1, 5, 4], [2, 3, 6], [2, 6, 5], [7, 4, 5], [7, 5, 6]]) I.push(...f.map(i => i + o));
  });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I);
  g.computeVertexNormals();
  // orientation: compare first triangle normal to the line normal
  return g;
}
/** Smooth deterministic noise (sum of sines) for leather creases. */
export const wob = (a, b, s = 0) => Math.sin(a * 1.0 + 1.7 * Math.sin(b * .7 + s) + s * 2.1) * .6 + Math.sin(a * 2.3 - b * 1.1 + s * 5.3) * .4;

/** n+1 x-positions across [-hi,hi] whose columns follow the seam lines at +-sx (crisp grooves). */
export function seamColumns(sx, hi, nC = 44, nW = 26) {
  const off = [0, .0011, .0022, .0036, .0055], w = hi - sx, half = [];
  for (let i = 0; i < nC / 2; i++) half.push((sx - .0075) * (i / (nC / 2 - 1)));
  for (const o of [...off].reverse()) half.push(sx - o);
  for (const o of off.slice(1)) half.push(sx + o);
  for (let i = 0; i < nW; i++) half.push(sx + .0075 + (w - .0075) * (i / (nW - 1)));
  return [...half.slice(1).reverse().map(x => -x), ...half];
}

/**
 * Upholstered sheet draped over a profile (headrest, waterfall front).
 *  center/edge : [z,y] profiles at x=0 and at the side edge
 *  hw(s)       : half width;  seam(s): x of the panel seam;  k(u): centre->edge blend
 *  thickC/E    : thickness at centre / side edge
 * Returns { geo, at(s, x) -> {p,n} } so trims can be laid on the surface.
 */
export function drape({ center, edge, hw, seam, k, thickC, thickE, puffC, puffW, groove, nS = 80, ends = .012, wrinkle = 0, dips = () => 0 }) {
  const C = path2(center, nS), E = path2(edge, nS);
  const N = arr => arr.map((_, i) => { const a = arr[Math.max(0, i - 1)], b = arr[Math.min(nS, i + 1)]; const dz = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dz, dy) || 1; return [-dy / l, dz / l]; });
  // orientation of the normal: must point outwards (away from profile centroid)
  const cz = (C[0][0] + C[nS][0]) / 2, cy = (C[0][1] + C[nS][1]) / 2, NC = N(C), NE = N(E), m = nS >> 1;
  const sg = NC[m][0] * (C[m][0] - cz) + NC[m][1] * (C[m][1] - cy) < 0 ? -1 : 1;
  const len = C.reduce((s, p, i) => i ? s + Math.hypot(p[0] - C[i - 1][0], p[1] - C[i - 1][1]) : 0, 0);
  const base = (i, x, off) => {
    const s = i / nS, h = hw(s), u = clamp(Math.abs(x) / h), q = k(u);
    const n0 = lerp(NC[i][0], NE[i][0], q) * sg, n1 = lerp(NC[i][1], NE[i][1], q) * sg, l = Math.hypot(n0, n1);
    return V(x, lerp(C[i][1], E[i][1], q) + n1 / l * off, lerp(C[i][0], E[i][0], q) + n0 / l * off);
  };
  const disp = (i, x) => {
    const s = i / nS, h = hw(s), sx = seam(s), a = Math.abs(x), end = Math.min(smooth(0, ends / len, s), smooth(0, ends / len, 1 - s));
    let d = a < sx ? puffC * (1 - Math.pow(a / sx, 6)) : puffW * Math.pow(Math.max(0, Math.sin(Math.PI * clamp((a - sx) / (h - sx), 0, 1))), .6);
    d -= groove * Math.exp(-(((a - sx) / .0024) ** 2));
    const near = Math.exp(-Math.abs(a - sx) / .025) + .7 * Math.exp(-(h - a) / .02);
    d += wrinkle * near * wob(s * len / .008, x / .03, x > 0 ? 1 : 4) + dips(s, x);
    return d * end - (1 - end) * .004;
  };
  const thick = (i, x) => { const s = i / nS, end = Math.min(smooth(0, ends / len, s), smooth(0, ends / len, 1 - s)); return lerp(thickC, thickE, k(clamp(Math.abs(x) / hw(s)))) * lerp(.35, 1, end); };
  const rings = [];
  for (let i = 0; i <= nS; i++) {
    const s = i / nS, h = hw(s), te = thick(i, h), r = [], hi = h - te * .5;
    for (const x of seamColumns(seam(s), hi)) r.push(base(i, x, disp(i, x)));
    for (let a = 1; a < 8; a++) { const t = a / 8 * Math.PI; r.push(base(i, hi + Math.sin(t) * te * .5, 0).add(base(i, hi, disp(i, hi) - te * .5 * (1 - Math.cos(t))).sub(base(i, hi, 0)))); }
    for (let j = 0; j <= 20; j++) { const x = lerp(hi, -hi, j / 20); r.push(base(i, x, -thick(i, x) + (Math.abs(j - 10) === 10 ? disp(i, x) : 0))); }
    for (let a = 7; a > 0; a--) { const t = a / 8 * Math.PI; r.push(base(i, -hi - Math.sin(t) * te * .5, 0).add(base(i, -hi, disp(i, -hi) - te * .5 * (1 - Math.cos(t))).sub(base(i, -hi, 0)))); }
    rings.push(r);
  }
  const at = (s, x, off = 0) => { const i = clamp(Math.round(s * nS), 0, nS), a = base(i, x, disp(i, x) + off), b = base(i, x, disp(i, x) + off + .001); return { p: a, n: b.sub(a).normalize() }; };
  return { geo: loft(rings, { crease: 65 }), at, nS };
}
