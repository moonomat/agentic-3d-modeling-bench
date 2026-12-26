// Small parametric solid-modelling kit: three.js for curves/triangulation, manifold-3d for exact booleans.
import * as THREE from 'three';
import Module from 'manifold-3d';
export const wasm = await Module(); wasm.setup?.();
export const { Manifold, CrossSection, Mesh } = wasm;
const rad = Math.PI / 180;
export const polar = (r, a) => [r * Math.cos(a * rad), r * Math.sin(a * rad)];
let TOL = 0.006;
export const setTolerance = t => { TOL = t; };
export const segs = (r, tol = TOL) => 4 * Math.max(4, Math.ceil(Math.PI / Math.acos(1 - Math.min(tol / Math.max(r, tol * 2), 0.5)) / 4));

// ---------- materials are attached to surfaces: every primitive carries an id -> material name
export const surfaceMaterial = new Map();
export function tag(m, mat = 'cast', axis = [0, 0]) { const o = m.asOriginal(); surfaceMaterial.set(o.originalID(), { mat, axis }); return o; } // axis: centre of the turning marks

// ---------- 2D
export const cs = pts => new CrossSection([pts], 'NonZero');
export const circle = (r, c = [0, 0]) => CrossSection.circle(r, segs(r)).translate(c);
export const poly = pts => { // [x, v, cornerRadius] -> outline with true arc fillets
  const out = [], n = pts.length;
  for (let i = 0; i < n; i++) {
    const p = new THREE.Vector2(...pts[i]), r = pts[i][2] || 0;
    const a = new THREE.Vector2(...pts[(i + n - 1) % n]).sub(p).normalize(), b = new THREE.Vector2(...pts[(i + 1) % n]).sub(p).normalize();
    const half = Math.acos(THREE.MathUtils.clamp(a.dot(b), -1, 1)) / 2;
    if (!r || half > Math.PI / 2 - 1e-3) { out.push([p.x, p.y]); continue; }
    const c = p.clone().addScaledVector(a.clone().add(b).normalize(), r / Math.sin(half));
    const t0 = p.clone().addScaledVector(a, r / Math.tan(half)).sub(c), t1 = p.clone().addScaledVector(b, r / Math.tan(half)).sub(c);
    const a0 = Math.atan2(t0.y, t0.x); let d = Math.atan2(t1.y, t1.x) - a0; d = Math.atan2(Math.sin(d), Math.cos(d));
    const k = Math.max(3, Math.ceil(Math.abs(d) / (2 * Math.PI) * segs(r)));
    for (let j = 0; j <= k; j++) out.push([c.x + r * Math.cos(a0 + d * j / k), c.y + r * Math.sin(a0 + d * j / k)]);
  }
  return THREE.ShapeUtils.area(out.map(q => ({ x: q[0], y: q[1] }))) < 0 ? out.reverse() : out;
};
export const shape = pts => cs(poly(pts));
export const rect = (w, h, r = 0, c = [0, 0]) => shape([[-w / 2, -h / 2, r], [w / 2, -h / 2, r], [w / 2, h / 2, r], [-w / 2, h / 2, r]]).translate(c);
export const bar = (a, b, w, round = 0) => { // strip between two points, optionally with round ends
  const d = new THREE.Vector2(b[0] - a[0], b[1] - a[1]), L = d.length(), ang = d.angle() / rad;
  let s = rect(L, w).translate([L / 2, 0]).rotate(ang).translate(a);
  return round ? CrossSection.union([s, circle(w / 2, a), circle(w / 2, b)]) : s;
};
export const sector = (r0, r1, a0, a1) => {
  const n = Math.ceil((a1 - a0) / 360 * segs(r1)), o = [];
  for (let i = 0; i <= n; i++) o.push(polar(r1, a0 + (a1 - a0) * i / n));
  if (r0 > 0) for (let i = n; i >= 0; i--) o.push(polar(r0, a0 + (a1 - a0) * i / n)); else o.push([0, 0]);
  return cs(o);
};
export const U = (...a) => CrossSection.union(a.flat());
const off = (s, d, r = Math.abs(d)) => s.offset(d, 'Round', 2, { segments: segs(r, TOL / 2) });
/** round concave corners by rc and convex corners by rv */
export const soften = (s, rc, rv = 0) => { if (rc) s = off(off(s, rc), -rc); if (rv) s = off(off(s, -rv), rv); return s.simplify(TOL * 0.6); };

// ---------- 3D
/**
 * Loft of one outline through rings [h, offset].  The offset runs along the outline normals, so fillets,
 * roundings and draft are all just offset curves.  Rings are [h, offset, foot]; opt.foot(x, v, facing) scales the
 * foot fillet locally (facing = outline normal . radial direction) and opt.extra(x, v, h) adds local draft,
 * opt.lift(x, v, h) shears ring heights (used where a face follows the leaning core half).
 */
export function loft(section, rings, mat = 'cast', opt = {}) {
  const local = opt.foot || opt.extra || opt.lift, step = opt.step ?? 2.5;   // local rules need evenly spaced outline points
  const dense = c => c.flatMap((p, i) => { const q = c[(i + 1) % c.length], k = Math.max(1, Math.ceil(Math.hypot(q[0] - p[0], q[1] - p[1]) / step)); return Array.from({ length: k }, (_, j) => [p[0] + (q[0] - p[0]) * j / k, p[1] + (q[1] - p[1]) * j / k]); });
  const contours = section.toPolygons().filter(c => c.length > 2).map(c => local ? dense(c) : c);
  const solids = contours.map(c => {
    const pts = c.map(p => new THREE.Vector2(p[0], p[1])), hole = THREE.ShapeUtils.area(pts) < 0;
    if (hole) pts.reverse();
    const n = pts.length, sgn = hole ? -1 : 1;
    const nrm = pts.map((p, i) => {
      const e0 = p.clone().sub(pts[(i + n - 1) % n]).normalize(), e1 = pts[(i + 1) % n].clone().sub(p).normalize();
      const a = new THREE.Vector2(e0.y, -e0.x), b = new THREE.Vector2(e1.y, -e1.x);
      const k = 1 / Math.max(0.35, 1 + a.dot(b)); return a.add(b).multiplyScalar(k); // mitre vector
    });
    const R = hole ? [[rings[0][0] - 1, ...rings[0].slice(1)], ...rings, [rings.at(-1)[0] + 1, ...rings.at(-1).slice(1)]] : rings;
    const V = [], T = [];
    for (const [h, d, foot = 0] of R) pts.forEach((p, i) => {
      const f = d + foot * (opt.foot ? opt.foot(p.x, p.y, (nrm[i].x * p.x + nrm[i].y * p.y) * sgn / p.length()) : 1) + (opt.extra ? opt.extra(p.x, p.y, h) : 0); const x = p.x + nrm[i].x * f * sgn, y = p.y + nrm[i].y * f * sgn; V.push(x, y, h + (opt.lift ? opt.lift(x, y, h) : 0));
    });
    for (let r = 0; r < R.length - 1; r++) for (let i = 0; i < n; i++) {
      const a = r * n + i, b = r * n + (i + 1) % n; T.push(a, b, b + n, a, b + n, a + n);
    }
    const cap = THREE.ShapeUtils.triangulateShape(pts, []), top = (R.length - 1) * n;
    for (const [a, b, c2] of cap) { T.push(a, c2, b); T.push(top + a, top + b, top + c2); }
    const m = new Manifold(new Mesh({ numProp: 3, vertProperties: new Float32Array(V), triVerts: new Uint32Array(T) }));
    return { hole, m: tag(m, mat) };
  });
  const outer = Manifold.union(solids.filter(s => !s.hole).map(s => s.m)), holes = solids.filter(s => s.hole).map(s => s.m);
  return holes.length ? outer.subtract(Manifold.union(holes)) : outer;
}
/** ring list for a boss standing on a surface: foot fillet, drafted wall, rounded top (dir=-1: hanging boss) */
export function bossRings({ base, top, foot = 0, round = 0, draft = 0, refH = null, sink = 2, n = 6 }) {
  const s = Math.sign(top - base), k = Math.tan(draft * rad), ref = refH ?? base, w = h => -k * (h - ref) * s, out = [];
  out.push([base - s * sink, w(base), foot]);
  if (foot) for (let i = 0; i <= n; i++) { const a = Math.PI / 2 * i / n, h = base + s * foot * (1 - Math.cos(a)); out.push([h, w(h), foot * (1 - Math.sin(a))]); }
  else out.push([base, w(base)]);
  if (round) for (let i = 0; i <= n; i++) { const a = Math.PI / 2 * i / n, h = top - s * round * (1 - Math.sin(a)); out.push([h, w(h) - round * (1 - Math.cos(a))]); }
  else out.push([top, w(top)]);
  return s > 0 ? out : out.reverse();
}
/** ring list for a through cut with rounded lips at h0 (bottom) and h1 (top) */
export function lipRings(h0, h1, lip, ext = 1, n = 5) {
  const lo = [], hi = [];
  for (let i = 0; i <= n; i++) { const a = Math.PI / 2 * i / n, d = lip * (1 - Math.sin(a)), e = lip * (1 - Math.cos(a)); lo.push([h0 + e, d]); hi.unshift([h1 - e, d]); }
  return [[h0 - ext, lip], ...lo, ...hi, [h1 + ext, lip]];
}
/** solid of revolution from [r, h, cornerRadius] profile */
export function turned(profile, mat = 'cast', c = [0, 0]) {
  const R = Math.max(...profile.map(p => p[0]));
  return tag(shape(profile).revolve({ segments: segs(R) }), mat, c).translate([c[0], c[1], 0]);
}
/** drilled hole / counterbore: list of [r, h] from bottom to top */
export const drill = (c, steps, mat = 'machined') => turned([[0, steps[0][1]], ...steps, [0, steps.at(-1)[1]]], mat, c);
export const tilt = (m, deg, h, c = [0, 0]) => m.translate([-c[0], -c[1], -h]).rotate([deg, 0, 0]).translate([c[0], c[1], h]);
