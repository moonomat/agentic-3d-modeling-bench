// Parametric builder: PARAMS -> THREE.Group. Operations: swept bend + rounded outline (seat),
// tapered loft with knee (legs), rounded bars trimmed to the leg faces (aprons, stretchers).
import * as THREE from 'three';
import { mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';
import { solidWood, veneer, plyEdge } from './textures.js';

const V3 = THREE.Vector3;

// ---------- quad soup with area-weighted smooth normals ----------
class Mesher {
  constructor() { this.p = []; this.uv = []; }
  tri(a, b, c, ua, ub, uc) { this.p.push(...a, ...b, ...c); this.uv.push(...ua, ...ub, ...uc); }
  quad(a, b, c, d, ua, ub, uc, ud) { this.tri(a, b, c, ua, ub, uc); this.tri(a, c, d, ua, uc, ud); }
  geometry() {
    const { p } = this, acc = new Map(), n = new Float32Array(p.length), key = i => `${Math.round(p[i] * 1e6)},${Math.round(p[i + 1] * 1e6)},${Math.round(p[i + 2] * 1e6)}`;
    const a = new V3(), b = new V3(), c = new V3();
    for (let i = 0; i < p.length; i += 9) {
      a.fromArray(p, i); b.fromArray(p, i + 3).sub(a); c.fromArray(p, i + 6).sub(a); b.cross(c);
      for (let j = 0; j < 9; j += 3) { const k = key(i + j); (acc.get(k) || acc.set(k, new V3()).get(k)).add(b); }
    }
    for (let i = 0; i < p.length; i += 3) a.copy(acc.get(key(i))).normalize().toArray(n, i);
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
    g.setAttribute('normal', new THREE.BufferAttribute(n, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2));
    return mergeVertices(g, 1e-6);
  }
}

// rounded-rectangle outline in unit form: list of {a,b, na,nb, face}; a,b in [0,1] picks the side, na/nb the arc direction
function roundRect(seg = 3) {
  const out = [], corners = [[1, 1, 0], [0, 1, 90], [0, 0, 180], [1, 0, 270]];
  for (const [a, b, st] of corners) for (let i = 0; i <= seg; i++) {
    const t = (st + 90 * i / seg) * Math.PI / 180; out.push({ a, b, na: Math.cos(t), nb: Math.sin(t) });
  }
  return out;
}
const RR = roundRect();
const ringPoint = (q, a0, a1, b0, b1, r, inset = 0) => [
  (q.a ? a1 - r : a0 + r) + q.na * (r - inset), (q.b ? b1 - r : b0 + r) + q.nb * (r - inset)];

// ---------- legs ----------
export function legProfile(P, axis) {
  const L = P.leg, half = (axis === 'x' ? P.overall.width : P.overall.depth) / 2;
  const X = axis === 'x', to = X ? L.topOuterX : L.topOuterZ, ti = X ? L.topInnerX : L.topInnerZ;
  const foot = X ? L.footX : L.footZ, knee = X ? L.kneeYX : L.kneeYZ, top = P.seat.topY - P.seat.thickness, y0 = L.footRound;
  const outer = y => half + (to - half) * (y - y0) / (top - y0);
  const slope = (half - foot - ti) / (knee - y0), w = slope * L.kneeBlend * 2;
  const inner = y => { const b = ti + slope * (knee - y), h = Math.max(w - Math.abs(ti - b), 0) / w; return Math.max(ti, b) + h * h * w / 4; };
  return { outer, inner, knee };
}

function buildLeg(P, sx, sz, uOff) {
  const L = P.leg, px = legProfile(P, 'x'), pz = legProfile(P, 'z'), T = P.material.woodTile;
  const top = P.seat.topY - P.seat.thickness + L.sinkIntoSeat;
  const kn = [px.knee, pz.knee], b = L.kneeBlend, lo = Math.min(...kn) - b * 1.1, hi = Math.min(top - 0.005, Math.max(...kn) + b * 1.1);
  const ys = [0.1, 0.2, 0.3, 0.4]; for (let i = 0; i <= 14; i++) ys.push(lo + (hi - lo) * i / 14); ys.push(top);
  // foot rounding: full inset at the floor, none at y = footRound
  const list = [];
  for (let i = 0; i <= 3; i++) { const t = i / 3 * Math.PI / 2; list.push({ y: L.footRound * (1 - Math.cos(t)), inset: L.footRound * (1 - Math.sin(t)) }); }
  for (const y of ys) list.push({ y, inset: 0 });
  const m = new Mesher(), flip = sx * sz > 0;
  const ring = list.map(({ y, inset }) => {
    const xo = px.outer(y), xi = px.inner(y), zo = pz.outer(y), zi = pz.inner(y);
    return RR.map(q => { const [x, z] = ringPoint(q, xi, xo, zi, zo, L.edgeRound, inset); return { p: [sx * x, y, sz * z], dx: xo - x, dz: zo - z }; });
  });
  // grain follows the outer edges; the two outer faces are continuous round the outer corner
  const uvOf = (v, f) => [(uOff + (f === 'zo' ? v.dx : f === 'xo' ? -v.dz : f === 'zi' ? 0.052 + v.dx : -0.052 - v.dz)) / T, v.p[1] / T];
  const n = RR.length;
  const face = i => { const a = RR[i], c = RR[(i + 1) % n], na = a.na + c.na, nb = a.nb + c.nb; return Math.abs(nb) >= Math.abs(na) ? (nb > 0 ? 'zo' : 'zi') : (na > 0 ? 'xo' : 'xi'); };
  const put = (a, b, c, d, f) => { const q = flip ? [a, b, c, d] : [d, c, b, a]; m.quad(...q.map(v => v.p), ...q.map(v => uvOf(v, f))); };
  for (let j = 0; j + 1 < ring.length; j++) for (let i = 0; i < n; i++) {
    const k = (i + 1) % n; put(ring[j][i], ring[j + 1][i], ring[j + 1][k], ring[j][k], face(i));
  }
  const r = ring[0]; // sole only: the top end is buried in the seat
  for (let i = 1; i + 1 < n; i++) {
    const t = [r[0], r[i], r[i + 1]]; if (!flip) t.reverse();
    m.tri(...t.map(v => v.p), ...t.map(v => [(uOff + v.dx) / T, (0.6 + v.dz) / T]));
  }
  return m.geometry();
}

// ---------- bars (aprons + stretchers) ----------
// axis 'x': runs across; cross-section spans [y0,y1] and [c0,c1] on the other axis; end(y) = half length at height y
function buildBar(P, axis, y0, y1, c0, c1, end, r, uOff, vOff) {
  const m = new Mesher(), T = P.material.woodTile, n = RR.length, Lm = end((y0 + y1) / 2);
  const mk = s => RR.map(q => {
    const [c, y] = ringPoint(q, c0, c1, y0, y1, r), l = s * end(y);
    return { p: axis === 'x' ? [l, y, c] : [c, y, l], l, y: y - y0, c: c - c0 };
  });
  const A = mk(-1), B = mk(1), h = y1 - y0, d = c1 - c0;
  const uv = (v, f) => [(uOff + (f === 'c1' ? v.y : f === 'y1' ? h + (d - v.c) : f === 'c0' ? h + d + (h - v.y) : -(d - v.c))) / T, (vOff + v.l + Lm) / T];
  for (let i = 0; i < n; i++) {
    const k = (i + 1) % n, na = RR[i].na + RR[k].na, nb = RR[i].nb + RR[k].nb;
    const f = Math.abs(na) >= Math.abs(nb) ? (na > 0 ? 'c1' : 'c0') : (nb > 0 ? 'y1' : 'y0');
    const q = axis === 'x' ? [A[k], A[i], B[i], B[k]] : [B[k], B[i], A[i], A[k]];
    m.quad(...q.map(v => v.p), ...q.map(v => uv(v, f)));
  }
  return m.geometry(); // ends are buried in the legs
}

// ---------- seat ----------
export function seatProfile(P) {
  const S = P.seat, A = S.bendAngle * Math.PI / 180, R = S.bendRadius, r = S.edgeRound, t = S.thickness;
  const tail = (P.overall.height - S.topY - R * (1 - Math.cos(A)) + r * (Math.sin(A) + Math.cos(A) - 1)) / Math.sin(A);
  if (tail < 0) throw new Error('raised edge too low for this bend radius/angle');
  const z0 = S.rearZ + (R + t) * Math.sin(A) + tail * Math.cos(A), flat = S.frontZ - z0, arc = R * A;
  return {
    flat, arc, tail, length: flat + arc + tail,
    // point on the sitting surface at arc length s, with tangent T (rearwards) and normal N (upper side), as [z,y]
    at(s) {
      if (s <= flat) return { p: [S.frontZ - s, S.topY], T: [-1, 0], N: [0, 1] };
      const a = Math.min((s - flat) / R, A), e = Math.max(0, s - flat - arc), T = [-Math.cos(a), Math.sin(a)], N = [Math.sin(a), Math.cos(a)];
      return { p: [z0 - R * Math.sin(a) + e * T[0], S.topY + R * (1 - Math.cos(a)) + e * T[1]], T, N };
    },
  };
}

function buildSeat(P) {
  const S = P.seat, prof = seatProfile(P), L = prof.length, w = S.width / 2, r = S.edgeRound, t = S.thickness, G = S.segments;
  // right half of the unrolled outline (x, s) with outward normals, front -> lip
  const o = [], rf = S.frontCornerR, rb = S.lipCornerR;
  for (let i = 0; i <= G.corner; i++) { const a = i / G.corner * Math.PI / 2; o.push([w - rf + rf * Math.sin(a), rf - rf * Math.cos(a), Math.sin(a), -Math.cos(a)]); }
  const mid = []; for (let i = 1; i < G.flat; i++) mid.push(rf + (prof.flat - rf) * i / G.flat);
  for (let i = 0; i <= G.bend; i++) mid.push(prof.flat + prof.arc * i / G.bend);
  for (const s of mid) if (s < L - rb - 1e-4) o.push([w, s, 1, 0]);
  for (let i = 0; i <= G.corner; i++) { const a = i / G.corner * Math.PI / 2; o.push([w - rb + rb * Math.cos(a), L - rb + rb * Math.sin(a), Math.cos(a), Math.sin(a)]); }
  const pos = (x, s, d) => { const f = prof.at(s); return [x, f.p[1] + d * f.N[1], f.p[0] + d * f.N[0]]; };
  const nor = (nx, ns, nd, s) => { const f = prof.at(s); return [nx, ns * f.T[1] + nd * f.N[1], ns * f.T[0] + nd * f.N[0]]; };
  const make = (pos_, nor_, uv_, idx) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos_, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor_, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv_, 2)); g.setIndex(idx); return g; };

  const sheet = up => {
    const p = [], n = [], uv = [], id = [], M = G.across, d = up ? 0 : -t;
    for (const [x, s, nx, ns] of o) for (let k = 0; k <= M; k++) {
      const xx = (x - nx * r) * (2 * k / M - 1), ss = s - ns * r;
      p.push(...pos(xx, ss, d)); n.push(...nor(0, 0, up ? 1 : -1, ss)); uv.push(xx / S.width + 0.5, ss / L);
    }
    for (let j = 0; j + 1 < o.length; j++) for (let k = 0; k < M; k++) { const a = j * (M + 1) + k, b = a + 1, c = a + M + 1, e = c + 1; up ? id.push(a, b, e, a, e, c) : id.push(a, e, b, a, c, e); }
    return make(p, n, uv, id);
  };
  // edge band: closed loop, section = quarter round + straight + quarter round
  const loop = [...o, ...o.slice().reverse().map(([x, s, nx, ns]) => [-x, s, -nx, ns])]; loop.push(loop[0]);
  const sec = []; for (let i = 0; i <= 3; i++) { const a = i / 3 * Math.PI / 2; sec.push([-r + r * Math.sin(a), -r + r * Math.cos(a), Math.sin(a), Math.cos(a)]); }
  for (let i = 0; i <= 3; i++) { const a = i / 3 * Math.PI / 2; sec.push([-r + r * Math.cos(a), -t + r - r * Math.sin(a), Math.cos(a), -Math.sin(a)]); }
  const p = [], n = [], uv = [], id = []; let u = 0;
  loop.forEach(([x, s, nx, ns], j) => {
    if (j) u += Math.hypot(x - loop[j - 1][0], s - loop[j - 1][1]);
    for (const [e, d, ne, nd] of sec) { p.push(...pos(x + nx * e, s + ns * e, d)); n.push(...nor(nx * ne, ns * ne, nd, s + ns * e)); uv.push(u / 0.8, 1 + d / t); }
  });
  const K = sec.length;
  for (let j = 0; j + 1 < loop.length; j++) for (let k = 0; k + 1 < K; k++) { const a = j * K + k, b = a + 1, c = a + K, e = c + 1; id.push(a, e, c, a, b, e); }
  return { top: sheet(true), under: sheet(false), edge: make(p, n, uv, id) };
}

// ---------- assembly ----------
const LEG_U = { FL: 0.075, FR: 0.250, RL: 0.425, RR: 0.600 }; // strip of the wood texture used by each leg (m)

export function buildMaterials(P) {
  const M = P.material, L = P.leg;
  const wood = solidWood(M.texSize, M.woodTile, [
    { u: LEG_U.FL + 0.014, v: 0.040, a: 0.0085, b: 0.016, live: 1 },  // knot at the front-left foot
    { u: LEG_U.FR + 0.022, v: 0.165, a: 0.0035, b: 0.006 },
    { u: LEG_U.RL + 0.066, v: 0.260, a: 0.0040, b: 0.010 },
  ]);
  const top = veneer(1536, 1792, 'top'), under = veneer(1536, 1792, 'under'), edge = plyEdge(4096, 128);
  const mat = (name, t, rough, tint = 0xffffff) => new THREE.MeshStandardMaterial({
    name, map: t.map, roughnessMap: t.orm, metalnessMap: t.orm, normalMap: t.normal, normalScale: new THREE.Vector2(M.normalScale, M.normalScale),
    roughness: rough, metalness: 0, color: tint });
  return {
    leg: mat('acacia_legs', wood, M.woodRoughness, M.legTint), rail: mat('acacia_rails', wood, M.woodRoughness, M.railTint),
    seatTop: mat('seat_veneer_top', top, M.seatRoughness), seatUnder: mat('seat_veneer_underside', under, M.seatRoughness + 0.05),
    edge: mat('plywood_edge', edge, M.edgeRoughness),
  };
}

export function buildStool(P, mats) {
  const root = new THREE.Group(); root.name = 'bar_stool';
  const add = (parent, name, geo, mat) => { const m = new THREE.Mesh(geo, mat); m.name = name; m.castShadow = m.receiveShadow = true; parent.add(m); };
  const group = name => { const g = new THREE.Group(); g.name = name; root.add(g); return g; };

  const seat = buildSeat(P), gs = group('seat');
  add(gs, 'seat_top', seat.top, mats.seatTop); add(gs, 'seat_underside', seat.under, mats.seatUnder); add(gs, 'seat_edge', seat.edge, mats.edge);

  const gl = group('legs');
  for (const [k, sx, sz] of [['FL', -1, 1], ['FR', 1, 1], ['RL', -1, -1], ['RR', 1, -1]])
    add(gl, `leg_${sz > 0 ? 'front' : 'rear'}_${sx < 0 ? 'left' : 'right'}`, buildLeg(P, sx, sz, LEG_U[k]), mats.leg);

  const px = legProfile(P, 'x'), pz = legProfile(P, 'z'), A = P.apron, T = P.stretcher, yTop = P.seat.topY - P.seat.thickness + P.leg.sinkIntoSeat;
  const ga = group('aprons'), gt = group('stretchers');
  const pair = (g, name, axis, y0, y1, face, th, r, embed, uo) => {
    const along = axis === 'x' ? px : pz, end = y => along.inner(y) + embed, c1 = face, c0 = face - th;
    const names = axis === 'x' ? ['front', 'rear'] : ['right', 'left'];
    add(g, `${name}_${names[0]}`, buildBar(P, axis, y0, y1, c0, c1, end, r, uo, 0.03), mats.rail);
    add(g, `${name}_${names[1]}`, buildBar(P, axis, y0, y1, -c1, -c0, end, r, uo + 0.11, 0.17), mats.rail);
  };
  pair(ga, 'apron', 'x', A.bottomY, yTop, P.leg.topOuterZ - A.recessFront, A.thickness, A.edgeRound, A.embed, 0.17);
  pair(ga, 'apron', 'z', A.bottomY, yTop, P.leg.topOuterX - A.recessSide, A.thickness, A.edgeRound, A.embed, 0.34);
  pair(gt, 'stretcher', 'x', T.frontBackY - T.height / 2, T.frontBackY + T.height / 2, pz.outer(T.frontBackY) - T.recessFrontBack, T.thickness, T.edgeRound, T.embed, 0.51);
  pair(gt, 'stretcher', 'z', T.sideY - T.height / 2, T.sideY + T.height / 2, px.outer(T.sideY) - T.recessSide, T.thickness, T.edgeRound, T.embed, 0.03);
  return root;
}
