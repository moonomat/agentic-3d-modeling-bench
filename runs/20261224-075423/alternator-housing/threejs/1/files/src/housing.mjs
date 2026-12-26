// Feature tree of the housing. Every number comes from params.mjs.
import { P } from './params.mjs';
import { uni, cut, isect, circle, slot, rect, polygon, union2, plane, extrude, cylinder, cone } from './sdf.mjs';
const { hypot, max, min } = Math, INF = 1e3;

export function buildHousing(p = P) {
  const { skirt: s, flare: f, registerPads: rp, rearWall: rw, lugs, ear, ribs, hub, vents, recess: rc, terminals: tm, under: un } = p;
  const [cx, cz] = s.center, rad = (x, z) => hypot(x - cx, z - cz), radIn = (x, z) => hypot(x - s.innerCenter[0], z - s.innerCenter[1]), radReg = (x, z) => hypot(x - f.innerCenter[0], z - f.innerCenter[1]);
  const rim = plane(f.rimY, f.rimTilt), ceiling = plane(s.ceiling, s.ceilingTilt), S45 = Math.SQRT1_2, machined = [];
  const m = c => (machined.push(c), c);

  // 1. skirt + deck disc, flared register ring
  const skirtWall = (x, y, z) => rad(x, z) - (s.radius - s.draft * y);
  const skirt = (x, y, z) => isect(skirtWall(x, y, z), y - s.deckTop, s.deckEdgeRadius);
  const oval = z => { const o = f.rearOval, t = max(0, min(1, (o.fromZ - z) / (o.fromZ - o.toZ))); return o.amount * t * t * (3 - 2 * t); };
  const flare = (x, y, z) => { const r = hypot(x - f.center[0], z - f.center[1]) - oval(z); return max(isect(r - (f.outerRadius - f.outerDraft * (y + 3)), (r - s.radius + y - f.topY) * S45, f.fillet), y - 4); };

  // 2. rear wall, cheeks and mounting ear
  const earPlan = polygon(ear.outline), earSketch = (x, z, y) => earPlan(x, z) + ear.draft * (max(y, ear.bottomY) - 45.5) * max(0, min(1, (-z - 24) / 8)); // the cheeks below stay vertical
  const arc = circle(s.center, ribs.arcRadius);
  const rear = (x, y, z) => isect(isect(rad(x, z) - (rw.radius + rw.taper * (y + 14)), z - rw.zLimit - rw.zLimitSlope * (ear.bottomY - y), 1), y - ear.bottomY - 0.2);
  const earLow = (x, y, z) => isect(max(earSketch(x, z, y), y - 45.5, min(y - 42, 0.5 - arc(x, z))), min(ear.bottomY - y, ear.cheekZ - z), ear.bottomEdge);
  const sp = ear.sidePad, padLine = slot(sp.from, sp.to, sp.protrude);
  const sidePad = extrude(padLine, sp.y0, sp.y1, { top: 0.7, bottom: 0.4 });

  // 3. ribs, bosses and the arc-shaped step of the ear: one sketch, one top face
  const clip = circle(s.center, ribs.outerClip), taper = y => ribs.draft * (y - 45.5);
  const arcStep = (x, z, y) => max(min(earSketch(x, z, y), clip(x, z)), taper(y) - arc(x, z), z - (x < 0 ? ribs.arcEndZ[0] : ribs.arcEndZ[1]));
  const bars = ribs.bars.map(([a, b, w]) => { const g = slot(a, b, w); return (x, z, y) => isect(g(x, z) + taper(y), clip(x, z), 0.8); });
  const ribSketch = union2(ribs.planFillet, arcStep, ...bars, ...ribs.bosses.map(b => { const g = circle(b.center, b.r); return (x, z, y) => g(x, z) + taper(y); }));
  const ribLayer = extrude(ribSketch, 41.5, ribs.topY, { top: ribs.edge });
  const lb = ribs.lowBar, lowSketch = slot(lb.from, lb.to, lb.half), lowBar = extrude((x, z) => max(lowSketch(x, z), clip(x, z)), 41.5, lb.topY, { top: 0.9, draft: 0.12, yRef: 45 });
  const earBoss = cylinder(ear.boss.center, ear.boss.radius, 40, ear.boss.topY, { top: 0.4 }), earInset = (x, y, z) => isect(earBoss(x, y, z), earSketch(x, z, y) + 0.1, 1.2);

  // 4. bearing hub
  const hubBody = cylinder(hub.center, hub.radius, 40, hub.topY, { top: hub.edge, draft: hub.draft, yRef: 48 });
  const bites = hub.bites.map(b => cylinder(b.center, b.r, b.y, INF));
  const hubSolid = (x, y, z) => { let d = hubBody(x, y, z); if (d < 8) for (const b of bites) d = cut(d, b(x, y, z), 0.5); return d; };

  // 5. fixing lugs with their bolt holes
  const lugDir = lugs.centers.map(c => { const l = hypot(c[0] - cx, c[1] - cz); return [(c[0] - cx) / l, (c[1] - cz) / l]; });
  const lugSolids = lugs.centers.map((c, i) => extrude(slot(c, [c[0] - lugDir[i][0] * 9, c[1] - lugDir[i][1] * 9], lugs.radius), -20, lugs.topY, { top: lugs.edge, draft: lugs.draft, yRef: -14 }));

  // 6. cavity: bore, widened rear part, register with three support pads
  const registerWall = (x, y, z) => radReg(x, z) - oval(z) - (f.innerRadius - f.innerDraft * (y + 5));
  const boreMain = (x, y, z) => radIn(x, z) - (s.innerRadius - s.innerDraft * y);
  const boreRear = (x, y, z) => { const r = rad(x, z), wall = r - (rw.innerRadius - rw.innerDraft * y), step = max(y + 2, (r - s.innerRadius + y - rw.registerTopY) * S45, registerWall(x, y, z));
    return isect(min(wall, step), max(Math.abs(x) - rw.innerHalfWidth - max(0, min(2, -y - 2)), z), 1.2); };
  const bore = (x, y, z) => isect(uni(boreMain(x, y, z), boreRear(x, y, z), 0.8), y - ceiling(z), s.ceilingFillet);
  const pads = (x, z) => { let d = INF; lugDir.forEach(([ux, uz]) => { const X = x - cx, Z = z - cz, along = X * ux + Z * uz, t = Math.abs(Z * ux - X * uz); d = min(d, max(t - rp.halfLength, -along)); }); return d; };
  const register = m((x, y, z) => { const r = radReg(x, z) - oval(z), ring = isect(registerWall(x, y, z), (r - s.innerRadius + y - f.innerTopY) * S45, 0.3); return cut(ring, pads(x, z), rp.endRadius); });
  m((x, y, z) => max(registerWall(x, y, z), y + 3.9, z));
  const padBore = m((x, y, z) => max(hypot(x - rp.center[0], z - rp.center[1]) - rp.innerRadius, y - rp.topY));
  const padFace = m((x, y, z) => max(radReg(x, z) - oval(z) - f.innerRadius, y - rim(z) - rp.recess));

  // 7. terminal corner
  const blk = polygon(rc.block.outline), block = extrude((x, z) => max(blk(x, z), rad(x, z) - 63.2), plane(rc.block.bottomY, rc.block.tilt, 60), 41.5, { bottom: 0.5 });
  const sideBlk = polygon(tm.side.block.outline), sideBlock = extrude((x, z) => max(sideBlk(x, z), rad(x, z) - 63.2), tm.side.block.bottomY, 41.5, { bottom: 0.6 });
  const rcFloor = plane(rc.floor, rc.tilt, 60), slotG = polygon(rc.slot.outline), slotC = circle(rc.slot.bossCenter, rc.slot.bossClear);
  const cutO = { bottom: rc.fillet, draft: -rc.draft, yRef: 37 };
  const recesses = [...rc.areas.map(a => polygon(a)), (x, z, y) => isect(slotG(x, z), -slotC(x, z), 1.2) - rc.slot.draft * (y - 40)].map(g => extrude(g, rcFloor, INF, cutO));
  const padG = union2(rc.pad.blend, ...rc.pad.circles.map(([x, z, r]) => circle([x, z], r)), polygon(rc.pad.web)), pad = extrude((x, z) => max(padG(x, z), rad(x, z) - 64), 28, rc.pad.topY, { top: 0.8, draft: 0.1, yRef: 32.5 });

  // 8. blade-terminal housings
  const shell = (x, z, y) => skirtWall(x, y, z) + 0.03 + tm.wallDraft * max(0, y - tm.wallDraftY); // flush with the skirt below
  const sb = tm.side, fb = tm.front, sideRect = rect(sb.x, sb.z, sb.corner), bump = circle(sb.bump.center, sb.bump.r);
  const sideBox = extrude((x, z, y) => isect(uni(sideRect(x, z), bump(x, z), sb.bump.blend), shell(x, z, y), 4), 41, tm.topY, { top: tm.edge, draft: tm.draft, yRef: 45.5 });
  const frontRect = rect(fb.x, fb.z, fb.corner), link = union2(1.5, slot(fb.rib.from, fb.rib.to, fb.rib.half), circle(hub.drillTop[1].center, fb.rib.endBoss));
  const frontBox = extrude((x, z, y) => isect(uni(frontRect(x, z) + tm.draft * (y - 45.5), link(x, z) + fb.rib.draft * (y - 49), fb.rib.blend), shell(x, z, y), 4), 28, tm.topY, { top: tm.edge });
  const sockets = [sb, fb].flatMap(b => [extrude(rect(b.socket.x, b.socket.z, b.socket.corner), tm.socketFloor, INF, { draft: -0.008, yRef: 45, bottom: 0.6 })]);
  const seats = [sb, fb].map(b => m(cylinder(b.seat, tm.seatRadius, tm.seatY, 45)));
  const termHoles = [sb, fb].flatMap(b => [m(cylinder(b.seat, tm.hole, 0, 45)), cone(b.seat, tm.hole + tm.holeFlare, 26.0, tm.hole - 0.05, tm.holeFlareY)]);

  // 9. underside details
  const underB = un.bosses.map(b => cylinder(b.center, b.r, b.y, 42, { bottom: b.y > 38 ? 0 : 0.7 }));
  const nb = un.nutBoss, nutBoss = cylinder(nb.center, nb.r, nb.y, 41, { bottom: 0.5 }), tongue = extrude(polygon(nb.tongue.outline), nb.tongue.y, 41, { bottom: 0.6 }), nutSocket = extrude(polygon(nb.socket), -INF, nb.floor, { top: 0.5 });
  const cs = un.clampSeat, clampSeats = un.clampSeats.map(c => {
    const a = c.angle * Math.PI / 180, ca = Math.cos(a), sa = Math.sin(a), w = cs.width / 2;
    const bar = extrude(rect([-cs.length / 2, cs.length / 2], [-w, w], 1.5), c.base - cs.height, c.base + 1.5, { bottom: cs.edge }), mid = extrude(rect([-cs.midLength / 2, cs.midLength / 2], [-w - 0.1, w + 0.1], 0.5), c.base - cs.midHeight, c.base + 1.5, { bottom: cs.edge });
    const leg = extrude(rect([-cs.legWidth / 2, cs.legWidth / 2], [0, cs.legReach], 0.5), c.base - cs.legHeight, c.base + 1.5, { bottom: cs.edge });
    return (x, y, z) => { const X = x - c.center[0], Z = z - c.center[1]; if (hypot(X, Z) > 18) return hypot(X, Z) - 12.5; const u = X * ca + Z * sa, v = -X * sa + Z * ca; return min(bar(u, y, v), mid(u, y, v), leg(u, y, c.side * v)); };
  });

  // 10. vents and holes
  const ventG = vents.sectors.map(v => {
    const ventOuter = circle(s.center, v.outer ?? vents.outerRadius), inner = v.inner ? circle(s.center, v.inner) : null, r = v.r;
    // rounding: offset every boundary inwards by r, combine as distances, offset back
    const L = v.corners, n = L.length, sg = Math.sign(L.reduce((q, a, i) => q + a[0] * L[(i + 1) % n][1] - L[(i + 1) % n][0] * a[1], 0));
    const lines = L.map((a, i) => { const b = L[(i + 1) % n], dx = b[0] - a[0], dz = b[1] - a[1], l = hypot(dx, dz); return [sg * dz / l, -sg * dx / l, sg * (dz * a[0] - dx * a[1]) / l]; });
    return (x, z) => { let d = -INF; for (const l of lines) d = isect(d, l[0] * x + l[1] * z - l[2], r); d = isect(d, ventOuter(x, z), r); if (inner) d = isect(d, -inner(x, z), r); return d; };
  });
  const ventCuts = ventG.map(g => extrude(g, 32, 60, { draft: -vents.draft, yRef: 41.5 }));
  const holeCuts = p.holes.map(h => ({ f: m(cylinder(h.center, h.r, 0, 60)), e: h.edge ?? 0.5 }));
  const g = p.bossGroove, groove = m(extrude((x, z) => { const r = hypot(x - g.center[0], z - g.center[1]); return max(r - g.outer, g.inner - r); }, g.floor, 60)), pinTop = m(cylinder(g.center, g.inner + 0.3, g.pinTop, 60));
  const b = hub.bore, hubBore = m(cylinder(b.center, b.radius, 0, b.topY)), hubBore2 = m(cylinder(b.center, b.innerRadius, 0, b.innerTopY)), centre = m(cylinder(hub.centreHole.center, hub.centreHole.radius, 0, 70));
  const dm = hub.dimples, dimples = dm.points.map(c => cone(c, dm.tipRadius, hub.topY - dm.depth, dm.radius + 0.4, hub.topY + 0.4));
  const drills = [...hub.drillTop.map(d => cylinder(d.center, d.r, d.y, 55, { bottom: 0.6 })), ...hub.drillBottom.map(d => cylinder(d.center, d.r, 20, d.y, { top: 0.6 }))];
  const earHole = m(cylinder(ear.boss.center, ear.boss.hole, 30, 60)), earSpot = m(cylinder(ear.boss.center, ear.boss.spotRadius, 30, ear.boss.spotY)), sk = ear.boss.skewCut, skewDisc = circle(sk.center, sk.radius), earSkew = (x, y, z) => max(skewDisc(x, z), y - sk.y - sk.slope * (sk.x0 - x)), earPockets = ear.pockets.map(q => extrude(polygon(q), ear.pocketFloor, 60, { bottom: 0.8, draft: -ear.pocketDraft, yRef: 45.5 }));
  const lugHoles = lugs.centers.map(c => m(cylinder(c, lugs.hole, -30, 20)));
  m((x, y, z) => y - rim(z)); m((x, y, z) => max(earBoss(x, 47, z), Math.abs(y - ear.boss.topY)));

  const fold = (d, list, op, r, x, y, z) => { for (const q of list) d = op(d, q(x, y, z), r); return d; };
  function solid(x, y, z) {
    const r = rad(x, z);
    // outside shape
    let d = uni(skirt(x, y, z), flare(x, y, z), f.fillet);
    if (z < 5) d = uni(d, uni(rear(x, y, z), earLow(x, y, z), z < -30 ? ear.rootFillet : 0.8), 0.8);
    if (z < -20) d = uni(d, sidePad(x, y, z), 0.6);
    if (y < 15) d = fold(d, lugSolids, uni, lugs.fillet, x, y, z);
    if (y > 30) { d = uni(d, ribLayer(x, y, z), ribs.fillet * min(1, max(0, (66 - r) / 2.4))); d = uni(d, lowBar(x, y, z), 1); d = uni(d, hubSolid(x, y, z), hub.fillet); if (z < -45) d = uni(d, earInset(x, y, z), 0); if (z < -40) d = fold(d, earPockets, cut, 0.8, x, y, z); }
    // hollow inside
    let c = bore(x, y, z);
    if (y < 6) { c = uni(c, register(x, y, z), z < -15 ? 0 : 0.5); c = min(uni(c, padBore(x, y, z), rp.endRadius * max(0, 1 - Math.abs(pads(x, z)) / 4) * max(0, min(1, (rp.topY - y) / 2))), padFace(x, y, z)); }
    d = cut(d, c, 0.5 * max(0, min(1, (y + 13) / 3)));
    if (y > 10) {
      // terminal corner
      const k = tm.fillet * Math.min(1, max(0.02, (64.4 - r) / 1.5));
      if (r < 63.6) { d = uni(d, block(x, y, z), rc.block.fillet); d = uni(d, sideBlock(x, y, z), 1); }
      if (z > 35) { d = fold(d, recesses, cut, rc.edge, x, y, z); d = uni(d, pad(x, y, z), 1); d = uni(d, frontBox(x, y, z), k); }
      if (x < -30) d = uni(d, sideBox(x, y, z), k);
      d = fold(d, sockets, cut, 0.5, x, y, z); d = fold(d, seats, cut, 0, x, y, z); d = fold(d, termHoles, cut, 0, x, y, z);
      // underside
      for (let i = 0; i < underB.length; i++) d = uni(d, underB[i](x, y, z), un.bosses[i].y > 38 ? 0 : 0.8);
      if (x < 0 && z > 35 && z < 65) { d = uni(d, tongue(x, y, z), 0.5); d = uni(d, nutBoss(x, y, z), 0.5); }
      d = fold(d, clampSeats, uni, 0.6, x, y, z);
      if (x < 0 && z > 35 && z < 65) d = cut(d, nutSocket(x, y, z), 0.5);
      // openings
      d = fold(d, ventCuts, cut, vents.edge, x, y, z);
      for (const h of holeCuts) d = cut(d, h.f(x, y, z), h.e);
      d = cut(d, groove(x, y, z), 0); d = cut(d, pinTop(x, y, z), 0);
      d = cut(d, hubBore(x, y, z), b.edge); d = cut(d, hubBore2(x, y, z), 0); d = cut(d, centre(x, y, z), 0.4); d = fold(d, dimples, cut, 0.5, x, y, z); d = fold(d, drills, cut, 0, x, y, z);
      if (z < -40) { d = cut(d, earSkew(x, y, z), 0); d = cut(d, earSpot(x, y, z), 0); d = cut(d, earHole(x, y, z), 0.4); }
    } else for (const h of lugHoles) d = cut(d, h(x, y, z), lugs.spot);
    // machined open face
    return isect(d, rim(z) - y, f.rimEdge);
  }
  // was the surface at this point (unit normal n) produced by one of the machining cuts?
  const isMachined = (x, y, z, n, tol = 0.065) => machined.some(q => { if (Math.abs(q(x, y, z)) > tol) return false; const h = 0.01;
    const a = q(x + h, y, z) - q(x - h, y, z), b = q(x, y + h, z) - q(x, y - h, z), c = q(x, y, z + h) - q(x, y, z - h); return Math.abs(a * n[0] + b * n[1] + c * n[2]) > 0.93 * hypot(a, b, c); });
  // volume to mesh, derived from the outermost features (+ margin)
  const discs = [[...f.center, f.outerRadius + f.rearOval.amount + 1], [cx, cz, s.radius], [...ear.boss.center, ear.boss.radius + 1.5], ...lugs.centers.map(c => [...c, lugs.radius]), ...ear.outline.slice(1).map(q => [q[0], q[1], 0])], M = 2.5;
  const ext = (k, sg) => sg * (Math.max(...discs.map(d => sg * d[k] + d[2])) + M), tops = [s.deckTop, ribs.topY, hub.topY, tm.topY, ear.boss.topY];
  return { solid, isMachined, bounds: { min: [ext(0, -1), Math.min(rim(ext(1, -1)), rim(ext(1, 1))) - M, ext(1, -1)], max: [ext(0, 1), Math.max(...tops) + M, ext(1, 1)] } };
}
