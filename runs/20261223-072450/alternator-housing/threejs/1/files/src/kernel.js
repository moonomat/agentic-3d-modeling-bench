// Small CAD layer: three.js curves/geometry in, manifold-3d for exact booleans, three.js geometry out.
import * as THREE from 'three';
import Module from 'manifold-3d';

const wasm = await Module(); wasm.setup();
export const { Manifold, CrossSection, Mesh } = wasm;
const TAU = Math.PI * 2, rad = (d) => d * Math.PI / 180;

/* ---------- 2D regions (plan view, x / z in mm) ---------- */
const area = (p) => p.reduce((s, a, i) => { const b = p[(i + 1) % p.length]; return s + a[0] * b[1] - b[0] * a[1]; }, 0);
const cs = (pts) => new CrossSection([area(pts) < 0 ? [...pts].reverse() : pts], 'Positive'); // winding-independent
export const poly = (pts) => cs(pts);
export const disc = ([x, z], r, n = Math.max(24, Math.min(256, Math.round(r * 5)))) =>
  cs(new THREE.Path().absarc(x, z, r, 0, TAU).getPoints(n).slice(0, -1).map((p) => [p.x, p.y]));
export const rect = (x0, z0, x1, z1) => cs([[x0, z0], [x1, z0], [x1, z1], [x0, z1]]);
export const capsule = (a, b, w) => CrossSection.hull([disc(a, w / 2, 32), disc(b, w / 2, 32)]);
export const roundOpen = (r, s) => (s > 0 ? r.offset(-s, 'Round', 2, 48).offset(s, 'Round', 2, 48) : r);  // rounds convex corners
export const roundClose = (r, s) => (s > 0 ? r.offset(s, 'Round', 2, 48).offset(-s, 'Round', 2, 48) : r); // rounds concave corners
export const roundRect = (x, z, r, rotDeg = 0) => {
  const c = [(x[0] + x[1]) / 2, (z[0] + z[1]) / 2];
  return roundOpen(rect(x[0] - c[0], z[0] - c[1], x[1] - c[0], z[1] - c[1]), r).rotate(rotDeg).translate(c);
};

/* ---------- solids ---------- */
function solid(verts, tris) {
  let vol = 0; const v = verts;
  for (let i = 0; i < tris.length; i += 3) {
    const [a, b, c] = [tris[i] * 3, tris[i + 1] * 3, tris[i + 2] * 3];
    vol += v[a] * (v[b + 1] * v[c + 2] - v[b + 2] * v[c + 1]) - v[a + 1] * (v[b] * v[c + 2] - v[b + 2] * v[c]) + v[a + 2] * (v[b] * v[c + 1] - v[b + 1] * v[c]);
  }
  if (vol < 0) for (let i = 0; i < tris.length; i += 3) [tris[i], tris[i + 1]] = [tris[i + 1], tris[i]];
  return new Manifold(new Mesh({ numProp: 3, vertProperties: new Float32Array(v), triVerts: new Uint32Array(tris) }));
}

/** Loft one region through [y, offset] levels; every vertex slides along its mitred normal. */
export function loft(region, levels) {
  const loops = region.simplify(0.012).toPolygons().map((l) => l.map((p) => [p[0], p[1]]));
  const flat = loops.flat(), n = flat.length, nrm = [];
  for (const l of loops) l.forEach((p, i) => {
    const a = l[(i + l.length - 1) % l.length], b = l[(i + 1) % l.length];
    const u = new THREE.Vector2(p[0] - a[0], p[1] - a[1]).normalize(), w = new THREE.Vector2(b[0] - p[0], b[1] - p[1]).normalize();
    const m = new THREE.Vector2(u.y + w.y, -u.x - w.x).normalize(), k = 1 / Math.max(0.5, m.x * u.y - m.y * u.x);
    nrm.push([m.x * k, m.y * k]);
  });
  // offset ring; edges that would reverse (arc radius used up by the inset) collapse to one point
  const cache = new Map();
  const ring = (o) => {
    if (cache.has(o)) return cache.get(o);
    const raw = flat.map((p, i) => [p[0] + nrm[i][0] * o, p[1] + nrm[i][1] * o]); let s = 0;
    for (const l of loops) {
      let g = l.map((_, i) => [s + i]);
      const mid = (src, q) => [q.reduce((t, i) => t + src[i][0], 0) / q.length, q.reduce((t, i) => t + src[i][1], 0) / q.length];
      for (let again = true; again && g.length > 3;) {
        again = false;
        for (let i = 0; i < g.length && g.length > 3; i++) {
          const j = (i + 1) % g.length, a = mid(raw, g[i]), b = mid(raw, g[j]), c = mid(flat, g[i]), d = mid(flat, g[j]);
          const e = [d[0] - c[0], d[1] - c[1]], L = Math.hypot(...e);
          if (L < 1.2 && (b[0] - a[0]) * e[0] + (b[1] - a[1]) * e[1] < 0.004 * L) { g[i] = [...g[i], ...g[j]]; g.splice(j, 1); again = true; }
        }
      }
      for (const q of g) if (q.length > 1) { const m = mid(raw, q); for (const i of q) raw[i] = m; }
      s += l.length;
    }
    cache.set(o, raw); return raw;
  };
  const verts = [], tris = [];
  for (const [y, o] of levels) for (const p of ring(o)) verts.push(p[0], y, p[1]);
  const cap = (o) => { let k = 0; const r = ring(o); const ps = loops.map((l) => l.map(() => r[k++]));
    const tri = (t) => t.reduce((s, [a, b, c]) => s + Math.abs((r[b][0] - r[a][0]) * (r[c][1] - r[a][1]) - (r[c][0] - r[a][0]) * (r[b][1] - r[a][1])) / 2, 0), want = ps.reduce((s, l) => s + area(l) / 2, 0);
    let best = null, err = Infinity;
    for (const [eps, cvx] of [[-1, false], [1e-6, false], [1e-3, false], [-1, true]]) { const t = wasm.triangulate(ps, eps, cvx), e = Math.abs(tri(t) - want); if (e < err) { err = e; best = t; } if (err < 1e-3 * Math.abs(want)) break; }
    if (err > 1e-3 * Math.abs(want)) console.warn('loft: cap area off by', err.toFixed(2), 'of', want.toFixed(2));
    return best; };
  for (const [y, o] of levels) { // an inset larger than a corner radius would fold the outline
    const r = ring(o); let s = 0; const A = loops.map((l) => { let q = 0; for (let i = 0; i < l.length; i++) { const u = r[s + i], w = r[s + (i + 1) % l.length]; q += u[0] * w[1] - w[0] * u[1]; } s += l.length; return q / 2; });
    const c = new CrossSection(loops.map((l, j) => { const s0 = loops.slice(0, j).reduce((t, m) => t + m.length, 0); return r.slice(s0, s0 + l.length); }), 'Positive').area(), want = A.reduce((t, q) => t + q, 0);
    if (Math.abs(c - want) > 0.02 + 1e-4 * Math.abs(want)) { const bad = []; let s1 = 0; for (const l of loops) { for (let i = 0; i < l.length; i++) { const i1 = (i + 1) % l.length, e = [l[i1][0] - l[i][0], l[i1][1] - l[i][1]], f = [r[s1 + i1][0] - r[s1 + i][0], r[s1 + i1][1] - r[s1 + i][1]]; if (e[0] * f[0] + e[1] * f[1] < 0) bad.push(l[i].map((x) => +x.toFixed(1)).join(',')); } s1 += l.length; }
      console.warn(`loft: outline folds at y=${y.toFixed(2)} offset=${o.toFixed(2)} (${c.toFixed(2)} vs ${want.toFixed(2)})`, new Error().stack.split('\n').slice(2, 5).map((x) => x.trim().split('/').pop()).join(' < '), 'at', bad.slice(0, 12).join(' ')); }
  }
  const L = levels.length - 1;
  for (const t of cap(levels[0][1])) tris.push(t[0], t[1], t[2]);
  for (const t of cap(levels[L][1])) tris.push(L * n + t[2], L * n + t[1], L * n + t[0]);
  let s = 0;
  for (const l of loops) {
    for (let i = 0; i < l.length; i++) {
      const a = s + i, b = s + (i + 1) % l.length;
      for (let j = 0; j < L; j++) tris.push(j * n + a, (j + 1) * n + a, (j + 1) * n + b, j * n + a, (j + 1) * n + b, j * n + b);
    }
    s += l.length;
  }
  return solid(verts, tris);
}

/** Pad (or pocket cutter): region from base to tip, concave "flare" at the base, rounded edge at the tip. */
export function pad(region, { base, tip, flare = 0, round = 0, draft = 0, root = 2.5, n = 5 }) {
  const d = Math.sign(tip - base), H = Math.abs(tip - base), t = Math.tan(rad(draft));
  const w = (h) => t * (H / 2 - h), lv = [[-root, w(0) + flare]];
  if (flare > 0) for (let i = 0; i <= n; i++) { const a = i / n * Math.PI / 2, h = flare * (1 - Math.cos(a)); lv.push([h, w(h) + flare * (1 - Math.sin(a))]); }
  if (round > 0) for (let i = 0; i <= n; i++) { const a = i / n * Math.PI / 2, h = H - round + round * Math.sin(a); lv.push([h, w(h) - round * (1 - Math.cos(a))]); }
  else lv.push([H, w(H)]);
  const out = [];
  for (const [h, o] of lv) if (!out.length || h - out.at(-1)[0] > 1e-4) out.push([h, o]);
  return loft(region, out.map(([h, o]) => [base + d * h, o]));
}

/** Body in polar form: levels of {y, r} with r a number or r(theta). */
export function polar([cx, cz], levels, thetas = 128) {
  const th = typeof thetas === 'number' ? Array.from({ length: thetas }, (_, i) => i / thetas * TAU) : thetas;
  const n = th.length, verts = [], tris = [];
  for (const { y, r } of levels) for (const a of th) { const q = typeof r === 'function' ? r(a) : r; verts.push(cx + q * Math.cos(a), y, cz + q * Math.sin(a)); }
  const c0 = verts.length / 3; verts.push(cx, levels[0].y, cz, cx, levels.at(-1).y, cz);
  const L = levels.length - 1;
  for (let i = 0; i < n; i++) {
    const b = (i + 1) % n;
    tris.push(c0, i, b, c0 + 1, L * n + b, L * n + i);
    for (let j = 0; j < L; j++) tris.push(j * n + i, (j + 1) * n + i, (j + 1) * n + b, j * n + i, (j + 1) * n + b, j * n + b);
  }
  return solid(verts, tris);
}
/** Turned body from a [r, y] profile. */
export const turned = (c, prof, n) => polar(c, prof.map(([r, y]) => ({ y, r })), n ?? Math.max(28, Math.min(256, Math.round(Math.max(...prof.map((p) => p[0])) * 6))));
export const arc = (r0, y0, r, a0, a1, n = 5) => Array.from({ length: n + 1 }, (_, i) => { const a = rad(a0 + (a1 - a0) * i / n); return [r0 + r * Math.cos(a), y0 + r * Math.sin(a)]; });

/** Tapped hole cutter with a true helical groove. */
export function tapped(c, { rMinor, rMajor, pitch }, y0, y1) {
  const n = 24, step = pitch / 6, lv = [];
  const wave = (p) => { const f = p - Math.floor(p), t = Math.abs(f - 0.5) * 2; return Math.min(1, Math.max(0, t * 1.5 - 0.3)); };
  for (let y = y0; y <= y1 + 1e-6; y += step) lv.push({ y, r: (a) => rMinor + (rMajor - rMinor) * wave(y / pitch + a / TAU) });
  return polar(c, lv, n);
}
export const hull3 = (pts) => Manifold.hull(pts);
export const shear = (m, k, y0 = 0) => m.transform([1, 0, 0, 0, 0, 1, 0, 0, 0, k, 1, 0, 0, y0, 0, 1]);
export const union = (...m) => Manifold.union(m.flat());

/* ---------- output ---------- */
/** Manifold -> one THREE.BufferGeometry per material, face-weighted normals split at creases, box-projected UVs. */
export function toGeometries(m, materialOf, { crease = 38, tile = 24, flatWidth = 2.2 } = {}) {
  const mesh = m.getMesh(), T = mesh.triVerts, V = mesh.vertProperties, np = mesh.numProp, nT = T.length / 3, nV = V.length / np;
  const id = new Uint32Array(nV).map((_, i) => i);
  for (let i = 0; i < (mesh.mergeFromVert?.length ?? 0); i++) id[mesh.mergeFromVert[i]] = mesh.mergeToVert[i];
  const mat = new Array(nT);
  for (let r = 0; r < mesh.runOriginalID.length; r++) for (let t = mesh.runIndex[r] / 3; t < mesh.runIndex[r + 1] / 3; t++) mat[t] = materialOf(mesh.runOriginalID[r]);
  const P = (i) => new THREE.Vector3(V[i * np], V[i * np + 1], V[i * np + 2]);
  const N = [], A = new Float64Array(nT), inc = Array.from({ length: nV }, () => []), edge = new Map();
  for (let t = 0; t < nT; t++) {
    const [a, b, c] = [P(T[t * 3]), P(T[t * 3 + 1]), P(T[t * 3 + 2])], n = b.sub(a).cross(c.sub(a));
    A[t] = n.length() / 2; N.push(n.normalize());
    for (let k = 0; k < 3; k++) { const i = id[T[t * 3 + k]], j = id[T[t * 3 + (k + 1) % 3]]; inc[i].push(t); const e = i < j ? i * nV + j : j * nV + i; edge.has(e) ? edge.get(e).push(t) : edge.set(e, [t]); }
  }
  // total area of each coplanar patch -> large flat faces keep flat shading next to fillets
  const par = Int32Array.from({ length: nT }, (_, i) => i), find = (x) => { while (par[x] !== x) x = par[x] = par[par[x]]; return x; };
  for (const [a, b] of edge.values()) if (b !== undefined && N[a].dot(N[b]) > 0.99995) par[find(a)] = find(b);
  const patch = new Float64Array(nT), rim = new Float64Array(nT); for (let t = 0; t < nT; t++) patch[find(t)] += A[t];
  for (const [e, [a, b]] of edge) { const pa = find(a), pb = b === undefined ? -1 : find(b); if (pa === pb) continue; const L = P(Math.floor(e / nV)).distanceTo(P(e % nV)); rim[pa] += L; if (pb >= 0) rim[pb] += L; }
  for (let t = 0; t < nT; t++) if (par[t] === t) patch[t] = 2 * patch[t] / Math.max(rim[t], 1e-9) > flatWidth ? 1000 : Math.min(1, patch[t] / 0.02);
  const cosC = Math.cos(rad(crease)), groups = {}, n = new THREE.Vector3();
  for (let t = 0; t < nT; t++) {
    if (A[t] < 1e-9) continue;
    const g = groups[mat[t]] ??= { pos: [], nor: [], uv: [], idx: [], map: new Map() };
    const f = N[t], ax = [Math.abs(f.x), Math.abs(f.y), Math.abs(f.z)], d = ax.indexOf(Math.max(...ax));
    for (let k = 0; k < 3; k++) {
      const v = T[t * 3 + k], i = id[v]; n.set(0, 0, 0); const seen = new Set();
      for (const q of inc[i]) if (A[q] > 1e-9 && N[q].dot(f) > cosC) { const r = find(q); if (seen.has(r)) continue; seen.add(r); n.addScaledVector(N[q], patch[r]); }
      if (n.lengthSq() < 1e-20) n.copy(f); n.normalize();
      const x = V[v * np], y = V[v * np + 1], z = V[v * np + 2];
      const uv = d === 0 ? [z, y] : d === 1 ? [x, z] : [x, y];
      const key = `${i}|${d}|${n.x.toFixed(3)},${n.y.toFixed(3)},${n.z.toFixed(3)}`;
      let o = g.map.get(key);
      if (o === undefined) { o = g.pos.length / 3; g.map.set(key, o); g.pos.push(x / 1000, y / 1000, z / 1000); g.nor.push(n.x, n.y, n.z); g.uv.push(uv[0] / tile, uv[1] / tile); }
      g.idx.push(o);
    }
  }
  const out = {};
  for (const [k, g] of Object.entries(groups)) {
    const b = new THREE.BufferGeometry();
    b.setAttribute('position', new THREE.Float32BufferAttribute(g.pos, 3)); b.setAttribute('normal', new THREE.Float32BufferAttribute(g.nor, 3)); b.setAttribute('uv', new THREE.Float32BufferAttribute(g.uv, 2)); b.setIndex(g.idx);
    out[k] = b;
  }
  return out;
}
