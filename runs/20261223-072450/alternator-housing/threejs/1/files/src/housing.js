// Parametric construction of the alternator housing. Returns { housing: Manifold, machined:Set<id>, oring }
import * as THREE from 'three';
import { P } from './params.js';
import * as K from './kernel.js';
const { pad, polar, turned, arc, disc, rect, poly, capsule, roundOpen, roundClose, roundRect, shear, union, loft } = K;
const rad = (d) => d * Math.PI / 180, TAU = 2 * Math.PI;
const smooth = (x) => { const t = Math.min(1, Math.max(0, x)); return t * t * (3 - 2 * t); };
/** 1 inside [a0,a1] degrees, 0 outside, blended over b degrees centred on the limits */
const sector = (a0, a1, b) => (th) => { const d = ((th * 180 / Math.PI) % 360 + 360) % 360; return smooth((d - a0) / b + 0.5) * smooth((a1 - d) / b + 0.5); };

export function buildHousing(p = P) {
  const machined = new Set();
  const mach = (m) => { const o = m.asOriginal(); machined.add(o.originalID()); return o; };
  const k = p.tilt.slope, tilt = (m) => shear(m, k);
  const tiltBelow = (m, yHi, yLo) => m.warp((v) => { v[1] += k * v[2] * Math.min(1, Math.max(0, (yHi - v[1]) / (yHi - yLo))); });
  const { barrel: b, ear: e, lugs, cavity: c, web: w, hub: h, low, nut } = p;

  /* ===== outer casting ===== */
  const barrel = turned(b.c, [[b.rRim - b.rimRound, b.rim], ...arc(b.rRim - b.rimRound, b.rim + b.rimRound, b.rimRound, -90, 0).slice(1),
    [b.rFlange, b.stepLow], [b.rLow, b.stepTop], [b.rTop, 34], [b.rTop, b.top - b.topRound], ...arc(b.rTop - b.topRound, b.top - b.topRound, b.topRound, 0, 90, 7).slice(1)], p.seg.big).warp((v) => { const f = Math.min(1, Math.max(0, (b.stepTop - v[1]) / (b.stepTop - b.stepLow))); v[0] += (b.cFlange[0] - b.c[0]) * f; v[2] += (b.cFlange[1] - b.c[1]) * f; });
  const D = 1.54, corner = ([x, z], d) => disc([x, z - D * d], e.rCorner, 36);
  const tri = (d) => K.CrossSection.hull([disc(e.tip, e.rTip + d, 90), corner(e.cornerR, d), corner(e.cornerL, d)]);
  const pts = (cs, y) => cs.toPolygons()[0].map((q) => [q[0], y, q[1]]);
  const facet = K.hull3([...pts(tri(e.facetDraftTop), 36.5), ...pts(tri(e.facetDraftLow), b.rim)]).intersect(
    turned(e.backC, [[e.backR - b.rimRound, b.rim], ...arc(e.backR - b.rimRound, b.rim + b.rimRound, b.rimRound, -90, 0).slice(1), [e.backR, 37]], p.seg.big));
  const outline = roundClose(tri(0).add(disc(b.c, b.rTop, p.seg.big)), 2.5);
  const low0 = (o) => K.CrossSection.hull([disc([e.tip[0], e.tip[1] + e.flankDraft * 0.85], e.rTip + e.flankDraft * 0.95 + o, 90), disc(e.cornerR, e.rCorner + e.flankDraft + o, 36), disc(e.cornerL, e.rCorner + e.flankDraft + o, 36)]);
  const slab = K.hull3([...pts(low0(-e.bottomRound), e.bottom), ...pts(low0(-0.2), e.bottom + 0.2), ...pts(low0(0), e.bottom + e.bottomRound), ...pts(tri(0), b.top)]);
  // fillet between barrel and ear, plus the vertical fillets beside the ear corners
  const fy = e.bottom + 0.52, rf = e.fillet;
  const earFillet = turned(e.backC, [[e.backR - 0.6, fy - rf - 0.8], ...arc(e.backR + rf, fy - rf, rf, 180, 90, 6), [e.backR + rf, fy + 1.5]], p.seg.big).intersect(loft(tri(0.4), [[25, 0], [40, 0]]));
  const cornerFill = loft(outline.intersect(disc(e.backC, e.backR - 0.5, p.seg.big)).intersect(rect(-60, -24, 60, -8)), [[b.rim + 1, 0], [41, 0]]);
  // raised label pad on the left flank
  const l = e.plate, [ax, az] = l.from, [bx, bz] = l.to, L = Math.hypot(bx - ax, bz - az), ux = (bx - ax) / L, uz = (bz - az) / L;
  const strip = (i, o) => { const q = [[i, -3], [L - i, -3], [L - i, o], [i, o]].map(([s, t]) => [ax + ux * s + uz * t, az + uz * s - ux * t]); return q; };
  const plate = K.hull3([...strip(0, 0.2).map(([x, z]) => [x, l.y0, z]), ...strip(1.2, l.out).map(([x, z]) => [x, l.y0, z]), ...strip(2.4, l.out).map(([x, z]) => [x, l.y1 - 0.9, z]), ...strip(2.6, 0.1).map(([x, z]) => [x, l.y1, z])]);
  // tilted spot-face and recess under the ear
  const u = e.underCut, tt = Math.tan(rad(u.tiltDeg));
  const under = polar(u.c, [{ y: e.bottom - 8, r: u.r }, { y: u.y, r: u.r }], 96).warp((v) => { if (v[1] > e.bottom - 4) v[1] -= tt * (v[0] - u.c[0]); });
  const earBody = tiltBelow(union(slab), 41, 37).subtract(under).add(tiltBelow(plate, 60, 59));
  const lugSolid = (g) => {
    const a = rad(g.dir), inward = [g.c[0] - Math.cos(a) * 9, g.c[1] - Math.sin(a) * 9], stem = capsule(g.c, inward, g.r * 2), near = disc(g.c, g.r + 6, 64);
    const neck = (c0, r0) => { const d = disc(c0, r0, p.seg.big); return roundOpen(roundClose(stem.add(d), lugs.neck).intersect(near).subtract(disc(c0, r0 - 4, p.seg.big)).add(stem), lugs.round + 0.15); };
    const y0 = b.rim, dr = lugs.draft, ym = b.stepLow, m = dr * (lugs.top - ym) / (lugs.top - y0);
    return [loft(neck(b.cFlange, b.rFlange - lugs.draft - 0.05), [[y0, dr - 0.7], [y0 + 0.2, dr - 0.3], [y0 + 0.7, dr], [ym, m]]),
      loft(neck(b.c, b.rLow - 0.2), [[ym - 0.5, m], ...arc(-lugs.round, lugs.top - lugs.round, lugs.round, 0, 90).map(([o, y]) => [y, o])])];
  };
  const step = (n, m) => { if (process.env.STAGES) console.log(n, 'genus', m.genus(), 'pieces', m.decompose().length); return m; };
  let S = tiltBelow(union(barrel, facet, lugs.list.flatMap(lugSolid)), -4, -12).add(earBody).add(earFillet).add(cornerFill);

  step('outer', S);
  /* ===== interior ===== */
  const th = []; { const jumps = [c.backFrom, c.backTo, ...c.pads.flat()]; for (let d = 0; d < 360; d += 0.5) { const near = jumps.some((j) => Math.abs(d - j) < 3.2); if (near || d % 1.5 === 0) th.push(rad(d)); } }
  const back = sector(c.backFrom, c.backTo, c.blend), pads = c.pads.map(([a0, a1]) => sector(a0, a1, c.padBlend)), inPad = (t) => Math.max(...pads.map((f) => f(t)));
  const shift = (r, from, to) => (t) => r + (to[0] - from[0]) * Math.cos(t) + (to[1] - from[1]) * Math.sin(t);
  const lerp = (a, d, t) => a + (d - a) * t;
  const wall = (y) => { const f = (c.ceiling - y) / (c.ceiling - c.coneTop), F = lerp(c.front.rTop, c.front.rLow, Math.min(1.1, f)), B = shift(lerp(c.back.rTop, c.back.rLow, Math.min(1.1, f)), c.c, c.cBack); return (t) => lerp(F, B(t), back(t)); };
  const spig = shift(c.spigotBackR, c.c, c.spigotBackC), spigot = (t) => lerp(c.spigotR, spig(t), back(t));
  const cone = (y) => (t) => { const top = lerp(c.coneTop, c.back.coneTop, back(t)), bot = lerp(c.coneLow, c.back.coneLow, back(t)), f = Math.min(1, Math.max(0, (top - y) / (top - bot))), a = wall(y)(t); return lerp(lerp(a, spigot(t), f), a, inPad(t)); };
  const inner = polar(c.c, [...arc(0, c.ceiling - c.ceilRound, c.ceilRound, 90, 0).map(([o, y]) => ({ y, r: (t) => wall(y)(t) - c.ceilRound + o })),
    ...[30, 20, 10, c.coneTop].map((y) => ({ y, r: wall(y) })), ...[-1, -1.9, -2.8, -3.6, -4.1, c.coneLow].map((y) => ({ y, r: cone(y) })), { y: c.coneLow - 0.6, r: cone(c.coneLow) }], th);
  const innerTilt = inner.warp((v) => { v[1] += k * v[2] * Math.min(1, Math.max(0, v[1] / 35)); });
  const bore = (o) => (t) => lerp(spigot(t), c.padR, inPad(t)) + o;
  const spigotCut = mach(tiltBelow(polar(c.c, [{ y: c.coneLow - 0.05, r: bore(0) }, { y: b.rim + c.rimEdge, r: bore(0) }, { y: b.rim, r: bore(c.rimEdge) }, { y: b.rim - 4, r: bore(c.rimEdge) }], th), -5, -12));
  const padFace = mach(tilt(turned(c.c, [[c.padFaceR, b.rim - 4], [c.padFaceR, c.padFace]], p.seg.big)));
  S = S.subtract(innerTilt).subtract(spigotCut).subtract(padFace);

  step('interior', S);
  /* ===== features on the underside ===== */
  const inside = loft(disc(c.c, 63.5, p.seg.big), [[5, 0], [43, 0]]);
  const down = (r, y, o = {}) => tilt(pad(r, { base: c.ceiling, tip: y, flare: 1.8, round: 0.8, draft: 1.5, root: 1.2, ...o }));
  const lowUnder = roundClose(roundOpen(poly(low.under.poly), low.corner), 1.5);
  const sl = p.socketL, sb = p.socketB;
  const underside = [
    down(lowUnder, low.under.y).intersect(inside),
    down(roundOpen(rect(sl.under.x[0], sl.under.z[0], sl.under.x[1], sl.under.z[1]), 2.4), sl.under.y).intersect(inside),
    ...w.diode.map((d) => down(disc(d.c, w.diodeUnderR), w.diodeUnder, { flare: 0, round: 0.45, draft: 0 })),
    down(disc(w.front.c, w.front.underR), w.front.under), down(disc(w.right.c, w.right.underR), w.right.under),
    down(roundOpen(poly(nut.pad), 1.2), nut.padY, { flare: 0.4, round: 0.4, draft: 0 }),
    down(disc(nut.c, nut.bossR, 64), nut.bossY, { flare: 0, round: 0.6, draft: 0 }).subtract(tilt(loft(rect(nut.c[0] - 12, 40, nut.openX, 65), [[20, 0], [nut.padY, 0]]))),
    ...p.clips.flatMap((q) => {
      const place = (r) => r.rotate(q.rot).translate(q.c), o = { base: q.root, flare: 0, round: 0.55, draft: 1, root: 0.8, n: 4 };
      const [bl, bw] = q.bar, [kl, kw] = q.block, box = (x0, z0, x1, z1, r) => roundOpen(rect(x0, z0, x1, z1), r), s = q.tab;
      return [tilt(pad(place(capsule([-(bl - bw) / 2, 0], [(bl - bw) / 2, 0], bw)), { ...o, tip: q.y })),
        tilt(pad(place(box(-kl / 2, -kw / 2, kl / 2, kw / 2, 0.8)), { ...o, tip: q.yb })),
        tilt(pad(place(box(-q.tabW / 2, Math.min(0, s * q.tabTo), q.tabW / 2, Math.max(0, s * q.tabTo), 0.8)), { ...o, tip: q.y }))];
    }),
  ];
  if (process.env.STAGES) underside.reduce((m, q, i) => step('underside ' + i, m.add(q)), S);
  S = union(S, underside);

  step('underside', S);
  /* ===== sunken floor from above ===== */
  const cutLow = (r) => pad(roundClose(roundOpen(r, low.corner), 1), { base: b.top, tip: low.floor, flare: low.edge, round: low.round, draft: low.draft, root: 6 })
    .warp((v) => { v[1] += low.floorTilt * v[2] * Math.min(1, Math.max(0, (42 - v[1]) / 9)); });
  S = S.subtract(union(cutLow(poly(low.right).add(poly(low.left))), cutLow(poly(low.slot))));
  const upLow = (r, tip, o = {}) => pad(r, { base: low.floor + low.floorTilt * 65, tip, flare: 1.2, round: 0.9, draft: 1.5, root: 1.5, ...o });
  const pl = low.platform, platform = roundClose(disc(pl.big, pl.rBig).add(disc(pl.small, pl.rSmall)).add(rect(...pl.box)), 2.2);
  const body = barrel.add(turned(b.c, [[b.rTop, 36], [b.rTop, 60]], p.seg.big));
  // socket B with the tall rib to the hub
  const rb = sb.rib, sqB = roundRect(sb.x, sb.z, sb.corner, sb.rot), notchB = disc(h.pins[1].c, h.pinBossR);
  const pillar = sqB.add(notchB).add(rect(rb.x - rb.w / 2, rb.z0, rb.x + rb.w / 2, rb.z1));
  const pillarR = roundClose(pillar, rb.blend), ribR = roundOpen(pillarR.intersect(rect(-9, 38, 7, 66)), rb.w / 2 - 0.08);
  S = union(S, upLow(platform, pl.top).intersect(body), upLow(sqB, sb.top, { round: sb.round, flare: sb.flare, draft: 1 }).intersect(body),
    upLow(ribR, sb.top, { round: sb.round, flare: sb.flare, draft: rb.draft }).intersect(body).subtract(loft(rect(-12, 30, 10, 40.4), [[20, 0], [41.5, 0]])),
    loft(disc(w.nutRing.c, w.nutRing.r + 1.1).intersect(rect(-12.6, 40, -5, 61.4)), [[29, 0], [b.top - 0.02, 0]]));

  step('sunken', S);
  /* ===== raised web on the back face ===== */
  const column = (y0, y1) => union(turned(b.c, [[b.rTop, y0], [b.rTop, y1]], p.seg.big), loft(tri(0), [[y0, 0], [y1, 0]]), loft(outline.intersect(rect(-60, -24, 60, -8)), [[y0, 0], [y1, 0]]));
  const prism = column(36, 60);
  const O = w.hubC, ray = (q, r) => { const dx = q[0] - O[0], dz = q[1] - O[1], s = r / Math.hypot(dx, dz); return [O[0] + dx * s, O[1] + dz * s]; };
  const beyond = outline.offset(3, 'Round', 2, 48), env = 0.03;
  const crown = loft(outline, [[38, env], [w.top - w.round, env], ...arc(-w.round, w.top - w.round, w.round, 0, 90).slice(1).map(([o, y]) => [y, o])]);
  const net = beyond.subtract(disc(O, w.ringR, p.seg.big))
    .subtract(poly([O, ray(w.diode[1].c, 200), [0, 300], ray(w.diode[0].c, 200)]))
    .add(union2(w.diode.flatMap((d) => [disc(d.c, w.diodeR), capsule(ray(d.c, 14), ray(d.c, 80), w.spokeW)])).intersect(beyond))
    .add(capsule([w.topSpoke.x, 8], [w.topSpoke.x, -45], w.topSpoke.w)).add(disc(w.front.c, w.front.r))
    .add(union2(w.ends.map(([q0, q1]) => capsule(q0, q1, w.endW))));
  const pk = union2(e.pockets.map((q) => poly(q)));
  const webO = { base: b.top, tip: w.top, flare: w.flare, round: w.round, draft: w.draft, root: 3.2 };
  const web = roundOpen(roundClose(net, w.pocketCorner), w.round + 0.3);
  S = union(S,
    pad(web, webO).subtract(pad(roundOpen(pk, e.pocketCorner), { base: w.top, tip: b.top, flare: 1.2, round: 1.0, draft: 5, root: 3 })).intersect(prism).intersect(crown),
    pad(disc(w.right.c, w.right.r), { ...webO, flare: 0.9, round: 0.9, draft: 2 }),
    pad(rect(15, w.right.ribZ - w.right.ribW / 2, 70, w.right.ribZ + w.right.ribW / 2), { ...webO, tip: w.right.ribTop, flare: 0.8, round: 0.8, draft: 28 }).intersect(loft(outline, [[38, 0], [w.right.ribTop - 2.4, 0], ...arc(-2.4, w.right.ribTop - 2.4, 2.4, 0, 90, 6).slice(1).map(([o, y]) => [y, o])])),
    pad(capsule(w.diagR.from, w.diagR.to, w.diagR.w), { ...webO, flare: 1.1 }).intersect(prism),
    pad(roundClose(capsule(w.diagL.from, w.diagL.to, w.diagL.w).add(disc(w.diagL.from, h.pinBossR)), 3), { ...webO, flare: 1.1 }),
    pad(disc(w.nutRing.c, w.nutRing.r), { ...webO, flare: 1.0, round: 0.9, draft: 2 }),
    pad(disc(e.bossC, e.bossR, 128), { base: w.top, tip: e.bossTop, flare: 0.3, round: 0.3, draft: 0, root: 1, n: 3 }).intersect(prism));
  // hub
  const hubR = roundClose(roundOpen(h.notches.reduce((r, n) => r.subtract(disc(n.c, n.r)), disc(O, h.r, 180)), h.round + 0.15), h.flare + 0.3);
  S = S.add(pad(hubR, { base: b.top, tip: h.top, flare: h.flare, round: h.round, draft: 0.5, root: 2.5 }));
  // socket L
  const sqL = roundClose(roundOpen(roundRect([sl.x[0] - 8, sl.x[1]], sl.z, 0.5, sl.rot).intersect(disc(b.c, b.rTop - 0.18, p.seg.big)), sl.corner).add(disc(sl.bump.c, sl.bump.r)), 1.8);
  S = S.add(pad(sqL, { base: b.top, tip: sl.top, flare: sl.flare, round: sl.round, draft: 0.7, root: 3.2 }).intersect(prism))
    .add(loft(sqL.subtract(disc(b.c, 61.8)), [[37, 0], [b.top + 0.5, 0]]).intersect(prism));

  step('web+hub+socket', S);
  /* ===== openings ===== */
  const cut = [], cutM = [];
  for (const s of [sl, sb]) {
    cut.push(pad(roundRect(s.inX, s.inZ, s.inCorner, s.rot), { base: s.top, tip: s.seat, flare: 0.35, round: 0.5, draft: 1.9, root: 3, n: 3 }));
    cutM.push(turned(s.hole, [[s.spotR, s.seat + 0.4], [s.spotR, s.spot]].reverse(), 72));
    const [r, y1, y0] = s.chamfer; cutM.push(turned(s.hole, [[r + 0.6, y0 - 1.2], [r, y0], [s.holeR, y1], [s.holeR, s.spot + 0.3]], 64));
  }
  const vc = p.vents;
  for (const v of vc.list) {
    let r = poly(v.poly).intersect(disc(vc.c, v.rOut, 256)); if (v.rIn) r = r.subtract(disc(vc.c, v.rIn, 180));
    cut.push(tilt(pad(roundClose(roundOpen(r, vc.corner), 2), { base: c.ceiling, tip: 60, flare: vc.edge, round: 0, draft: 0, root: 3 })).subtract(loft(disc(w.front.c, w.front.underR, 72), [[20, 0], [70, 0]])));
  }
  const hole = (q, r, y0, y1, ch0 = 0.4, ch1 = 0.4) => turned(q, [[r + ch0, y0 - 1.5], [r + ch0, y0], [r, y0 + ch0], [r, y1 - ch1], [r + ch1, y1], [r + ch1, y1 + 1.5]], Math.max(32, Math.round(r * 10)));
  const at = (y, z) => y + k * z;
  for (const d of w.diode) cutM.push(hole(d.c, w.diodeHole, at(w.diodeUnder, d.c[1]), w.top, 0.2, 0.35));
  cutM.push(hole(w.right.c, w.right.hole, at(w.right.under, w.right.c[1]), w.top, 0.4, 0.9));
  cutM.push(hole(low.platform.big, low.holeBig, at(low.under.y, 61), pl.top, 0.3, 0.3), hole(low.platform.small, low.holeSmall, at(low.under.y, 74), pl.top, 0.5, 0.3));
  cutM.push(hole(e.hole, e.rHole, at(e.spotBottom, e.hole[1] * 0) , e.spotTop, 0.25, 0.25));
  // spot faces on the ear: shallow ring groove around the seat
  const groove = (y0, y1) => { const A = polar(e.hole, [{ y: y0, r: e.spotR }, { y: y1, r: e.spotR }], 90); return A.subtract(polar(e.hole, [{ y: y0 - 1, r: e.spotR - 0.7 }, { y: y1 + 1, r: e.spotR - 0.7 }], 90)); };
  cutM.push(groove(e.bossTop - e.spotGroove, e.bossTop + 1));
  cutM.push(polar(e.hole, [{ y: 30, r: e.spotR }, { y: e.spotBottom, r: e.spotR }], 90));
  // front boss: tapped
  const fr = w.front, frY = at(fr.under, fr.c[1]);
  cutM.push(K.tapped(fr.c, { rMinor: fr.hole, rMajor: fr.hole + 0.4, pitch: 0.8 }, frY - 1.2, w.top + 1.2), hole(fr.c, fr.hole, frY, w.top, 1.0, 1.0));
  // lugs: tapped through
  for (const g of lugs.list) {
    const y0 = at(b.rim, g.c[1]), t = lugs.thread;
    cutM.push(K.tapped(g.hole, t, y0 - 1, lugs.top + 1), hole(g.hole, t.rMinor, y0, lugs.top, t.csk - t.rMinor, 0.6));
  }
  // nut boss
  const nr = w.nutRing, hexR = nut.hexAF / 2 / Math.cos(Math.PI / 6);
  const collar = turned(nut.c, [[nut.collarR, nr.boreFloor - 1], [nut.collarR, nr.boreFloor + 1.2], [nut.collarR - 0.7, nr.boreFloor + 2.2], [nut.collarR - 0.7, nut.collarTop - 0.5], [nut.collarR - 1.1, nut.collarTop]], 40);
  cutM.push(turned(nr.c, [[nr.bore, nr.boreFloor], [nr.bore, w.top - 0.3], [nr.bore + 0.3, w.top], [nr.bore + 0.3, w.top + 2]], 72).subtract(collar));
  cutM.push(turned(nut.c, [[nut.boreLow, 30], [nut.boreLow, 37], [nut.boreTop, 43], [nut.boreTop, nut.collarTop - 0.4], [nut.boreTop + 0.5, nut.collarTop + 0.1], [nut.boreTop + 0.5, 50]], 36));
  cut.push(tilt(loft(poly(Array.from({ length: 6 }, (_, i) => { const a = rad(nut.hexRot + i * 60); return [nut.c[0] + hexR * Math.cos(a), nut.c[1] + hexR * Math.sin(a)]; })), [[20, 0.4], [nut.bossY, 0.4], [nut.bossY + 0.5, 0], [nut.hexTop, 0]])));
  // hub
  for (const q of h.dimples) cut.push(turned(q, [[h.dimple.r1 * 0.7, h.dimple.y], [h.dimple.r1, h.dimple.y + 0.25], [h.dimple.r0, h.top - 0.15], [h.dimple.r0 + 0.3, h.top + 0.5]], 40));
  const B = h.bore, G = B.groove, bY = at(c.ceiling, B.c[1]);
  cutM.push(turned(B.c, [[B.r + B.mouth, bY - 3], [B.r + B.mouth, bY], [B.r, bY + B.mouth], [B.r, G.y0], [G.r, G.y0 + 1e-3], [G.r, G.y1], [B.r, G.y1 + 1e-3], [B.r, B.floor]], 180));
  cutM.push(turned(h.centre.c, [[B.r2, B.floor - 0.5], [B.r2, B.floor2]], 120), hole(h.centre.c, h.centre.r, B.floor2, h.top, 0.2, 0.25));
  h.pins.forEach((q, i) => cut.push(turned(q.c, [[h.pinR, 20], [h.pinR, 60]], 28).intersect(loft(rect(q.c[0] - 9, q.c[1] - 9, q.c[0] + 9, q.c[1] + 9), [[20, 0], [55, 0]]))));
  // ejector-pin marks
  const E = p.ejectors, mark = ([x, z, r], y) => turned([x, z], [[r, y - 0.6], [r, y + E.depth]], 40);
  for (const q of E.list) cut.push(mark(q, at(c.ceiling, q[1]))); for (const q of E.low) cut.push(mark(q, at(low.under.y, q[1]))); for (const q of E.ear) cut.push(mark(q, at(e.bottom, q[1])));
  if (process.env.STAGES) { cut.forEach((q, i) => step('cut ' + i, S.subtract(q))); cutM.forEach((q, i) => step('machined ' + i, S.subtract(q))); }
  S = S.subtract(union(cut));
  S = S.subtract(union(cutM.map(mach)));

  const oring = torus(h.oring);
  return { housing: S, machined, oring };
}
const union2 = (list) => list.reduce((a, q) => a.add(q));
// O-ring as a three.js torus lying in the bore groove
function torus(o) { const g = new THREE.TorusGeometry(o.r / 1000, o.tube / 1000, 20, 120); g.rotateX(Math.PI / 2); g.translate(o.c[0] / 1000, o.y / 1000, o.c[1] / 1000); return g; }
