import * as THREE from 'three';
import { mergeGeometries, mergeVertices, toCreasedNormals } from 'three/addons/utils/BufferGeometryUtils.js';
export const D = Math.PI / 180, TAU = Math.PI * 2, UV = 60; // one texture tile = 60 mm
export const polar = (r, deg, z = 0) => new THREE.Vector3(r * Math.cos(deg * D), r * Math.sin(deg * D), z);

export function interp(tab, x) { // piecewise linear table [[x,y]...]
  if (x <= tab[0][0]) return tab[0][1];
  for (let i = 1; i < tab.length; i++) if (x <= tab[i][0]) { const [a, b] = [tab[i - 1], tab[i]]; return b[0] === a[0] ? b[1] : a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]); }
  return tab.at(-1)[1];
}

// replaces corners carrying a third value by arcs of that radius
export function fillet(pts, step = 18) {
  const out = [];
  pts.forEach((p, i) => {
    const R = p[2];
    if (!R || !i || i === pts.length - 1) return out.push([p[0], p[1]]);
    const P = new THREE.Vector2(p[0], p[1]), a = new THREE.Vector2(...pts[i - 1].slice(0, 2)).sub(P), b = new THREE.Vector2(...pts[i + 1].slice(0, 2)).sub(P);
    const la = a.length(), lb = b.length(); a.normalize(); b.normalize();
    const ang = Math.acos(THREE.MathUtils.clamp(a.dot(b), -1, 1)); if (Math.PI - ang < .05) return out.push([p[0], p[1]]);
    const t = Math.min(R / Math.tan(ang / 2), la * .49, lb * .49), r = t * Math.tan(ang / 2);
    const c = P.clone().addScaledVector(a.clone().add(b).normalize(), r / Math.sin(ang / 2));
    const s = P.clone().addScaledVector(a, t).sub(c), e = P.clone().addScaledVector(b, t).sub(c);
    let d = e.angle() - s.angle(); while (d > Math.PI) d -= TAU; while (d < -Math.PI) d += TAU;
    const n = Math.max(2, Math.ceil(Math.abs(d) / D / step)), s0 = s.angle();
    for (let k = 0; k <= n; k++) out.push([c.x + r * Math.cos(s0 + d * k / n), c.y + r * Math.sin(s0 + d * k / n)]);
  });
  return out;
}

export function finish(geo, crease = 32, boxUV = !geo.attributes.uv) {
  let g = geo.index ? geo.toNonIndexed() : geo;
  if (boxUV) {
    const p = g.attributes.position, uv = new Float32Array(p.count * 2), a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3();
    for (let i = 0; i < p.count; i += 3) {
      a.fromBufferAttribute(p, i); b.fromBufferAttribute(p, i + 1).sub(a); c.fromBufferAttribute(p, i + 2).sub(a); b.cross(c);
      const x = Math.abs(b.x), y = Math.abs(b.y), z = Math.abs(b.z), [m, n] = z >= x && z >= y ? [0, 1] : x >= y ? [1, 2] : [0, 2];
      for (let k = 0; k < 3; k++) { uv[(i + k) * 2] = p.getComponent(i + k, m) / UV; uv[(i + k) * 2 + 1] = p.getComponent(i + k, n) / UV; }
    }
    g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  }
  g.deleteAttribute('normal');
  { // drop degenerate triangles
    const p = g.attributes.position.array, t = g.attributes.uv.array, P = [], T = [], a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3();
    for (let i = 0; i < p.length / 9; i++) {
      a.fromArray(p, i * 9); b.fromArray(p, i * 9 + 3).sub(a); c.fromArray(p, i * 9 + 6).sub(a);
      if (b.cross(c).length() > 1e-7) { P.push(...p.slice(i * 9, i * 9 + 9)); T.push(...t.slice(i * 6, i * 6 + 6)); }
    }
    g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(T, 2));
  }
  return mergeVertices(toCreasedNormals(g, crease * D), 1e-4);
}
export const join = list => mergeGeometries(list.filter(Boolean), false);

// grid[i][j] -> surface; winding so that (i direction) x (j direction) points inside unless flipped
export function gridSurface(grid, { closed = true, flip = false, uv = null, crease = 32 } = {}) {
  const P = [], T = [], n = grid[0].length, J = closed ? n : n - 1;
  const put = (i, j) => { const v = grid[i][j % n]; P.push(v.x, v.y, v.z); if (uv) T.push(...uv(i, j)); };
  for (let i = 0; i < grid.length - 1; i++) for (let j = 0; j < J; j++) {
    const q = [[i, j], [i, j + 1], [i + 1, j + 1], [i, j], [i + 1, j + 1], [i + 1, j]];
    if (flip) { [q[1], q[2]] = [q[2], q[1]]; [q[4], q[5]] = [q[5], q[4]]; }
    q.forEach(([a, b]) => put(a, b));
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
  if (uv) g.setAttribute('uv', new THREE.Float32BufferAttribute(T, 2));
  return finish(g, crease);
}

// revolve [z, r, fillet] around Z. bump(z, r, deg) may add a radial displacement
export function lathe(profile, { seg = 96, start = 0, crease = 32, bump = null } = {}) {
  const pr = fillet(profile), rm = Math.max(...pr.map(p => p[1])), rep = Math.max(1, Math.round(TAU * rm / UV)), len = [0];
  for (let i = 1; i < pr.length; i++) len.push(len[i - 1] + Math.hypot(pr[i][0] - pr[i - 1][0], pr[i][1] - pr[i - 1][1]));
  const grid = pr.map(([z, r]) => Array.from({ length: seg }, (_, j) => { const a = start + 360 * j / seg; return polar(r + (bump ? bump(z, r, a) : 0), a, z); }));
  return gridSurface(grid, { crease, uv: (i, j) => [j / seg * rep, len[i] / UV] });
}

export function extrude(shape, z0, z1, bevel = 0, { curveSegments = 24, crease = 32, bevelSegments = 2 } = {}) {
  const g = new THREE.ExtrudeGeometry(shape, { depth: z1 - z0 - 2 * bevel, bevelEnabled: bevel > 0, bevelThickness: bevel, bevelSize: bevel, bevelOffset: -bevel, bevelSegments, curveSegments });
  g.translate(0, 0, z0 + bevel); g.deleteAttribute('uv'); return finish(g, crease, true);
}
export const poly = pts => new THREE.Shape(pts.map(p => new THREE.Vector2(p[0], p[1])));
export const circle = (r, x = 0, y = 0, Cls = THREE.Shape) => { const s = new Cls(); s.absarc(x, y, r, 0, TAU, false); return s; };
export const hexagon = (af, turn = 0) => poly(Array.from({ length: 6 }, (_, i) => { const a = (turn + 30 + i * 60) * D, r = af / 2 / Math.cos(Math.PI / 6); return [r * Math.cos(a), r * Math.sin(a)]; }));
// places a part built along +Z so that its axis starts at p and runs along dir
export const along = (g, p, dir) => g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 0, 1), dir.clone().normalize())).translate(p.x, p.y, p.z);

// round bar swept along a point list
export function sweep(points, radius, seg = 14) {
  const grid = [], tan = points.map((p, i) => points[Math.min(i + 1, points.length - 1)].clone().sub(points[Math.max(i - 1, 0)]).normalize());
  let n = new THREE.Vector3(0, 0, 1).cross(tan[0]).normalize(), L = 0; const len = [];
  points.forEach((p, i) => {
    n.addScaledVector(tan[i], -n.dot(tan[i])).normalize(); const b = tan[i].clone().cross(n);
    if (i) L += p.distanceTo(points[i - 1]); len.push(L);
    grid.push(Array.from({ length: seg }, (_, j) => p.clone().addScaledVector(n, radius * Math.cos(TAU * j / seg)).addScaledVector(b, radius * Math.sin(TAU * j / seg))));
  });
  return gridSurface(grid, { flip: false, crease: 50, uv: (i, j) => [j / seg * .5, len[i] / UV] });
}

// conical annulus with a ring of round holes. z0/z1 = z at radii band[0]/band[1]
export function holedBand({ count, r, radius, band, phase, z0, z1, outward }) {
  const nT = 360 / count / 2, nS = 4, half = 180 / count, N = 2 * (nT + nS), rings = [0, .12, .45, 1], out = [];
  const zAt = R => z0 + (z1 - z0) * (R - band[0]) / (band[1] - band[0]);
  const rect = []; // perimeter in (dAngle, radius)
  for (let i = 0; i < nS; i++) rect.push([half, band[0] + (band[1] - band[0]) * i / nS]);
  for (let i = 0; i < nT; i++) rect.push([half - 2 * half * i / nT, band[1]]);
  for (let i = 0; i < nS; i++) rect.push([-half, band[1] - (band[1] - band[0]) * i / nS]);
  for (let i = 0; i < nT; i++) rect.push([-half + 2 * half * i / nT, band[0]]);
  const rim = [];
  for (let h = 0; h < count; h++) {
    const a0 = phase + h * 360 / count;
    const c = polar(r, a0), er = polar(1, a0), et = polar(1, a0 + 90);
    const hole = rect.map((_, k) => { const w = (k - nS / 2) / N * TAU, p = c.clone().addScaledVector(et, radius * Math.cos(w)).addScaledVector(er, radius * Math.sin(w)); p.z = zAt(Math.hypot(p.x, p.y)); return p; });
    const edge = rect.map(([da, R]) => polar(R, a0 + da, zAt(R)));
    const grid = rings.map(t => hole.map((p, k) => { const q = p.clone().lerp(edge[k], t); if (t && t < 1) { const R = Math.hypot(p.x, p.y) * (1 - t) + rect[k][1] * t, A = Math.atan2(q.y, q.x) / D; return polar(R, A, zAt(R)); } return q; }));
    out.push(gridSurface(grid, { flip: outward < 0 })); rim.push(hole);
  }
  return { geo: join(out), rim };
}
