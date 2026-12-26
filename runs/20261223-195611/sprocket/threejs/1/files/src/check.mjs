// Topology check of the geometry for the nominal and a few changed parameter sets.
import { params } from './params.mjs';
import { buildSprocketGeometry } from './sprocket.mjs';
const variant = (f) => { const p = structuredClone(params); f(p); return p; };
const cases = {
  nominal: params, teeth15: variant((p) => { p.chain.teeth = 15; }), noPocket: variant((p) => { p.pocket.enabled = false; }),
  holes6: variant((p) => { p.holes.count = 6; p.holes.radius = 2; p.holes.chamferRadius = 2.3; }), thick: variant((p) => { p.plate.thickness = 7; p.boss.height = 11; }),
  spline12: variant((p) => { p.spline.count = 12; }),
};
for (const [name, p] of Object.entries(cases)) {
  const g = buildSprocketGeometry(p), a = g.attributes.position.array, n = g.attributes.normal.array, id = new Map(), ids = [];
  for (let i = 0; i < a.length; i += 3) { const k = [a[i], a[i + 1], a[i + 2]].map((v) => Math.round(v * 1e8)).join(); if (!id.has(k)) id.set(k, id.size); ids.push(id.get(k)); }
  const e = new Map(); let vol = 0, area = 0, badN = 0, nan = 0; for (const v of a) if (!Number.isFinite(v)) nan++;
  const ix = g.index.array;
  for (let t = 0; t < ix.length; t += 3) {
    const [i, j, k] = [ix[t], ix[t + 1], ix[t + 2]], V = (q) => [a[3 * q], a[3 * q + 1], a[3 * q + 2]].map((v) => v * 1000), A = V(i), B = V(j), C = V(k);
    const u = B.map((q, x) => q - A[x]), w = C.map((q, x) => q - A[x]), f = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]], l = Math.hypot(...f);
    vol += (f[0] * A[0] + f[1] * A[1] + f[2] * A[2]) / 6; area += l / 2;
    if (l > 1e-4) for (const q of [i, j, k]) if ((f[0] * n[3 * q] + f[1] * n[3 * q + 1] + f[2] * n[3 * q + 2]) / l < 0.8) badN++;
    for (const [p1, p2] of [[i, j], [j, k], [k, i]]) { const key = `${ids[p1]}_${ids[p2]}`; e.set(key, (e.get(key) ?? 0) + 1); }
  }
  let open = 0; for (const [k, c] of e) { const [x, y] = k.split('_'); if (e.get(`${y}_${x}`) !== c || c !== 1) open++; }
  console.log(name.padEnd(9), 'tris', ix.length / 3, 'open/non-manifold edges', open, 'NaN', nan, 'bad normals', badN, 'volume mm3', vol.toFixed(1), 'area mm2', area.toFixed(1));
}
