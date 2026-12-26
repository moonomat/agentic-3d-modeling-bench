import * as THREE from 'three';
import { D, TAU, UV, polar, interp, lathe, extrude, poly, circle, hexagon, along, sweep, holedBand, gridSurface, join, finish, fillet } from './geo.js';
import { makeTextures } from './textures.js';
const V = (x, y, z) => new THREE.Vector3(x, y, z);

// ---------------------------------------------------------------- tyre
function tyre(p) {
  const toPolar = t => t.map(([a, r]) => [Math.atan2(a, r - p.sectionR) / D, Math.hypot(a, r - p.sectionR)]);
  const land = toPolar(p.land), floor = toPolar(p.floor), L = x => interp(land, x), F = x => Math.min(L(x), x > floor.at(-1)[0] ? 1e9 : interp(floor, x));
  // columns: s = 0 at the lug centre, 1 at the lateral groove centre
  const S = [0, .125, .25, .335, .42, .56, .7, .8, .9, 1], lat = p.lateral;
  const uLug = (s, top) => interp([[0, 0], [.7, .5 - top], [.8, .5 - lat.floorHalf], [1, .5]], s);
  const rows = []; // each row: s -> [u, phi, R]
  const flat = (phi, d = 0) => rows.push(s => [uLug(s, lat.topHalf), phi, L(phi) - d]);
  const c = p.centreGroove, st = p.step, zz = p.zigzag;
  flat(c.halfFloor, c.depth); flat(c.halfTop); flat(6); flat(9.8);
  for (let k = 0; k < 4; k++) rows.push(s => {
    const phi = interp([[.25, st.tab[k]], [.42, st.out[k]]], s), dep = k === 1 || k === 2 ? interp([[.25, st.depthTab], [.42, st.depthOut]], s) : 0;
    return [interp([[0, 0], [.25, st.uTab[k]], [.42, st.uOut[k]], [1, .5]], s), phi, L(phi) - dep];
  });
  flat(32.4);
  for (let k = 0; k < 4; k++) rows.push(s => {
    const top = k === 2 ? lat.topHalf - .02 : lat.topHalf, u = uLug(s, top), phi = k < 2 ? zz.apex[k] + (zz.valley[k] - zz.apex[k]) * u / .5 : interp([[0, zz.apex[k]], [.7, zz.valley[k]]], s);
    return [u, phi, k === 0 || (k === 3 && s <= .7) ? L(phi) : F(phi)];
  });
  p.lugRows.forEach(phi => rows.push(s => [uLug(s, interp([[54, lat.topHalf], [63, lat.topHalfOuter]], phi)), phi, s <= .7 ? L(phi) : F(phi)]));
  p.sidewallRows.forEach(phi => flat(phi));

  const half = side => rows.map(row => {
    const ring = [];
    for (let t = 0; t < p.pitches; t++) for (let q = -(S.length - 1); q < S.length - 1; q++) {
      const [u, phi, R] = row(S[Math.abs(q)]);
      const a = 360 / p.pitches * (t + p.phase + (side < 0 ? p.otherSidePhase : 0) + Math.sign(q) * u);
      ring.push(polar(p.sectionR + R * Math.cos(phi * D), a, side * R * Math.sin(phi * D)));
    }
    return ring;
  });
  const n = rows.length, rep = 34, uv = m => (i, j) => [j / m * rep, i * .1];
  const front = half(1), back = half(-1), m = front[0].length, geos = [gridSurface(front, { crease: 24, uv: uv(m) }), gridSurface(back, { flip: true, crease: 24, uv: uv(m) })];
  // floor strip of the centre groove joins the two staggered halves
  const seam = side => Array.from({ length: m }, (_, j) => polar(Math.hypot(front[0][0].x, front[0][0].y), 360 * j / m, side * Math.abs(front[0][0].z) * 1.02));
  geos.push(gridSurface([seam(-1), seam(1)], { uv: uv(m) }));
  return join(geos).translate(p.offset[0], p.offset[1], p.z);
}

// ---------------------------------------------------------------- spokes
function spokeLine(P, k, hubOffset) {
  const s = P.spokes, q = s.set[k], a = s.phase + 10 * k;
  const rim = polar(s.rimR, a, q.rimZ), hub = polar(s.hubR, a + q.swing, q.hubZ), hole = polar(P.hub.holes.r, q.hole);
  return { q, a, rim, hub, hole, dir: hub.clone().sub(rim).normalize() };
}
function rim(P) {
  const p = P.rim, s = P.spokes, h = p.half, prof = [...h.slice(1).reverse().map(([z, r]) => [-z, r]), ...h].map(([z, r]) => [z + p.z, r]);
  const fine = []; prof.forEach((q, i) => { if (i) { const o = prof[i - 1], n = Math.abs(q[0] - p.z) < 18 && Math.abs(o[0] - p.z) < 18 ? 2 : 1; for (let k = 1; k < n; k++) fine.push([(o[0] + q[0]) / 2, (o[1] + q[1]) / 2]); } fine.push(q); });
  const pitch = 360 / (s.groups * s.set.length);
  const bump = (z, r, a) => {
    if (r > 226.5) return 0;
    const k = Math.round((a - s.phase) / pitch), q = s.set[((k % 4) + 4) % 4], d = Math.hypot((a - s.phase - k * pitch) * D * r, z - q.rimZ);
    return d < p.dimple.radius ? -p.dimple.height * Math.cos(Math.PI / 2 * d / p.dimple.radius) ** 2 : 0;
  };
  return lathe(fine.reverse(), { seg: p.segments, start: s.phase, bump, crease: 60 }); // visible side faces the hub
}
function spokeGroup(P) { // one group of four, repeated around the wheel
  const s = P.spokes, wires = [], nipples = [];
  s.set.forEach((_, k) => {
    const { q, a, rim, dir, hole } = spokeLine(P, k);
    const t = V(hole.x, hole.y, 0).sub(V(rim.x, rim.y, 0)).dot(V(dir.x, dir.y, 0)) / (dir.x ** 2 + dir.y ** 2); // nearest approach to the hole axis
    const bend = 5, A = rim.clone().addScaledVector(dir, t - bend), C = rim.clone().addScaledVector(dir, t - .6); C.x = (C.x + hole.x) / 2; C.y = (C.y + hole.y) / 2;
    const f = P.hub.face, rr = P.hub.holes.r, zf = z => z[0] + (z[1] - z[0]) * (rr - P.hub.holes.band[0]) / (P.hub.holes.band[1] - P.hub.holes.band[0]);
    const outer = q.side === 'front' ? zf(f.frontOuter) : zf(f.backOuter), inner = q.side === 'front' ? zf(f.frontInner) : zf(f.backInner);
    const far = Math.abs(q.hubZ - outer) < Math.abs(q.hubZ - inner) ? inner : outer, sg = Math.sign(far - q.hubZ);
    const B = V(hole.x, hole.y, C.z + sg * bend), pts = [rim.clone().addScaledVector(dir, 11), rim.clone().addScaledVector(dir, t * .5)];
    const curve = new THREE.QuadraticBezierCurve3(A, C, B); pts.push(...curve.getPoints(8), V(hole.x, hole.y, far - sg * (s.headSunk + 1)));
    wires.push(sweep(pts, s.radius));
    const head = lathe([[-3, 1.9], [-1.4, s.headR - .4], [-.6, s.headR, .3], [.1, s.headR - .5], [.55, s.headR * .5], [.7, 0]], { seg: 20, crease: 60 });
    wires.push(along(head, V(hole.x, hole.y, far - sg * s.headSunk), V(0, 0, sg)));
    nipples.push(along(lathe(s.nipple, { seg: 20, crease: 60 }), rim, dir));
  });
  return { wires: join(wires), nipples: join(nipples) };
}

// ---------------------------------------------------------------- hub
function hub(P) {
  const p = P.hub, H = p.holes, f = p.face, geos = [], seg = p.segments;
  const rows = [['lip', H.back], ['rearTip', H.back], ['fins', H.back], ['frontTip', H.front], ['front', H.front]];
  rows.forEach(([k, start]) => geos.push(lathe(p[k], { seg, start, crease: 38 })));
  for (const [phase, o, i, out] of [[H.front, f.frontOuter, f.frontInner, -1], [H.back, f.backOuter, f.backInner, 1]]) {
    const A = holedBand({ ...H, phase, z0: o[0], z1: o[1], outward: -out }), B = holedBand({ ...H, phase, z0: i[0], z1: i[1], outward: out });
    geos.push(A.geo, B.geo);
    A.rim.forEach((ring, h) => geos.push(gridSurface([ring, B.rim[h]], { flip: out < 0, crease: 40 })));
  }
  for (let i = 0; i < 4; i++) {
    const cr = p.crossRibs, a = 90 * i, w = cr.width / 2;
    geos.push(extrude(poly([[83, -w], [cr.top, -w], [cr.top, w], [83, w]]), cr.z[0], cr.z[1], .5).rotateZ((cr.angle + a) * D));
    const c = polar(p.boltR, p.boltAngle + a);
    geos.push(extrude(circle(p.boss.radius), p.boss.z[0], p.boss.z[1], .3).translate(c.x, c.y, 0));
  }
  return join(geos);
}
function brakeSide(P) { // drum bore, ribs, pads and bearing tower inside the drum
  const p = P.hub, geos = [lathe(p.drum, { seg: p.segments, start: p.holes.back, crease: 38 }), lathe([...p.core].reverse(), { seg: 96 }), lathe(p.ringRib, { seg: 120 })], bolts = [];
  const rb = p.webRib, pd = p.pad;
  for (let i = 0; i < 4; i++) {
    const ang = (p.boltAngle + 90 * i) * D;
    // rib drawn in (r, -z) and stood up into the axial plane
    const pts = [...rb.top.map(([r, z]) => [r, z]), ...rb.foot];
    const g = extrude(poly(pts), -rb.width / 2, rb.width / 2, rb.bevel, { bevelSegments: 3, crease: 40 });
    g.applyMatrix4(new THREE.Matrix4().makeBasis(V(1, 0, 0), V(0, 0, 1), V(0, -1, 0))); // x->r, y->z
    geos.push(g.rotateZ(ang));
    const h = pd.half, a1 = Math.atan2(h.at(-1)[1], h.at(-1)[0]), arc = Array.from({ length: 13 }, (_, k) => { const t = a1 * (1 - k / 6); return [pd.outerR * Math.cos(t), pd.outerR * Math.sin(t)]; });
    const shape = poly([...h.slice(0, -1).map(([s, d]) => [s, -d]), ...arc.map(([x, y]) => [x, -y]), ...h.slice(0, -1).reverse()]);
    shape.holes.push(circle(pd.bore + pd.bevel * 0, P.hub.boltR, 0, THREE.Path));
    geos.push(extrude(shape, pd.z, 41, pd.bevel, { curveSegments: 40 }).rotateZ(ang));
    const c = polar(p.boltR, p.boltAngle + 90 * i);
    geos.push(extrude(circle(pd.bore + 1.5), pd.boreZ, 40, 0).translate(c.x, c.y, 0));
    bolts.push(extrude(circle(pd.headR), pd.headZ, 16, .6).translate(c.x, c.y, 0));
  }
  return { cast: join(geos), bolts: join(bolts) };
}

// ---------------------------------------------------------------- sprocket
function sprocket(p) {
  const pitchR = p.chainPitch / 2 / Math.sin(Math.PI / p.teeth), step = 360 / p.teeth, halfStep = step / 2 * D;
  // half tooth, from the middle of the roller seat to the tip: seat arc, flank, tip
  const half = [], seatEnd = 62;
  for (let a = 0; a <= seatEnd; a += seatEnd / 7) { const x = p.rollerR * Math.sin(a * D), y = pitchR - p.rollerR * Math.cos(a * D); half.push([Math.atan2(x, y), Math.hypot(x, y)]); }
  const e = half.at(-1), tipA = halfStep - p.tipHalf / p.tipR;
  for (const t of [.25, .5, .75, 1]) { const w = 1 - (1 - t) ** 1.35; half.push([e[0] + (tipA - e[0]) * w, e[1] + (p.tipR - .4 - e[1]) * t]); }
  half.push([halfStep - p.tipHalf * .45 / p.tipR, p.tipR]);
  const ring = [];
  for (let t = 0; t < p.teeth; t++) {
    const a0 = (p.phase + step / 2 + t * step) * D;
    for (let k = half.length - 1; k > 0; k--) ring.push([a0 - half[k][0], half[k][1]]);
    for (const h of half) ring.push([a0 + h[0], h[1]]);
  }
  const sl = r => Math.max(0, (r - p.taperR) / (p.tipR - p.taperR)) ** 1.7, zf = r => p.z[1] + (p.tipZ[1] - p.z[1]) * sl(r), zb = r => p.z[0] + (p.tipZ[0] - p.z[0]) * sl(r);
  const fr = [0, .22, .45, .65, .83, 1], at = (t, z) => ring.map(([a, r]) => { const R = p.plateR + (r - p.plateR) * t; return V(R * Math.cos(a), R * Math.sin(a), z(R)); });
  const geos = [gridSurface(fr.map(t => at(t, zf)).reverse(), { crease: 20 }), gridSurface(fr.map(t => at(t, zb)), { crease: 20 }), gridSurface([at(1, zb), at(1, zf)], { crease: 35 })];
  // plate faces with lightening holes
  const h = p.holes, centres = []; for (let i = 0; i < h.repeat; i++) h.angles.forEach(a => centres.push(polar(h.r, a + 360 / h.repeat * i)));
  const outline = ring.map(([a]) => new THREE.Vector2(p.plateR * Math.cos(a), p.plateR * Math.sin(a)));
  for (const [z, up] of [[p.z[1], 1], [p.z[0], -1]]) {
    const s = new THREE.Shape(outline); s.holes.push(circle(p.innerR, 0, 0, THREE.Path)); centres.forEach(c => s.holes.push(circle(h.radius + h.bevel, c.x, c.y, THREE.Path)));
    const g = new THREE.ShapeGeometry(s, 36); if (up < 0) { const ix = g.index.array; for (let i = 0; i < ix.length; i += 3) [ix[i], ix[i + 1]] = [ix[i + 1], ix[i]]; }
    g.translate(0, 0, z); g.deleteAttribute('uv'); geos.push(finish(g, 30, true));
  }
  centres.forEach(c => geos.push(lathe([[p.z[1], h.radius + h.bevel], [p.z[1] - h.bevel, h.radius], [p.z[0] + h.bevel, h.radius], [p.z[0], h.radius + h.bevel]], { seg: 72 }).translate(c.x, c.y, 0)));
  geos.push(lathe([[p.z[1], p.innerR], [p.z[0], p.innerR]], { seg: 72 }));
  return join(geos);
}
function fasteners(P) {
  const f = P.fasteners, geos = [lathe(f.lockPlate, { seg: 96 })];
  for (let i = 0; i < 4; i++) {
    const c = polar(P.hub.boltR, P.hub.boltAngle + 90 * i), n = f.nut, t = f.lockTab, R = n.acrossFlats / 2 / Math.cos(Math.PI / 6);
    // hexagon with turned (chamfered) top corners
    const hex = (af, z) => Array.from({ length: 48 }, (_, k) => { const a = k * 7.5, w = ((a % 60) + 60) % 60 - 30; return z(Math.min(af / 2 / Math.cos(w * D)), a + 30 + n.turn[i]); });
    const lvl = (z, lim) => hex(n.acrossFlats, (r, a) => polar(Math.min(r, lim), a, z));
    const top = n.z[1], nut = gridSurface([lvl(n.z[0], R - .25), lvl(top - n.bevel * 1.3, R - .25), lvl(top - n.bevel * .4, R - .9), lvl(top, n.acrossFlats / 2 - .5), lvl(top, f.stud.radius - .6)], { crease: 28 });
    const stud = lathe([[top - 1, f.stud.radius], [f.stud.top, f.stud.radius, .7], [f.stud.top, 0]], { seg: 28 });
    const tab = extrude(poly([[t.reach - t.thickness, -t.width / 2], [t.reach, -t.width / 2], [t.reach, t.width / 2], [t.reach - t.thickness, t.width / 2]]), 55.8, t.top, .4).rotateZ(t.directions[i] * D);
    const foot = extrude(poly([[0, -t.width / 2], [t.reach, -t.width / 2], [t.reach, t.width / 2], [0, t.width / 2]]), 55.6, 57.1, .3).rotateZ(t.directions[i] * D);
    [nut, stud, tab, foot].forEach(g => geos.push(g.translate(c.x, c.y, 0)));
  }
  return join(geos);
}
function cap(P) {
  const p = P.cap, geos = [lathe(p.register, { seg: 96 })], c = p.circlip, a0 = c.gap[0], a1 = 360 + c.gap[1], s = new THREE.Shape();
  s.absarc(0, 0, c.outer, a0 * D, a1 * D, false); s.absarc(0, 0, c.inner, a1 * D, a0 * D, true); geos.push(extrude(s, c.z[0], c.z[1], .4, { curveSegments: 64 }));
  for (const [a, d] of [[a0, 1], [a1, -1]]) { const l = c.lug, m = a + d * l.width / 2 / c.outer / D, w = l.width / 2; geos.push(extrude(poly([[c.inner, -w], [l.outer, -w], [l.outer, w], [c.inner, w]]), c.z[0], l.top, .5).rotateZ(m * D)); }
  // cover: revolved outside, flat bottom of the recess is a plate with two spanner holes
  const cv = fillet(p.cover), z = p.cover.at(-1)[0], hs = p.spannerHoles, rIn = 25; geos.push(lathe([...p.cover.slice(0, -1), [z, rIn]], { seg: 96 }));
  const sh = circle(rIn); sh.holes.push(circle(15.4, 0, 0, THREE.Path)); const cs = hs.angles.map(a => polar(hs.r, a)); cs.forEach(q => sh.holes.push(circle(hs.radius, q.x, q.y, THREE.Path)));
  const g = new THREE.ShapeGeometry(sh, 48).translate(0, 0, z); g.deleteAttribute('uv'); geos.push(finish(g, 30, true));
  cs.forEach(q => geos.push(lathe([[z, hs.radius], [z - 1.6, hs.radius * .8], [z - 1.8, 0]], { seg: 20 }).translate(q.x, q.y, 0)));
  return { cover: join(geos), axle: lathe(p.axle, { seg: 64 }) };
}

// ---------------------------------------------------------------- assembly
export function buildWheel(P) {
  const cache = {}, mats = Object.fromEntries(Object.entries(P.materials).map(([k, m]) => {
    const t = m.tex ? (cache[m.tex] ??= makeTextures(m.tex)) : {}; const M = new THREE.MeshStandardMaterial({ color: m.color, metalness: m.metalness, roughness: m.roughness, ...t }); M.normalScale.y = -1; // glTF green-channel convention
    M.name = k; return [k, M];
  }));
  const wheel = new THREE.Group(); wheel.name = 'MotorcycleRearWheel';
  const add = (name, geo, mat, parent = wheel) => { const m = new THREE.Mesh(geo.scale(.001, .001, .001), mats[mat]); m.name = name; parent.add(m); return m; };
  add('Tyre', tyre(P.tyre), 'rubber');
  add('Rim', rim(P), 'chrome');

  const sg = spokeGroup(P), n = P.spokes.groups; let wires, nipples;
  for (let i = 0; i < n; i++) {
    const g = new THREE.Group(); g.name = `SpokeGroup_${i + 1}`; g.rotation.z = TAU / n * i; wheel.add(g);
    if (!i) { wires = add('Spokes', sg.wires, 'spoke', g); nipples = add('Nipples', sg.nipples, 'nipple', g); } else { const w = wires.clone(), q = nipples.clone(); w.name += `_${i + 1}`; q.name += `_${i + 1}`; g.add(w, q); }
  }
  const hubGroup = new THREE.Group(); hubGroup.name = 'HubAssembly'; hubGroup.position.set(P.hub.offset[0] / 1000, P.hub.offset[1] / 1000, 0); hubGroup.rotation.set(P.hub.tilt[1] * D, -P.hub.tilt[0] * D, 0); wheel.add(hubGroup);
  const rear = (pr, o) => lathe([...pr].reverse(), o); // faces looking towards -Z
  const bs = brakeSide(P), c = cap(P), b = P.bearing;
  add('Hub', hub(P), 'aluminium', hubGroup);
  add('BrakeDrum', bs.cast, 'drum', hubGroup);
  add('DrumBolts', bs.bolts, 'darkSteel', hubGroup);
  add('BearingRings', join([rear(b.collar), rear(b.washer)]), 'machined', hubGroup);
  add('BearingSeal', rear(b.seal, { crease: 60 }), 'seal', hubGroup);
  add('AxleSpacer', rear(b.spacer, { seg: 64 }), 'darkSteel', hubGroup);
  const sp = add('Sprocket', sprocket(P.sprocket), 'sprocket', hubGroup); sp.position.set(P.sprocket.offset[0] / 1000, P.sprocket.offset[1] / 1000, 0);
  add('SprocketNuts', fasteners(P), 'fastener', hubGroup);
  add('BearingCap', c.cover, 'darkSteel', hubGroup);
  add('AxleSleeve', c.axle, 'fastener', hubGroup);

  const v = P.valve, base = polar(1, v.angle), radial = base.clone().negate(), o = V(0, 0, v.z), flip = pr => pr.map(([r, q, f]) => [-r, q, f]);
  add('Valve', join([along(lathe(flip(v.stem), { seg: 24, crease: 50 }), o, radial),
    along(extrude(hexagon(v.nut.acrossFlats, 0), -v.nut.r[1], -v.nut.r[0], .5), o, radial), along(extrude(circle(v.washer.radius), -v.washer.r[1], -v.washer.r[0], .4), o, radial)]), 'brass');
  const w = P.balanceWeight, line = spokeLine(P, w.spoke);
  add('BalanceWeight', along(lathe(w.profile, { seg: 32, crease: 40 }), line.rim, line.dir).rotateZ(TAU / n * w.group), 'lead');

  // wheel frame -> world frame of the scan
  const z = V(...P.pose.axis).normalize(), x = V(1, 0, 0).addScaledVector(z, -z.x).normalize(), y = z.clone().cross(x);
  wheel.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, z)); wheel.position.set(...P.pose.origin);
  wheel.updateMatrixWorld(true);
  const scene = new THREE.Scene(); scene.name = 'Scene'; scene.add(wheel); return scene;
}
