// Parametric 13-tooth motorcycle front sprocket. All dimensions in millimetres / degrees.
// Local frame: axis = +Z, back face at z = 0, hub collar towards +Z.
import * as THREE from 'three';

export const PARAMS = {
  position: [0, 0.495],            // axis position in the local XY plane
  plate: { thickness: 5.845, edgeRound: 0.1 },
  teeth: {
    count: 13, phase: 7.654,       // phase: direction of a tooth centre line
    tipRadius: 35.81, tipCorner: 0.45,
    seatCentre: 33.63, seatRadius: 5.48, seatAngle: 57.5,   // roller seat
    workRadius: 22.33, workAngle: 4.32,                     // working curve
    flankLength: 1.0, toppingRadius: 8.31,                  // straight flank, convex topping curve
  },
  bevel: { startRadius: 29.66, startSlope: 0.05, radius: 15.9 },     // tooth side bevel (both faces)
  scallop: { centre: 29.0, rimRadius: 3.335, sphereRadius: 5.5 },    // mud-relief scoops in every gap (both faces)
  hub: { radius: 17.0, height: 8.805, edgeRound: 0.25, baseFillet: 0.87 },
  bore: {
    splines: 15, groovePhase: 1.971,
    grooveRadius: 12.53, tipRadius: 11.026,
    halfWidth: 1.1265, halfWidthAt: 11.8, flankSlope: 0.5657,  // groove half width at given x, and its taper
    grooveFillet: 0.34, tipFillet: 0.78,
    chamferRadius: 13.17, chamferSlope: 0.41,
  },
  holes: {
    count: 8, pitchRadius: 21.04, phase: -12.478, radius: 2.504,
    patternOffset: [0.2275, -0.017],   // pattern is slightly eccentric on the real part
    chamferRadius: 2.92, chamferDepth: 0.24,
  },
  finish: { grainTile: 9, textureSize: 512, seed: 7 },
  quality: { seat: 14, work: 5, flank: 3, topping: 10, corner: 5, tip: 4, scallopRows: 8, loftRows: 3, round: 3, fillet: 8, hole: 72 },
};

const RAD = Math.PI / 180, lerp = (a, b, t) => a + (b - a) * t;
const rot = ([x, y], a) => [x * Math.cos(a) - y * Math.sin(a), x * Math.sin(a) + y * Math.cos(a)];

// ---------------------------------------------------------------- surface patches
class Patch {
  constructor() { this.p = []; this.n = []; this.uv = []; this.i = []; }
  vert(p, n, uv) { const l = Math.hypot(...n); this.p.push(...p); this.n.push(n[0] / l, n[1] / l, n[2] / l); this.uv.push(...uv); return this.p.length / 3 - 1; }
  tri(a, b, c) {
    const P = k => new THREE.Vector3().fromArray(this.p, 3 * k), N = k => new THREE.Vector3().fromArray(this.n, 3 * k);
    const A = P(a), g = P(b).sub(A).cross(P(c).sub(A));
    if (g.length() < 1e-9) return;                                   // collapsed corner
    if (g.dot(N(a).add(N(b)).add(N(c))) < 0) this.i.push(a, c, b); else this.i.push(a, b, c);
  }
  // rows of {p, n, uv?}; consecutive rows are joined by quads
  grid(rows) {
    const id = rows.map(r => r.map(v => this.vert(v.p, v.n, v.uv ?? [v.p[0], v.p[1]])));
    for (let a = 0; a + 1 < id.length; a++) for (let b = 0; b + 1 < id[a].length; b++) {
      const q = [id[a][b], id[a][b + 1], id[a + 1][b + 1], id[a + 1][b]];
      this.tri(q[0], q[1], q[2]); this.tri(q[0], q[2], q[3]);
    }
  }
  geometry(tile) {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv.map(v => v / tile), 2));
    g.setIndex(this.i);
    return g;
  }
}

// ---------------------------------------------------------------- 2D profiles
// Half tooth gap, from gap centre (on +X) to tooth centre line. fn(t) -> {p, n (pointing out of the metal)}
function toothSegments(P, Q) {
  const T = P.teeth, half = Math.PI / T.count, a1 = T.seatAngle * RAD, a2 = a1 + T.workAngle * RAD;
  const seat = t => { const a = a1 * t; return { p: [T.seatCentre - T.seatRadius * Math.cos(a), T.seatRadius * Math.sin(a)], n: [Math.cos(a), -Math.sin(a)] }; };
  const e1 = seat(1).p, wc = [e1[0] + T.workRadius * Math.cos(a1), e1[1] - T.workRadius * Math.sin(a1)];
  const work = t => { const a = lerp(a1, a2, t); return { p: [wc[0] - T.workRadius * Math.cos(a), wc[1] + T.workRadius * Math.sin(a)], n: [Math.cos(a), -Math.sin(a)] }; };
  const e2 = work(1).p, n2 = [Math.cos(a2), -Math.sin(a2)];
  const flank = t => ({ p: [e2[0] + T.flankLength * t * Math.sin(a2), e2[1] + T.flankLength * t * Math.cos(a2)], n: n2 });
  const e3 = flank(1).p, tc = [e3[0] - T.toppingRadius * n2[0], e3[1] - T.toppingRadius * n2[1]];
  // corner circle, internally tangent to topping circle and tip circle
  const r1 = T.toppingRadius - T.tipCorner, r2 = T.tipRadius - T.tipCorner, d = Math.hypot(...tc), b0 = Math.atan2(tc[1], tc[0]);
  const b = Math.acos((r2 * r2 + d * d - r1 * r1) / (2 * r2 * d));
  const cc = [b0 - b, b0 + b].map(a => [r2 * Math.cos(a), r2 * Math.sin(a)])
    .sort((u, v) => (v[0] - tc[0]) * n2[0] + (v[1] - tc[1]) * n2[1] - (u[0] - tc[0]) * n2[0] - (u[1] - tc[1]) * n2[1])[0];
  const arc = (c, r, s, e) => t => { const a = lerp(s, e, t); return { p: [c[0] + r * Math.cos(a), c[1] + r * Math.sin(a)], n: [Math.cos(a), Math.sin(a)] }; };
  const h3 = Math.atan2(cc[1] - tc[1], cc[0] - tc[0]), h4 = Math.atan2(cc[1], cc[0]);
  if (h4 >= half) throw new Error('tooth is pointed: reduce tipRadius');
  return [[seat, Q.seat], [work, Q.work], [flank, Q.flank], [arc(tc, T.toppingRadius, Math.atan2(n2[1], n2[0]), h3), Q.topping],
    [arc(cc, T.tipCorner, h3, h4), Q.corner], [arc([0, 0], T.tipRadius, h4, half), Q.tip]];
}

const bevelDepth = (B, r) => {
  if (r <= B.startRadius) return { d: 0, s: 0 };
  const th = Math.atan(B.startSlope), u = r - B.startRadius + B.radius * Math.sin(th), q = Math.sqrt(B.radius ** 2 - u * u);
  return { d: B.radius * Math.cos(th) - q, s: u / q };
};
const scallopDepth = (S, x, y) => {
  const h = Math.sqrt(S.sphereRadius ** 2 - S.rimRadius ** 2), dx = x - S.centre, q = Math.sqrt(S.sphereRadius ** 2 - dx * dx - y * y);
  return { d: Math.max(0, q - h), n: [-dx, -y, q] };
};

function toothProfile(P) {
  const Q = P.quality, segs = toothSegments(P, Q), c = P.plate.edgeRound;
  const at = u => { const i = Math.min(Math.floor(u), segs.length - 1), v = segs[i][0](u - i); v.u = u; v.in = [v.p[0] - c * v.n[0], v.p[1] - c * v.n[1]]; return v; };
  const root = (f, a, b) => { for (let i = 0; i < 60; i++) { const m = (a + b) / 2; if (f(at(m)) < 0) a = m; else b = m; } return (a + b) / 2; };
  const uA = root(v => Math.hypot(v.in[0] - P.scallop.centre, v.in[1]) - P.scallop.rimRadius, 0, 3);
  const uB = root(v => Math.hypot(...v.in) - P.bevel.startRadius, 0, 4);
  if (uA >= uB) throw new Error('scallop overlaps tooth bevel');
  let us = [uA, uB];
  segs.forEach(([, n], i) => { for (let k = 0; k < n; k++) us.push(i + k / n); });
  us.push(segs.length);
  us.sort((a, b) => a - b);
  const keep = [uA, uB];
  us = us.filter(u => keep.includes(u) || keep.every(k => Math.abs(k - u) > 0.02));
  const nodes = us.map(at);
  let s = 0; nodes.forEach((v, i) => { if (i) s += Math.hypot(v.p[0] - nodes[i - 1].p[0], v.p[1] - nodes[i - 1].p[1]); v.s = s; });
  return { nodes, A: us.indexOf(uA), B: us.indexOf(uB), K: us.indexOf(4) };   // K: start of the tip corner
}

// Closed spline-bore profile as polar samples, sorted by angle. n points into the bore.
function boreProfile(P) {
  const B = P.bore, step = 2 * Math.PI / B.splines, half = step / 2;
  const hit = R => { let x = R; for (let i = 0; i < 30; i++) x = Math.sqrt(R * R - (B.halfWidth - B.flankSlope * (x - B.halfWidthAt)) ** 2); return [x, B.halfWidth - B.flankSlope * (x - B.halfWidthAt)]; };
  const polar = (R, a) => [R * Math.cos(a), R * Math.sin(a)], ang = p => Math.atan2(p[1], p[0]);
  const fillet = (a, b, c, R, n, sign) => {
    const unit = (p, q) => { const l = Math.hypot(p[0] - q[0], p[1] - q[1]); return [(p[0] - q[0]) / l, (p[1] - q[1]) / l]; };
    const u = unit(a, b), v = unit(c, b), h = Math.acos(u[0] * v[0] + u[1] * v[1]) / 2, m = unit([u[0] + v[0], u[1] + v[1]], [0, 0]);
    const o = [b[0] + m[0] * R / Math.sin(h), b[1] + m[1] * R / Math.sin(h)], k = R / Math.tan(h);
    const s = ang([b[0] + u[0] * k - o[0], b[1] + u[1] * k - o[1]]), e = ang([b[0] + v[0] * k - o[0], b[1] + v[1] * k - o[1]]);
    const d = THREE.MathUtils.euclideanModulo(e - s + Math.PI, 2 * Math.PI) - Math.PI;
    return Array.from({ length: n + 1 }, (_, i) => { const t = s + d * i / n; return { p: [o[0] + R * Math.cos(t), o[1] + R * Math.sin(t)], n: [sign * Math.cos(t), sign * Math.sin(t)] }; });
  };
  const a = hit(B.grooveRadius), b = hit(B.tipRadius);
  const f1 = fillet(polar(B.grooveRadius, ang(a) - 0.02), a, b, B.grooveFillet, 5, -1);
  const f2 = fillet(a, b, polar(B.tipRadius, ang(b) + 0.02), B.tipFillet, 7, 1);
  const arc = (R, s, e, n) => Array.from({ length: n + 1 }, (_, i) => { const t = lerp(s, e, i / n); return { p: polar(R, t), n: [-Math.cos(t), -Math.sin(t)] }; });
  const h = [...arc(B.grooveRadius, 0, ang(f1[0].p), 5).slice(0, -1), ...f1, ...f2, ...arc(B.tipRadius, ang(f2.at(-1).p), half, 4).slice(1)];
  const mir = v => ({ p: [v.p[0], -v.p[1]], n: [v.n[0], -v.n[1]] });
  const one = [...h.slice(1, -1).reverse().map(mir), ...h], out = [];
  for (let k = 0; k < B.splines; k++) for (const v of one) { const w = B.groovePhase * RAD + k * step; out.push({ p: rot(v.p, w), n: rot(v.n, w) }); }
  let s = 0; out.forEach((v, i) => { if (i) s += Math.hypot(v.p[0] - out[i - 1].p[0], v.p[1] - out[i - 1].p[1]); v.s = s; v.r = Math.hypot(...v.p); v.a = ang(v.p); });
  return out;
}

// ---------------------------------------------------------------- solid
export function buildPatches(P = PARAMS) {
  const Q = P.quality, H = P.plate.thickness, c = P.plate.edgeRound, part = {};
  const wrap = len => Math.max(1, Math.round(len / P.finish.grainTile)) * P.finish.grainTile / len;   // whole texture repeats around closed walls
  for (const k of ['plate_faces', 'tooth_bevels', 'mud_scallops', 'tooth_flanks', 'hub_collar', 'spline_bore', 'lightening_holes']) part[k] = new Patch();
  const { nodes, A, B, K } = toothProfile(P), N = nodes.length - 1, per = 2 * Math.PI / P.teeth.count;
  const bore = boreProfile(P), ring = [...bore, bore[0]];

  const holeCentres = Array.from({ length: P.holes.count }, (_, i) => {
    const a = (P.holes.phase + 360 * i / P.holes.count) * RAD;
    return [P.holes.patternOffset[0] + P.holes.pitchRadius * Math.cos(a), P.holes.patternOffset[1] + P.holes.pitchRadius * Math.sin(a)];
  });
  const filletR = P.hub.radius + P.hub.baseFillet;
  for (const h of holeCentres) if (Math.hypot(...h) - P.holes.chamferRadius <= filletR) throw new Error('hole chamfer runs into hub fillet');

  const mir = (v, on) => on ? { ...v, p: [v.p[0], -v.p[1]], in: [v.in[0], -v.in[1]], n: [v.n[0], -v.n[1]] } : v;
  // depth of the side face below the plate face at a profile node
  const depthAt = i => i <= A ? scallopDepth(P.scallop, ...nodes[i].in).d : i >= B ? bevelDepth(P.bevel, Math.hypot(...nodes[i].in)).d : 0;

  for (const side of [1, -1]) {
    const zf = d => side > 0 ? H - d : d, outline = [];
    for (let k = 0; k < P.teeth.count; k++) {
      const gap = P.teeth.phase * RAD + (k - 0.5) * per, W = (p, d) => [...rot(p, gap), zf(d)], Nn = (x, y, z) => [...rot([x, y], gap), side * z];

      // scallop: spherical patch between rim circle and gap edge
      const S = P.scallop, edge = [];
      for (let i = -A; i <= A; i++) edge.push(mir(nodes[Math.abs(i)], i < 0));
      const a0 = Math.atan2(nodes[A].in[1], nodes[A].in[0] - S.centre), len = nodes[A].s;
      const rim = edge.map((v, j) => {
        if (j === 0 || j === 2 * A) return v.in;
        const f = (Math.sign(j - A) * v.s / len + 1) / 2, a = lerp(2 * Math.PI - a0, a0, f);
        return [S.centre + S.rimRadius * Math.cos(a), S.rimRadius * Math.sin(a)];
      });
      part.mud_scallops.grid(Array.from({ length: Q.scallopRows + 1 }, (_, r) => edge.map((v, j) => {
        const t = r / Q.scallopRows, x = lerp(rim[j][0], v.in[0], t), y = lerp(rim[j][1], v.in[1], t), q = scallopDepth(S, x, y);
        return { p: W([x, y], r ? q.d : 0), n: Nn(...q.n) };
      })));

      // tooth bevel: surface of revolution, following the tooth outline
      const tip = []; for (let i = K; i < N; i++) tip.push(nodes[i]);
      const tipIn = [...tip.map(v => v.in), nodes[N].in, ...tip.map(v => rot([v.in[0], -v.in[1]], per)).reverse()];
      const an = tipIn.map(p => Math.atan2(p[1], p[0]) - per / 2), frac = an.map(a => a / an.at(-1));
      const bv = (r, a) => { const q = bevelDepth(P.bevel, r + 1e-9); return { p: W([r * Math.cos(a), r * Math.sin(a)], q.d), n: Nn(q.s * Math.cos(a), q.s * Math.sin(a), 1) }; };
      const row = i => { const [x, y] = nodes[i].in, r = Math.hypot(x, y), h = per / 2 - Math.atan2(y, x); return frac.map(f => [r, per / 2 + f * h]); };
      const rows = []; for (let i = B; i <= K; i++) rows.push(row(i));
      const last = rows.at(-1);
      for (let j = 1; j <= Q.loftRows; j++) rows.push(last.map(([r, a], m) => [lerp(r, Math.hypot(...tipIn[m]), j / Q.loftRows), lerp(a, an[m] + per / 2, j / Q.loftRows)]));
      part.tooth_bevels.grid(rows.map(r => r.map(([q, a]) => bv(q, a))));

      // plate face outline of this pitch
      for (const p of rim) outline.push(rot(p, gap));
      for (let i = A + 1; i < B; i++) outline.push(rot(nodes[i].in, gap));
      for (const [r, a] of rows[0]) outline.push(rot([r * Math.cos(a), r * Math.sin(a)], gap));
      for (let i = B - 1; i > A; i--) outline.push(rot([nodes[i].in[0], -nodes[i].in[1]], gap + per));
    }

    // plane face with hub (or bore) and hole openings
    const bz = P.bore, inner = bore.map(v => { const r = side > 0 ? filletR : bz.chamferRadius; return [r * Math.cos(v.a), r * Math.sin(v.a)]; });
    const circles = holeCentres.map(h => Array.from({ length: Q.hole }, (_, i) => { const a = 2 * Math.PI * i / Q.hole; return [h[0] + P.holes.chamferRadius * Math.cos(a), h[1] + P.holes.chamferRadius * Math.sin(a)]; }));
    const v2 = l => l.map(p => new THREE.Vector2(...p)), holes = [inner, ...circles], f = part.plate_faces, base = f.p.length / 3;
    const tris = THREE.ShapeUtils.triangulateShape(v2(outline), holes.map(v2));
    for (const p of [outline, ...holes].flat()) f.vert([...p, zf(0)], [0, 0, side], p);
    for (const t of tris) f.tri(...t.map(i => i + base));

    // hole chamfers
    const hc = P.holes, cr = hc.chamferRadius - hc.radius;
    for (const h of holeCentres) part.lightening_holes.grid([[hc.chamferRadius, 0], [hc.radius, hc.chamferDepth]].map(([r, d]) => Array.from({ length: Q.hole + 1 }, (_, i) => {
      const a = 2 * Math.PI * i / Q.hole; return { p: [h[0] + r * Math.cos(a), h[1] + r * Math.sin(a), zf(d)], n: [-hc.chamferDepth * Math.cos(a), -hc.chamferDepth * Math.sin(a), side * cr] };
    })));
    // lead-in cone of the spline bore
    const zb = side > 0 ? P.hub.height : 0;
    part.spline_bore.grid([0, 1].map(q => ring.map(v => {
      const r = q ? v.r : bz.chamferRadius, d = (bz.chamferRadius - r) * bz.chamferSlope;
      return { p: [r * Math.cos(v.a), r * Math.sin(v.a), zb - side * d], n: [-bz.chamferSlope * Math.cos(v.a), -bz.chamferSlope * Math.sin(v.a), side] };
    })));
  }

  // tooth flanks: rounded edge - wall - rounded edge, all around
  for (let k = 0; k < P.teeth.count; k++) {
    const gap = P.teeth.phase * RAD + (k - 0.5) * per, loop = [];
    for (let i = -N; i <= N; i++) loop.push({ v: mir(nodes[Math.abs(i)], i < 0), d: depthAt(Math.abs(i)), s: Math.sign(i) * nodes[Math.abs(i)].s });
    const ringOf = (t, side) => loop.map(({ v, d, s }) => {
      const a = t * Math.PI / 2, z = d + c * (1 - Math.cos(a)), pz = side > 0 ? H - z : z, o = c * Math.sin(a);
      return { p: [...rot([v.in[0] + v.n[0] * o, v.in[1] + v.n[1] * o], gap), pz], n: [...rot([v.n[0] * Math.sin(a), v.n[1] * Math.sin(a)], gap), side * Math.cos(a)], uv: [s * wrap(2 * nodes[N].s), pz] };
    });
    const rows = [];
    for (let j = 0; j <= Q.round; j++) rows.push(ringOf(j / Q.round, 1));
    for (let j = Q.round; j >= 0; j--) rows.push(ringOf(j / Q.round, -1));
    part.tooth_flanks.grid(rows);
  }

  // hub collar: revolved section (r, z, nr, nz)
  const hb = P.hub, sec = [[P.bore.chamferRadius, hb.height, 0, 1]];
  for (let i = 0; i <= 5; i++) { const a = Math.PI / 2 * i / 5; sec.push([hb.radius - hb.edgeRound * (1 - Math.sin(a)), hb.height - hb.edgeRound * (1 - Math.cos(a)), Math.sin(a), Math.cos(a)]); }
  for (let i = 0; i <= Q.fillet; i++) { const a = Math.PI / 2 * i / Q.fillet; sec.push([filletR - hb.baseFillet * Math.cos(a), H + hb.baseFillet * (1 - Math.sin(a)), Math.cos(a), Math.sin(a)]); }
  let l = 0; const arcLen = sec.map((s, i) => i ? l += Math.hypot(s[0] - sec[i - 1][0], s[1] - sec[i - 1][1]) : 0);
  // planar mapping on the annulus, wrapped mapping on the wall
  const turn = 2 * Math.PI, a0 = ring[0].a, hubRow = ([r, z, nr, nz], uv) => ring.map((v, i) => {
    const w = i === ring.length - 1 ? turn : THREE.MathUtils.euclideanModulo(v.a - a0, turn);
    return { p: [r * Math.cos(v.a), r * Math.sin(v.a), z], n: [nr * Math.cos(v.a), nr * Math.sin(v.a), nz], uv: uv && [w * hb.radius * wrap(turn * hb.radius), uv] };
  });
  part.hub_collar.grid(sec.slice(0, 2).map(s => hubRow(s)));
  part.hub_collar.grid(sec.slice(1).map((s, i) => hubRow(s, arcLen[i + 1])));

  // spline walls
  const bd = r => (P.bore.chamferRadius - r) * P.bore.chamferSlope, total = bore.at(-1).s + Math.hypot(bore[0].p[0] - bore.at(-1).p[0], bore[0].p[1] - bore.at(-1).p[1]);
  part.spline_bore.grid([1, 0].map(q => ring.map((v, i) => { const z = q ? hb.height - bd(v.r) : bd(v.r); return { p: [...v.p, z], n: [...v.n, 0], uv: [(i === ring.length - 1 ? total : v.s) * wrap(total), z] }; })));
  // hole walls
  for (const h of holeCentres) part.lightening_holes.grid([H - P.holes.chamferDepth, P.holes.chamferDepth].map(z => Array.from({ length: Q.hole + 1 }, (_, i) => {
    const a = 2 * Math.PI * i / Q.hole; return { p: [h[0] + P.holes.radius * Math.cos(a), h[1] + P.holes.radius * Math.sin(a), z], n: [-Math.cos(a), -Math.sin(a), 0], uv: [a * P.holes.radius * wrap(2 * Math.PI * P.holes.radius), z] };
  })));
  return part;
}

// ---------------------------------------------------------------- procedural finish
function tileNoise(size, cells, rnd) {                                 // periodic smooth value noise, -1..1
  const g = Float32Array.from({ length: cells * cells }, () => rnd() * 2 - 1), out = new Float32Array(size * size), s = t => t * t * (3 - 2 * t);
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
    const u = x * cells / size, v = y * cells / size, i = Math.floor(u), j = Math.floor(v), a = s(u - i), b = s(v - j), G = (p, q) => g[(q % cells) * cells + p % cells];
    out[y * size + x] = lerp(lerp(G(i, j), G(i + 1, j), a), lerp(G(i, j + 1), G(i + 1, j + 1), a), b);
  }
  return out;
}
function finishTextures(F, { bump, rough, roughVar, name }) {
  let s = F.seed; const rnd = () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const n = F.textureSize, o = [8, 48, 96, 200].map(c => tileNoise(n, c, rnd)), nor = new Uint8ClampedArray(n * n * 4), orm = nor.slice(), col = nor.slice();
  const h = i => 0.35 * o[1][i] + 0.4 * o[2][i] + 0.25 * o[3][i], at = (x, y) => h(((y + n) % n) * n + (x + n) % n);
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    const i = y * n + x, dx = (at(x + 1, y) - at(x - 1, y)) * bump, dy = (at(x, y + 1) - at(x, y - 1)) * bump, l = Math.hypot(dx, dy, 1);
    nor.set([127.5 - 127.5 * dx / l, 127.5 - 127.5 * dy / l, 127.5 + 127.5 / l, 255].map(Math.round), 4 * i);
    const r = rough + roughVar * (0.2 * o[0][i] + 0.9 * h(i));
    orm.set([255, Math.round(255 * Math.min(1, r)), 255, 255], 4 * i);
    const c = Math.round(246 + 2 * o[0][i] + 7 * h(i)); col.set([c, c, c, 255], 4 * i);
  }
  const tex = (d, t, srgb) => {
    const m = new THREE.DataTexture(d, n, n, THREE.RGBAFormat); m.name = `${name}_${t}`; m.wrapS = m.wrapT = THREE.RepeatWrapping;
    m.magFilter = THREE.LinearFilter; m.minFilter = THREE.LinearMipmapLinearFilter; m.generateMipmaps = true; m.needsUpdate = true;
    if (srgb) m.colorSpace = THREE.SRGBColorSpace; return m;
  };
  const mr = tex(orm, 'metalRough');
  return { map: tex(col, 'colour', true), normalMap: tex(nor, 'normal'), roughnessMap: mr, metalnessMap: mr };
}

export function createSprocket(P = PARAMS) {
  const steel = (name, color, opt) => new THREE.MeshStandardMaterial({ name, color, metalness: 1, roughness: 1, normalScale: new THREE.Vector2(1, -1), ...finishTextures(P.finish, { name, ...opt }) });
  const face = steel('satin_steel', '#b4b3af', { bump: 0.28, rough: 0.42, roughVar: 0.10 });      // tumbled, satin silver-grey
  const cut = steel('machined_steel', '#a09f9c', { bump: 0.5, rough: 0.50, roughVar: 0.12 });     // blanked / broached edges, coarser
  const mats = { tooth_flanks: cut, spline_bore: cut, lightening_holes: cut };
  const group = new THREE.Group(); group.name = 'front_sprocket_13T';
  // mm, Z-up part frame -> metres, Y-up scan frame
  const M = new THREE.Matrix4().makeRotationX(-Math.PI / 2).multiply(new THREE.Matrix4().makeScale(1e-3, 1e-3, 1e-3))
    .multiply(new THREE.Matrix4().makeTranslation(P.position[0], P.position[1], 0));
  for (const [name, patch] of Object.entries(buildPatches(P))) {
    const g = patch.geometry(P.finish.grainTile); g.applyMatrix4(M);
    const m = new THREE.Mesh(g, mats[name] ?? face); m.name = name; group.add(m);
  }
  return group;
}
