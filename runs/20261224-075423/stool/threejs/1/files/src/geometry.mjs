import * as THREE from 'three';
const D2R = Math.PI / 180;

/** Collects vertices in mm and emits a BufferGeometry in metres. */
class Mesher {
  constructor() { this.p = []; this.n = []; this.uv = []; this.i = []; }
  v(p, n, uv) {
    const l = Math.hypot(...n) || 1;
    this.p.push(p[0] / 1000, p[1] / 1000, p[2] / 1000);
    this.n.push(n[0] / l, n[1] / l, n[2] / l); this.uv.push(uv[0], uv[1]);
    return this.p.length / 3 - 1;
  }
  /** Triangle, wound to agree with its vertex normals; degenerate ones are dropped. */
  tri(a, b, c) {
    const P = (k) => new THREE.Vector3().fromArray(this.p, k * 3), N = (k) => new THREE.Vector3().fromArray(this.n, k * 3);
    const g = P(b).sub(P(a)).cross(P(c).sub(P(a)));
    if (g.length() < 1e-12) return;
    if (g.dot(N(a).add(N(b)).add(N(c))) < 0) this.i.push(a, c, b); else this.i.push(a, b, c);
  }
  quad(a, b, c, d) { this.tri(a, b, c); this.tri(a, c, d); }
  geometry() {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2));
    g.setIndex(this.i); return g;
  }
}

/* ---------- derived dimensions ---------- */
export function derive(P) {
  const { overall: O, seat: S, legs: L } = P;
  const X = O.width / 2, Z = O.depth / 2, yu = S.undersideHeight, yk = L.kneeHeight, b = L.kneeBlend;
  const lerp = (a, c, t) => a + (c - a) * t;
  const outer = (foot, top) => (y) => lerp(foot, top, y / yu);
  // piecewise linear inner face with a parabolic blend around the knee
  const inner = (foot, top) => (y) => {
    const m = (top - foot) / yk;
    if (y <= yk - b) return foot + m * y;
    if (y >= yk + b) return top;
    const t = y - (yk - b);
    return foot + m * (yk - b) + m * t - (m * t * t) / (4 * b);
  };
  const top = yu + S.thickness, a = S.bendAngle * D2R, Ri = S.bendInnerRadius;
  // straight part of the lip above the bend makes up the remaining height
  const lip = (O.height - top - Ri * (1 - Math.cos(a))) / Math.sin(a);
  if (lip < 0) throw new Error('bend radius too large for the overall height');
  const outerR = Ri + S.thickness;
  const arc = Ri * a;
  // rear-most point of the seat is placed so the bend starts just behind the rear legs
  const flat = S.frontZ + L.topOuterZ;
  return { X, Z, yu, top, a, Ri, outerR, lip, arc, flat, len: flat + arc + lip,
    ox: outer(X, L.topOuterX), oz: outer(Z, L.topOuterZ),
    ix: inner(X - L.footWidth, L.topInnerX), iz: inner(Z - L.footDepth, L.topInnerZ) };
}

/* ---------- seat: rounded blank bent along a profile ---------- */
export function seatGeometries(P) {
  const { seat: S, detail: Q } = P, d = derive(P), t = S.thickness, W = S.width / 2, e = S.edgeEase;
  // profile of the top face: s = developed length from the front edge; h = depth below top face
  const bend = (s, h) => {
    if (s <= d.flat) return { z: S.frontZ - s, y: d.top - h, n: [1, 0] };
    const th = Math.min((s - d.flat) / d.Ri, d.a), r = d.Ri + h, k = Math.max(0, s - d.flat - d.arc);
    const cz = S.frontZ - d.flat, cy = d.top + d.Ri;
    return { z: cz - r * Math.sin(th) - k * Math.cos(th), y: cy - r * Math.cos(th) + k * Math.sin(th), n: [Math.cos(th), Math.sin(th)] };
  };
  const at = (x, s, h) => { const q = bend(s, h); return [x, q.y, q.z]; };
  // local frame -> world normal: nx across, ns along the profile (rearwards), nt out of the top face
  const nrm = (s, nx, ns, nt) => { const [c, k] = bend(s, 0).n; return [nx, nt * c + ns * k, nt * k - ns * c]; };

  // one side of the developed outline, front (s=0) to rear (s=len), at x>0
  const half = [];
  const corner = (r, s0, from) => { for (let i = 0; i <= Q.cornerSegments; i++) {
    const f = (from + (i / Q.cornerSegments) * 90) * D2R; half.push({ x: W - r, s: s0, r, nx: Math.cos(f), ns: Math.sin(f) }); } };
  corner(S.frontCornerRadius, S.frontCornerRadius, -90);
  const sEnd = d.len - S.lipCornerRadius, marks = [];
  for (let i = 0; i <= 6; i++) marks.push(S.frontCornerRadius + (d.flat - S.frontCornerRadius) * i / 6);
  for (let i = 1; i <= Q.arcSegments; i++) marks.push(d.flat + d.arc * i / Q.arcSegments);
  for (const s of marks) if (s > S.frontCornerRadius + 1e-6 && s < sEnd - 1e-6) half.push({ x: W, s, r: 0, nx: 1, ns: 0 });
  corner(S.lipCornerRadius, sEnd, 0);
  const pos = (o, inset) => o.r ? [o.x + (o.r - inset) * o.nx, o.s + (o.r - inset) * o.ns] : [o.x - inset, o.s];

  // split long bent spans inside the lip corners so the faces follow the arc
  const faces = (h, nt, uv) => { const m = new Mesher(); let prev;
    for (const o of half) { const [x, s] = pos(o, e);
      const row = [-1, 1].map((k) => m.v(at(k * x, s, h), nrm(s, 0, 0, nt), uv(k * x, s)));
      if (prev) m.quad(prev[0], prev[1], row[1], row[0]); prev = row; }
    return m; };
  const u = (x) => (x + W) / (2 * W), v = (s) => 1 - s / d.len; // v=1 at the front edge
  const top = faces(0, 1, (x, s) => [u(x) * 0.5, v(s)]);
  const under = faces(t, -1, (x, s) => [0.5 + u(x) * 0.5, v(s)]);

  // edge band: eased arris, flat ply face, eased arris - swept right round the outline
  const sec = [];
  for (let i = 0; i <= Q.edgeSegments; i++) { const f = i / Q.edgeSegments * 90 * D2R; sec.push({ in: e * (1 - Math.sin(f)), h: e * (1 - Math.cos(f)), c: Math.sin(f), nt: Math.cos(f) }); }
  for (let i = 0; i <= Q.edgeSegments; i++) { const f = i / Q.edgeSegments * 90 * D2R; sec.push({ in: e * (1 - Math.cos(f)), h: t - e * (1 - Math.sin(f)), c: Math.cos(f), nt: -Math.sin(f) }); }
  const loop = [...half.map((o) => [o, 1]), ...half.slice().reverse().map((o) => [o, -1])]; loop.push(loop[0]);
  const m = new Mesher(); let prev, run = 0, last;
  for (const [o, k] of loop) {
    const [cx, cs] = pos(o, 0); if (last) run += Math.hypot(k * cx - last[0], cs - last[1]); last = [k * cx, cs];
    const row = sec.map((q) => { const [x, s] = pos(o, q.in); return m.v(at(k * x, s, q.h), nrm(s, k * o.nx * q.c, o.ns * q.c, q.nt), [run / 400, 1 - q.h / t]); });
    if (prev) for (let j = 0; j + 1 < row.length; j++) m.quad(prev[j], prev[j + 1], row[j + 1], row[j]);
    prev = row;
  }
  return { top: top.geometry(), under: under.geometry(), edge: m.geometry() };
}

/* ---------- solid-wood members: lofted rounded rectangles ---------- */
/** stations: [{o:[x,y,z] , a:[..], b:[..], hw, hd}] centre, section axes, half sizes. uvBox: atlas cell in metres-> uv */
function loft(stations, radius, seg, cell, capA = true, capB = true) {
  const m = new Mesher(), rings = [];
  const outline = (hw, hd) => { const r = Math.min(radius, hw * .9, hd * .9), pts = [];
    [[1, -1, -90], [1, 1, 0], [-1, 1, 90], [-1, -1, 180]].forEach(([sx, sy, a0]) => { for (let i = 0; i <= seg; i++) {
      const f = (a0 + 90 * i / seg) * D2R; pts.push([sx * (hw - r) + r * Math.cos(f), sy * (hd - r) + r * Math.sin(f), Math.cos(f), Math.sin(f)]); } });
    pts.push(pts[0]); return pts; };
  const comb = (o, a, x, b, y) => [0, 1, 2].map((k) => o[k] + a[k] * x + b[k] * y);
  const ref = outline(Math.max(...stations.map((s) => s.hw)), Math.max(...stations.map((s) => s.hd)));
  const per = [0]; for (let i = 1; i < ref.length; i++) per.push(per[i - 1] + Math.hypot(ref[i][0] - ref[i - 1][0], ref[i][1] - ref[i - 1][1]));
  let len = 0; const run = stations.map((s, i) => i ? (len += Math.hypot(...s.o.map((c, k) => c - stations[i - 1].o[k]))) : 0);
  const pts = stations.map((s) => outline(s.hw, s.hd).map((q) => comb(s.o, s.a, q[0], s.b, q[1])));
  const sub = (p, q) => p.map((c, k) => c - q[k]), cross = (p, q) => [p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0]];
  stations.forEach((s, i) => {
    const q = outline(s.hw, s.hd), lo = Math.max(0, i - 1), hi = Math.min(stations.length - 1, i + 1);
    rings.push(q.map((c, j) => { // normal = section normal made perpendicular to the longitudinal tangent
      const tl = sub(pts[hi][j], pts[lo][j]), L = Math.hypot(...tl), tn = tl.map((x) => x / L);
      const n0 = comb([0, 0, 0], s.a, c[2], s.b, c[3]), dt = n0[0] * tn[0] + n0[1] * tn[1] + n0[2] * tn[2];
      return m.v(pts[i][j], n0.map((x, k) => x - dt * tn[k]), cell(per[j], run[i])); }));
    if (i) for (let j = 0; j + 1 < q.length; j++) m.quad(rings[i - 1][j], rings[i - 1][j + 1], rings[i][j + 1], rings[i][j]);
  });
  const cap = (i, sgn) => { const s = stations[i], n = cross(s.a, s.b), dir = sub(stations.at(-1).o, stations[0].o);
    const k = (n[0] * dir[0] + n[1] * dir[1] + n[2] * dir[2] > 0 ? 1 : -1) * sgn, nn = n.map((x) => x * k);
    const c = m.v(s.o, nn, cell(per.at(-1) / 2, run[i])), r = pts[i].map((p, j) => m.v(p, nn, cell(per[j], run[i])));
    for (let j = 0; j + 1 < r.length; j++) m.tri(c, r[j], r[j + 1]); };
  if (capA) cap(0, -1); if (capB) cap(stations.length - 1, 1);
  return m.geometry();
}

export function legGeometry(P, sx, sz, cell) {
  const { legs: L, detail: Q } = P, d = derive(P), ys = [0, 110, 220, 330, 440].filter((y) => y < L.kneeHeight - L.kneeBlend - 5);
  for (let i = 0; i <= Q.kneeSegments; i++) ys.push(L.kneeHeight - L.kneeBlend + 2 * L.kneeBlend * i / Q.kneeSegments);
  ys.push(d.yu);
  const st = ys.map((y) => { const xo = d.ox(y), xi = d.ix(y), zo = d.oz(y), zi = d.iz(y);
    return { o: [sx * (xo + xi) / 2, y, sz * (zo + zi) / 2], a: [sx, 0, 0], b: [0, 0, sz], hw: (xo - xi) / 2, hd: (zo - zi) / 2 }; });
  return loft(st, L.edgeRadius, 4, cell);
}

/** Horizontal rail between two legs; the ends are mitred to the legs' inner faces. */
export function railGeometry(P, { axis, side, y0, y1, face, thickness, radius }, cell) {
  const d = derive(P), end = axis === 'x' ? d.ix : d.iz, embed = 0.4;
  const ym = (y0 + y1) / 2, hh = (y1 - y0) / 2, c = side * (face - thickness / 2);
  const slope = (end(y1) - end(y0)) / (y1 - y0); // skewed section axis keeps the end faces flush with the leg
  const st = [-1, 1].map((k) => { const e = k * (end(ym) + embed);
    return { o: axis === 'x' ? [e, ym, c] : [c, ym, e], a: axis === 'x' ? [k * slope, 1, 0] : [0, 1, k * slope], b: axis === 'x' ? [0, 0, side] : [side, 0, 0], hw: hh, hd: thickness / 2 }; });
  return loft(st, radius, 4, cell);
}
