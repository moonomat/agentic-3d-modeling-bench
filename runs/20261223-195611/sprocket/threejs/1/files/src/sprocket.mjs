import * as THREE from 'three';

const RAD = Math.PI / 180, TAU = Math.PI * 2;
const { sin, cos, hypot, atan2, sqrt, abs, max, min, ceil, PI } = Math;
const lerp = (a, b, t) => a + (b - a) * t;
const pol = (r, a) => [r * cos(a), r * sin(a)];
const mod = (a, m) => ((a % m) + m) % m;
const bisect = (f, a, b) => { // f(a), f(b) have opposite sign
  const s = f(a) > 0;
  for (let i = 0; i < 60; i++) { const m = (a + b) / 2; if ((f(m) > 0) === s) a = m; else b = m; }
  return (a + b) / 2;
};

/* ---------- mesh collector: indexed patches with their own normals (crisp edges between patches) ---------- */
class Mesher {
  constructor(tile) { this.p = []; this.n = []; this.uv = []; this.i = []; this.tile = tile; }
  v(x, y, z, n, u = x, w = y) {
    const l = hypot(...n) || 1;
    this.p.push(x, y, z); this.n.push(n[0] / l, n[1] / l, n[2] / l); this.uv.push(u / this.tile, w / this.tile);
    return this.p.length / 3 - 1;
  }
  tri(a, b, c) { // drops degenerate faces, winds to match the vertex normals
    const P = (i) => [this.p[3 * i], this.p[3 * i + 1], this.p[3 * i + 2]], A = P(a), B = P(b), C = P(c);
    const u = B.map((q, k) => q - A[k]), w = C.map((q, k) => q - A[k]);
    const f = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]];
    const same = (S, T) => hypot(S[0] - T[0], S[1] - T[1], S[2] - T[2]) < 1e-6;
    if (same(A, B) || same(B, C) || same(A, C)) return;
    let d = 0; for (const k of [a, b, c]) for (let j = 0; j < 3; j++) d += f[j] * this.n[3 * k + j];
    d < 0 ? this.i.push(a, c, b) : this.i.push(a, b, c);
  }
  grid(rows, closed = false) { // rows: arrays of vertex ids of equal length
    for (let r = 0; r + 1 < rows.length; r++) {
      const A = rows[r], B = rows[r + 1], n = A.length;
      for (let c = 0; c < (closed ? n : n - 1); c++) {
        const d = (c + 1) % n; this.tri(A[c], A[d], B[d]); this.tri(A[c], B[d], B[c]);
      }
    }
  }
  face(outer, holes, z, up) { // planar face with openings
    const V = (l) => l.map((q) => new THREE.Vector2(q[0], q[1]));
    const all = [outer, ...holes].flat(), id = all.map((q) => this.v(q[0], q[1], z, [0, 0, up]));
    for (const t of THREE.ShapeUtils.triangulateShape(V(outer), holes.map(V))) this.tri(id[t[0]], id[t[1]], id[t[2]]);
  }
  wall(pts, zLo, zHi) { // closed vertical wall; pts: {x,y,nx,ny}
    let L = 0; const s = [0];
    for (let i = 1; i <= pts.length; i++) { const a = pts[i - 1], b = pts[i % pts.length]; L += hypot(b.x - a.x, b.y - a.y); s.push(L); }
    const k = max(1, Math.round(L / this.tile)) * this.tile / L, lo = [], hi = [];
    for (let i = 0; i <= pts.length; i++) {
      const q = pts[i % pts.length], a = zLo(q), b = zHi(q);
      lo.push(this.v(q.x, q.y, a, [q.nx, q.ny, 0], s[i] * k, a)); hi.push(this.v(q.x, q.y, b, [q.nx, q.ny, 0], s[i] * k, b));
    }
    this.grid([lo, hi]);
  }
}

/* ---------- 2D profiles: chains of arcs and lines, evaluated as {x,y,nx,ny} ---------- */
const arc = (cx, cy, r, a0, a1, side) => ({ // side = +1: normal points away from the centre
  len: abs(r * (a1 - a0)), turn: abs(a1 - a0),
  at: (t) => { const a = lerp(a0, a1, t); return { x: cx + r * cos(a), y: cy + r * sin(a), nx: side * cos(a), ny: side * sin(a) }; },
});
const line = (a, b, nx, ny) => ({ len: hypot(b[0] - a[0], b[1] - a[1]), turn: 0, at: (t) => ({ x: lerp(a[0], b[0], t), y: lerp(a[1], b[1], t), nx, ny }) });
const sample = (segs, m, cuts = []) => { // cuts: functions whose zero crossings become exact vertices
  const out = [];
  segs.forEach((s) => {
    const n = max(1, ceil(s.turn / (m.maxAngle * RAD)), ceil(s.len / m.maxStep)), ts = [];
    for (let i = 0; i <= n; i++) ts.push(i / n);
    for (const f of cuts) {
      const g = (t) => { const q = s.at(t); return f(q.x, q.y); };
      for (let i = 0; i < n; i++) if (g(i / n) > 0 !== g((i + 1) / n) > 0) {
        const t = bisect(g, i / n, (i + 1) / n), j = Math.round(t * n);
        if (j > 0 && j < n && abs(t - j / n) < 0.25 / n) ts[ts.indexOf(j / n)] = t; else ts.push(t);
      }
    }
    ts.sort((a, b) => a - b).forEach((t) => { const q = s.at(t), l = out.at(-1); if (!l || hypot(l.x - q.x, l.y - q.y) > 1e-7 || l.nx * q.nx + l.ny * q.ny < 0.95) out.push(q); });
  });
  return out;
};
const rot = (q, a) => ({ ...q, x: q.x * cos(a) - q.y * sin(a), y: q.x * sin(a) + q.y * cos(a), nx: q.nx * cos(a) - q.ny * sin(a), ny: q.nx * sin(a) + q.ny * cos(a) });
const mirror = (q) => ({ ...q, y: -q.y, ny: -q.ny });
const circleX = (R1, c, R2, pick) => { // intersections of circle(0,R1) with circle(c,R2)
  const d = hypot(...c), a = (d * d + R1 * R1 - R2 * R2) / (2 * d), h = sqrt(max(0, R1 * R1 - a * a)), u = [c[0] / d, c[1] / d];
  return [[a * u[0] - h * u[1], a * u[1] + h * u[0]], [a * u[0] + h * u[1], a * u[1] - h * u[0]]].sort(pick)[0];
};

export function buildSprocketGeometry(P) {
  const M = new Mesher(P.finish.tileSize), m = P.mesh, T = P.plate.thickness, H = P.boss.height;
  const N = P.chain.teeth, step = TAU / N, pitchR = P.chain.pitch / (2 * sin(PI / N));
  const rootR = pitchR - P.tooth.rootBelowPitch, tipR = pitchR + P.tooth.tipAbovePitch;
  const gapAngle = (k) => P.tooth.crestPhase * RAD + step * (k + 0.5);

  /* tooth gap half profile, gap axis = +X, from the root up to the middle of the tooth tip */
  const { seatRadius: Rs, seatAngle, flankLength, flankTipRadius: Rf, cornerRadius: Rc } = P.tooth;
  const sa = seatAngle * RAD, C1 = [rootR + Rs, 0];
  const p1 = [C1[0] - Rs * cos(sa), Rs * sin(sa)], dir = [sin(sa), cos(sa)], nr = [dir[1], -dir[0]];
  const p2 = [p1[0] + dir[0] * flankLength, p1[1] + dir[1] * flankLength];
  const C2 = [p2[0] - nr[0] * Rf, p2[1] - nr[1] * Rf];                 // convex upper flank
  const C3 = circleX(tipR - Rc, C2, Rf - Rc, (a, b) => a[1] - b[1]);   // tip corner
  const a2 = atan2(nr[1], nr[0]), a3 = atan2(C3[1] - C2[1], C3[0] - C2[0]), aT = atan2(C3[1], C3[0]);
  if (!(aT < step / 2)) throw new Error('tooth becomes pointed: reduce tipAbovePitch');
  const gapSegs = [arc(C1[0], 0, Rs, PI, PI - sa, -1), line(p1, p2, ...nr), arc(...C2, Rf, a2, a3, 1), arc(...C3, Rc, a3, aT, 1)];
  const tipSeg = arc(0, 0, tipR, aT, step / 2, 1);

  /* side features as depth below the face */
  const bv = P.bevel, bevR = tipR - bv.belowTip, be = bv.entryAngle * RAD;
  const bevelDepth = (r) => r <= bevR ? 0 : bv.radius * cos(be) - sqrt(max(0, bv.radius ** 2 - (r - bevR + bv.radius * sin(be)) ** 2));
  const pk = P.pocket, pkX = pitchR - pk.centreBelowPitch, pkR = sqrt(pk.ballRadius ** 2 - pk.ballCentreAboveFace ** 2);
  const pocketDepth = (X, Y) => pk.enabled ? max(0, sqrt(max(0, pk.ballRadius ** 2 - (X - pkX) ** 2 - Y * Y)) - pk.ballCentreAboveFace) : 0;
  const inPocket = (x, y) => pkR - hypot(x - pkX, y), belowBevel = (x, y) => bevR - hypot(x, y);

  const half = sample(gapSegs, m, pk.enabled ? [inPocket, belowBevel] : [belowBevel]);
  const iP = pk.enabled ? half.findIndex((q) => inPocket(q.x, q.y) < 1e-6) : 0;
  const iB = half.findIndex((q) => belowBevel(q.x, q.y) < 1e-6);
  if (pk.enabled && iP > iB) throw new Error('pocket runs into the tooth bevel');
  half.forEach((q, i) => { q.d = i < iP ? pocketDepth(q.x, q.y) : i > iB ? bevelDepth(hypot(q.x, q.y)) : 0; });
  const cols = m.toothColumns, tipD = bevelDepth(tipR);

  const outerWall = [], flatOuter = [];
  for (let k = 0; k < N; k++) {
    const g = gapAngle(k), L = half.slice(1).reverse().map((q) => rot(mirror(q), g)), R = half.map((q) => rot(q, g));
    outerWall.push(...L, ...R);
    for (let c = 1; c < cols; c++) outerWall.push({ ...rot(tipSeg.at(0), lerp(0, step - 2 * aT, c / cols) + g), d: tipD });
    // flat face boundary: flank, pocket arc, flank, bevel start
    const flank = (a) => a.map((q) => [q.x, q.y]);
    flatOuter.push(...flank([...half.slice(max(iP, 1), iB + 1)].reverse().map((q) => rot(mirror(q), g))));
    const Q = half[iP], n = 2 * iP, w0 = atan2(-Q.y, Q.x - pkX), w1 = TAU - abs(w0);
    const rim = [];
    if (pk.enabled) for (let j = 0; j <= n; j++) { // pocket arc on the gap's inner side
      const w = lerp(w0, -w1, j / n), q = j === 0 ? mirror(Q) : j === n ? Q : { x: pkX + pkR * cos(w), y: pkR * sin(w) };
      rim.push(q); if (j > 0 && j < n) { const s = rot({ ...q, nx: 0, ny: 0 }, g); flatOuter.push([s.x, s.y]); }
    }
    flatOuter.push(...flank(half.slice(iP, iB + 1).map((q) => rot(q, g))));
    const phB = atan2(half[iB].y, half[iB].x);
    for (let c = 1; c < cols; c++) flatOuter.push(pol(bevR, g + lerp(phB, step - phB, c / cols)));

    for (const [z0, up] of [[T, 1], [0, -1]]) {
      if (pk.enabled) {
        const edge = [...half.slice(1, iP + 1).reverse().map(mirror), ...half.slice(0, iP + 1)], rows = [];
        for (let i = 0; i <= m.pocketRows; i++) rows.push(edge.map((e, j) => {
          const t = i / m.pocketRows, x = lerp(rim[j].x, e.x, t), y = lerp(rim[j].y, e.y, t);
          const d = i === 0 || j === 0 || j === n ? 0 : pocketDepth(x, y);
          const zc = pk.ballCentreAboveFace + pocketDepth(x, y), q = rot({ x, y, nx: -(x - pkX), ny: -y }, g);
          return M.v(q.x, q.y, z0 - up * d, [q.nx, q.ny, up * zc]);
        }));
        M.grid(rows);
      }
      const rows = [];
      for (let i = iB; i < half.length; i++) {
        const last = i === half.length - 1, q = half[i], r = last ? tipR : hypot(q.x, q.y), ph = last ? aT : atan2(q.y, q.x), row = [];
        const s = (r - bevR + bv.radius * sin(be)) / bv.radius;
        for (let c = 0; c <= cols; c++) {
          const a = g + lerp(ph, step - ph, c / cols), [x, y] = pol(r, a);
          row.push(M.v(x, y, z0 - up * bevelDepth(r), [s * cos(a), s * sin(a), up * sqrt(1 - s * s)]));
        }
        rows.push(row);
      }
      M.grid(rows);
    }
  }
  M.wall(outerWall, (q) => q.d, (q) => T - q.d);

  /* splined bore */
  const S = P.spline, fa = S.flankAngle * RAD, sStep = TAU / S.count;
  const f0 = [S.grooveRadius, S.flankOffset], fd = [-cos(fa), sin(fa)], fn = [-sin(fa), -cos(fa)]; // direction inwards, normal into the groove
  const onLine = (c) => { const t = (c[0] - f0[0]) * fd[0] + (c[1] - f0[1]) * fd[1]; return [f0[0] + fd[0] * t, f0[1] + fd[1] * t]; };
  const corner = (R, side) => { // centre at distance `side*R` from the flank and tangent to the end circle
    const o = [f0[0] + side * R * fn[0], f0[1] + side * R * fn[1]], rad = side > 0 ? S.grooveRadius - R : S.landRadius + R;
    const b = o[0] * fd[0] + o[1] * fd[1], c = o[0] ** 2 + o[1] ** 2 - rad * rad, t = -b - sqrt(b * b - c);
    return [o[0] + fd[0] * t, o[1] + fd[1] * t];
  };
  const cg = corner(S.grooveCornerRadius, 1), cl = corner(S.landCornerRadius, -1), tg = onLine(cg), tl = onLine(cl);
  const ag = atan2(cg[1], cg[0]), al = atan2(cl[1], cl[0]);
  const ang = (c, t) => atan2(t[1] - c[1], t[0] - c[0]);
  const splineHalf = sample([
    arc(0, 0, S.grooveRadius, 0, ag, -1), arc(...cg, S.grooveCornerRadius, ag, ang(cg, tg), -1), line(tg, tl, ...fn),
    arc(...cl, S.landCornerRadius, ang(cl, tl), -PI + al, 1), arc(0, 0, S.landRadius, al, sStep / 2, -1)], m);
  const bore = [];
  for (let k = 0; k < S.count; k++) {
    const g = S.groovePhase * RAD + k * sStep;
    bore.push(...splineHalf.slice(1).reverse().map((q) => rot(mirror(q), g)), ...splineHalf.slice(0, -1).map((q) => rot(q, g)));
  }
  const cskDepth = (c, r) => max(0, c.slope * (c.radius - r));
  M.wall(bore, (q) => cskDepth(S.countersinkBottom, hypot(q.x, q.y)), (q) => H - cskDepth(S.countersinkTop, hypot(q.x, q.y)));
  const rim = (r) => bore.map((q) => pol(r, atan2(q.y, q.x)));
  for (const [c, z0, up] of [[S.countersinkTop, H, 1], [S.countersinkBottom, 0, -1]]) {
    const out = rim(c.radius), rows = [0, 0.5, 1].map((t) => bore.map((q, i) => {
      const x = lerp(q.x, out[i][0], t), y = lerp(q.y, out[i][1], t), r = hypot(x, y);
      return M.v(x, y, t === 1 ? z0 : z0 - up * cskDepth(c, r), [-c.slope * x / r, -c.slope * y / r, up]);
    }));
    M.grid(rows, true);
  }

  /* lightening holes; the rims of the top chamfers follow the boss fillet where they overlap */
  const h = P.holes, B = P.boss, filR = B.radius + B.filletRadius, holeLoops = { top: [], bottom: [] }, notches = [];
  const topZ = (r) => r >= filR ? T : T + B.filletRadius - sqrt(max(0, B.filletRadius ** 2 - (filR - r) ** 2));
  for (let k = 0; k < h.count; k++) {
    const a = h.phase * RAD + k * TAU / h.count, cx = h.offset.x + h.circleRadius * cos(a), cy = h.offset.y + h.circleRadius * sin(a);
    const toAxis = atan2(-cy, -cx), rad = (t, d) => hypot(cx + d * cos(t), cy + d * sin(t));
    const inside = (t) => filR - rad(t, h.chamferRadius), cut = inside(toAxis) > 1e-4, w = cut ? bisect((u) => inside(toAxis + u), 0, PI) : 0;
    const ts = [], add = (from, to, n) => { for (let i = 0; i < n; i++) ts.push(lerp(from, to, i / n)); };
    let nIn = 0;
    if (cut) { nIn = max(6, ceil(2 * w / TAU * h.count * 12)); add(toAxis - w, toAxis + w, nIn); add(toAxis + w, toAxis - w + TAU, m.holeSegments - 8); } else add(toAxis, toAxis + TAU, m.holeSegments);
    const zRim = ts.map((t) => topZ(rad(t, h.chamferRadius))), cw = h.chamferRadius - h.radius;
    if (cut && rad(toAxis, h.chamferRadius) < B.radius) throw new Error('hole chamfer runs into the boss');
    const pt = (t, d) => [cx + d * cos(t), cy + d * sin(t)];
    const topLoop = ts.map((t) => pt(t, h.chamferRadius)), d1 = h.chamferSlope * cw;
    const cn = (t, i) => { const k = (zRim[i] - T + d1) / cw; return [-k * cos(t), -k * sin(t), 1]; };
    M.wall(ts.map((t) => { const [x, y] = pt(t, h.radius); return { x, y, nx: -cos(t), ny: -sin(t) }; }), () => d1, () => T - d1);
    M.grid([ts.map((t, i) => M.v(...pt(t, h.radius), T - d1, cn(t, i))),
      ts.map((t, i) => M.v(...topLoop[i], zRim[i], cn(t, i)))], true);
    M.grid([ts.map((t) => M.v(...pt(t, h.radius), d1, [-h.chamferSlope * cos(t), -h.chamferSlope * sin(t), -1])),
      ts.map((t) => M.v(...pt(t, h.chamferRadius), 0, [-h.chamferSlope * cos(t), -h.chamferSlope * sin(t), -1]))], true);
    holeLoops.bottom.push(ts.map((t) => pt(t, h.chamferRadius)));
    if (!cut) holeLoops.top.push(topLoop);
    else { // seen from the axis: inner arc borders the fillet, far arc borders the flat face
      const near = topLoop.slice(0, nIn + 1).map((q) => ({ q, a: mod(atan2(q[1], q[0]), TAU) })), far = [...topLoop.slice(nIn), topLoop[0]];
      if (mod(near[0].a - near.at(-1).a, TAU) < PI) { near.reverse(); far.reverse(); }
      notches.push({ near, far: far.reverse(), a0: near[0].a, span: mod(near.at(-1).a - near[0].a, TAU) });
    }
  }

  /* boss: angular stations shared by edge radius, wall and base fillet */
  const base = notches.length ? notches[0].a0 - 1e-3 : 0, ord = (s) => mod(s.a - base, TAU);
  let st = [];
  for (let i = 0; i < m.bossSegments; i++) {
    const a = TAU * i / m.bossSegments, pad = 0.3 * TAU / m.bossSegments;
    if (!notches.some((n) => mod(a - n.a0 + pad, TAU) < n.span + 2 * pad)) st.push({ a, q: pol(filR, a) });
  }
  for (const n of notches) n.near.forEach((e, i) => st.push({ ...e, notch: i === 0 ? n : null }));
  st.sort((p, q) => ord(p) - ord(q));
  const ring = (r, z, nr, nz) => [...st, st[0]].map((s, i) => { const a = s.a, ua = i === st.length ? TAU : ord(s); return M.v(...pol(r, s.a), z, [nr * cos(a), nr * sin(a), nz], r * ua, z); });
  const eR = B.edgeRadius, eRows = [];
  for (let i = 0; i <= 5; i++) { const t = i / 5 * PI / 2; eRows.push(ring(i ? B.radius - eR + eR * sin(t) : B.radius - eR, i === 5 ? H - eR : H - eR + eR * cos(t), sin(t), cos(t))); }
  M.grid(eRows);
  M.grid([ring(B.radius, H - eR, 1, 0), ring(B.radius, T + B.filletRadius, 1, 0)]);
  const fRows = [];
  for (let i = 0; i <= m.filletRows; i++) fRows.push(st.map((s) => {
    const rOut = hypot(...s.q), tOut = Math.acos(max(0, min(1, (filR - rOut) / B.filletRadius))), t = tOut * i / m.filletRows, end = i === m.filletRows;
    const r = filR - B.filletRadius * cos(t), z = end ? topZ(rOut > filR - 1e-9 ? filR : rOut) : T + B.filletRadius * (1 - sin(t));
    const [x, y] = end ? s.q : pol(i ? r : B.radius, s.a);
    return M.v(x, y, z, [cos(t) * cos(s.a), cos(t) * sin(s.a), sin(t)]);
  }));
  M.grid(fRows, true);

  /* flat faces */
  const flatInner = [];
  for (let i = 0; i < st.length; i++) {
    const n = st[i].notch;
    if (!n) { flatInner.push(st[i].q); continue; }
    flatInner.push(...n.far); i += n.near.length - 1;
  }
  M.face(flatOuter, [flatInner, ...holeLoops.top], T, 1);
  M.face(flatOuter, [rim(S.countersinkBottom.radius), ...holeLoops.bottom], 0, -1);
  M.face(st.map((s) => pol(B.radius - eR, s.a)), [rim(S.countersinkTop.radius)], H, 1);

  /* local mm, Z-up -> metres, Y-up, in the scan's position */
  const pos = new Float32Array(M.p.length), nor = new Float32Array(M.n.length), q9 = (v) => Math.round(v * 1e6) / 1e9;
  for (let i = 0; i < M.p.length; i += 3) {
    pos.set([q9(M.p[i] + P.axis.x), q9(M.p[i + 2]), q9(-(M.p[i + 1] + P.axis.y))], i);
    nor.set([M.n[i], M.n[i + 2], -M.n[i + 1]], i);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  geo.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
  geo.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(M.uv), 2));
  geo.setIndex(M.i);
  return geo;
}
