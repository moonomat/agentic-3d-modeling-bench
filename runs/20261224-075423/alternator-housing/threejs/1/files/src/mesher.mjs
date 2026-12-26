// Dual contouring of a solid (keeps sharp edges), run in parallel over slabs along Z.
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';
import os from 'node:os';
import { buildHousing } from './housing.mjs';

const B = 8, H = 0.01;
const gradient = (f, x, y, z, h, o) => { const a = f(x + h, y, z) - f(x - h, y, z), b = f(x, y + h, z) - f(x, y - h, z), c = f(x, y, z + h) - f(x, y, z - h), l = Math.hypot(a, b, c) || 1; o[0] = a / l; o[1] = b / l; o[2] = c / l; return o; };

// minimise sum (n.(v-p))^2 around the mass point, ignoring weak directions (Jacobi eigen solver)
function solveQEF(N, D, n, out) {
  let a = 0, b = 0, c = 0, d = 0, e = 0, f = 0, r0 = 0, r1 = 0, r2 = 0;
  for (let i = 0; i < n; i++) { const x = N[3 * i], y = N[3 * i + 1], z = N[3 * i + 2], q = D[i]; a += x * x; b += x * y; c += x * z; d += y * y; e += y * z; f += z * z; r0 += x * q; r1 += y * q; r2 += z * q; }
  const A = [[a, b, c], [b, d, e], [c, e, f]], V = [[1, 0, 0], [0, 1, 0], [0, 0, 1]];
  for (let s = 0; s < 8; s++) for (const [p, q] of [[0, 1], [0, 2], [1, 2]]) { if (Math.abs(A[p][q]) < 1e-12) continue;
    const t0 = (A[q][q] - A[p][p]) / (2 * A[p][q]), t = Math.sign(t0 || 1) / (Math.abs(t0) + Math.hypot(1, t0)), co = 1 / Math.hypot(1, t), si = t * co;
    for (let k = 0; k < 3; k++) { const u = A[k][p], v = A[k][q]; A[k][p] = co * u - si * v; A[k][q] = si * u + co * v; }
    for (let k = 0; k < 3; k++) { const u = A[p][k], v = A[q][k]; A[p][k] = co * u - si * v; A[q][k] = si * u + co * v; }
    for (let k = 0; k < 3; k++) { const u = V[k][p], v = V[k][q]; V[k][p] = co * u - si * v; V[k][q] = si * u + co * v; } }
  out[0] = out[1] = out[2] = 0; const m = Math.max(A[0][0], A[1][1], A[2][2]) * 0.03;
  for (let k = 0; k < 3; k++) if (A[k][k] > m) { const w = (V[0][k] * r0 + V[1][k] * r1 + V[2][k] * r2) / A[k][k]; for (let j = 0; j < 3; j++) out[j] += V[j][k] * w; }
}

if (!isMainThread && workerData.job === 'surface') {
  const { solid: f, bounds } = buildHousing(), { cell: s, nx, ny, nz } = workerData, [ox, oy, oz] = bounds.min;
  const sx = nx * B + 1, sy = ny * B + 1, sz = B + 1, val = new Float64Array(sx * sy * sz);
  const id = (i, j, k) => i + nx * B * (j + ny * B * k);
  const N = new Float64Array(36), D = new Float64Array(12), g = [0, 0, 0], q = [0, 0, 0], Q = new Float64Array(36);
  const C = [[0, 0, 0], [1, 0, 0], [0, 1, 0], [1, 1, 0], [0, 0, 1], [1, 0, 1], [0, 1, 1], [1, 1, 1]], E = [[0, 1], [2, 3], [4, 5], [6, 7], [0, 2], [1, 3], [4, 6], [5, 7], [0, 4], [1, 5], [2, 6], [3, 7]];
  parentPort.on('message', bk => {
    if (bk < 0) return parentPort.close();
    const vid = [], vpos = [], quads = [], h = s * B / 2, edges = new Map();
    const active = [];
    const scan = (i0, j0, n) => { // quadtree over the slab: skip regions far from the surface
      if (i0 >= nx || j0 >= ny) return;
      // 1.5: draft and fillets make the field slightly steeper than a true distance
      const c = f(ox + (i0 + n / 2) * B * s, oy + (j0 + n / 2) * B * s, oz + (bk + .5) * B * s);
      if (Math.abs(c) > 1.5 * Math.hypot(n * h, n * h, h) + s) return; if (n === 1) return void active.push([i0, j0]);
      n /= 2; scan(i0, j0, n); scan(i0 + n, j0, n); scan(i0, j0 + n, n); scan(i0 + n, j0 + n, n); };
    for (let j = 0; j < ny; j += 4) for (let i = 0; i < nx; i += 4) scan(i, j, 4);
    val.fill(NaN); const at = (i, j, k) => { const o = i + sx * (j + sy * k); let v = val[o]; if (v !== v) v = val[o] = f(ox + i * s, oy + j * s, oz + (bk * B + k) * s) || 1e-9; return v; };
    for (const [bi, bj] of active) for (let k = 0; k < B; k++) for (let j = bj * B; j < bj * B + B; j++) for (let i = bi * B; i < bi * B + B; i++) {
      const v = C.map(c => at(i + c[0], j + c[1], k + c[2])); let mask = 0; for (let c = 0; c < 8; c++) if (v[c] < 0) mask |= 1 << c; if (mask === 0 || mask === 255) continue;
      let n = 0, mx = 0, my = 0, mz = 0; const gk = bk * B + k;
      for (const [a, b] of E) { if ((v[a] < 0) === (v[b] < 0)) continue;
        const ax = a < b ? (b ^ a) : 0, ca = C[a], key = (i + ca[0] + sx * (j + ca[1] + sy * (k + ca[2]))) * 3 + (ax === 1 ? 0 : ax === 2 ? 1 : 2); let e = edges.get(key);
        if (!e) { const px = ox + (i + ca[0]) * s, py = oy + (j + ca[1]) * s, pz = oz + (gk + ca[2]) * s, dx = ax === 1 ? s : 0, dy = ax === 2 ? s : 0, dz = ax === 4 ? s : 0;
          let t0 = 0, t1 = 1, f0 = v[a], f1 = v[b], t = 0; for (let it = 0; it < 7; it++) { t = it & 1 ? (t0 + t1) / 2 : t0 + (t1 - t0) * f0 / (f0 - f1); const ft = f(px + dx * t, py + dy * t, pz + dz * t); if (Math.abs(ft) < 1e-5) break; if ((ft < 0) === (f0 < 0)) { t0 = t; f0 = ft; } else { t1 = t; f1 = ft; } }
          const X = px + dx * t, Y = py + dy * t, Z = pz + dz * t; gradient(f, X, Y, Z, H, g); e = [X, Y, Z, g[0], g[1], g[2]]; edges.set(key, e); }
        Q[3 * n] = e[0]; Q[3 * n + 1] = e[1]; Q[3 * n + 2] = e[2]; N[3 * n] = e[3]; N[3 * n + 1] = e[4]; N[3 * n + 2] = e[5]; mx += e[0]; my += e[1]; mz += e[2]; n++; }
      mx /= n; my /= n; mz /= n; for (let c = 0; c < n; c++) D[c] = N[3 * c] * (Q[3 * c] - mx) + N[3 * c + 1] * (Q[3 * c + 1] - my) + N[3 * c + 2] * (Q[3 * c + 2] - mz);
      solveQEF(N, D, n, q); const lx = ox + i * s, ly = oy + j * s, lz = oz + gk * s, cl = (w, l) => Math.max(l - 0.05 * s, Math.min(l + 1.05 * s, w));
      let vx = cl(mx + q[0], lx), vy = cl(my + q[1], ly), vz = cl(mz + q[2], lz);
      for (let it = 0; it < 3; it++) { const e = f(vx, vy, vz); if (Math.abs(e) < 5e-4) break; gradient(f, vx, vy, vz, H, g); vx = cl(vx - g[0] * e, lx); vy = cl(vy - g[1] * e, ly); vz = cl(vz - g[2] * e, lz); } // settle on the exact surface
      vid.push(id(i, j, gk)); vpos.push(vx, vy, vz);
      const o = v[0] < 0; // quads around the three edges leaving corner 0
      if (j && gk && o !== (v[1] < 0)) quads.push(...(o ? [id(i, j - 1, gk - 1), id(i, j, gk - 1), id(i, j, gk), id(i, j - 1, gk)] : [id(i, j - 1, gk - 1), id(i, j - 1, gk), id(i, j, gk), id(i, j, gk - 1)]));
      if (i && gk && o !== (v[2] < 0)) quads.push(...(o ? [id(i - 1, j, gk - 1), id(i - 1, j, gk), id(i, j, gk), id(i, j, gk - 1)] : [id(i - 1, j, gk - 1), id(i, j, gk - 1), id(i, j, gk), id(i - 1, j, gk)]));
      if (i && j && o !== (v[4] < 0)) quads.push(...(o ? [id(i - 1, j - 1, gk), id(i, j - 1, gk), id(i, j, gk), id(i - 1, j, gk)] : [id(i - 1, j - 1, gk), id(i - 1, j, gk), id(i, j, gk), id(i, j - 1, gk)]));
    }
    parentPort.postMessage({ bk, vid: Float64Array.from(vid), vpos: Float64Array.from(vpos), quads: Float64Array.from(quads) });
  });
}
if (!isMainThread && workerData.job === 'normals') {
  const { solid: f } = buildHousing(), { pos } = workerData, g = [0, 0, 0];
  parentPort.on('message', ([a, b]) => { if (a < 0) return parentPort.close(); const nor = new Float32Array((b - a) * 3); for (let i = a; i < b; i++) { gradient(f, pos[3 * i], pos[3 * i + 1], pos[3 * i + 2], 0.05, g); nor.set(g, (i - a) * 3); } parentPort.postMessage({ a, nor }); });
}
if (!isMainThread && workerData.job === 'shade') {
  // per-corner normals from the exact surface, plus machined/cast classification
  const { solid: f, isMachined } = buildHousing(), { pos, idx } = workerData, g = [0, 0, 0];
  parentPort.on('message', ([a, b]) => {
    if (a < 0) return parentPort.close(); const nor = new Float32Array((b - a) * 9), mat = new Uint8Array(b - a);
    for (let t = a; t < b; t++) { const v = [0, 1, 2].map(c => idx[3 * t + c] * 3), c = [0, 1, 2].map(k => (pos[v[0] + k] + pos[v[1] + k] + pos[v[2] + k]) / 3);
      const ux = pos[v[1]] - pos[v[0]], uy = pos[v[1] + 1] - pos[v[0] + 1], uz = pos[v[1] + 2] - pos[v[0] + 2], wx = pos[v[2]] - pos[v[0]], wy = pos[v[2] + 1] - pos[v[0] + 1], wz = pos[v[2] + 2] - pos[v[0] + 2];
      let F = [uy * wz - uz * wy, uz * wx - ux * wz, ux * wy - uy * wx]; const l = Math.hypot(...F) || 1; F = F.map(q => q / l);
      const sliver = l / Math.max(ux * ux + uy * uy + uz * uz, wx * wx + wy * wy + wz * wz, (ux - wx) ** 2 + (uy - wy) ** 2 + (uz - wz) ** 2) ** .5 < 0.12; // face normal not reliable
      for (let e = 0; e < 3; e++) { const p = [0, 1, 2].map(k => pos[v[e] + k]), L = Math.hypot(c[0] - p[0], c[1] - p[1], c[2] - p[2]) || 1, w = Math.min(0.3, L * .3) / L;
        let X = p.map((q, k) => q + (c[k] - q) * w); const d = f(...X); X = X.map((q, k) => q - F[k] * Math.max(-.1, Math.min(.1, d)));
        gradient(f, X[0], X[1], X[2], 0.012, g); const ok = sliver || g[0] * F[0] + g[1] * F[1] + g[2] * F[2] > 0.75, o = ((t - a) * 3 + e) * 3; nor[o] = ok ? g[0] : F[0]; nor[o + 1] = ok ? g[1] : F[1]; nor[o + 2] = ok ? g[2] : F[2]; }
      mat[t - a] = isMachined(c[0], c[1], c[2], F) ? 1 : 0; }
    parentPort.postMessage({ a, nor, mat });
  });
}

function pool(job, data, tasks, onResult) {
  return new Promise((done, fail) => { let next = 0, left = tasks.length; const n = Math.min(tasks.length, Math.max(1, os.cpus().length - 3));
    for (let i = 0; i < n; i++) { const w = new Worker(new URL(import.meta.url), { workerData: { job, ...data } }), feed = () => w.postMessage(next < tasks.length ? tasks[next++] : job === 'surface' ? -1 : [-1]);
      w.on('error', fail); w.on('message', m => { onResult(m); if (!--left) done(); feed(); }); feed(); } });
}

export async function contour(cell) {
  const { solid, bounds } = buildHousing(), [nx, ny, nz] = [0, 1, 2].map(k => Math.ceil((bounds.max[k] - bounds.min[k]) / (cell * B))), R = [];
  await pool('surface', { cell, nx, ny, nz }, [...Array(nz).keys()], m => R[m.bk] = m);
  const map = new Map(), pos = []; for (const m of R) for (let i = 0; i < m.vid.length; i++) { map.set(m.vid[i], pos.length / 3); pos.push(m.vpos[3 * i], m.vpos[3 * i + 1], m.vpos[3 * i + 2]); }
  const idx = [], mid = (a, b) => Math.abs(solid((pos[3 * a] + pos[3 * b]) / 2, (pos[3 * a + 1] + pos[3 * b + 1]) / 2, (pos[3 * a + 2] + pos[3 * b + 2]) / 2));
  for (const m of R) for (let i = 0; i < m.quads.length; i += 4) { const [a, b, c, d] = [0, 1, 2, 3].map(k => map.get(m.quads[i + k])); if (d === undefined || a === undefined || b === undefined || c === undefined) continue; if (mid(a, c) <= mid(b, d)) idx.push(a, b, c, a, c, d); else idx.push(a, b, d, b, c, d); }
  return { pos: Float32Array.from(pos), idx: Uint32Array.from(idx) };
}
export async function vertexNormals(pos) {
  const n = pos.length / 3, nor = new Float32Array(n * 3), tasks = []; for (let a = 0; a < n; a += 10000) tasks.push([a, Math.min(n, a + 10000)]);
  await pool('normals', { pos }, tasks, m => nor.set(m.nor, m.a * 3)); return nor;
}
export async function shade(pos, idx) {
  const n = idx.length / 3, nor = new Float32Array(n * 9), mat = new Uint8Array(n), tasks = []; for (let a = 0; a < n; a += 4000) tasks.push([a, Math.min(n, a + 4000)]);
  await pool('shade', { pos, idx }, tasks, m => { nor.set(m.nor, m.a * 9); mat.set(m.mat, m.a); }); return { nor, mat };
}
