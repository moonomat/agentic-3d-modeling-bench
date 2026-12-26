// Small modelling kit on top of three.js (all inputs in cm).
import * as THREE from 'three';
import { mergeGeometries, mergeVertices, toCreasedNormals } from 'three/addons/utils/BufferGeometryUtils.js';
export const V = (x, y, z) => new THREE.Vector3(x, y, z);
export const lerp = (a, b, t) => a + (b - a) * t;
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };

// ---- interpolation of tables of numbers (centripetal Catmull-Rom by chord length)
export function spline(rows, keyDims) {
  const n = rows.length, k = [0];
  for (let i = 1; i < n; i++) {
    let d = 0; for (const j of keyDims) d += (rows[i][j] - rows[i - 1][j]) ** 2;
    k.push(k[i - 1] + Math.max(1e-3, Math.pow(d, 0.25)));
  }
  const L = k[n - 1];
  const f = (t) => {
    const x = clamp(t) * L; let i = 0; while (i < n - 2 && k[i + 1] < x) i++;
    const h = k[i + 1] - k[i], u = (x - k[i]) / h, out = [];
    for (let j = 0; j < rows[0].length; j++) {
      const p0 = rows[i][j], p1 = rows[i + 1][j];
      const m = (a) => a <= 0 ? (rows[1][j] - rows[0][j]) / (k[1] - k[0]) : a >= n - 1 ? (rows[n - 1][j] - rows[n - 2][j]) / (k[n - 1] - k[n - 2]) :
        (((rows[a][j] - rows[a - 1][j]) / (k[a] - k[a - 1])) * (k[a + 1] - k[a]) + ((rows[a + 1][j] - rows[a][j]) / (k[a + 1] - k[a])) * (k[a] - k[a - 1])) / (k[a + 1] - k[a - 1]);
      const u2 = u * u, u3 = u2 * u;
      out.push((2 * u3 - 3 * u2 + 1) * p0 + (u3 - 2 * u2 + u) * h * m(i) + (-2 * u3 + 3 * u2) * p1 + (u3 - u2) * h * m(i + 1));
    }
    return out;
  };
  f.keys = k.map((x) => x / L);
  return f;
}
export const range = (n) => Array.from({ length: n + 1 }, (_, i) => i / n);
export const cosRange = (n, p = 1) => range(n).map((t) => lerp(t, 0.5 - 0.5 * Math.cos(Math.PI * t), p));

// ---- parametric grid surface. fn(u,v)->Vector3, us/vs parameter lists. UV in cm.
export function grid(fn, us, vs, { closeU = false, flip = false } = {}) {
  const nu = us.length, nv = vs.length, pos = [], uv = [], idx = [], g = [];
  for (const v of vs) g.push(us.map((u) => fn(u, v)));
  // arc-length UVs, measured along the middle row / column
  const mr = g[nv >> 1], mc = nu >> 1, su = [0], sv = [0];
  let best = mr; let bl = 0; for (const r of g) { let l = 0; for (let i = 1; i < nu; i++) l += r[i].distanceTo(r[i - 1]); if (l > bl) { bl = l; best = r; } }
  for (let i = 1; i < nu; i++) su.push(su[i - 1] + best[i].distanceTo(best[i - 1]));
  for (let j = 1; j < nv; j++) sv.push(sv[j - 1] + g[j][mc].distanceTo(g[j - 1][mc]));
  for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const p = g[j][i]; pos.push(p.x, p.y, p.z); uv.push(su[i], sv[j]); }
  for (let j = 0; j < nv - 1; j++) for (let i = 0; i < nu - 1; i++) {
    const a = j * nu + i, b = a + 1, c = a + nu, d = c + 1;
    const tri = (p, q, r) => { if (g[(p / nu) | 0][p % nu].distanceToSquared(g[(q / nu) | 0][q % nu]) < 1e-10 || g[(q / nu) | 0][q % nu].distanceToSquared(g[(r / nu) | 0][r % nu]) < 1e-10 || g[(p / nu) | 0][p % nu].distanceToSquared(g[(r / nu) | 0][r % nu]) < 1e-10) return; flip ? idx.push(p, r, q) : idx.push(p, q, r); };
    tri(a, b, d); tri(a, d, c);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setIndex(idx); weldNormals(geo);
  return geo;
}
// vertex normals averaged by position, so uv seams and closed loops stay smooth
export function weldNormals(geo) {
  geo.computeVertexNormals();
  const p = geo.attributes.position, idx = geo.index, m = new Map(), key = (i) => `${Math.round(p.getX(i) * 2e4)},${Math.round(p.getY(i) * 2e4)},${Math.round(p.getZ(i) * 2e4)}`;
  const A = V(), B = V(), C = V(), keys = []; for (let i = 0; i < p.count; i++) keys.push(key(i));
  for (let t = 0; t < idx.count; t += 3) {
    const [a, b, c] = [idx.getX(t), idx.getX(t + 1), idx.getX(t + 2)];
    A.fromBufferAttribute(p, a); B.fromBufferAttribute(p, b); C.fromBufferAttribute(p, c);
    const n = B.clone().sub(A).cross(C.clone().sub(A));
    for (const i of [a, b, c]) { const k = keys[i]; if (!m.has(k)) m.set(k, V(0, 0, 0)); m.get(k).add(n); }
  }
  const nn = geo.attributes.normal; for (let i = 0; i < p.count; i++) { const n = m.get(keys[i]); if (n && n.lengthSq() > 0) { const q = n.clone().normalize(); nn.setXYZ(i, q.x, q.y, q.z); } else nn.setXYZ(i, 0, 1, 0); }
}
// mechanical parts: crease normals + box-projected UVs in cm
export function solid(geo, crease = 32) {
  let g = geo.index ? geo.toNonIndexed() : geo; g = toCreasedNormals(g, THREE.MathUtils.degToRad(crease));
  const p = g.attributes.position, uv = new Float32Array(p.count * 2), A = V(), B = V(), C = V();
  for (let i = 0; i < p.count; i += 3) {
    A.fromBufferAttribute(p, i); B.fromBufferAttribute(p, i + 1); C.fromBufferAttribute(p, i + 2);
    const n = B.clone().sub(A).cross(C.clone().sub(A)), ax = Math.abs(n.x), ay = Math.abs(n.y), az = Math.abs(n.z);
    [A, B, C].forEach((q, k) => { const [s, t] = ax >= ay && ax >= az ? [q.z, q.y] : ay >= az ? [q.x, q.z] : [q.x, q.y]; uv[(i + k) * 2] = s; uv[(i + k) * 2 + 1] = t; });
  }
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'uv'].includes(k)) g.deleteAttribute(k);
  g.clearGroups(); return mergeVertices(g, 1e-5);
}
export const merge = (list) => { const g = mergeGeometries(list.map((x) => x.index ? x : mergeVertices(x)), false); return g; };
export function mirrorX(geo) {
  const g = geo.clone(), p = g.attributes.position, n = g.attributes.normal, ix = g.index;
  for (let i = 0; i < p.count; i++) { p.setX(i, -p.getX(i)); n.setX(i, -n.getX(i)); }
  for (let i = 0; i < ix.count; i += 3) { const a = ix.getX(i); ix.setX(i, ix.getX(i + 1)); ix.setX(i + 1, a); }
  return g;
}
// surface of revolution about Y; profile [[r,y],...]
export function lathe(profile, seg = 48, crease = 32) {
  const g = new THREE.LatheGeometry(profile.map(([r, y]) => new THREE.Vector2(Math.max(r, 0), y)), seg);
  const area = profile.reduce((s, [r, y], i) => { const [r2, y2] = profile[(i + 1) % profile.length]; return s + r * y2 - r2 * y; }, 0);
  const n = g.index; if (area < 0) for (let i = 0; i < n.count; i += 3) { const a = n.getX(i); n.setX(i, n.getX(i + 1)); n.setX(i + 1, a); }
  // drop degenerate pole triangles
  const p = g.attributes.position, keep = [], A = V(), B = V(), C = V();
  for (let i = 0; i < n.count; i += 3) { const t = [n.getX(i), n.getX(i + 1), n.getX(i + 2)]; A.fromBufferAttribute(p, t[0]); B.fromBufferAttribute(p, t[1]); C.fromBufferAttribute(p, t[2]); if (B.clone().sub(A).cross(C.clone().sub(A)).length() > 1e-7) keep.push(...t); }
  g.setIndex(keep); return solid(g, crease);
}
// tube with rounded ends along a list of points
export function tube(pts, r, sides = 10, { closed = false, cap = true } = {}) {
  const c = new THREE.CatmullRomCurve3(pts, closed, 'centripetal'), n = pts.length - 1;
  const seg = Math.max(2, n), fr = [];
  const T = pts.map((p, i) => pts[Math.min(i + 1, n)].clone().sub(pts[Math.max(i - 1, 0)]).normalize());
  let N = Math.abs(T[0].y) < 0.9 ? V(0, 1, 0) : V(1, 0, 0); N.sub(T[0].clone().multiplyScalar(N.dot(T[0]))).normalize();
  for (let i = 0; i <= n; i++) { N = N.clone().sub(T[i].clone().multiplyScalar(N.dot(T[i]))).normalize(); fr.push([pts[i], N, T[i].clone().cross(N), r]); }
  const rings = [];
  if (cap) for (const a of [0, 0.5, 0.85]) rings.push([pts[0].clone().addScaledVector(T[0], -r * 0.6 * Math.cos(a * Math.PI / 2)), fr[0][1], fr[0][2], r * Math.max(1e-4, Math.sin(a * Math.PI / 2))]);
  rings.push(...fr);
  if (cap) for (const a of [0.85, 0.5, 0]) rings.push([pts[n].clone().addScaledVector(T[n], r * 0.6 * Math.cos(a * Math.PI / 2)), fr[n][1], fr[n][2], r * Math.max(1e-4, Math.sin(a * Math.PI / 2))]);
  return grid((u, v) => { const [p, a, b, q] = rings[Math.round(v)]; const t = u * Math.PI * 2; return p.clone().addScaledVector(a, Math.cos(t) * q).addScaledVector(b, Math.sin(t) * q); }, range(sides), rings.map((_, i) => i), { flip: false });
}
// extrude a [z,y] outline along X
export function extrudeX(outline, x0, x1, bevel = 0.1, crease = 30, holes = []) {
  const s = new THREE.Shape(outline.map(([z, y]) => new THREE.Vector2(z, y)));
  const g = new THREE.ExtrudeGeometry(s, { depth: x1 - x0 - 2 * bevel, bevelEnabled: bevel > 0, bevelThickness: bevel, bevelSize: bevel, bevelOffset: -bevel, bevelSegments: 3, steps: 1 });
  // shape x->Z, y->Y, extrusion z->X (det = -1, so swap winding)
  const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const a = p.getX(i), b = p.getY(i), c = p.getZ(i); p.setXYZ(i, x0 + bevel + c, b, a); }
  for (let i = 0; i < p.count; i += 3) { const t = [p.getX(i), p.getY(i), p.getZ(i)]; p.setXYZ(i, p.getX(i + 1), p.getY(i + 1), p.getZ(i + 1)); p.setXYZ(i + 1, ...t); }
  return solid(g, crease);
}
export function smoothClosed(pts, n) { const c = new THREE.CatmullRomCurve3(pts.map(([a, b]) => V(a, b, 0)), true, 'centripetal'); return c.getPoints(n).slice(0, -1).map((p) => [p.x, p.y]); }
export function smoothOpen(pts, n) { const c = new THREE.CatmullRomCurve3(pts.map((p) => V(...p)), false, 'centripetal'); return c.getSpacedPoints(n); }
export function roundBox(w, h, d, r, seg = 4) { // centred
  const s = new THREE.Shape(), a = w / 2 - r, b = h / 2 - r; s.absarc(a, b, r, 0, Math.PI / 2); s.absarc(-a, b, r, Math.PI / 2, Math.PI); s.absarc(-a, -b, r, Math.PI, 1.5 * Math.PI); s.absarc(a, -b, r, 1.5 * Math.PI, 2 * Math.PI);
  const e = Math.min(r * 0.6, d * 0.3), g = new THREE.ExtrudeGeometry(s, { depth: d - 2 * e, bevelEnabled: true, bevelThickness: e, bevelSize: e, bevelOffset: -e, bevelSegments: seg, curveSegments: 6 }); g.translate(0, 0, -d / 2 + e); return g;
}
export function place(geo, origin, X, Y, Z) { const g = geo.clone(); g.applyMatrix4(new THREE.Matrix4().makeBasis(X, Y, Z).setPosition(origin)); return g; }
// resample a dense polyline at fixed pitch -> [{p,t}]
export function resample(pts, pitch) {
  const L = [0]; for (let i = 1; i < pts.length; i++) L.push(L[i - 1] + pts[i].p.distanceTo(pts[i - 1].p));
  const T = L[L.length - 1], n = Math.max(1, Math.round(T / pitch)), out = []; let j = 0;
  for (let k = 0; k < n; k++) { const s = (k + 0.5) * T / n; while (L[j + 1] < s) j++; const f = (s - L[j]) / (L[j + 1] - L[j] || 1); out.push({ p: pts[j].p.clone().lerp(pts[j + 1].p, f), n: pts[j].n.clone().lerp(pts[j + 1].n, f).normalize(), t: pts[j + 1].p.clone().sub(pts[j].p).normalize() }); }
  return out;
}
// value noise, deterministic
const h3 = (x, y, z) => { let n = Math.imul(x, 374761393) ^ Math.imul(y, 668265263) ^ Math.imul(z, 2147483647 - 1234567); n = Math.imul(n ^ (n >>> 13), 1274126177); return ((n ^ (n >>> 16)) >>> 0) / 4294967295; };
export function noise(x, y, z) {
  const i = Math.floor(x), j = Math.floor(y), k = Math.floor(z), s = (t) => t * t * (3 - 2 * t), a = s(x - i), b = s(y - j), c = s(z - k);
  const l = (p, q, t) => p + (q - p) * t, f = (dj, dk) => l(h3(i, j + dj, k + dk), h3(i + 1, j + dj, k + dk), a);
  return l(l(f(0, 0), f(1, 0), b), l(f(0, 1), f(1, 1), b), c) * 2 - 1;
}
