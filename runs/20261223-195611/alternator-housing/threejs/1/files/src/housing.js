// Alternator end housing assembled from the dimensions in params.js
import * as THREE from 'three';
import { Manifold, CrossSection, U, polar, circle, poly, shape, rect, bar, sector, soften, loft, bossRings, lipRings, turned, drill, tilt, tag, setTolerance, segs, Mesh } from './kit.js';
const rad = Math.PI / 180, smooth = (x, a, b) => THREE.MathUtils.smoothstep(x, a, b);

export function buildHousing(P) {
  setTolerance(P.tol);
  const { body: B, skirt: S, backWall: W, cavity: C, backCavity: BC, ear: E, ribs: R, bosses: X, hub: H, low: L, sockets: K, df: D, lugs: G } = P;
  const T = Math.tan(B.draft * rad), core = m => tilt(m, P.coreTilt.deg, P.coreTilt.pivotH);
  const at = (r, a) => polar(r, a), top = B.top;
  const lugAt = a => { const c = polar(G.r, a); return [c[0], c[1] + (c[1] > 0 ? G.shiftV : 0)]; };

  // ---------------------------------------------------------------- outlines shared by several features
  const earHull = CrossSection.hull([circle(E.R, [0, E.r]), circle(E.cornerR, [E.cornerX + E.skew, E.cornerV]), circle(E.cornerR, [-E.cornerX + E.skew, E.cornerV])]);
  const c30 = X.big.angles.map(a => at(X.r, a)), cTop = at(X.r, X.top.angle), cB = at(X.bplus.r, X.bplus.angle), cD = at(D.r, D.a);
  const notch = H.notches.map(n => ({ ...n, c: at(n.r, n.a) }));

  // ---------------------------------------------------------------- outer half of the mould
  const highDisc = turned([[0, 24], [B.R + T * (top - 24), 24], [B.R, top, B.topRound], [0, top]], 'cast', B.center);
  const lowDisc = turned([[0, B.bottom], [B.R + T * (top - B.bottom), B.bottom], [B.R + T * (top - L.floor), L.floor, L.edgeRound], [0, L.floor]], 'cast', B.center);

  // raised web: ear plate, spokes and boss rings as one outline, so all junctions are filleted together
  const spokes = R.spoke.angles.map(a => U(bar(at(15, a), at(R.spoke.r1, a), R.spoke.w), sector(R.spoke.r0, R.spoke.r2, a < 90 ? a : a - 8, a < 90 ? a + 8 : a)));
  let web = U(earHull.subtract(circle(R.bandR)), circle(R.hubR), ...spokes,
    bar([R.vertical.x, 15], [R.vertical.x, R.bandR + 4], R.vertical.w0),
    ...c30.map(c => circle(X.big.R, c)), circle(X.top.R, cTop), circle(D.R, cD),
    bar(R.diagA.from, R.diagA.to, R.diagA.w, 1), bar(R.diagB.from, R.diagB.to, R.diagB.w, 1), circle(3.4, notch[0].c));
  web = soften(web, R.blend, R.corner);
  // the foot fillet fades out where the web runs into the outer faces of the ear and of the drum
  const edgeFade = (x, v, facing) => (Math.hypot(x - cD[0], v - cD[1]) < D.R + 0.3 ? 0.55 : 1) * Math.max(1 - smooth(Math.hypot(x, v), 60.5, 62.9), smooth(-facing, 0, 0.6));
  const webSolid = loft(web, bossRings({ base: top, top: R.h, foot: R.foot, round: R.topRound, sink: 8 }), 'cast', { foot: edgeFade });
  const sideRib = loft(bar([15, 0], [P.sideRib.r1, 0], P.sideRib.w, 0), bossRings({ base: top, top: P.sideRib.h, foot: 1.2, round: 0.7, sink: 2, n: 4 }), 'cast', { foot: x => 1 - smooth(x, 58, 62) })
    .intersect(turned([[0, 20], [B.R + T * (top - 20), 20], [B.R, P.sideRib.h + .01, 3.2], [0, P.sideRib.h + .01]], 'cast', B.center));
  const bplus = loft(circle(X.bplus.R, cB), bossRings({ base: top, top: R.h, foot: R.foot, round: R.topRound }));

  // ear plate below the web, underside follows the core half
  const earPlate = loft(web.intersect(U(earHull, sector(0, 65, 25, 155))).intersect(rect(200, 100, 0, [0, 84])), [[32.5, 0], [top - 0.4, 0]])
    .subtract(core(tag(Manifold.cube([200, 200, 40], true), 'cast').translate([0, 0, E.under - 20])));

  // thick wall behind the ear and the corner gussets
  const lean = Math.tan(P.coreTilt.deg * rad), slope = (W.Rtop - W.Rbot) / (W.hTop - W.hBot), rw = h => (h - W.hTop) * slope;
  const hw = h => W.halfWTop + (W.hTop - h) * (W.halfWBot - W.halfWTop) / (W.hTop - W.hBot);
  const trap = Manifold.hull([-16, 40].flatMap(h => [5, 90].flatMap(v => [[-hw(h), v, h], [hw(h), v, h]])));
  const f = W.underFillet, wallRings = [[S.rimH + 1.6, rw(S.rimH + 1.6)]];
  for (let i = 0; i <= 5; i++) { const a = Math.PI / 2 * i / 5, h = E.under - f + f * Math.sin(a); wallRings.push([h, rw(h), f * (1 - Math.cos(a))]); }
  wallRings.push([E.under + 0.04, rw(E.under), f]);
  const backWall = loft(circle(W.Rtop, W.center).intersect(rect(110, 80, 0, [0, 50])), wallRings, 'cast', { lift: (x, v, h) => h > 20 ? v * lean : 0, foot: x => 1 - smooth(Math.abs(x), 36, 44) }).intersect(tag(trap));
  const coreLift = (x, v, h) => h < -5 ? v * Math.tan(P.coreTilt.deg * rad) : 0;   // rim face follows the core half
  const rimRings = (r, w = () => 0) => [[S.rimH, w(S.rimH) - r], [S.rimH + r * .3, w(S.rimH) - r * .3], [S.rimH + r, w(S.rimH + r)]];
  const gw = h => (36 - h) * Math.tan(W.gussetDraft * rad);
  const gussets = [-1, 1].map(s => loft(soften(U(earHull, circle(B.R - 0.05, B.center)), 1.5).intersect(rect(30, 26, 0, [s * (W.halfWTop - 1.1 + 15), 38])), [...rimRings(S.rimRound).map(([h, d]) => [h, d, gw(h)]), [36, 0], [top - 2.5, 0]], 'cast', { lift: coreLift, foot: (x, v) => smooth(v, 36.5, 39.5) }));

  // flange skirt (core half) and screw lugs
  const skirt = core(turned([[0, S.rimH], [S.R, S.rimH, S.rimRound], [S.R - 0.1, S.shoulderLow, S.shoulderRound], [S.Rtop, S.shoulderHigh], [0, S.shoulderHigh]], 'cast', S.center));
  const lugs = G.angles.map(a => {   // one drafted pin, plus webs that only add the concave blends to skirt and drum
    const c = lugAt(a), k = (G.Rbot - G.Rtop) / 20, w = h => k * (G.top - h), near = circle(11.5, c), low = S.shoulderLow - 1.1;
    const web = (r, ctr, blend) => soften(U(circle(r, ctr), circle(G.Rtop - 0.04, c)), blend).intersect(near), opt = { lift: coreLift }, deg = Math.atan(k) / rad;
    const mid = [S.center[0], S.center[1] + (P.coreTilt.pivotH + 10) * Math.tan(P.coreTilt.deg * rad)];
    const lo = loft(web(S.R - 0.1 - w(S.rimH), mid, G.blend), [...rimRings(S.rimRound, w), [low, w(low)]], 'cast', opt);
    const up = loft(web(B.R + 0.1 - w(S.shoulderLow), B.center, G.blend * 0.6), bossRings({ base: S.shoulderLow, top: G.top, draft: deg, refH: G.top, round: G.topRound, sink: 0 }));
    const pin = loft(circle(G.Rtop, c), [...rimRings(S.rimRound, w), ...bossRings({ base: S.shoulderLow, top: G.top, draft: deg, refH: G.top, round: G.topRound, sink: 0 })], 'cast', opt);
    return Manifold.union([lo, up, pin]);
  });

  // ---------------------------------------------------------------- recessed terminal area
  const pocketRings = () => { // from floor (shrunk by the foot fillet) up through the plate with a rounded lip
    // all offsets are carried in the scalable third ring value, see pocketFade
    const k = Math.tan(L.wallDraft * rad), w = h => k * (h - L.refH), o = [[15, w(L.floor) - L.foot]];
    for (let i = 0; i <= 5; i++) { const a = Math.PI / 2 * i / 5, h = L.floor + L.foot * (1 - Math.cos(a)); o.push([h, w(h) - L.foot * (1 - Math.sin(a))]); }
    for (let i = 0; i <= 4; i++) { const a = Math.PI / 2 * i / 4, h = top - L.lip * (1 - Math.sin(a)); o.push([h, w(h) + L.lip * (1 - Math.cos(a))]); }
    o.push([top + 0.01, o.at(-1)[1]], [top + 6, o.at(-1)[1]]); return o.map(([h, d]) => [h, 0, d]);
  };
  // the outlines run out through the drum wall; the corners left standing in the wall are rounded
  const drum = circle(B.R + 0.1, B.center), pocketCut = soften(drum.subtract(U(shape(L.pocketA), shape(L.pocketB), rect(K.side - 5, 40, 0, [0, -78]))), 0, L.exitRound);
  const pocketOutline = circle(74, B.center).subtract(pocketCut).intersect(sector(0, 90, -123, -40));
  const pocketFade = (x, v, facing) => Math.hypot(x, v) > 61 ? 1 - smooth(Math.abs(facing), 0.1, 0.8) : 1;
  const pockets = loft(pocketOutline, pocketRings(), 'cast', { foot: pocketFade });

  // ---------------------------------------------------------------- hub
    let hub = loft(circle(H.R), bossRings({ base: top, top: H.top, foot: H.foot, round: H.topRound, draft: H.draft, refH: 47, sink: 3 }), 'cast', { foot: (x, v) => 1 - smooth(-v, 15.5, 18.5) });
  for (const n of notch) hub = hub.subtract(drill(n.c, [[H.notchR, n.from], [H.notchR + 0.25, H.top + 1]], 'cast'));

  // ---------------------------------------------------------------- terminal sockets
  const kL = at(K.r, K.left.angle), kB = at(K.r, K.bottom.angle);
  const sq = c => rect(K.side, K.side, K.corner, c);
  const leftSocket = loft(soften(U(sq(kL), circle(K.left.bumpR, [-K.left.bumpAt, 0])), 1.6),
    bossRings({ base: top, top: K.top, foot: K.left.foot, round: K.topRound, draft: 1.2, refH: 49, sink: 14 }), 'cast',
    { foot: x => smooth(x, -62, -57) });
  const ribOutline = soften(U(sq(kB), bar([0, -20], [0, -45], K.bottom.ribW), circle(4.1, notch[1].c)), K.bottom.blend);
  const bottomSocket = loft(ribOutline, bossRings({ base: L.floor, top: K.top, foot: L.foot, round: K.topRound, sink: 8 }), 'cast', {
    foot: (x, v) => 1 - smooth(-v, 50, 61),
    extra: (x, v, h) => Math.max(0, 49 - h) * Math.tan((Math.abs(x) < 6 && v > -40.7 ? K.bottom.ribDraft : 0.4) * rad) });
  const cPB = at(L.padBig.r, L.padBig.a), cPS = at(L.padSmall.r, L.padSmall.a);
  const padOutline = soften(U(circle(L.padBig.R, cPB), circle(L.padSmall.R, cPS), rect(K.side - 2, K.side - 2, 3, kB), ...L.padLinks.map(q => shape(q))), 1.8);
  const pads = loft(padOutline.intersect(circle(63)), bossRings({ base: L.floor, top: L.padH, foot: L.foot, round: 1.2, draft: 3, refH: 33, sink: 3 }));

  const step = loft(shape(L.step.pts), bossRings({ base: L.floor, top: L.step.h, foot: 0.8, round: 0.8, sink: 3, n: 4 }));

  // ---------------------------------------------------------------- union of the outer half
  const pin = Manifold.union;
  let solid = pin([highDisc, webSolid, bplus, sideRib]).subtract(pockets);
  solid = pin([solid, lowDisc, earPlate, backWall, ...gussets, skirt, ...lugs, hub, leftSocket, bottomSocket, pads, step]);

  // ear machining, gate stub and casting pockets
  const eBoss = drill([0, E.r], [[E.boss.R, 40], [E.boss.R, E.boss.h - E.boss.round], [E.boss.R - E.boss.round, E.boss.h]]).intersect(tag(Manifold.hull([loft(earHull, [[30, -0.02], [60, -0.02]])]), 'cast'));
  // gate stub: thin pad on the left flank, positioned along the tangent line head circle -> corner circle
  const g = E.gate, c2 = new THREE.Vector2(-E.cornerX + E.skew, E.cornerV), c1 = new THREE.Vector2(0, E.r), dd = c2.clone().sub(c1);
  const ang = dd.angle() - Math.acos((E.R - E.cornerR) / dd.length()), nn = new THREE.Vector2(Math.cos(ang), Math.sin(ang));
  const p0 = c1.clone().addScaledVector(nn, E.R), run = c2.clone().addScaledVector(nn, E.cornerR).sub(p0), len = run.length();
  const q = (t, o) => p0.clone().addScaledVector(run, t).addScaledVector(nn, o).toArray();
  const gate = Manifold.hull([[0, 0, 0], [0.4, 0.8, 0.5], [0.9, 1.7, 0.95], [1.4, 2.4, 1]].flatMap(([dt, dh, o]) =>
    [g.t0 * len + dt, g.t1 * len - dt].flatMap(s => [g.h0 + dh * .3, g.h1 - dh].flatMap(h => { const a = q(s / len, o * g.out), b = q(s / len, -2); return [[a[0], a[1], h], [b[0], b[1], h]]; }))));
  solid = pin([solid, eBoss, tag(gate)]);
  const moved = pts => pts.map(([x, v, r]) => [x + P.earPocket.pitch, v, r]);
  const pocket = pts => loft(shape(pts), [...bossRings({ base: R.h, top: P.earPocket.floor, foot: 0.7, round: 1.1, draft: 3, refH: 46, sink: 2, n: 4 })]);
  const cuts = [pocket(P.earPocket.pts), pocket(moved(P.earPocket.pts))];

  // ---------------------------------------------------------------- inside: everything the core occupies
  let cav = turned([[0, -40], [C.registerR - 0.5, -40], [C.registerR - 0.5, C.registerH - 0.2], [C.registerR, C.registerH], [C.Rlow, C.shoulderH], [C.R, C.top, C.round], [0, C.top]]);
  const bcOut = circle(BC.R, BC.center).intersect(rect(2 * BC.halfW, 60, 0, [0, 50]));
  const kb = Math.tan(BC.draft * rad), bw = h => kb * (C.top - h), rb = [[BC.registerH - 0.7, bw(BC.coneH) + BC.coneGrow - 0.5], [BC.registerH, bw(BC.coneH) + BC.coneGrow], [BC.coneH, bw(BC.coneH)]];
  for (let i = 0; i <= 5; i++) { const a = Math.PI / 2 * i / 5, h = C.top - C.round * (1 - Math.sin(a)); rb.push([h, bw(h) - C.round * (1 - Math.cos(a))]); }
  const backCav = loft(soften(bcOut, 0, BC.corner), rb);
  const padsIn = P.pads.list.map(p => loft(soften(sector(p.R ?? P.pads.R, 72, p.a0, p.a1), 0, P.pads.round), [[P.pads.faceH, -P.pads.ledge], [P.pads.ledgeH, -P.pads.ledge], [P.pads.ledgeH + .3, 0], [P.pads.top, 0]]));
  // machined register bore: full circle interrupted by the lug pads, but continuous across the back sector
  const bore = (s, h) => tag(s.extrude(25).translate([0, 0, h - 25]), 'machined'), regC = circle(C.registerR);
  const backReg = bore(soften(bcOut, 0, BC.corner).offset(bw(BC.coneH) + BC.coneGrow, 'Round', 2, { segments: 64 }).intersect(regC), BC.registerH - .01);
  const register = bore(regC, C.registerH - .01);
  const blk = (sec, h, round, base = C.top) => loft(sec, bossRings({ base, top: h, foot: 0.8, round, draft: 1, refH: h + 3, sink: 6, n: 4 }));
  const [kx, ku] = [K.left.underX, K.left.underW / 2];
  const cp = { c: cD, hex: cs6(D.cup.hexAF, cD) };
  const islands = [
    // both floor blocks in one outline, with the inside corners against the drum wall filleted
    loft(circle(75).intersect(rect(160, 90, 0, [0, -31])).subtract(soften(circle(C.R + 0.5).subtract(U(shape(L.block), shape([[kx, -ku + 1.1, K.left.underCorner], [kx, ku, K.left.underCorner], [-80, ku], [-80, -ku + 1.1]]))), 0, L.wallFillet)),
      bossRings({ base: C.top, top: L.under, foot: 0.8, round: L.underRound, draft: 1, refH: L.under + 3, sink: 6, n: 4 }), 'cast', { foot: (x, v) => Math.hypot(x, v) > 60 ? 0 : 1 }),
    ...c30.map(c => blk(circle(X.big.under.R, c), X.big.under.h, 0.45)),
    blk(circle(X.top.under.R, cTop), X.top.under.h, 0.9), blk(circle(X.bplus.under.R, cB), X.bplus.under.h, 0.9),
    blk(CrossSection.hull([circle(D.pad.R, cD), circle(D.pad.lobeR, D.pad.lobe)]).add(CrossSection.hull([circle(D.pad.R - 1, cD), circle(D.pad.webR, D.pad.web), circle(1, [-11.5, -29])])), D.pad.h, 0.6),
    loft(circle(D.cup.R, cD), bossRings({ base: D.pad.h + 1, top: D.cup.h, round: 0.7, n: 3 }))
      .subtract(pin([loft(cp.hex, [[D.cup.h - 2, 0], [D.pad.h, 0]]), loft(rect(12, D.cup.slot, 0, [cD[0] - 6, cD[1]]), [[D.cup.h - 2, 0], [D.pad.h, 0]])])),
  ];
  // brush-holder clips: two castellated rails with a cross tab each
  const Q = P.clips;
  for (const c of Q.at) {
    const place = m => m.rotate([0, 0, c.a + 90]);
    for (const s of [-1, 1]) {
      const x = c.x0 + s * Q.spacing / 2, y = -Q.r - (c.dr ?? 0), block = (w, l, cx, cy, h) => place(loft(rect(w, l, 1.1, [cx, cy]), bossRings({ base: c.base + .3, top: c.base - h, round: 0.5, draft: 1.5, sink: 2.5, n: 3 })));
      const e = (Q.len - Q.mid) / 2 - Q.seg;
      islands.push(block(Q.w, e, x, y + (Q.len - e) / 2, Q.ends), block(Q.w, e, x, y - (Q.len - e) / 2, Q.ends), block(Q.w - .3, Q.len - 1, x, y, Q.ends - 0.6),
        block(Q.w + 0.5, Q.mid / 2 - Q.seg / 2, x, y + Q.mid / 4, Q.mids), block(Q.w + 0.5, Q.mid / 2 - Q.seg / 2, x, y - Q.mid / 4, Q.mids), block(Q.w + .2, Q.mid - 1, x, y, Q.mids - 0.5),
        block(Q.spacing / 2 - Q.crossTo + 0.5, Q.crossW, c.x0 + s * (Q.crossTo + (Q.spacing / 2 - Q.crossTo) / 2), y + Q.crossOff, Q.ends));
    }
  }
  const M = P.ejectorMarks, mark = (x, v, r, h) => loft(circle(r, [x, v]), [[h - 4, 0], [h + M.depth - .12, 0], [h + M.depth, -.12]]);
  cav = pin([cav.subtract(pin(padsIn)), backCav, backReg, register.subtract(pin(padsIn))]).subtract(pin(islands));
  cav = pin([cav, ...M.list.map(m => mark(m[0], m[1], m[2] ? M.big : M.small, C.top)), ...M.low.map(m => mark(m[0], m[1], M.small, L.under)), ...M.ear.map(m => mark(m[0], m[1], M.big, E.under))]);
  // rim face
  const rimCut = tag(Manifold.cube([220, 220, 30], true), 'machined').translate([0, 0, S.rimH - 15]);
  cuts.push(core(cav), core(rimCut));

  // ---------------------------------------------------------------- openings and drillings
  for (const w of P.windows.list) cuts.push(loft(soften(sector(w.r0, w.r1, w.a0, w.a1), 0, w.corner), lipRings(w.under, top, P.windows.lip)));
  const through = (c, r, h0, h1, ch = 0.35) => drill(c, [[r + ch + 1, h0 - 1], [r + ch, h0], [r, h0 + ch], [r, h1 - ch], [r + ch, h1], [r + ch, h1 + 1]]);
  c30.forEach(c => cuts.push(through(c, X.big.hole, X.big.under.h + c[1] * .0105 + .02, R.h)));
  const cone = (c, r, cs0, d0, cs1, d1, h0, h1) => drill(c, [[cs0, h0 - 2], [cs0, h0], [r, h0 + d0], [r, h1 - d1], [cs1, h1], [cs1, h1 + 2]]);
  cuts.push(cone(cTop, X.top.hole, X.top.cs, X.top.csDepth, X.top.cs, X.top.csDepth, X.top.under.h + .47, R.h));
  cuts.push(cone(cB, X.bplus.hole, X.bplus.hole + .35, .35, X.bplus.cs, X.bplus.csDepth, X.bplus.under.h, R.h));
  cuts.push(through(cPB, L.padBig.hole, L.under - .4, L.padH, 0.2));
  // ear
  const ec = [0, E.r], gr = E.groove;
  cuts.push(through(ec, E.hole, E.spot.h, E.boss.h, E.chamfer), drill(ec, [[E.spot.R, 30], [E.spot.R, E.spot.h]]));
  cuts.push(tag(CrossSection.circle(E.tiltSpot.R, segs(E.tiltSpot.R)).extrude(8).translate([0, 0, -8]), 'machined', [0, E.r]).rotate([0, E.tiltSpot.deg, 0]).translate([0, E.r, E.tiltSpot.h0]));
  cuts.push(turned([[gr.r - gr.w, E.boss.h + .01], [gr.r, E.boss.h - gr.d, .3], [gr.r + gr.w, E.boss.h + .01], [gr.r, E.boss.h + 1]], 'machined', ec));
  // hub
  cuts.push(turned([[0, 36], [H.bore.R + H.bore.mouth + .6, 36], [H.bore.R + H.bore.mouth, C.top], [H.bore.R, C.top + H.bore.mouth], [H.bore.R, H.bore.top], [H.recess.R, H.bore.top], [H.recess.R, H.recess.top], [0, H.recess.top]], 'machined'));
  cuts.push(through([0, 0], H.hole, H.recess.top, H.top, 0.25));
  H.pins.angles.forEach(a => cuts.push(drill(at(H.pins.r, a), [[H.pins.r2, H.pins.floor], [H.pins.R, H.top], [H.pins.R + .3, H.top + 1]], 'cast')));
  const N = P.snapRing; cuts.push(drill([0, 0], [[N.grooveR, N.h - N.grooveH / 2], [N.grooveR, N.h + N.grooveH / 2]]));
  for (const n of notch) cuts.push(drill(n.c, [[H.notchHole - .1, n.floor], [H.notchHole, n.from - .3], [H.notchHole + .3, n.from], [H.notchHole + .3, n.from + .5]], 'cast'), drill(n.c, [[H.notchHole + .1, n.under - 3.5], [H.notchHole, n.under]], 'cast'));
  // sockets
  for (const [c, hu2] of [[kL, K.left.under], [kB, L.under - .4]]) {
    const inner = rect(K.inner, K.inner, K.innerCorner, c);
    cuts.push(loft(inner, bossRings({ base: K.top, top: K.floor, foot: 0.5, round: 0.35, draft: K.draft, refH: 46, sink: 2, n: 3 })));
    const e = K.exit, pr = [[K.hole + e, hu2 - 2]]; for (let i = 0; i <= 5; i++) { const a = Math.PI / 2 * i / 5; pr.push([K.hole + e * (1 - Math.sin(a)), hu2 + e * 1.15 * (1 - Math.cos(a))]); }
    cuts.push(drill(c, [...pr, [K.hole, K.spot.h - .2], [K.hole + .2, K.spot.h], [K.spot.R, K.spot.h], [K.spot.R, K.floor + .01]]));
  }
  // DF terminal well with central stub
  const Y = D.stub;
  cuts.push(turned([[Y.r0, D.wellFloor], [D.well - .1, D.wellFloor], [D.well, R.h - .5], [D.well + .5, R.h], [D.well + .5, R.h + 1], [Y.r1 - .6, R.h + 1], [Y.r1 - .6, Y.h], [Y.r1, Y.h - .5]], 'cast', cD));
  cuts.push(drill(cD, [[D.hole, D.pad.h - 4], [D.hole, 38], [Y.bore, 41], [Y.bore, Y.h - .4], [Y.bore + .4, Y.h], [Y.bore + .4, Y.h + 2]]), drill(cD, [[0.5, Y.h], [Y.r1 + .3, Y.h], [Y.r1 + .3, R.h + 1]], 'cast'));
  // lug screw holes: visible depth from both faces
  for (const a of G.angles) {
    const c = lugAt(a), rim = S.rimH + c[1] * Math.tan(P.coreTilt.deg * rad), h = G.hole, b = G.bottomHole;
    cuts.push(drill(c, [[0.05, G.top - G.topDepth - .9], [h, G.top - G.topDepth], [h, G.top - G.cs * .6], [h + G.cs * .6, G.top], [h + G.cs * .6, G.top + 2]]));
    cuts.push(drill(c, [[b + G.cs, rim - 2], [b + G.cs, rim], [b, rim + G.cs], [b, rim + G.bottomDepth], [0.05, rim + G.bottomDepth + .9]]));
  }
  cuts.push(threadCutter(L.thread, L.under - .6, L.padH + .1).translate([cPS[0], cPS[1], 0]));
  cuts.push(drill(cPS, [[L.thread.cs, L.under - 2], [L.thread.cs, L.under - .5], [L.thread.minor, L.under + .3], [L.thread.minor, L.padH - .8], [L.thread.cs, L.padH], [L.thread.cs, L.padH + 1]]));

  solid = solid.subtract(pin(cuts));
  const parts = solid.decompose().sort((a, b) => b.volume() - a.volume());
  const info = { components: parts.map(p => +p.volume().toFixed(2)), genus: parts[0].genus() };
  return { housing: parts[0], ring: snapRing(N), info };
}
const cs6 = (af, c) => shape([0, 1, 2, 3, 4, 5].map(i => { const p = polar(af / Math.sqrt(3), i * 60); return [p[0] + c[0], p[1] + c[1], 0.25]; }));

/** internal thread as one helical height field round the drill axis */
function threadCutter(t, h0, h1) {
  const nA = 40, nH = Math.round((h1 - h0) / t.pitch * 8), V = [0, 0, h0], F = [];
  for (let j = 0; j <= nH; j++) for (let i = 0; i < nA; i++) {
    const h = h0 + (h1 - h0) * j / nH, ph = ((h / t.pitch - i / nA) % 1 + 1) % 1, tri = 1 - Math.abs(2 * ph - 1);
    const r = t.minor + (t.major - t.minor) * THREE.MathUtils.clamp(tri * 1.3 - .1, 0, 1), a = 2 * Math.PI * i / nA; V.push(r * Math.cos(a), r * Math.sin(a), h);
  }
  const id = (j, i) => 1 + j * nA + (i + nA) % nA, topI = V.length / 3; V.push(0, 0, h1);
  for (let j = 0; j < nH; j++) for (let i = 0; i < nA; i++) F.push(id(j, i), id(j, i + 1), id(j + 1, i + 1), id(j, i), id(j + 1, i + 1), id(j + 1, i));
  for (let i = 0; i < nA; i++) F.push(0, id(0, i + 1), id(0, i), topI, id(nH, i), id(nH, i + 1));
  return tag(new Manifold(new Mesh({ numProp: 3, vertProperties: new Float32Array(V), triVerts: new Uint32Array(F) })), 'machined');
}
/** open wire ring lying off-centre in the bearing bore groove */
function snapRing(N) {
  const span = 360 - N.gap, c = polar(N.shift, N.dir);
  const ring = tag(CrossSection.circle(N.wire, 20).translate([N.R, 0]).revolve({ segments: 120 }, span), 'steel').rotate([0, 0, N.gapAt + N.gap / 2]);
  return ring.translate([c[0], c[1], N.h]);
}
