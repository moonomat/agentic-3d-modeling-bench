import * as THREE from 'three';
import { Soup, D2R, lerp, table, spline, fillet, polar } from './geom.js';
import { surface, recipes } from './textures.js';

export function makeMaterials() {
  const T = Object.fromEntries(Object.entries(recipes).map(([k, f]) => [k, surface(k, f())]));
  const mat = (name, t, o = {}) => { const m = new THREE.MeshStandardMaterial({ name, map: t.map, roughnessMap: t.rm, metalnessMap: t.rm, normalMap: t.normal, roughness: 1, metalness: 1, normalScale: new THREE.Vector2(1, -1), ...o }); // glTF normal-map convention
    if (o.color) m.color = new THREE.Color(o.color); return m; };
  return {
    rubber: mat('tyre_rubber', T.rubber, { vertexColors: true }), chrome: mat('chromed_steel_rim', T.chrome), aluminium: mat('cast_aluminium', T.aluminium), aluminiumDark: mat('cast_aluminium_dirty', T.aluminium, { color: 0xbab6b0 }),
    sprocket: mat('sprocket_steel', T.plainSteel), nut: mat('fastener_steel', T.plainSteel, { color: 0xf0e8dc }), greasy: mat('greasy_dark_steel', T.greasySteel), spoke: mat('spoke_steel', T.spokeSteel), nipple: mat('nipple_plated', T.aluminium, { color: 0xc6c0b4 }),
    liner: mat('brake_drum_liner', T.drumLiner), weight: mat('balance_weight', T.aluminium, { color: 0xa5a199 }), brass: mat('valve_brass', T.plainSteel, { color: 0xfffaf0 }), seal: new THREE.MeshStandardMaterial({ name: 'seal_rubber', color: 0x2b2a28, roughness: .72, metalness: 0 }),
  };
}

export function placement({ axis, origin }) {
  const z = new THREE.Vector3(...axis).normalize(), x = new THREE.Vector3(1, 0, 0).addScaledVector(z, -z.x).normalize(), y = z.clone().cross(x);
  return new THREE.Matrix4().makeBasis(x, y, z).setPosition(new THREE.Vector3(...origin)); // mm
}

/* ---------- tyre: structured tread cell, repeated around the circumference ---------- */
function tyre(P) {
  const t = P.tyre, S = new Soup(), pitchMM = 2 * Math.PI * 312 / t.pitches, mm = 1 / 44; // psi per mm on the tread
  const zz = t.zigzag, sg = t.shoulderGroove, sl = t.slot, slope = Math.atan2((zz.outerPsi - zz.innerPsi) / mm, (zz.flatInner - zz.flatOuter) * pitchMM), tl = zz.cornerR * Math.tan(slope / 2);
  // zigzag groove = trapezoid wave with corner arcs, offset sideways by w; returns [x, y] in mm for the 6 arc columns
  const C1 = [zz.flatOuter * pitchMM - tl, zz.outerPsi / mm - zz.cornerR], C2 = [zz.flatInner * pitchMM + tl, zz.innerPsi / mm + zz.cornerR];
  const zigPt = (k, w) => { const a = slope * (k < 3 ? k / 2 : (5 - k) / 2), r = k < 3 ? zz.cornerR + w : w - zz.cornerR, C = k < 3 ? C1 : C2; return [C[0] + r * Math.sin(a), C[1] + r * Math.cos(a)]; };
  const half = [0, sl.floorHalf, sl.topHalf, sl.topHalf + sl.chamfer, ...[0, 1, 2, 3, 4, 5].map(k => zigPt(k, 0)[0] / pitchMM), .5];
  const cols = [...half.slice(1).reverse().map(v => -v), ...half], sgn = v => v < 0 ? -1 : 1;
  const zig = w => v => { const i = half.indexOf(Math.abs(v)); if (i < 4) return [v, zz.outerPsi + w * mm]; if (i === half.length - 1) return [v, zz.innerPsi + w * mm]; const p = zigPt(i - 4, w); return [sgn(v) * p[0] / pitchMM, p[1] * mm]; };
  const hex = ([p0, p1], w) => v => [v, lerp(p0, p1, THREE.MathUtils.clamp((Math.abs(v) - .09) / .41, 0, 1)) + w * mm];
  const flat = psi => v => [v, psi], z0 = () => 0, dd = d => () => d;
  const slotW = v => { const a = Math.abs(v); return a <= sl.floorHalf + 1e-6 ? 1 : a <= sl.topHalf + 1e-6 ? sl.chamfer * pitchMM / 6.5 : 0; };
  const block = (base = 0) => (v, psi) => { const w = slotW(v), d = table(sl.depth, psi); return w === 1 ? Math.max(d, 0) : Math.max(base, w * d); };
  const cg = t.centreGroove, R = [];
  R.push([flat(0), dd(cg.depth)], [flat(cg.halfWidth * .45 * mm), dd(cg.depth * .8)], [flat(cg.halfWidth * mm), dd(.12)], [flat(cg.halfWidth * 1.5 * mm), z0], [flat(.17), z0], [flat(.27), z0]);
  R.push([zig(-zz.topHalf - zz.chamfer), z0], [zig(-zz.topHalf), dd(zz.chamfer * .7)], [zig(-zz.floorHalf), dd(zz.depth)], [zig(zz.floorHalf), dd(zz.depth)], [zig(zz.topHalf), dd(zz.chamfer * .7)], [zig(zz.topHalf + zz.chamfer), z0]);
  R.push([flat(.78), z0], [hex(sg.innerPsi, -sg.chamfer), z0], [hex(sg.innerPsi, 0), dd(sg.chamfer * .7)], [hex(sg.innerPsi, sg.wall), dd(sg.depth)], [hex(sg.outerPsi, -sg.wall), dd(sg.depth)]);
  R.push([hex(sg.outerPsi, 0), block(sg.chamfer * .7)], [hex(sg.outerPsi, sg.chamfer), block()]);
  for (const p of [1.235, 1.285, t.shoulderPsi, 1.315, 1.36, 1.42, 1.5, 1.6, 1.68, 1.8, 1.9, 2]) R.push([flat(p), block(p === t.shoulderPsi ? .15 : 0)]);
  // smooth interpolation of the meridian on each side of the shoulder corner
  const mk = (rows) => { const s = spline(rows.map(r => [r[0] * 40, Math.hypot(r[1] - t.centreR, r[2])]), 6); return p => table(s, p * 40); };
  const k = t.meridian.findIndex(r => r[0] === t.shoulderPsi), rhoA = mk([[-.1, t.meridian[1][1], t.meridian[1][2]], ...t.meridian.slice(0, k + 1)]), rhoB = mk(t.meridian.slice(k)), ang = mk2(t);
  function mk2() { const s = t.meridian.map(r => [r[0], Math.atan2(r[2], r[1] - t.centreR)]); return p => table(s, p); }
  const dirt = d => { const w = Math.min(1, d / 2.2); return [lerp(.42, 1, w), lerp(.445, 1, w), lerp(.485, 1, w)]; };
  const N = t.pitches, m = cols.length, uvN = 40;
  for (const side of [1, -1]) {
    const phase = t.slotCentre + (side < 0 ? .5 : 0); let arc = 0, last = null;
    const rows = [], arcs = [], cl = [];
    const row = (f) => { const pts = [], c = []; let mid; for (let n = 0; n < N; n++) for (let j = 0; j < m - (n === N - 1 ? 0 : 1); j++) { const q = f(cols[j]); pts.push(polar(q.r, (n + phase + q.v) * 2 * Math.PI / N, t.centreZ + side * q.z)); c.push(q.c); if (n === 0 && cols[j] === 0) mid = q; }
      if (last) arc += Math.hypot(mid.r - last.r, mid.z - last.z); last = mid; arcs.push(arc); rows.push(pts); cl.push(c); };
    for (const [pos, dep] of R) row(v => { const [vv, psi] = pos(v), d = dep(v, psi), rho = (psi <= t.shoulderPsi ? rhoA : rhoB)(psi) - d, a = ang(psi); return { v: vv, r: t.centreR + rho * Math.cos(a), z: rho * Math.sin(a), c: dirt(psi > 1.6 ? .2 : d) }; });
    for (const [r, z] of t.bead) row(v => ({ v, r, z, c: dirt(.9) }));
    S.grid(rows, { uv: (i, j) => [j / (m - 1) / N * uvN, arcs[i] / 49], col: (i, j) => cl[i][j], flip: side < 0 });
  }
  return S.build(50);
}

/* ---------- rim: rolled section revolved, with a pressed dimple at every nipple ---------- */
function rim(P) {
  const { half, centreZ, segments, dimpleSegments, dimple } = P.rim, L = P.lacing, S = new Soup();
  const right = spline(half, 3), full = [...right.slice(1).reverse().map(([z, r]) => [-z, r]), ...right]; // z ascending
  const dimples = []; for (let g = 0; g < L.groups; g++) for (const s of L.sets) dimples.push([(s.dimple[0] + g * L.step) * D2R, s.dimple[1] - centreZ]);
  const bump = (a, z, r) => { let h = 0; for (const [da, dz] of dimples) { let d = a - da; d -= Math.round(d / (2 * Math.PI)) * 2 * Math.PI; const q = (d * r / dimple.radiusTangential) ** 2 + ((z - dz) / dimple.radiusAxial) ** 2; if (q < 1) h = Math.max(h, dimple.height * (1 - q) ** 1.6); } return h; };
  const zone = 12.5, tile = 70, nU = Math.round(2 * Math.PI * 225 / tile); let s = 0; const arc = full.map((p, i) => i ? s += Math.hypot(p[0] - full[i - 1][0], p[1] - full[i - 1][1]) : 0);
  // normals face the hub -> flipped orientation
  const strip = (lo, hi, n, sub) => { const idx = full.map((p, i) => [p, arc[i]]).filter(([p]) => p[0] >= lo - 1e-6 && p[0] <= hi + 1e-6), pts = [];
    idx.forEach(([p, a], i) => { if (i && sub) for (let k = 1; k < sub; k++) { const [q, b] = idx[i - 1]; pts.push([[lerp(q[0], p[0], k / sub), lerp(q[1], p[1], k / sub)], lerp(b, a, k / sub)]); } pts.push([p, a]); });
    S.grid(pts.map(([p]) => Array.from({ length: n + 1 }, (_, j) => { const a = (j % n) / n * 2 * Math.PI; return polar(p[1] - (sub ? bump(a, p[0], p[1]) : 0), a, centreZ + p[0]); })), { uv: (i, j) => [j / n * nU, pts[i][1] / tile], flip: true }); };
  const edge = full.map(p => p[0]).filter(z => z >= zone)[0];
  strip(-99, -edge, segments); strip(-edge, edge, dimpleSegments, 1); strip(edge, 99, segments);
  return S.build(40);
}

/* ---------- hub ---------- */
function flangePatch(S, h, r0, r1, z0, z1, phase, holeC, inward) { // conical band r0..r1 with a ring of true circular holes
  const k = h.segments / h.holesPerFlange, side = 5, step = 360 / h.holesPerFlange, zAt = r => lerp(z0, z1, (r - r0) / (r1 - r0)), rings = 3;
  for (let n = 0; n < h.holesPerFlange; n++) {
    const c = phase + n * step, B = []; // boundary loop (angle offset deg, r), counter-clockwise seen from +Z
    for (let i = 0; i < side; i++) B.push([-step / 2, lerp(r1, r0, i / side)]); for (let i = 0; i < k; i++) B.push([lerp(-step / 2, step / 2, i / k), r0]);
    for (let i = 0; i < side; i++) B.push([step / 2, lerp(r0, r1, i / side)]); for (let i = 0; i < k; i++) B.push([lerp(step / 2, -step / 2, i / k), r1]);
    const cc = polar(holeC, c * D2R, 0), rows = []; for (let q = 0; q <= rings; q++) rows.push([]);
    for (let i = 0; i <= B.length; i++) { const b = B[i % B.length], p = polar(b[1], (c + b[0]) * D2R, 0), dx = p[0] - cc[0], dy = p[1] - cc[1], l = Math.hypot(dx, dy);
      for (let q = 0; q <= rings; q++) { const f = lerp(h.flangeHoleR, l, (q / rings) ** 1.4), x = cc[0] + dx / l * f, y = cc[1] + dy / l * f; rows[q].push([x, y, zAt(Math.hypot(x, y))]); } }
    S.grid(rows, { uv: (i, j) => { const p = rows[i][j]; let a = Math.atan2(p[1], p[0]) / D2R - c; a -= Math.round(a / 360) * 360; return [(a + c) / 360 * 11, Math.hypot(p[0], p[1]) / 60]; }, flip: inward < 0 });
    const mid = inward > 0 ? -5 : 5; S.grid([rows[0], rows[0].map(p => [p[0], p[1], p[2] + mid])], { uv: (i, j) => [j / 10, i / 10], flip: inward > 0 }); // bore wall
  }
}
function hubShell(P) {
  const h = P.hub, S = new Soup(), n = h.segments, o = { segs: n }, [r0, r1] = h.patch, F = h.faces;
  const fin = z => [[z - 3.0, h.finValley + .35], [z - 1.9, h.finValley + 1.7], [z - .95, h.finCrest - .7], [z, h.finCrest], [z + .95, h.finCrest - .7], [z + 1.9, h.finValley + 1.7], [z + 3.0, h.finValley + .35]];
  const drum = [[F.backInner[0], r0], [-50.6, 89.3], [-48.6, h.finValley], ...h.finZ.flatMap((z, i) => i < h.finZ.length - 1 ? [...fin(z), [(z + h.finZ[i + 1]) / 2, h.finValley - .1]] : fin(z).slice(0, 5)), ...h.relief];
  S.revolve(h.backRim, o); S.revolve(h.backTip, o); S.revolve(drum, o); S.revolve(h.frontTip, o); S.revolve(h.nose, o);
  // align patch seams with the lathe segmentation by revolving patches in the hole phase
  flangePatch(S, h, r0, r1, ...F.frontOuter, h.holePhase.front, P.lacing.holeR, 1); flangePatch(S, h, r0, r1, ...F.frontInner, h.holePhase.front, P.lacing.holeR, -1);
  flangePatch(S, h, r0, r1, ...F.backOuter, h.holePhase.back, P.lacing.holeR, -1); flangePatch(S, h, r0, r1, ...F.backInner, h.holePhase.back, P.lacing.holeR, 1);
  for (let k = 0; k < 4; k++) { const a = (P.datum + 90 * k) * D2R, f = h.fins, u = [Math.cos(a), Math.sin(a)], v = [-u[1], u[0]], sec = fillet([[-f.base - .4, 83.5], [-f.base, 87.9, 1.5], [-f.half - .5, 89.6, 1.5], [-f.half, f.topR, .9], [f.half, f.topR, .9], [f.half + .5, 89.6, 1.5], [f.base, 87.9, 1.5], [f.base + .4, 83.5]], false, 30);
    const sec2 = sec.map(([x, r]) => [x, r]); S.grid([-52.6, -9.3].map(z => sec2.map(([x, r]) => [u[0] * r + v[0] * x, u[1] * r + v[1] * x, z])), { uv: (i, j) => [j / 20, i] });
  }
  return S.build(38);
}
function hubCavity(P) { // everything seen through the open brake side
  const h = P.hub, S = new Soup(), L = new Soup(), n = h.segments, w = h.web;
  const i0 = h.cavity.findIndex(p => p[0] === -26); // liner is a separate steel insert
  S.revolve(h.cavity.slice(0, i0 + 2), { segs: n }); L.revolve(h.cavity.slice(i0 + 1), { segs: n });
  const V = (r, a) => new THREE.Vector2(r * Math.cos(a), r * Math.sin(a)), pads = [];
  for (let k = 0; k < 4; k++) {
    // mounting pad = the web left standing between two neighbouring pockets
    const s = (P.datum + 90 * k) * D2R, pk = w.pocket, at = (r, deg, f) => { const v = V(r, s + deg * D2R); return [v.x, v.y, f]; }, m = pk.length, a0 = 45 - pk[0][1], a1 = 45 - pk[m - 1][1], pts = [];
    for (let i = 1; i <= 6; i++) pts.push(at(w.innerR, lerp(-a0, a0, i / 7)));
    pk.forEach(([r, a, f]) => pts.push(at(r, 45 - a, f))); for (let i = 0; i <= 8; i++) pts.push(at(w.outerR, lerp(a1, -a1, i / 8))); pk.slice().reverse().forEach(([r, a, f]) => pts.push(at(r, a - 45, f)));
    const sh = new THREE.Shape(fillet(pts, true, 25).map(p => new THREE.Vector2(...p))); pads.push(sh);
    const q = V(P.studs.r, s), cb = new THREE.Path(); cb.absarc(q.x, q.y, h.counterbore.r, 0, 2 * Math.PI, true); sh.holes.push(cb);
    const cbz = h.counterbore, B = new Soup();
    B.revolve([[cbz.dimpleZ, 0], [cbz.dimpleZ, cbz.dimpleR, .6], [cbz.headZ, cbz.dimpleR + .8, .6], [cbz.headZ, cbz.headR, .8], [cbz.floorZ, cbz.headR + .3, .5], [cbz.floorZ, cbz.r + .4]].map(p => p), { segs: 40 });
    for (let i = 0; i < B.p.length; i += 3) { B.p[i] += q.x; B.p[i + 1] += q.y; } S.p.push(...B.p); S.uv.push(...B.uv);
    S.revolve(h.ridge.profile, { segs: 24, a0: P.datum + 45 + 90 * k - h.ridge.halfAngle, a1: P.datum + 45 + 90 * k + h.ridge.halfAngle });
    // stiffening rib with flared ends
    const rb = h.rib, e = spline(rb.edge, 3), rA = e[0][0], rB = e[e.length - 1][0], u = [Math.cos(s), Math.sin(s)], t = [-u[1], u[0]];
    const flare = r => { let f = 0; for (const d of [r - rA - 1.4, rB - r - .6]) if (d < rb.flare) f = Math.max(f, rb.flare - Math.sqrt(Math.max(0, rb.flare ** 2 - (rb.flare - Math.max(d, 0)) ** 2))); return rb.half + f; };
    const rows = e.map(([r, z]) => { const b = flare(r), c = rb.round, rz = table(rb.root, r); return [[-b - .5, rz], [-b, z + c * 1.6], [-b + c * .3, z + c * .3], [-b + c, z], [b - c, z], [b - c * .3, z + c * .3], [b, z + c * 1.6], [b + .5, rz]].map(([x, zz]) => [u[0] * r + t[0] * x, u[1] * r + t[1] * x, zz]); });
    S.grid(rows, { uv: (i, j) => [e[i][0] / 60, Math.max(-.6, rows[i][j][2] / 60) + Math.abs(j - 3.5) / 60] });
  }
  const g = new THREE.ExtrudeGeometry(pads, { depth: w.floorZ - w.padZ - w.bevel, bevelEnabled: true, bevelThickness: w.bevel, bevelSize: w.bevel, bevelOffset: -w.bevel, bevelSegments: 3, curveSegments: 40 }); g.translate(0, 0, w.padZ + w.bevel); S.add(g);
  return [S.build(38), L.build(30)];
}

/* ---------- sprocket ---------- */
function sprocket(P) {
  const s = P.sprocket, S = new Soup(), step = 360 / s.teeth, Rc = s.rootR + s.seatR, sa = s.seatAngle * D2R, out = [];
  const tooth = []; for (let i = -5; i <= 5; i++) { const a = sa * i / 5; tooth.push([Math.sin(a) * s.seatR, Rc - Math.cos(a) * s.seatR]); }
  const [ex, ey] = tooth[10], l = (s.tipR - ey) / Math.sin(sa), tip = [ex + Math.cos(sa) * l, s.tipR], hs = step / 2 * D2R, rot = (p, a) => [p[0] * Math.cos(a) + p[1] * Math.sin(a), -p[0] * Math.sin(a) + p[1] * Math.cos(a)];
  const next = rot([-tip[0], tip[1]], 2 * hs), nb = rot(tooth[0], 2 * hs), flank = fillet([[ex, ey], [...tip, s.tipFillet], [...next, s.tipFillet], nb], false, 30).slice(1, -1);
  const cell = [...tooth, ...flank]; // clockwise from the root centre
  for (let k = s.teeth - 1; k >= 0; k--) for (let i = cell.length - 1; i >= 0; i--) { const p = rot(cell[i], (k * step + 90 - s.phase - step / 2) * D2R - Math.PI * 0); out.push(p); } out.push(out[0]);
  const [zb, zf] = s.z, mid = (zb + zf) / 2, H = (zf - zb) / 2, rIn = 89.5, hz = r => H - Math.max(0, r - s.taperFrom) * s.taper;
  const ring = f => out.map(p => { const r = Math.hypot(...p), q = lerp(rIn, r, f) / r; return [p[0] * q, p[1] * q]; }), cham = out.map(p => { const r = Math.hypot(...p), q = (r - s.chamfer) / r; return [p[0] * q, p[1] * q]; });
  for (const d of [1, -1]) { const rows = [ring(0), ring(.33), ring(.62), cham].map(R => R.map(p => [...p, mid + d * hz(Math.hypot(...p))])); rows.push(out.map(p => [...p, mid + d * (hz(Math.hypot(...p)) - s.chamfer)])); S.grid(rows, { uv: (i, j) => [rows[i][j][0] / 60, rows[i][j][1] / 60], flip: d > 0 });
    if (d > 0) S.grid([rows[4], out.map(p => [...p, mid - (hz(Math.hypot(...p)) - s.chamfer)])], { uv: (i, j) => [j / 40, i / 6], flip: true }); }
  const sh = new THREE.Shape(out.slice(0, -1).map(p => { const r = Math.hypot(...p); return new THREE.Vector2(p[0] * rIn / r, p[1] * rIn / r); })), b = new THREE.Path(); b.absarc(0, 0, s.boreR, 0, 2 * Math.PI, true); sh.holes.push(b);
  for (let k = 0; k < 4; k++) for (const o of [-1, 1]) { const a = (P.datum + 90 * k + o * s.holes.offset) * D2R, q = new THREE.Path(); q.absarc(s.holes.r * Math.cos(a), s.holes.r * Math.sin(a), s.holes.d / 2, 0, 2 * Math.PI, true); sh.holes.push(q); }
  const bv = .5, g = new THREE.ExtrudeGeometry(sh, { depth: zf - zb - 2 * bv, bevelEnabled: true, bevelThickness: bv, bevelSize: bv, bevelOffset: -bv, bevelSegments: 2, curveSegments: 32 }); g.translate(0, 0, zb + bv);
  // drop the bevelled outer edge (buried in the tooth ring): push it outward to rIn at full thickness
  const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const r = Math.hypot(p.getX(i), p.getY(i)); if (r > rIn - bv * 1.6) { const q = (rIn + .02) / r; p.setX(i, p.getX(i) * q); p.setY(i, p.getY(i) * q); p.setZ(i, p.getZ(i) > mid ? zf : zb); } }
  S.add(g); return S.build(38);
}

/* ---------- fasteners ---------- */
function hexNut(S, { af, z0, z1, x = 0, y = 0, phase = 0, frame = null }) { // chamfered hexagon prism; phase = direction of a flat
  const R = af / Math.sqrt(3), C = [], n = 48, hexR = a => { let d = (a / D2R - phase) % 60; if (d > 30) d -= 60; if (d < -30) d += 60; return af / 2 / Math.cos(d * D2R); };
  const cr = af / 2 * .97, top = r => z1 - Math.max(0, r - cr) * .58, ring = (f, z) => Array.from({ length: n + 1 }, (_, i) => { const a = (phase + 30 + (i % n) * 360 / n) * D2R, r = f(a); return [x + r * Math.cos(a), y + r * Math.sin(a), z(r)]; });
  let rows = [ring(hexR, () => z0), ring(hexR, top), ring(() => cr, () => z1), ring(() => .1, () => z1)]; if (frame) rows = rows.map(r => r.map(frame)); S.grid(rows, { uv: (i, j) => [j / 12, i / 6] });
}
function fasteners(P) {
  const S = new Soup(), T = new Soup(), s = P.studs;
  for (let k = 0; k < 4; k++) { const a = (P.datum + 90 * k) * D2R, [x, y] = polar(s.r, a, 0); hexNut(S, { af: s.nutAF, z0: s.nutZ[0], z1: s.nutZ[1], x, y, phase: s.nutPhase[k] });
    const c = new Soup().revolve([[s.nutZ[1] - .5, s.studR], [s.studZ, s.studR, 1.1], [s.studZ, 0]], { segs: 28 }); for (let i = 0; i < c.p.length; i += 3) { c.p[i] += x; c.p[i + 1] += y; } S.p.push(...c.p); S.uv.push(...c.uv);
    // lock-plate tab folded up against the nut
    const d = s.tabDir[k] * D2R, t = s.tab, sh = new THREE.Shape(fillet([[-t.width / 2, 0], [t.width / 2, 0], [t.width / 2, t.height, 1.6], [-t.width / 2, t.height, 1.6]], true, 30).map(p => new THREE.Vector2(...p))), g = new THREE.ExtrudeGeometry(sh, { depth: t.thick - .6, bevelEnabled: true, bevelSize: .3, bevelThickness: .3, bevelOffset: -.3, bevelSegments: 2 });
    const X = new THREE.Vector3(-Math.sin(d), Math.cos(d), 0), Z = new THREE.Vector3(Math.cos(d), Math.sin(d), 0), Y = new THREE.Vector3(0, 0, 1); g.applyMatrix4(new THREE.Matrix4().makeBasis(X, Y, Z).setPosition(x + Z.x * (t.dist - t.thick / 2), y + Z.y * (t.dist - t.thick / 2), 56.8)); T.add(g);
    const foot = new THREE.CylinderGeometry(t.dist + .4, t.dist + .4, 1.1, 40); foot.rotateX(Math.PI / 2); foot.translate(x, y, 56.55); T.add(foot);
  }
  return [S.build(30), T];
}

/* ---------- spokes ---------- */
function lacing(P, rimToHub) {
  const L = P.lacing, S = new Soup(), N = new Soup(), W = new Soup(), H = new Soup(), r = L.spokeD / 2, V = p => new THREE.Vector3(...p);
  for (let g = 0; g < L.groups; g++) for (const s of L.sets) {
    const o = g * L.step, end = V(polar(L.nippleR, (s.nip + o) * D2R, s.nipZ)).applyMatrix4(rimToHub), c = V(polar(L.holeR, (s.hole + o) * D2R, s.cornerZ)), u = end.clone().sub(c).normalize();
    const into = Math.sign(s.headZ - s.cornerZ), start = c.clone().add(new THREE.Vector3(0, 0, into * 6)), b = L.elbowBend, path = [start.toArray()];
    const z = new THREE.Vector3(0, 0, into); for (let i = 0; i <= 6; i++) { const t = i / 6; path.push(c.clone().addScaledVector(z, b * (1 - t) ** 2).addScaledVector(u, b * t * t).toArray()); }
    for (let i = 1; i <= 6; i++) path.push(c.clone().lerp(end, .04 + .96 * i / 6).toArray()); S.sweep(path, path.map(() => r), 12, 130, true, (g * 4 + L.sets.indexOf(s)) * .382);
    // rivet head on the opposite flange face, and the plug in the elbow's hole
    const hx = c.x, hy = c.y, hz = s.headZ + (into > 0 ? -1 : 1) * L.headInset, disc = (zz, out) => { const g2 = new THREE.CylinderGeometry(L.headD / 2 - .35, L.headD / 2 + .1, .8, 24); g2.rotateX(out * Math.PI / 2); g2.translate(hx, hy, zz - out * .4); H.add(g2); };
    disc(hz, into); disc(s.cornerZ + into * 3.6, -into);
    // nipple
    const rad = p => Math.hypot(p.x, p.y); let k = 0; for (let i = 0; i < 20; i++) k += (215 - rad(end.clone().addScaledVector(u, k))) / 1; const o215 = end.clone().addScaledVector(u, k), prof = fillet(L.nipple.map((p, i) => [p[0], p[1], i === 1 ? 1 : 0]));
    N.sweep(prof.map(p => o215.clone().addScaledVector(u, p[0]).toArray()).reverse(), prof.map(p => p[1]).reverse(), 16, 30, true, (g * 4 + L.sets.indexOf(s)) * .382);
    const w = P.balanceWeight; if (w.set === s.name && ((w.group % L.groups) + L.groups) % L.groups === g) { const e1 = u.clone().cross(new THREE.Vector3(0, 0, 1)).normalize(), e2 = u.clone().cross(e1), pr = spline(w.profile.slice(1, -1), 3); const ends = [[w.profile[0][0], .01], ...pr, [w.profile[w.profile.length - 1][0], .01]].reverse(); W.sweep(ends.map(p => o215.clone().addScaledVector(u, p[0]).addScaledVector(e2, w.offset).toArray()), ends.map(p => p[1]), 28, 30, false); }
  }
  return { spokes: S.build(40), nipples: N.build(40), heads: H.build(30), weight: W.build(35) };
}
function valve(P) {
  const v = P.valve, S = new Soup(), a = v.angle * D2R, u = [Math.cos(a), Math.sin(a)], t = [-u[1], u[0]]; // local (x: tangential, y: axial, z: towards hub)
  const fr = p => [u[0] * -p[2] + t[0] * p[0], u[1] * -p[2] + t[1] * p[0], v.z + p[1]], B = new Soup();
  hexNut(B, { af: v.nutAF, z0: -v.nutR[1], z1: -v.nutR[0], phase: 0 }); B.revolve([[-v.nutR[0] - .3, v.stemR], [-v.tipR - 6.2, v.stemR, .3], [-v.tipR - 5.8, v.stemR + .25, .2], [-v.tipR - .1, v.stemR + .25, 1.4], [-v.tipR, 0]], { segs: 28 });
  const p = B.p; for (let i = 0; i < p.length; i += 3) { const q = fr([p[i], p[i + 1], p[i + 2]]); S.p.push(...q); } S.uv = B.uv;
  // frame is left-handed or right-handed depending on t,z,u -> fix winding
  const det = new THREE.Vector3(...t, 0).cross(new THREE.Vector3(0, 0, 1)).dot(new THREE.Vector3(-u[0], -u[1], 0)); if (det < 0) for (let i = 0; i < S.p.length; i += 9) for (let k = 0; k < 3; k++) { const q = S.p[i + 3 + k]; S.p[i + 3 + k] = S.p[i + 6 + k]; S.p[i + 6 + k] = q; }
  return S.build(35);
}

export function buildWheel(P) {
  const M = makeMaterials(), root = new THREE.Group(); root.name = 'motorcycle_rear_wheel';
  const mH = placement(P.placement.hub), mR = placement(P.placement.rim), group = (name, m) => { const g = new THREE.Group(); g.name = name; const q = m.clone(), p = new THREE.Vector3().setFromMatrixPosition(q).multiplyScalar(.001); q.setPosition(p); q.decompose(g.position, g.quaternion, g.scale); root.add(g); return g; };
  const gH = group('hub_assembly', mH), gR = group('rim_and_tyre', mR), add = (g, name, geo, mat) => { const m = new THREE.Mesh(geo, mat); m.name = name; g.add(m); };
  const rev = (...ps) => { const S = new Soup(); for (const p of ps) S.revolve(p, { segs: 96 }); return S; };
  add(gR, 'tyre', tyre(P), M.rubber); add(gR, 'rim', rim(P), M.chrome); add(gR, 'valve', valve(P), M.brass);
  add(gH, 'hub_shell', hubShell(P), M.aluminium); const [cav, liner] = hubCavity(P); add(gH, 'hub_cavity', cav, M.aluminiumDark); add(gH, 'brake_drum_liner', liner, M.liner);
  add(gH, 'sprocket', sprocket(P), M.sprocket); const [nuts, tabs] = fasteners(P); add(gH, 'nuts_and_studs', nuts, M.nut);
  const b = P.bearing, lock = rev(b.lockPlate); lock.p.push(...tabs.p); lock.uv.push(...tabs.uv); add(gH, 'lock_plate', lock.build(35), M.sprocket);
  const boss = rev(b.collar); for (let k = 0; k < 4; k++) { const a = (P.datum + 90 * k) * D2R, g = new THREE.CylinderGeometry(P.studs.padR, P.studs.padR, P.sprocket.z[0] - 42.4, 40, 1, true); g.rotateX(Math.PI / 2); g.translate(P.studs.r * Math.cos(a), P.studs.r * Math.sin(a), (P.sprocket.z[0] + 42.6) / 2); boss.add(g); } add(gH, 'sprocket_mount', boss.build(35), M.aluminiumDark);
  add(gH, 'bearing_carrier', rev(b.carrier).build(35), M.greasy); add(gH, 'circlip', new Soup().revolve(b.circlip.profile, { segs: 90, a0: b.circlip.gap[1], a1: 360 + b.circlip.gap[0], caps: true }).build(35), M.greasy);
  add(gH, 'front_seal', rev(b.seal).build(35), M.greasy); add(gH, 'axle_spacer', rev(b.spacer.profile, b.axleBore).build(35), M.greasy);
  add(gH, 'back_spacer', rev(b.backSpacer).build(35), M.greasy); add(gH, 'back_seal', rev(b.backSeal).build(35), M.seal); add(gH, 'back_bearing_ring', rev(b.backRing).build(35), M.liner);
  const l = lacing(P, mH.clone().invert().multiply(mR)); add(gH, 'spokes', l.spokes, M.spoke); add(gH, 'spoke_heads', l.heads, M.spoke); add(gH, 'nipples', l.nipples, M.nipple); add(gH, 'balance_weight', l.weight, M.weight);
  return root;
}
