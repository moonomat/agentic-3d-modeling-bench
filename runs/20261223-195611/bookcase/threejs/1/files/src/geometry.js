// Parametric solids (mm). All return non-indexed BufferGeometry with position + normal.
import * as THREE from 'three';

/** Area-weighted normals, smoothed only across edges flatter than `angle`. Drops degenerate triangles. */
export function finish(positions, angle = 0.7) {
  const tris = [];
  const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3();
  for (let i = 0; i < positions.length; i += 9) {
    a.fromArray(positions, i); b.fromArray(positions, i + 3); c.fromArray(positions, i + 6);
    const n = b.clone().sub(a).cross(c.clone().sub(a));
    const area = n.length();
    if (area < 1e-6) continue;
    tris.push({ v: [a.clone(), b.clone(), c.clone()], n: n.divideScalar(area), area });
  }
  const key = (p) => `${Math.round(p.x * 1e3)},${Math.round(p.y * 1e3)},${Math.round(p.z * 1e3)}`;
  const at = new Map();
  for (const t of tris) for (const p of t.v) { const k = key(p); at.has(k) ? at.get(k).push(t) : at.set(k, [t]); }
  const pos = [], nor = [], cos = Math.cos(angle);
  for (const t of tris) for (const p of t.v) {
    const n = new THREE.Vector3();
    for (const o of at.get(key(p))) if (o.n.dot(t.n) > cos) n.addScaledVector(o.n, o.area);
    n.normalize();
    pos.push(p.x, p.y, p.z); nor.push(n.x, n.y, n.z);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  return g;
}

/**
 * Extrude a polygon between lo and hi along `axis` with rounded edges.
 * Polygon points are [p,q]: axis x -> (z,y), axis y -> (x,z), axis z -> (x,y).
 */
export function prism(poly, axis, lo, hi, edge = 1, holes = []) {
  const shape = new THREE.Shape(poly.map(([p, q]) => new THREE.Vector2(p, q)));
  for (const h of holes) shape.holes.push(new THREE.Path(h.map(([p, q]) => new THREE.Vector2(p, q))));
  const g = new THREE.ExtrudeGeometry(shape, edge > 0
    ? { depth: hi - lo - 2 * edge, bevelEnabled: true, bevelThickness: edge, bevelSize: edge, bevelOffset: -edge, bevelSegments: edge > 1 ? 3 : 1, curveSegments: 1 }
    : { depth: hi - lo, bevelEnabled: false, curveSegments: 1 });
  const src = (g.index ? g.toNonIndexed() : g).getAttribute('position');
  const out = [];
  const z0 = lo + Math.max(edge, 0);
  for (let i = 0; i < src.count; i++) {
    const p = src.getX(i), q = src.getY(i), d = src.getZ(i) + z0;
    if (axis === 'x') out.push(d, q, p); else if (axis === 'y') out.push(p, d, q); else out.push(p, q, d);
  }
  if (axis !== 'z') for (let i = 0; i < out.length; i += 9) // axis swap mirrors: restore winding
    for (let k = 0; k < 3; k++) [out[i + 3 + k], out[i + 6 + k]] = [out[i + 6 + k], out[i + 3 + k]];
  return finish(out);
}

export const rect = (p0, q0, p1, q1) => [[p0, q0], [p1, q0], [p1, q1], [p0, q1]];
export const box = (x0, y0, z0, x1, y1, z1, edge) => {
  // extrude along the longest side so the long edges are rounded evenly
  const d = [x1 - x0, y1 - y0, z1 - z0], m = d.indexOf(Math.max(...d));
  if (m === 0) return prism(rect(z0, y0, z1, y1), 'x', x0, x1, edge);
  if (m === 1) return prism(rect(x0, z0, x1, z1), 'y', y0, y1, edge);
  return prism(rect(x0, y0, x1, y1), 'z', z0, z1, edge);
};

/** Skin equal-length rings of [x,y,z] (counter-clockwise seen from above, rings from bottom to top). */
export function loft(rings, { capBottom = true, capTop = true, angle } = {}) {
  const out = [], tri = (a, b, c) => out.push(...a, ...b, ...c);
  for (let r = 0; r + 1 < rings.length; r++) {
    const A = rings[r], B = rings[r + 1], n = A.length;
    for (let i = 0; i < n; i++) { const j = (i + 1) % n; tri(A[i], A[j], B[j]); tri(A[i], B[j], B[i]); }
  }
  const cap = (ring, up) => {
    const c = ring.map((p) => new THREE.Vector2(p[0], -p[2]));
    for (const [i, j, k] of THREE.ShapeUtils.triangulateShape(c, []))
      up ? tri(ring[i], ring[j], ring[k]) : tri(ring[i], ring[k], ring[j]);
  };
  if (capBottom) cap(rings[0], false);
  if (capTop) cap(rings[rings.length - 1], true);
  return finish(out, angle);
}

/** Clip a convex/concave polygon to the half-plane n·p <= d (Sutherland-Hodgman). */
export function clip(poly, n, d) {
  const out = [], s = (p) => n[0] * p[0] + n[1] * p[1] - d;
  poly.forEach((a, i) => {
    const b = poly[(i + 1) % poly.length], sa = s(a), sb = s(b);
    if (sa <= 0) out.push(a);
    if ((sa < 0 && sb > 0) || (sa > 0 && sb < 0)) { const t = sa / (sa - sb); out.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]); }
  });
  return out;
}

/** Wood UVs: U follows the grain direction, V runs across it, both at true scale. */
export function grainUV(g, grain, tile, seed) {
  const G = new THREE.Vector3(...grain).normalize();
  const A = (Math.abs(G.x) > 0.9 ? new THREE.Vector3(0, 1, 0) : new THREE.Vector3(1, 0, 0)).addScaledVector(G, 0);
  A.addScaledVector(G, -A.dot(G)).normalize();
  const B = G.clone().cross(A);
  const rnd = (k) => { const s = Math.sin(seed * 127.1 + k * 311.7) * 43758.5453; return s - Math.floor(s); };
  const ou = rnd(1), ov = [rnd(2), rnd(3), rnd(4)];
  const P = g.getAttribute('position'), uv = [];
  const p = [0, 1, 2].map(() => new THREE.Vector3()), n = new THREE.Vector3();
  for (let i = 0; i < P.count; i += 3) {
    p.forEach((q, k) => q.fromBufferAttribute(P, i + k));
    n.copy(p[1]).sub(p[0]).cross(p[2].clone().sub(p[0])).normalize();
    const a = Math.abs(n.dot(A)), b = Math.abs(n.dot(B)), e = Math.abs(n.dot(G));
    for (const q of p) {
      let u = q.dot(G), v, k;
      if (e > a && e > b) { u = q.dot(A); v = q.dot(B); k = 0; }
      else if (a >= b) { v = q.dot(B); k = 1; } else { v = q.dot(A); k = 2; }
      uv.push(u / tile.lengthMm + ou, v / tile.widthMm + ov[k]);
    }
  }
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  return g;
}
