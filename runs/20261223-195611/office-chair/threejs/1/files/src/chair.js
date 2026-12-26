// Mid-back leather office chair, built entirely from the dimensions in params.js
import * as THREE from 'three';
import { P as DEFAULTS } from './params.js';
import { V, lerp, clamp, smooth, spline, range, cosRange, grid, solid, merge, mirrorX, lathe, tube, extrudeX, smoothClosed, smoothOpen, roundBox, place, resample, noise } from './geo.js';
import * as TEX from './textures.js';

const TAU = Math.PI * 2, DEG = Math.PI / 180;
const flipX = (g) => mirrorX(g);
function orient(g) { // make closed surfaces face outwards
  const p = g.attributes.position, ix = g.index, a = V(), b = V(), c = V(); let vol = 0;
  for (let i = 0; i < ix.count; i += 3) { a.fromBufferAttribute(p, ix.getX(i)); b.fromBufferAttribute(p, ix.getX(i + 1)); c.fromBufferAttribute(p, ix.getX(i + 2)); vol += a.dot(b.cross(c)); }
  if (vol < 0) { for (let i = 0; i < ix.count; i += 3) { const t = ix.getX(i); ix.setX(i, ix.getX(i + 1)); ix.setX(i + 1, t); } const n = g.attributes.normal; for (let i = 0; i < n.count; i++) n.setXYZ(i, -n.getX(i), -n.getY(i), -n.getZ(i)); }
  return g;
}

export function buildChair(P = DEFAULTS) {
  const F = P.finish, parts = [];
  const add = (group, name, mat, geo) => parts.push({ group, name, mat, geo });
  const thread = [], pipes = [];

  // ------------------------------------------------------------------ stitches
  const ST = P.stitch;
  function stitch(path, sides = [1]) { // path: [{p,n}]
    for (const q of resample(path, ST.pitch)) {
      const X = q.t.clone(), Y = q.n.clone().sub(X.clone().multiplyScalar(q.n.dot(X))).normalize(), Z = X.clone().cross(Y);
      const g = new THREE.OctahedronGeometry(1, 0).scale(ST.length / 2, ST.height, ST.width / 2); g.deleteAttribute('uv');
      const h = place(g, q.p.clone().addScaledVector(Y, ST.height * 0.25), X, Y, Z);
      for (const s of sides) thread.push(s > 0 ? h : mirrorXraw(h));
    }
  }
  const mirrorXraw = (g) => { const h = g.clone(), p = h.attributes.position, n = h.attributes.normal; for (let i = 0; i < p.count; i += 3) { for (const a of [p, n]) { const u = [a.getX(i), a.getY(i), a.getZ(i)], v = [a.getX(i + 1), a.getY(i + 1), a.getZ(i + 1)], w = [a.getX(i + 2), a.getY(i + 2), a.getZ(i + 2)]; a.setXYZ(i, -v[0], v[1], v[2]); a.setXYZ(i + 1, -u[0], u[1], u[2]); a.setXYZ(i + 2, -w[0], w[1], w[2]); } } return h; };
  const pipe = (pts, r = P.piping.radius) => { const g = orient(tube(pts, r, 10)); pipes.push(g, flipX(g)); };

  // ------------------------------------------------------------------ cushions
  function cushion(def, seed) {
    const sp = spline(def.rows.map((r) => [...r.M, ...r.S, ...r.E, r.b]), [0, 1, 6, 7]);
    const at = (t) => { const q = sp(t); return { M: V(0, q[0], q[1]), S: V(q[2], q[3], q[4]), E: V(q[5], q[6], q[7]), b: Math.max(0, q[8]) }; };
    const nrm = (t) => { const e = 2e-3, a = at(clamp(t - e)), b = at(clamp(t + e)); const d = b.S.clone().add(b.E).sub(a.S).sub(a.E); d.x = 0; d.normalize(); return V(0, d.z, -d.y); };
    const soft = (p, n, w) => p.addScaledVector(n, w * (0.1 * noise(p.x * 0.16 + seed, p.y * 0.16, p.z * 0.16) + 0.012 * noise(p.x * 0.6 + seed, p.y * 0.35, p.z * 0.35)));
    const centre = (u, t) => { // u in [-1,1], fuller than a circle so the panel stays flat and drops into the seams
      const { M, S } = at(t), a = Math.sqrt(Math.max(0, 1 - Math.abs(u) ** 3.6));
      const p = V(u * S.x, lerp(S.y, M.y, a), lerp(S.z, M.z, a)); return soft(p, nrm(t), a);
    };
    const side = (u, t) => {
      const { S, E, b } = at(t), n = nrm(t), a = Math.pow(Math.max(0, 1 - Math.abs(2 * u - 1) ** 3), 0.5);
      const p = S.clone().lerp(E, u).addScaledVector(n, b * a);
      // gathers where the leather is pulled into the edge seam
      const s = t * 34 + seed, g = 0.055 * Math.sin(s * 2.3 + 2 * noise(s * 0.5, seed, 0)) * (0.5 + 0.5 * noise(s * 0.23, 3, seed)) * Math.exp(-((1 - u) ** 2) / 0.02) * a;
      return soft(p.addScaledVector(n, g), n, a);
    };
    const vs = range(96), geo = [grid(centre, cosRange(44, 1).map((t) => t * 2 - 1), vs, { flip: true })];
    const sg = grid(side, cosRange(26, 1), vs, { flip: true }); geo.push(sg, flipX(sg));
    return { at, nrm, side, centre, geo, vs };
  }
  const surfNormal = (fn, u, t) => { const e = 4e-3, a = fn(Math.min(1, u + e), t).sub(fn(u - e, t)), b = fn(u, Math.min(1, t + e)).sub(fn(u, Math.max(0, t - e))); return b.cross(a).normalize(); };
  function edgeStitch(c, inset, t0 = 0.04, t1 = 0.96) {
    stitch(range(160).map((k) => { const t = lerp(t0, t1, k), { S, E } = c.at(t), u = 1 - inset / S.distanceTo(E); return { p: c.side(u, t), n: surfNormal(c.side, u, t) }; }), [1, -1]);
  }
  // hem that folds back behind a free-standing edge (head wings, seat front)
  function lining(c, inset) {
    const sect = [[0, 0], [0.12, 0.35], [0.22, 0.95], [0.5, 1.1], [inset, 1.35], [inset + 0.25, 2.2], [inset + 0.4, 3.6]];
    const fn = (w, t) => { const { E } = c.at(t), k = Math.min(1, t / 0.1, (1 - t) / 0.1), [x, d] = sect[Math.round(w)]; return V(E.x - x, E.y, E.z).addScaledVector(c.nrm(t), -d * k); };
    const g = grid(fn, sect.map((_, i) => i), c.vs, { flip: true });
    pipe(range(110).map((t) => fn(2, t)), 0.13);
    stitch(range(160).map((k) => { const t = lerp(0.06, 0.94, k); const p = fn(1, t).lerp(fn(2, t), 0.55); p.x += 0.02; return { p, n: V(1, 0, 0) }; }), [1, -1]);
    return [g, flipX(g)];
  }
  // sewn strip that joins a pad edge to the body below it
  function gusset(c, target, bulge = 0.22) {
    const fn = (w, t) => { const { E } = c.at(t), T = target(t, E), p = E.clone().lerp(T, w); const L = Math.min(1, E.distanceTo(T) / 2); p.x += bulge * L * Math.sin(Math.PI * clamp(w / 0.58)) * (w < 0.58 ? 1 : 0) + 0.12 * L * Math.sin(Math.PI * clamp((w - 0.58) / 0.42)); return p; };
    const g = grid(fn, [0, .06, .14, .25, .36, .46, .54, .58, .62, .7, .8, .9, 1], c.vs, { flip: true });
    pipe(range(110).map((t) => fn(0.58, t)), 0.15);
    for (const w of [0.3, 0.8]) stitch(range(160).map((k) => { const t = lerp(0.1, 0.92, k); return { p: fn(w, t), n: V(1, 0, 0) }; }), [1, -1]);
    return [g, flipX(g)];
  }
  const edgePipe = (c, t0 = 0, t1 = 1) => pipe(range(120).map((k) => c.at(lerp(t0, t1, k)).E));

  // ------------------------------------------------------------------ backrest shell
  const SH = P.shell, shS = spline(SH.rows.map((r) => [r.yS, r.yC, r.hw, r.zF, r.zR, r.bow]), [0, 2]);
  const shRow = (v) => { const [yS, yC, hw, zF, zR, bow] = shS(v); return { yS, yC, hw, zF, zR, bow, rc: Math.min(SH.cornerR, (zF - zR) * 0.48) }; };
  const shWarp = (r, x, z) => { const s = Math.min(1, Math.abs(x) / r.hw); return V(x, lerp(r.yC, r.yS, s * s), z - r.bow * (1 - s * s)); };
  const half = []; // section descriptors, rear centre -> side -> front centre
  for (const s of [0, .12, .24, .36, .48, .6, .7, .8, .88, .95]) half.push((r) => [s * (r.hw - r.rc), r.zR]);
  for (let k = 0; k <= 6; k++) half.push((r) => { const a = k / 6 * Math.PI / 2; return [r.hw - r.rc + r.rc * Math.sin(a), r.zR + r.rc - r.rc * Math.cos(a)]; });
  for (const s of [.25, .5, .75]) half.push((r) => [r.hw + 0.18 * Math.sin(Math.PI * s), lerp(r.zR + r.rc, r.zF - r.rc, s)]);
  for (let k = 0; k <= 5; k++) half.push((r) => { const a = k / 5 * Math.PI / 2; return [r.hw - r.rc + r.rc * Math.cos(a), r.zF - r.rc + r.rc * Math.sin(a)]; });
  for (const s of [.8, .5, .2, 0]) half.push((r) => [s * (r.hw - r.rc), r.zF]);
  const ring = [...half.map((f, i) => [f, 1]), ...half.slice(0, -1).reverse().map((f) => [f, -1])];
  const shVs = [-1, ...range(70), 2];
  const shell = grid((i, v) => { const cap = v < 0 || v > 1, r = shRow(clamp(v)), [f, s] = ring[i]; let [x, z] = f(r); if (cap) z = lerp(z, (r.zF + r.zR) / 2, 0.93); const p = shWarp(r, x * s, z); if (cap) p.y += v < 0 ? -0.35 : 0.3; return p; }, ring.map((_, i) => i), shVs);
  add('Backrest', 'BackShell', 'leather', orient(shell));
  const shV = (x, y) => { let a = 0, b = 1; for (let i = 0; i < 40; i++) { const m = (a + b) / 2, r = shRow(m); (shWarp(r, Math.min(Math.abs(x), r.hw), 0).y < y) ? a = m : b = m; } return (a + b) / 2; };
  const rearPt = (x, y) => { const v = shV(x, y), r = shRow(v), ax = Math.min(Math.abs(x), r.hw), d = ax - (r.hw - r.rc); let z = r.zR; if (d > 0) z += r.rc - Math.sqrt(Math.max(0, r.rc ** 2 - d * d)); return shWarp(r, Math.sign(x || 1) * ax, z); };
  const rearN = (x, y) => { const e = 0.05, a = rearPt(x - e, y).sub(rearPt(x + e, y)), b = rearPt(x, y + e).sub(rearPt(x, y - e)); return a.cross(b).normalize(); };
  // rear panel seam (sides + top) and the zip below it
  const rearSeam = range(90).map((k) => { const y = lerp(SH.zipTop + 0.4, 93.4, k), hw = shRow(shV(22, y)).hw, x = hw - lerp(0.4, SH.seamInset, smooth(SH.zipTop, 74, y)); return { p: rearPt(x, y), n: rearN(x, y) }; });
  stitch(rearSeam, [1, -1]); pipe(rearSeam.map((q) => q.p.clone().addScaledVector(q.n, -0.05).add(V(0.16, 0, 0))), 0.09);
  const sideSeam = range(120).map((k) => { const v = lerp(0.12, 0.965, k), r = shRow(v), z = Math.max(r.zF - r.rc - 0.1, (r.zF + r.zR) / 2), p = shWarp(r, r.hw, z); p.x += 0.06; return { p, n: V(1, 0, 0) }; });
  stitch(sideSeam, [1, -1]);
  // zipper
  const zp = smoothOpen(SH.zipPath.map(([x, y]) => [x, y, 0]), 120).map((q) => { const y = Math.max(q.y, 43.3); return { p: rearPt(q.x, y), n: rearN(Math.min(q.x, 22.4), Math.max(y, shRow(0.02).yC + 0.1)) }; });
  const zipHalf = zp.map((q) => ({ p: q.p, n: q.n })), zipFull = [...zipHalf, ...zipHalf.slice(0, -1).reverse().map((q) => ({ p: V(-q.p.x, q.p.y, q.p.z), n: V(-q.n.x, q.n.y, q.n.z) }))];
  const frame = zipFull.map((q, i) => { const t = zipFull[Math.min(i + 1, zipFull.length - 1)].p.clone().sub(zipFull[Math.max(i - 1, 0)].p).normalize(); return { ...q, b: q.n.clone().cross(t).normalize() }; });
  const tape = [[-0.46, -0.02], [-0.4, 0.05], [-0.16, 0.06], [0.16, 0.06], [0.4, 0.05], [0.46, -0.02]];
  let tg = grid((i, j) => { const q = frame[j], [a, h] = tape[i]; return q.p.clone().addScaledVector(q.b, a).addScaledVector(q.n, h); }, tape.map((_, i) => i), frame.map((_, i) => i));
  { const n = V().fromBufferAttribute(tg.attributes.normal, 3 + 6 * 30); if (n.dot(frame[30].n) < 0) tg = grid((i, j) => { const q = frame[j], [a, h] = tape[i]; return q.p.clone().addScaledVector(q.b, a).addScaledVector(q.n, h); }, tape.map((_, i) => i), frame.map((_, i) => i), { flip: true }); }
  add('Backrest', 'ZipTape', 'fabric', tg);
  const teeth = resample(zipFull, 0.17).map((q, i) => { const b = q.n.clone().cross(q.t).normalize(), g = new THREE.BoxGeometry(0.09, 0.09, 0.3); return place(g, q.p.clone().addScaledVector(q.n, 0.1).addScaledVector(b, i % 2 ? 0.07 : -0.07), q.t, q.n, q.t.clone().cross(q.n)); });
  add('Backrest', 'ZipTeeth', 'satin', solid(merge(teeth), 20));
  const sliders = []; for (const s of [-1, 1]) { const x = s * 0.95, o = rearPt(x, 43.75), n = rearN(x, 43.9); const X = V(1, 0, 0), Z = X.clone().cross(n).normalize(); for (const [w, h, d, up] of [[0.95, 0.5, 0.18, 0.2], [0.5, 0.3, 0.16, 0.36]]) sliders.push(place(roundBox(w, h, d, 0.12).rotateX(-Math.PI / 2), o.clone().addScaledVector(n, up), X, n, Z)); sliders.push(place(roundBox(1.0, 0.36, 0.09, 0.15).rotateX(-Math.PI / 2), o.clone().add(V(-s * 0.15, -0.1, 0)).addScaledVector(n, 0.46), X, n, Z)); }
  add('Backrest', 'ZipSliders', 'metalBlack', solid(merge(sliders.map((g) => { g.deleteAttribute('uv'); return g; })), 40));

  // ------------------------------------------------------------------ pads
  const head = cushion(P.headroll, 3.1), lum = cushion(P.lumbar, 7.7), sr = cushion(P.seatRear, 12.3), sf = cushion(P.seatFront, 21.9);
  add('Backrest', 'HeadRoll', 'leather', merge([...head.geo, ...lining(head, P.headroll.edgeInset)]));
  edgePipe(head); edgeStitch(head, P.piping.stitchInset);
  const sideFront = (y) => { const r = shRow(shV(shRow(0.5).hw, clamp(y, 45.6, 93.5) )); return V(r.hw - 0.25, y, r.zF - 0.55); };
  add('Backrest', 'LumbarPad', 'leather', merge([...lum.geo, ...gusset(lum, (t, E) => { const q = sideFront(E.y); q.z = Math.min(q.z, E.z - 0.05); return q; })]));
  edgePipe(lum); edgeStitch(lum, P.piping.stitchInset, 0.08, 0.94);
  const SB = P.seatBox;
  add('Seat', 'SeatRearPad', 'leather', merge([...sr.geo, ...gusset(sr, (t, E) => V(SB.halfWidth - 0.15, Math.min(E.y - 0.05, 49.6), E.z))]));
  edgePipe(sr); edgeStitch(sr, P.piping.stitchInset, 0.08, 0.93);
  add('Seat', 'SeatFrontRoll', 'leather', merge([...sf.geo, ...lining(sf, P.seatFront.edgeInset)]));
  edgePipe(sf); edgeStitch(sf, P.piping.stitchInset, 0.08, 0.95);

  // ------------------------------------------------------------------ seat box
  {
    const W = SB.halfWidth, prof = smoothClosed(SB.profile, 110), n = prof.length, C = [4, 47.2];
    const N = prof.map((p, i) => { const a = prof[(i + n - 1) % n], b = prof[(i + 1) % n], dz = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dz, dy); return [-dy / l, dz / l]; });
    const sgn = N.reduce((s, q, i) => s + q[0] * (prof[i][0] - C[0]) + q[1] * (prof[i][1] - C[1]), 0) > 0 ? 1 : -1;
    const sag = (x, y) => -SB.bow * (1 - (x / W) ** 2) * (1 - smooth(43.9, 47.6, y));
    const xs = []; for (const c of [1, .8, .55, .3, .12, 0]) xs.push([-1, c]); const r = SB.edgeR;
    for (const a of [15, 35, 55, 75, 90]) xs.push([-W + r - r * Math.cos(a * DEG), 0, r * (1 - Math.sin(a * DEG))]);
    for (const s of [-.8, -.6, -.4, -.2, 0, .2, .4, .6, .8]) xs.push([s * (W - r), 0, 0]);
    for (const a of [90, 75, 55, 35, 15]) xs.push([W - r + r * Math.cos(a * DEG), 0, r * (1 - Math.sin(a * DEG))]);
    for (const c of [0, .12, .3, .55, .8, 1]) xs.push([1, c]);
    const fn = (i, j) => { const p = prof[i % n], m = N[i % n], s = xs[j]; if (s.length === 3) { const [x, , d] = s; return V(x, p[1] - sgn * m[1] * d + sag(x, p[1]), p[0] - sgn * m[0] * d); } const c = s[1], z = p[0] - sgn * m[0] * r, y = p[1] - sgn * m[1] * r; return V(s[0] * (W + SB.sidePuff * Math.sqrt(1 - (1 - c) ** 2)), lerp(y, C[1], c * 0.98), lerp(z, C[0], c * 0.98)); };
    add('Seat', 'SeatBox', 'leather', orient(grid(fn, Array.from({ length: n + 1 }, (_, i) => i), xs.map((_, i) => i))));
    // top-stitch following the front edge of the side panel, plus the rear corner seam
    const loop = prof.map((p, i) => ({ p: V(W + 0.13, p[1] - sgn * N[i][1] * 1.25, p[0] - sgn * N[i][0] * 1.25), n: V(1, 0, 0) })).filter((q) => q.p.y > 45.0 && q.p.z > 6);
    loop.sort((a, b) => Math.atan2(a.p.y - 46, a.p.z - 14) - Math.atan2(b.p.y - 46, b.p.z - 14)); stitch(loop, [1, -1]);
    stitch(range(10).map((k) => ({ p: V(W + 0.1, lerp(44.6, 48.6, k), -14.2), n: V(1, 0, 0) })), [1, -1]);
    const B = SB.board, bw = W - B.inset, g = new THREE.BoxGeometry(2 * bw, B.thick, B.zMax - B.zMin, 36, 2, 24).toNonIndexed(), p = g.attributes.position;
    for (let i = 0; i < p.count; i++) { let x = p.getX(i), y = p.getY(i), z = p.getZ(i); const low = 0.5 - y / B.thick, cz = 1 - 0.012 * low; const edge = Math.max(0, Math.abs(x) - bw + 3) / 3, ez = Math.max(0, Math.abs(z) - (B.zMax - B.zMin) / 2 + 3) / 3; if (edge * ez > 0 && edge + ez > 1.2) { x *= 0.985; z *= 0.985; } p.setXYZ(i, x * cz, B.ySide - B.thick / 2 + y - SB.bow * (1 - (x / W) ** 2) + 0.06 * noise(x * 0.5, 1, z * 0.5) * low, z * cz + (B.zMax + B.zMin) / 2); }
    add('Seat', 'SeatUnderside', 'fabric', solid(g, 40));
  }
  add('Seat', 'Piping', 'leather', merge(pipes));

  // ------------------------------------------------------------------ arms
  {
    const A = P.arm, sp = spline(A.strap.map((s) => [...s.o, ...s.i, ...s.x]), [0, 1, 2, 3]);
    const sec = []; // rounded rectangle, unit descriptors: [cornerX, cornerB, angle]
    for (const [cx, cb, a0] of [[1, 1, 0], [-1, 1, 90], [-1, -1, 180], [1, -1, 270]]) { for (const a of [0, 30, 60, 90]) sec.push([cx, cb, (a0 + a) * DEG]); if (cb === 1 && cx === 1) for (const s of [.6, .2, -.2, -.6]) sec.push([s, 2, 0]); }
    sec.push(sec[0]);
    const strapPt = (k, t, shrink = 0) => {
      const [oz, oy, iz, iy, x0, x1] = sp(t), O = V(0, oy, oz), I = V(0, iy, iz), B = O.clone().sub(I), h = B.length() / 2, r = A.edgeR; B.normalize();
      const w = (x1 - x0) / 2, m = O.clone().add(I).multiplyScalar(0.5); m.x = (x0 + x1) / 2; const [cx, cb, a] = sec[k], q = shrink;
      let px, pb; if (cb === 2) { px = cx * (w - r - q); pb = h - q + A.crown * (1 - cx * cx); } else { px = cx * (w - r - q) + r * Math.cos(a); pb = cb * (h - r - q) + r * Math.sin(a); }
      if (q > 0.3) { px *= 0.6; pb *= 0.6; } return m.add(V(px, 0, 0)).addScaledVector(B, pb);
    };
    const T = (t) => { const a = sp(clamp(t - 1e-3)), b = sp(clamp(t + 1e-3)); return V(0, b[1] + b[3] - a[1] - a[3], b[0] + b[2] - a[0] - a[2]).normalize(); };
    const rows = [[0, .32, .3], [0, .31, .3], [0, .1, .2], [0, 0, 0.0], ...range(110).slice(1, -1).map((t) => [t, 0, 0]), [1, 0, 0], [1, .1, .2], [1, .31, .3], [1, .32, .3]];
    const strap = grid((k, j) => { const [t, q, e] = rows[j]; let p = strapPt(k, t, Math.min(q, 0.3)); if (j === 0 || j === rows.length - 1) { const c = V(0, 0, 0); for (let i = 0; i < sec.length - 1; i++) c.add(strapPt(i, t, 0.3)); p = c.multiplyScalar(1 / (sec.length - 1)).lerp(p, 0.02); } return p.addScaledVector(T(t), t === 0 ? -e : e); }, sec.map((_, i) => i), rows.map((_, i) => i));
    const br = A.bracket, plate = extrudeX(smoothClosed(br.outline, 130), br.x[0], br.x[1], br.bevel);
    const frame = merge([orient(strap), plate]);
    add('ArmRight', 'ArmFrame_R', 'plastic', frame); add('ArmLeft', 'ArmFrame_L', 'plastic', flipX(frame));
    const screwY = lathe([[1.28, 0], [1.28, 0.1], [1.2, 0.15], [1.08, 0.15], [1.04, 0.05], [A.screwR, 0.05], [A.screwR, 0.27], [0.9, 0.36], [0.55, 0.4], [0, 0.41]], 40, 40);
    const screws = merge(A.screws.map(([z, y]) => place(screwY, V(br.x[1] - 0.02, y, z), V(0, 0, 1), V(1, 0, 0), V(0, 1, 0))));
    add('ArmRight', 'ArmScrewCaps_R', 'satin', screws); add('ArmLeft', 'ArmScrewCaps_L', 'satin', flipX(screws));
    // soft pad
    const D = A.pad, keyT = (s) => { const i = Math.min(Math.floor(s), sp.keys.length - 2); return lerp(sp.keys[i], sp.keys[i + 1], s - i); };
    const hs = spline(D.rows.map((r) => [keyT(r.s), r.h]), [0]), O = (t) => { const q = sp(t); return V(0, q[1], q[0]); };
    const N = 90, t0 = keyT(D.rows[0].s), t1 = keyT(D.rows.at(-1).s), pts = range(N).map((k) => O(lerp(t0, t1, k))), L = [0]; for (let i = 1; i <= N; i++) L.push(L[i - 1] + pts[i].distanceTo(pts[i - 1])); const tot = L[N];
    const at = (s) => { let i = 0; while (i < N - 1 && L[i + 1] < s) i++; const f = (s - L[i]) / (L[i + 1] - L[i]); return lerp(t0, t1, (i + f) / N); };
    const hAt = (t) => { let a = 0, b = 1; for (let i = 0; i < 30; i++) { const m = (a + b) / 2; hs(m)[0] < t ? a = m : b = m; } return hs(a)[1]; };
    const ds = [0, .03, .1, .22, .4, .65, .95, 1.3, 1.7, 2.1, 2.6], vs = [...ds, ...range(44).slice(1, -1).map((k) => lerp(2.6, tot - 2.6, k)), ...ds.map((d) => tot - d).reverse()];
    const pad = grid((a, s) => {
      const t = at(clamp(s, 0, tot)), e = 2e-3, tan = O(clamp(t + e)).sub(O(clamp(t - e))).normalize(), n = V(0, -tan.z, tan.y).multiplyScalar(-Math.sign(tan.z) * (tan.z ? 1 : 1)); if (n.y < 0) n.negate(); if (s < 3 && n.z < 0) n.negate();
      const nose = clamp(s / D.noseLen), tail = clamp((tot - s) / D.tailLen), f = Math.sqrt(1 - (1 - nose) ** 2.2) * Math.sqrt(1 - (1 - tail) ** 2.2);
      const h = Math.max(1e-3, hAt(t) * Math.pow(f, 0.75)), w = Math.max(1e-3, D.halfWidth * f), c = Math.cos(a), si = Math.sin(a), up = si >= 0;
      const x = Math.sign(c) * Math.abs(c) ** (up ? 0.85 : 0.5) * w, y = (up ? 0.36 + 0.64 * si ** 0.8 : 0.36 - 0.4 * (-si) ** 0.5) * h + 0.05 * (1 - f);
      const p = O(t).addScaledVector(n, y); p.x = D.xMid + x; const q = 0.05 * noise(p.x * 0.4, p.y * 0.4, p.z * 0.3) * f; return p.addScaledVector(n, q);
    }, range(40).map((k) => k * TAU), vs);
    add('ArmRight', 'ArmPad_R', 'leather', orient(pad)); add('ArmLeft', 'ArmPad_L', 'leather', flipX(pad));
  }

  // ------------------------------------------------------------------ tilt mechanism
  {
    const M = P.mech, pl = extrudeX(M.plate, M.plateX - M.plateT / 2, M.plateX + M.plateT / 2, 0.06, 24), box = (w, h, d, r, x, y, z) => solid(roundBox(w, h, d, r).translate(x, y, z), 35);
    const T = M.tray, list = [pl, flipX(pl), box(2 * T.halfWidth, T.y[1] - T.y[0], T.z[1] - T.z[0], T.r, 0, (T.y[0] + T.y[1]) / 2, (T.z[0] + T.z[1]) / 2)];
    const fl = M.flange, fg = new THREE.BoxGeometry(2 * fl.halfWidth, fl.y[1] - fl.y[0], fl.z[1] - fl.z[0]).translate(0, (fl.y[0] + fl.y[1]) / 2, (fl.z[0] + fl.z[1]) / 2); list.push(solid(fg, 30));
    const side = (g, x, y, z, s) => place(g, V(x, y, z), V(0, 0, s), V(s, 0, 0), V(0, 1, 0));
    list.push(lathe(M.cone, 48, 28));
    const shaft = lathe([[0, -M.plateX], [0.42, -M.plateX], [0.42, M.plateX], [0, M.plateX]], 20); for (const [z, y] of M.pivots) list.push(side(shaft, 0, y, z, 1));
    const under = lathe([[0, -0.32], [0.42, -0.3], [0.5, -0.22], [0.5, 0.0], [0.72, 0.0], [0.72, 0.1], [0, 0.1]], 24);
    for (const [x, z] of M.bolts) for (const s of [-1, 1]) list.push(under.clone().translate(s * x, fl.y[0] - 0.1, z));
    add('Mechanism', 'TiltHousing', 'metalBlack', merge(list));
    const r = M.pivotR, ringG = lathe([[r, 0], [r, 0.22], [r - 0.08, 0.28], [r - 0.2, 0.28], [r - 0.26, 0.2], [r - 0.26, 0.05], [0, 0.05]], 32, 30), domeG = lathe([[r + 0.12, 0], [r + 0.12, 0.12], [r, 0.3], [r * 0.6, 0.45], [0, 0.5]], 32, 45);
    const xo = M.plateX + M.plateT / 2, piv = M.pivots.map(([z, y]) => side(ringG, xo, y, z, 1)); piv.push(side(domeG, -xo, M.pivots[0][1], M.pivots[0][0], -1));
    add('Mechanism', 'PivotRivets', 'steel', merge(piv));
    // tension knob
    const K = M.knob, a = V(...K.top), b = V(...K.bottom), Y = a.clone().sub(b).normalize(), Len = a.distanceTo(b), X = V(1, 0, 0), Z = X.clone().cross(Y), R = K.gripR, H = K.gripLen;
    const barrel = place(lathe([[0, 0.4], [K.barrelR, 0.4], [K.barrelR, Len - 0.12], [K.barrelR - 0.12, Len], [0, Len]], 48), b, X, Y, Z);
    const gp = [[1e-3, 0], [R * .5, 0], [R * .8, 0.02], [R - .32, 0.07], [R - .1, 0.25], [R, 0.55, .3], [R, 0.75, 1], [R + .04, H * .5, 1], [R + .06, H - .5, 1], [R + .06, H - .32, .2], [R + .06, H - .08, 0], [R - .02, H, 0], [K.barrelR + .1, H, 0], [K.barrelR + .08, H - .4, 0]], nu = K.ribs * 6;
    const grip = grid((k, j) => { const [r, y, d = 0] = gp[j], q = k % 6, rr = r - d * K.ribDepth * (q === 0 || q === 1 ? 1 : q === 2 || q === 5 ? 0.6 : 0), t = k / nu * TAU; return V(rr * Math.cos(t), y, rr * Math.sin(t)); }, Array.from({ length: nu + 1 }, (_, i) => i), gp.map((_, i) => i));
    add('Mechanism', 'TensionKnob', 'satin', merge([barrel, place(solid(orient(grip), 28), b, X, Y, Z)]));
  }
  // ------------------------------------------------------------------ height lever
  {
    const L = P.lever, rod = orient(tube(smoothOpen(L.path, 70), L.rodR, 14)); add('Mechanism', 'LeverRod', 'metalBlack', rod);
    const h = spline(L.handle, [0, 1, 3]), vs = [-1, ...range(46), 2];
    const g = grid((a, v) => { const [y, x, w, z, d] = h(clamp(v)), k = v < 0 || v > 1 ? 0.02 : 1, c = Math.cos(a), s = Math.sin(a), e = (q) => Math.sign(q) * Math.abs(q) ** 0.8; const dish = 0.22 * Math.exp(-(((y - 28.9) / 1.1) ** 2)) * (s < 0 ? 1 : 0) * Math.max(0, 1 - (c / 0.75) ** 2); return V(x + e(c) * w * k, y, z + e(s) * d * k + dish); }, range(28).map((t) => t * TAU), vs);
    add('Mechanism', 'LeverHandle', 'satin', orient(g));
  }
  // ------------------------------------------------------------------ gas lift
  {
    const C = P.column, c = C.chrome, t = C.tube, s = C.sleeve;
    add('Column', 'GasLiftRod', 'chrome', lathe([[0, c.y[0]], [c.r, c.y[0]], [c.r, c.y[1]], [0, c.y[1]]], 48));
    add('Column', 'ColumnTube', 'satin', lathe([[t.rBot, t.y[0]], [t.rTop, t.y[1] - 0.1], [t.rTop - 0.1, t.y[1]], [t.hole, t.y[1]], [t.hole, t.y[1] - 1.2], [0, t.y[1] - 1.2]], 64));
    const w = s.wall, rt = s.rTop, y1 = s.y[1];
    add('Column', 'ColumnSleeve', 'satin', lathe([[s.rBot, s.y[0]], [rt, y1 - 0.08], [rt - 0.07, y1], [rt - w, y1], [rt - w, y1 - 0.3], [rt - w - 0.07, y1 - 0.3], [rt - w - 0.07, y1 - 0.12], [rt - w - 0.16, y1 - 0.12], [rt - w - 0.16, y1 - 1.2], [0, y1 - 1.2]], 64));
  }
  // ------------------------------------------------------------------ star base
  {
    const B = P.base, R = B.stemRadius, list = [lathe(B.hub, 64, 40), lathe([[0, B.post.y[0]], [B.post.r - 0.1, B.post.y[0]], [B.post.r, B.post.y[0] + 0.1], [B.post.r, B.post.y[1]]], 28)];
    const as = [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 110, 120, 130, 140, 150, 160, 170, 180], r0 = 2.2, rs = [...range(22).map((k) => lerp(r0, R, k)), ...[.2, .38, .54, .68, .8, .89, .95, .985, 1].map((d) => R + d * B.tipR)];
    const nU = as.length + 4, leg = grid((i, r) => {
      const k = clamp((r - 3) / (R - 3)), d = clamp((r - R) / B.tipR), f = Math.sqrt(Math.max(0, 1 - d * d)), hw = Math.max(0.01, lerp(B.rootHalfWidth, B.tipR, k) * f), flare = 0.9 * Math.exp(-(((r - 3.6) / 1.4) ** 2) * (r > 3.6 ? 1 : 0));
      const yb = lerp(B.bottom.root, B.bottom.tip, k), H = (lerp(B.top.root, B.top.tip, k) - yb) * (1 - 0.12 * smooth(R - 2.5, R, r)) * (0.42 + 0.58 * Math.sqrt(Math.max(0, 1 - d ** 2.3))), w = hw + flare * 0.6;
      if (i >= as.length) { const j = i - as.length; return j === 3 ? V(w * 0.985, yb + 0.16, r) : V([-w * 0.93, 0, w * 0.93][j], yb, r - (d > .9 ? 0.05 : 0)); }
      const a = as[i] * DEG, c = Math.cos(a), s = Math.sin(a), x = Math.sign(c) * Math.abs(c) ** 0.62 * w * (1 - 0.14 * s); return V(x, yb + 0.16 + (H - 0.16) * s ** 0.72, r);
    }, Array.from({ length: nU }, (_, i) => i), rs);
    orient(leg); const lg = leg, casterP = [], wheelP = [], K = P.caster;
    const barrel = lathe([[0, K.barrelY[0]], [0.8, K.barrelY[0] + .03], [1.25, K.barrelY[0] + .35], [1.52, K.barrelY[0] + .95], [K.barrelR, K.barrelY[0] + 1.6], [K.barrelR, K.barrelY[1] - 0.08], [K.barrelR - 0.08, K.barrelY[1]], [K.barrelR - 0.22, K.barrelY[1]], [K.barrelR - 0.3, K.barrelY[1] - 0.25], [0, K.barrelY[1] - 0.25]], 40, 35);
    const pin = lathe([[0, K.barrelY[1] - 0.3], [K.pinR + .25, K.barrelY[1] - 0.3], [K.pinR + .25, B.bottom.tip - 0.12], [1.25, B.bottom.tip - 0.12], [1.25, B.bottom.tip + 0.2], [0, B.bottom.tip + 0.2]], 28);
    const cy = K.wheelR, arc = []; for (let a = -35; a <= 215; a += 10) arc.push([K.trail + K.coverR * Math.cos(a * DEG), cy + K.coverR * Math.sin(a * DEG)]); arc.push([K.trail - 1.2, 0.55], [K.trail + 1.2, 0.55]);
    const hood = extrudeX(arc, -K.gap, K.gap, 0.08, 30), Rw = K.wheelR, W = K.wheelW, g0 = K.gap + 0.08;
    const wheel = lathe([[0, 0], [Rw - .25, 0], [Rw - .12, 0.08], [Rw - .1, W * .42], [Rw - .2, W * .46], [Rw - .2, W * .52], [Rw - .02, W * .55], [Rw, W * .62], [Rw - .03, W * .72], [Rw - .16, W * .83], [Rw - .5, W * .93], [Rw - 1.1, W * 1.0], [Rw - 1.8, W * 1.04], [0, W * 1.06]], 56, 35);
    const wR = place(wheel, V(g0, cy, K.trail), V(0, 0, 1), V(1, 0, 0), V(0, 1, 0)), wL = flipX(wR);
    for (let i = 0; i < B.legs; i++) {
      const a = (B.startAngle + i * 360 / B.legs) * DEG; list.push(lg.clone().rotateY(a));
      const put = (g) => g.clone().rotateY(K.swivel[i % K.swivel.length] * DEG).translate(Math.sin(a) * R, 0, Math.cos(a) * R);
      casterP.push(put(barrel), put(pin), put(hood)); wheelP.push(put(wR), put(wL));
    }
    add('Base', 'StarBase', 'plastic', merge(list)); add('Base', 'CasterHousings', 'satin', merge(casterP)); add('Base', 'CasterWheels', 'satin', merge(wheelP));
  }
  // thread
  { const g = merge(thread.map((h) => { h.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(h.attributes.position.count * 2), 2)); return h; })); add('Stitching', 'Stitches', 'thread', g); }

  // ------------------------------------------------------------------ materials
  const mk = (name, f, extra = {}) => new THREE.MeshStandardMaterial({ name, color: f.color, roughness: f.roughness, metalness: 0, ...extra });
  const lt = TEX.leather(F.leather), pt = TEX.plastic(F.plastic), ft = TEX.fabric();
  const mats = {
    leather: mk('Black leather', F.leather, { roughness: 1, normalMap: lt.normal, roughnessMap: lt.rough }),
    plastic: mk('Textured black nylon', F.plastic, { roughness: 1, normalMap: pt.normal, roughnessMap: pt.rough }),
    satin: mk('Satin black plastic', F.satin), metalBlack: mk('Black powder-coated steel', F.metalBlack, {}),
    fabric: mk('Black dust cloth', F.fabric, { normalMap: ft.normal }), thread: mk('Black thread', F.thread),
    chrome: mk('Polished steel', F.chrome, { metalness: 1 }), steel: mk('Dark steel rivet', { color: '#3c3c3e', roughness: 0.35 }, { metalness: 0.85 }),
  };
  mats.leather.normalScale.set(0.8, 0.8); mats.plastic.normalScale.set(0.8, 0.8); mats.fabric.normalScale.set(0.6, 0.6);
  const tile = { leather: F.leather.tile, plastic: F.plastic.tile, fabric: F.fabric.tile };

  // ------------------------------------------------------------------ fit to the stated overall size, cm -> m
  const box = new THREE.Box3(); for (const q of parts) { q.geo.computeBoundingBox(); box.union(q.geo.boundingBox); }
  const size = box.getSize(V()), c = box.getCenter(V()), E = P.envelope, k = V(E.width / size.x, E.height / size.y, E.depth / size.z);
  const root = new THREE.Group(); root.name = 'OfficeChair'; const groups = {};
  const m = new THREE.Matrix4().makeScale(0.01 * k.x, 0.01 * k.y, 0.01 * k.z).multiply(new THREE.Matrix4().makeTranslation(-c.x, -box.min.y, 0));
  for (const q of parts) {
    q.geo.applyMatrix4(m); q.geo.normalizeNormals();
    const uv = q.geo.attributes.uv; if (tile[q.mat]) for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) / tile[q.mat], uv.getY(i) / tile[q.mat]); else q.geo.deleteAttribute('uv');
    if (!groups[q.group]) { groups[q.group] = new THREE.Group(); groups[q.group].name = q.group; root.add(groups[q.group]); }
    const mesh = new THREE.Mesh(q.geo, mats[q.mat]); mesh.name = q.name; mesh.castShadow = mesh.receiveShadow = true; groups[q.group].add(mesh);
  }
  root.userData = { raw: size.toArray(), scale: k.toArray(), min: box.min.toArray(), max: box.max.toArray() };
  return root;
}
