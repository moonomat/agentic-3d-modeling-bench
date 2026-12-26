// Parametric stool: buildStool(PARAMS) -> THREE.Group in metres, Y up, front = +Z.
import * as THREE from 'three';
import { solidWood, veneer, plyEdge, rng, SOLID_SHEET } from './textures.mjs';

const CM = 0.01, V = (x, y, z) => new THREE.Vector3(x, y, z);

// Collects vertices in cm; triangles are oriented to agree with the supplied normals.
class Mesher {
  constructor() { this.p = []; this.n = []; this.uv = []; this.i = []; }
  v(p, n, u, v) { this.p.push(p); this.n.push(n.clone().normalize()); this.uv.push(u, v); return this.p.length - 1; }
  tri(a, b, c) {
    const [A, B, C] = [this.p[a], this.p[b], this.p[c]], g = B.clone().sub(A).cross(C.clone().sub(A));
    if (g.lengthSq() < 1e-14) return;
    g.dot(this.n[a].clone().add(this.n[b]).add(this.n[c])) > 0 ? this.i.push(a, b, c) : this.i.push(a, c, b);
  }
  // rows: array of equally long vertex index arrays
  grid(rows) { for (let r = 0; r + 1 < rows.length; r++) for (let k = 0; k + 1 < rows[r].length; k++) {
    const a = rows[r][k], b = rows[r][k + 1], c = rows[r + 1][k + 1], d = rows[r + 1][k]; this.tri(a, b, c); this.tri(a, c, d); } }
  fan(idx) { for (let k = 1; k + 1 < idx.length; k++) this.tri(idx[0], idx[k], idx[k + 1]); }
  geometry() {
    const g = new THREE.BufferGeometry(), f = (a, s) => new Float32Array(a.flatMap(q => [q.x * s, q.y * s, q.z * s]));
    g.setAttribute('position', new THREE.BufferAttribute(f(this.p, CM), 3)); g.setAttribute('normal', new THREE.BufferAttribute(f(this.n, 1), 3));
    g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(this.uv), 2)); g.setIndex(this.i); return g;
  }
}

// ------------------------------------------------------------------ legs
// Inner/outer face positions of a leg as functions of height (positive quadrant).
export function legProfile(P) {
  const L = P.leg, T = P.seat.undersideY, b = L.footBevel;
  const make = (half, top, thT, thF) => {
    const slope = (half - top) / (T - b);                       // widest point (above the foot bevel) hits the overall size
    const outer = y => half - slope * (y - b);
    const inT = top - thT, inF = outer(0) - thF, k = L.kneeY, B = L.kneeBlend, m = (inF - inT) / k;
    const inner = y => { const d = k - y;                       // vertical above the knee, tapered below, quadratic blend
      return d <= -B ? inT : d >= B ? inT + m * d : inT + m * (d + B) ** 2 / (4 * B); };
    return { outer, inner };
  };
  return { x: make(P.overall.width / 2, L.topHalfWidth, L.topThickX, L.footThickX), z: make(P.overall.depth / 2, L.topHalfDepth, L.topThickZ, L.footThickZ) };
}

function legGeometry(P, prof, sx, sz, sheet) {
  const L = P.leg, T = P.seat.undersideY, b = L.footBevel, n = P.detail.cornerSegs, M = new Mesher();
  const ys = [b, 6, 14, 22, 30, 38, 45];
  for (let i = 0; i <= P.detail.kneeSegs; i++) ys.push(L.kneeY + L.kneeBlend * (2 * i / P.detail.kneeSegs - 1));
  ys.push(T);
  // section point: side 0 outer X, 1 outer Z, 2 inner X, 3 inner Z; each side owns half of both corner arcs
  const dirs = [[1, 0], [0, 1], [-1, 0], [0, -1]];
  const section = (y, inset) => {
    const x1 = prof.x.outer(y) - inset, x0 = prof.x.inner(y) + inset, z1 = prof.z.outer(y) - inset, z0 = prof.z.inner(y) + inset, r = L.edgeRadius - inset * .5;
    return (side, k) => { // k = 0 .. 2n+1
      const base = side * Math.PI / 2, first = k <= n, a = first ? base - Math.PI / 4 * (1 - k / n) : base + Math.PI / 4 * (k - n - 1) / n;
      const c = first ? side + 3 : side, q = c % 4;             // corner after side q
      const cx = q === 0 || q === 3 ? x1 - r : x0 + r, cz = q === 0 || q === 1 ? z1 - r : z0 + r;
      return { x: cx + r * Math.cos(a), z: cz + r * Math.sin(a), nx: Math.cos(a), nz: Math.sin(a) };
    };
  };
  for (let side = 0; side < 4; side++) {
    const [du, dv] = sheet(side), rows = [];
    const uvOf = (q, y) => { const a = side % 2 ? prof.x.outer(y) - q.x : prof.z.outer(y) - q.z; // grain follows the straight outer edge
      return [(a + du) / SOLID_SHEET.w, (y + dv) / SOLID_SHEET.h]; };
    const row = (y, inset, bevel) => { const S = section(y, inset), out = [], h = .05;
      const Sa = section(y + h, 0), Sb = section(y - h, 0);
      for (let k = 0; k < 2 * n + 2; k++) { const q = S(side, k), A = Sa(side, k), B = Sb(side, k);
        const t = V(-q.nz, 0, q.nx), up = V(A.x - B.x, 2 * h, A.z - B.z), N = up.cross(t);
        if (N.x * q.nx + N.z * q.nz < 0) N.negate(); N.normalize();
        if (bevel) N.add(V(0, -1, 0));
        N.x *= sx; N.z *= sz; out.push(M.v(V(q.x * sx, y, q.z * sz), N, ...uvOf(q, y))); }
      return out; };
    rows.push(row(0, b, true), row(b, 0, false)); for (const y of ys.slice(1)) rows.push(row(y, 0, false));
    M.grid(rows);
  }
  for (const [y, inset, N] of [[0, b, V(0, -1, 0)], [T, 0, V(0, 1, 0)]]) { // sole and top
    const S = section(y, inset), idx = [];
    for (let side = 0; side < 4; side++) for (let k = 0; k < 2 * n + 2; k++) { const q = S(side, k); idx.push(M.v(V(q.x * sx, y, q.z * sz), N, (q.x + 5) / SOLID_SHEET.w, (q.z + 30) / SOLID_SHEET.h)); }
    M.fan(idx);
  }
  return M.geometry();
}

// ------------------------------------------------------------------ aprons and stretchers
// Bar along `axis`, its ends cut to follow the inner leg faces. `out` = signed position of the outer face.
function railGeometry(P, prof, { axis, side, outer, y0, height, thickness, r }, [du, dv]) {
  const M = new Mesher(), n = P.detail.cornerSegs, end = y => prof[axis].inner(y) + P.joint.embed;
  const place = (l, y, d) => axis === 'x' ? V(l, y, side * d) : V(side * d, y, l);
  const dirN = (ny, nd) => axis === 'x' ? V(0, ny, side * nd) : V(side * nd, ny, 0);
  const d0 = outer - thickness, y1 = y0 + height, ring = [];
  for (let s = 0; s < 4; s++) { // faces: 0 outer, 1 top, 2 inner, 3 bottom
    const pts = [];
    for (let k = 0; k < 2 * n + 2; k++) {
      const first = k <= n, a = s * Math.PI / 2 + (first ? -Math.PI / 4 * (1 - k / n) : Math.PI / 4 * (k - n - 1) / n), q = (first ? s + 3 : s) % 4;
      const cd = q === 0 || q === 3 ? outer - r : d0 + r, cy = q === 0 || q === 1 ? y1 - r : y0 + r;
      pts.push({ d: cd + r * Math.cos(a), y: cy + r * Math.sin(a), nd: Math.cos(a), ny: Math.sin(a) });
    }
    const across = q => s % 2 ? q.d - d0 + s * 1.7 : q.y - y0 + s * 2.1;
    const rows = [-1, 0, 1].map(e => pts.map(q => { const l = e * end(q.y);
      return M.v(place(l, q.y, q.d), dirN(q.ny, q.nd), (across(q) + du) / SOLID_SHEET.w, (l + dv) / SOLID_SHEET.h); }));
    M.grid(rows); ring.push(...pts);
  }
  for (const e of [-1, 1]) M.fan(ring.map(q => M.v(place(e * end(q.y), q.y, q.d), axis === 'x' ? V(e, 0, 0) : V(0, 0, e), (q.d + du) / SOLID_SHEET.w, (q.y + dv) / SOLID_SHEET.h)));
  return M.geometry();
}

// ------------------------------------------------------------------ bent plywood seat
// Centre-line of the upper surface, arc length s measured from the front edge towards the lip.
export function seatProfile(P) {
  const S = P.seat, ys = S.undersideY + S.thickness, phi = S.bendAngle * Math.PI / 180, R = S.bendRadius,
    rise = P.overall.height - ys + S.edgeRound * (Math.sin(phi) + Math.cos(phi) - 1); // the eased edge lowers the crest slightly
  const straight = (rise - R * (1 - Math.cos(phi))) / Math.sin(phi);
  if (straight < 0) throw new Error('seat: bendRadius/bendAngle do not fit under overall.height');
  // rearmost point is the underside at the end of the straight
  const zBend = S.backZ + R * Math.sin(phi) + straight * Math.cos(phi) + S.thickness * Math.sin(phi);
  const flat = S.frontZ - zBend, arc = R * phi, length = flat + arc + straight;
  const at = s => { // point, tangent (towards the lip) and upper normal in the YZ plane
    if (s <= flat) return { y: ys, z: S.frontZ - s, ty: 0, tz: -1 };
    const a = Math.min((s - flat) / R, phi), e = Math.max(0, s - flat - arc);
    return { y: ys + R * (1 - Math.cos(a)) + e * Math.sin(a), z: zBend - R * Math.sin(a) - e * Math.cos(a), ty: Math.sin(a), tz: -Math.cos(a) };
  };
  return { at, flat, arc, straight, length };
}

function seatGeometries(P, prof) {
  const S = P.seat, D = P.detail, L = prof.length, W = S.width / 2, e = S.edgeRound, th = S.thickness, rF = S.cornerRadiusFront, rB = S.cornerRadiusBack;
  const point = (x, s, depth) => { const q = prof.at(s); return V(x, q.y + q.tz * depth, q.z - q.ty * depth); }; // depth below upper surface
  const normal = s => { const q = prof.at(s); return V(0, -q.tz, q.ty); };
  const tangent = s => { const q = prof.at(s); return V(0, q.ty, q.tz); };
  // stations along the straight part of the side edges
  const mids = [], a0 = prof.flat, a1 = prof.flat + prof.arc;
  for (let i = 1; i < 6; i++) mids.push(rF + (a0 - rF) * i / 6);
  for (let i = 0; i <= D.bendSegs; i++) mids.push(a0 + (a1 - a0) * i / D.bendSegs);
  const sBack = L - rB, sides = mids.filter(s => s > rF + .05 && s < sBack - .05);
  // corner stations: every bend station inside the lip corner is resolved by the corner's own fine angular steps
  const cN = D.planSegs, half = []; // right half outline: front centre -> lip centre {x,s,nx,ns}
  for (let i = 0; i <= cN; i++) { const a = i / cN * Math.PI / 2; half.push({ x: W - rF + rF * Math.sin(a), s: rF - rF * Math.cos(a), nx: Math.sin(a), ns: -Math.cos(a) }); }
  for (const s of sides) half.push({ x: W, s, nx: 1, ns: 0 });
  for (let i = 0; i <= cN; i++) { const a = i / cN * Math.PI / 2; half.push({ x: W - rB + rB * Math.cos(a), s: L - rB + rB * Math.sin(a), nx: Math.cos(a), ns: Math.sin(a) }); }
  const inset = q => ({ x: q.x - q.nx * e, s: q.s - q.ns * e });

  const face = (depth, sign, flipU) => { const M = new Mesher(), rows = [];
    for (const q of half) { const p = inset(q), row = [];
      for (let k = 0; k <= D.seatCols; k++) { const x = p.x * (2 * k / D.seatCols - 1); row.push(M.v(point(x, p.s, depth), normal(p.s).multiplyScalar(sign), x / S.width + .5, p.s / L)); }
      rows.push(row); }
    M.grid(rows); return M.geometry(); };

  // edge band: closed outline swept with an eased edge profile
  const front = [], nF = D.seatCols; // same divisions as the faces, so the seat is watertight
  for (let k = 1; k < nF; k++) front.push({ x: (W - rF) * (2 * k / nF - 1), s: 0, nx: 0, ns: -1 });
  const back = []; for (let k = 1; k < nF; k++) back.push({ x: -(W - rB) * (2 * k / nF - 1), s: L, nx: 0, ns: 1 });
  const left = half.map(q => ({ ...q, x: -q.x, nx: -q.nx })).reverse();
  const loop = [...half, ...back, ...left, ...front]; loop.push({ ...loop[0] });
  const lens = [0]; for (let i = 1; i < loop.length; i++) lens.push(lens[i - 1] + Math.hypot(loop[i].x - loop[i - 1].x, loop[i].s - loop[i - 1].s));
  const perimeter = lens.at(-1), prof2 = [], m = 4;
  for (let i = 0; i <= m; i++) { const a = i / m * Math.PI / 2; prof2.push({ in: e * (1 - Math.sin(a)), d: e * (1 - Math.cos(a)), o: Math.sin(a), u: Math.cos(a) }); }
  for (let i = m; i >= 0; i--) { const a = i / m * Math.PI / 2; prof2.push({ in: e * (1 - Math.sin(a)), d: th - e * (1 - Math.cos(a)), o: Math.sin(a), u: -Math.cos(a) }); }
  const M = new Mesher();
  M.grid(loop.map((q, i) => prof2.map(c => { const s = q.s - q.ns * c.in;
    const N = tangent(s).multiplyScalar(q.ns).add(V(q.nx, 0, 0)).multiplyScalar(c.o).addScaledVector(normal(s), c.u);
    return M.v(point(q.x - q.nx * c.in, s, c.d), N, lens[i] / perimeter, c.d / th); })));
  const spotU = lens[Math.round(cN * .35)] / perimeter;
  return { top: face(0, 1), under: face(th, -1), edge: M.geometry(), perimeter, spotU };
}

// ------------------------------------------------------------------ assembly
export function buildStool(P) {
  const F = P.finish, root = new THREE.Group(); root.name = 'Stool';
  const material = (name, t) => { const m = new THREE.MeshStandardMaterial({ map: t.map, normalMap: t.normalMap, roughnessMap: t.rough, metalnessMap: t.rough, roughness: 1, metalness: 0 });
    m.normalScale.set(1, -1); // maps are authored in glTF orientation (as GLTFLoader would set it)
    m.name = name; return m; };
  const add = (parent, name, g, m) => { const o = new THREE.Mesh(g, m); o.name = name; o.castShadow = o.receiveShadow = true; parent.add(o); return o; };
  const group = n => { const g = new THREE.Group(); g.name = n; root.add(g); return g; };

  // seat
  const sp = seatProfile(P), sg = seatGeometries(P, sp), seat = group('Seat');
  add(seat, 'Seat_top_veneer', sg.top, material('Veneer top, satin lacquer', veneer(F, P.seat.width, sp.length, 'top')));
  add(seat, 'Seat_underside_veneer', sg.under, material('Veneer back, satin lacquer', veneer(F, P.seat.width, sp.length, 'under')));
  add(seat, 'Seat_plywood_edge', sg.edge, material('Plywood edge', plyEdge(F, sg.perimeter, P.seat.thickness, P.seat.plies, sg.spotU)));

  // solid wood parts; every face gets its own region of the wood sheet
  const wood = material('Solid acacia, satin lacquer', solidWood(F)), rand = rng(F.seed + 11), prof = legProfile(P);
  const pick = (span = 5) => [5.2 + rand() * (SOLID_SHEET.w - 5.2 - span), rand() * SOLID_SHEET.h]; // u < 5.2 is reserved for the knot
  const legs = group('Legs');
  for (const [name, sx, sz] of [['front_left', -1, 1], ['front_right', 1, 1], ['rear_left', -1, -1], ['rear_right', 1, -1]]) {
    const off = [pick(), pick(), pick(), pick()];
    if (name === 'front_left') off[1] = [0, 0];                 // the knot sits at the foot of this leg's front face
    add(legs, `Leg_${name}`, legGeometry(P, prof, sx, sz, s => off[s]), wood);
  }
  const rails = (parent, prefix, spec, yX, yZ) => {
    for (const [name, axis, side] of [['front', 'x', 1], ['rear', 'x', -1], ['left', 'z', -1], ['right', 'z', 1]]) {
      const y0 = axis === 'x' ? yX : yZ, across = prof[axis === 'x' ? 'z' : 'x'];
      add(parent, `${prefix}_${name}`, railGeometry(P, prof, { axis, side, outer: across.outer(y0 + spec.height) - spec.recess, y0, height: spec.height, thickness: spec.thickness, r: spec.edgeRadius }, pick(6.3 + spec.height)), wood);
    }
  };
  const yA = P.seat.undersideY - P.apron.height;
  rails(group('Aprons'), 'Apron', P.apron, yA, yA);
  rails(group('Stretchers'), 'Stretcher', P.stretcher, P.stretcher.frontBackY, P.stretcher.sideY);
  return root;
}
