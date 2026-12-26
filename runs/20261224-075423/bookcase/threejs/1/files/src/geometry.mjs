import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z);

/** Collects triangles/quads/planar polygons, winding given by the caller. */
export class Builder {
  constructor() { this.p = []; }
  tri(a, b, c) {
    const n = V(b[0] - a[0], b[1] - a[1], b[2] - a[2]).cross(V(c[0] - a[0], c[1] - a[1], c[2] - a[2]));
    if (n.length() > 1e-7) this.p.push(...a, ...b, ...c);
  }
  quad(a, b, c, d) { this.tri(a, b, c); this.tri(a, c, d); }
  /** planar polygon; `map` turns 2D points into 3D, orientation follows `flip` */
  poly(pts, map, flip = false) {
    const v = pts.map((q) => new THREE.Vector2(q[0], q[1]));
    for (const [i, j, k] of THREE.ShapeUtils.triangulateShape(v, [])) {
      const t = [map(pts[i]), map(pts[j]), map(pts[k])];
      flip ? this.tri(t[0], t[2], t[1]) : this.tri(t[0], t[1], t[2]);
    }
  }
  geometry(crease = 40) {
    // make sure the closed shell points outwards
    let vol = 0; const p = this.p;
    for (let i = 0; i < p.length; i += 9)
      vol += V(p[i], p[i + 1], p[i + 2]).dot(V(p[i + 3], p[i + 4], p[i + 5]).cross(V(p[i + 6], p[i + 7], p[i + 8])));
    if (vol < 0) for (let i = 0; i < p.length; i += 9)
      for (let k = 0; k < 3; k++) [p[i + 3 + k], p[i + 6 + k]] = [p[i + 6 + k], p[i + 3 + k]];
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
    return creaseNormals(g, crease);
  }
}

/** Area-weighted normals, hard above the crease angle: big flat faces stay flat. */
export function creaseNormals(g, deg) {
  const P = g.attributes.position, n = P.count, cos = Math.cos(deg * Math.PI / 180);
  const area = [], unit = [], map = new Map(), key = [];
  const a = V(), b = V(), c = V();
  for (let t = 0; t < n; t += 3) {
    a.fromBufferAttribute(P, t); b.fromBufferAttribute(P, t + 1); c.fromBufferAttribute(P, t + 2);
    const m = b.clone().sub(a).cross(c.clone().sub(a)); area.push(m); unit.push(m.clone().normalize());
    [a, b, c].forEach((v, i) => {
      const k = v.toArray().map((x) => Math.round(x * 1e3)).join(); key[t + i] = k;
      if (!map.has(k)) map.set(k, []); map.get(k).push(t / 3);
    });
  }
  const N = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) {
    const f = (i / 3) | 0, s = V();
    for (const j of map.get(key[i])) if (unit[j].dot(unit[f]) > cos) s.add(area[j]);
    s.normalize().toArray(N, i * 3);
  }
  g.setAttribute('normal', new THREE.BufferAttribute(N, 3));
  return g;
}

/** Box given by its two corners with softly rounded edges. */
export function bar(x0, x1, y0, y1, z0, z1, r = 1, seg = 2) {
  const w = x1 - x0, h = y1 - y0, d = z1 - z0;
  let g = new RoundedBoxGeometry(w, h, d, seg, Math.min(r, w / 2.01, h / 2.01, d / 2.01));
  if (g.index) g = g.toNonIndexed();
  g.translate((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2);
  return g;
}

/** Vertical extrusion of a counter-clockwise plan polygon [[x,z]...]. */
export function plate(plan, y0, y1) {
  const b = new Builder(), n = plan.length;
  for (let i = 0; i < n; i++) {
    const p = plan[i], q = plan[(i + 1) % n];
    b.quad([p[0], y0, p[1]], [p[0], y1, p[1]], [q[0], y1, q[1]], [q[0], y0, q[1]]);
  }
  b.poly(plan, (q) => [q[0], y1, q[1]], true);
  b.poly(plan, (q) => [q[0], y0, q[1]], false);
  return b.geometry(30);
}

/** Loft through equally sized closed sections [{y, pts:[[x,z]...]}]. */
export function loft(sections, crease = 40) {
  const b = new Builder(), n = sections[0].pts.length;
  const at = (s, i) => [s.pts[i % n][0], s.y, s.pts[i % n][1]];
  for (let k = 0; k + 1 < sections.length; k++)
    for (let i = 0; i < n; i++)
      b.quad(at(sections[k], i), at(sections[k + 1], i), at(sections[k + 1], i + 1), at(sections[k], i + 1));
  const lo = sections[0], hi = sections.at(-1);
  b.poly(lo.pts, (q) => [q[0], lo.y, q[1]], false);
  b.poly(hi.pts, (q) => [q[0], hi.y, q[1]], true);
  return b.geometry(crease);
}

/**
 * Box-projected UVs in wood space. `grain` is the fibre direction, `side` a second frame axis.
 * u runs along the fibres (tile L mm), v across them (tile W mm).
 */
export function woodUV(g, grain, side, L, W, off = [0, 0]) {
  const G = V(...grain).normalize(), S = V(...side).normalize(), T = G.clone().cross(S);
  const P = g.attributes.position, N = g.attributes.normal, uv = new Float32Array(P.count * 2);
  const a = V(), n = V();
  for (let t = 0; t < P.count; t += 3) {
    n.set(0, 0, 0); for (let i = 0; i < 3; i++) n.add(a.fromBufferAttribute(N, t + i));
    const ng = Math.abs(n.dot(G)), ns = Math.abs(n.dot(S)), nt = Math.abs(n.dot(T));
    for (let i = 0; i < 3; i++) {
      a.fromBufferAttribute(P, t + i);
      let u, v;
      if (ng > ns && ng > nt) { u = a.dot(S) * 0.35; v = a.dot(T); }        // end grain
      else if (ns >= nt) { u = a.dot(G); v = a.dot(T); }
      else { u = a.dot(G); v = a.dot(S) + 90; }
      uv[(t + i) * 2] = u / L + off[0]; uv[(t + i) * 2 + 1] = v / W + off[1];
    }
  }
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  return g;
}

/** Split a non-indexed geometry by the face normal's Y component: [matching, rest]. */
export function splitByNormal(g, test) {
  const P = g.attributes.position.array, N = g.attributes.normal.array, out = [[[], []], [[], []]];
  const a = V(), b = V(), c = V();
  for (let i = 0; i < P.length; i += 9) {
    a.fromArray(P, i); b.fromArray(P, i + 3).sub(a); c.fromArray(P, i + 6).sub(a);
    const o = out[test(b.cross(c).normalize().y) ? 0 : 1];
    o[0].push(...P.slice(i, i + 9)); o[1].push(...N.slice(i, i + 9));
  }
  return out.map(([p, n]) => new THREE.BufferGeometry()
    .setAttribute('position', new THREE.Float32BufferAttribute(p, 3)).setAttribute('normal', new THREE.Float32BufferAttribute(n, 3)));
}

/** Drop duplicate vertices and convert mm to metres. */
export function finish(g) {
  for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'uv'].includes(k)) g.deleteAttribute(k);
  if (g.index) g = g.toNonIndexed();
  g.clearGroups();
  g = mergeVertices(g, 1e-4);
  g.scale(0.001, 0.001, 0.001);
  return g;
}
