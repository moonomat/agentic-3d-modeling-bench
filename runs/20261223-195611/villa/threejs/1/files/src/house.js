import { Model } from './geometry.js';

export function buildHouse(P) {
  const m = new Model(P), L = P.level, box = m.box.bind(m);
  const ops = r => P.windows.filter(w => w.ring === r || (r === 'plinth' && w.ring === 'ground'));

  // ---------- walls ----------
  m.walls('Basement_walls', 'plinth', P.basementOutline, L.base, L.stairBase, P.wall, ops('basement'), true);
  m.walls('Plinth_walls', 'plinth', P.plinthChain, L.stairBase, L.upperGround, P.wall, ops('plinth'), false);
  m.walls('Ground_walls', 'wall', P.groundChain, L.upperGround, L.firstSlabBottom, P.wall, ops('ground'), false);
  m.walls('Upper_walls', 'wall', P.upperChain, L.first, L.roofSlabBottom, P.wall, ops('upper'), false);
  const unused = P.windows.filter(w => !w.used); if (unused.length) throw new Error('openings not on a wall: ' + unused.map(w => w.name));
  const f = P.fin, c = P.chimney;
  box('Fin_wall', 'wall', f.x0, f.x1, L.base, f.top, f.z0, f.z1);
  box('Chimney', 'wall', c.x0, c.x1, L.base, c.top, c.z0, c.z1);

  // ---------- floors, terraces, roof ----------
  const t = P.wall, v = P.stairVoid;
  const bo = P.basementOutline, xE = bo[6][0] - t, zN = bo[5][1] + t, xStair = bo[8][0], zGar = bo[7][1];
  m.plate('Basement_floor', 'concrete', [[t,-t],[xStair-t,-t],[xStair-t,zGar-t],[xE,zGar-t],[xE,zN],[bo[4][0]+t,zN],[bo[4][0]+t,bo[4][1]+t],
    [bo[2][0]+t,bo[4][1]+t],[bo[2][0]+t,bo[1][1]+t],[t,bo[1][1]+t]], L.base, L.basement);
  box('Basement_floor', 'concrete', P.windows.find(w => w.name === 'S_garage_door').a, P.windows.find(w => w.name === 'S_garage_door').b, L.base + 0.02, L.basement, zGar - t, zGar + 0.0); // garage threshold
  box('Stair_base', 'concrete', bo[4][0], xStair - t, L.stairBase - 0.8, L.stairBase, zGar - t, -t);
  const xSplit = 24.14;                                   // step between +3' hall/office and +5' floors
  box('Floors', 'floor', t, xSplit, L.ground - 0.9, L.ground, bo[1][1] + t, -t);
  m.plate('Terrace_floor', 'slab', [[xSplit,-t],[v.x0,-t],[v.x0,v.z0],[v.x1,v.z0],[v.x1,zGar-t],[xE,zGar-t],[xE,zN],[bo[4][0]+t,zN],[bo[4][0]+t,bo[4][1]+t],[bo[2][0]+t,bo[4][1]+t],[bo[2][0]+t,bo[1][1]+t],[xSplit,bo[1][1]+t]],
    L.upperGround - 2.9, L.upperGround);
  m.plate('First_slab', 'slab', P.firstSlab, L.firstSlabBottom, L.first, [v]);
  m.plate('Roof_slab', 'slab', P.roofSlab, L.roofSlabBottom, L.roof, [v]);
  const b = P.soffitBeam;
  const recessX = P.upperChain[10][0], recessZ = P.upperChain[11][1], southZ = P.upperChain[10][1];
  box('Soffit_beam', 'slab', b.x0, b.x1, b.bottom, L.roofSlabBottom, P.tower.zFront - P.tower.post / 2, b.z1);
  box('Soffit_beam', 'slab', v.x1, b.x1, b.bottom, L.roofSlabBottom, recessZ, P.tower.zFront - P.tower.post / 2);
  box('Soffit_beam', 'slab', b.x1, recessX, b.bottom, L.roofSlabBottom, recessZ, southZ);
  const k = P.slabCorner; box('Slab_corner', 'slab', k.x0, k.x1, k.y0, k.y1, k.z0, k.z1);
  const r = P.recessPanel; box('Recess_panel', 'plinth', r.x0, r.x1, L.stairBase, L.upperGround, r.z0, r.z1);

  for (const w of P.windows) windowUnit(m, P, w);
  stairTower(m, P);
  louverScreens(m, P);
  stairs(m, P);
  for (const g of P.railings) railing(m, P, g);
  rampAndPatio(m, P);
  return m.toScene();
}

// box in wall-local coordinates: a..b along the wall, y, depth d0..d1 measured inwards from the outer face
function onWall(m, w, part, mat, a, b, y0, y1, d0, d1) {
  const s = { N: 1, W: 1, S: -1, E: -1 }[w.side], p = w.at + s * d0, q = w.at + s * d1, lo = Math.min(p, q), hi = Math.max(p, q);
  if (w.side === 'N' || w.side === 'S') m.box(part, mat, a, b, y0, y1, lo, hi);
  else m.box(part, mat, lo, hi, y0, y1, a, b);
}

function windowUnit(m, P, w) {
  const F = P.frame, T = P.track, part = (w.solid ? 'Door_' : 'Window_') + w.name;
  const put = (mat, ...a) => onWall(m, w, part, mat, ...a);
  const d0 = F.inset, d1 = F.depth, W = F.width, S = F.sash;
  // outer frame (doors have no bottom rail; a corner window has no jamb at the corner)
  const a0 = w.openA ? w.a + (w.side === 'W' ? F.depth : F.inset) : w.a;
  const ia = w.openA ? w.a + T.front : w.a + W, ib = w.b - W, y0 = w.solid ? w.y0 : w.y0 + W, y1 = w.y1 - W;
  if (!w.openA) put('frame', w.a, w.a + W, w.y0, w.y1, d0, d1);
  put('frame', w.b - W, w.b, w.y0, w.y1, d0, d1);
  put('frame', w.openA ? a0 : ia, ib, y1, w.y1, d0, d1);
  if (!w.solid) put('frame', w.openA ? a0 : ia, ib, w.y0, y0, d0, d1);
  // sliding panels
  const j = [ia, ...w.joints, ib], n = j.length - 1;
  for (let i = 0; i < n; i++) {
    const tr = w.tracks[i], z0 = T[tr], z1 = z0 + T.depth;
    const lap = q => (q >= 0 && q < n && w.tracks[q] !== tr ? S / 2 + 0.04 : 0);
    const p0 = j[i] - lap(i - 1), p1 = j[i + 1] + lap(i + 1);
    if (w.solid) { put('door', p0, p1, y0, y1, z0, z1); continue; }
    put('frame', p0, p0 + S, y0, y1, z0, z1); put('frame', p1 - S, p1, y0, y1, z0, z1);
    put('frame', p0 + S, p1 - S, y0, y0 + S, z0, z1); put('frame', p0 + S, p1 - S, y1 - S, y1, z0, z1);
    const zg = (z0 + z1) / 2 + (w.louver ? 0.03 : 0);
    put('glass', p0 + S, p1 - S, y0 + S, y1 - S, zg - F.glass / 2, zg + F.glass / 2);
    if (w.louver) {
      const l = P.windowLouver, h = y1 - y0 - 2 * S, cnt = Math.floor(h / l.pitch), off = (h - cnt * l.pitch + l.pitch) / 2;
      for (let q = 0; q < cnt; q++) { const y = y0 + S + off + q * l.pitch; put('louver', p0 + S, p1 - S, y - l.height / 2, y + l.height / 2, zg - F.glass / 2 - l.depth, zg - F.glass / 2 - 0.005); }
    }
  }
}

function stairTower(m, P) {
  const T = P.tower, h = T.post / 2, g = P.frame.glass / 2, L = P.level;
  const xs = Array.from({ length: T.xBays + 1 }, (_, i) => T.xFirst + (T.xLast - T.xFirst) * i / T.xBays);
  const zs = Array.from({ length: T.zBays + 1 }, (_, i) => T.zFront + (T.zBack - T.zFront) * i / T.zBays);
  const zWall = P.upperChain[11][1];
  const storey = (name, { y0, y1 }, full) => {
    const part = 'Stair_glazing_' + name, r = T.rail;
    const xRun = z => { for (let i = 0; i < T.xBays; i++) { const a = xs[i] + h, b = xs[i+1] - h;
      m.box(part, 'frame', a, b, y0, y0 + r, z - h, z + h); m.box(part, 'frame', a, b, y1 - r, y1, z - h, z + h);
      m.box(part, 'glass', a, b, y0 + r, y1 - r, z - g, z + g); } };
    const zRun = (x, stop) => { for (let i = 0; i < T.zBays; i++) { const b = zs[i] - h, a = Math.max(zs[i+1] + h, stop); if (a >= b - 0.01) break;
      m.box(part, 'frame', x - h, x + h, y0, y0 + r, a, b); m.box(part, 'frame', x - h, x + h, y1 - r, y1, a, b);
      m.box(part, 'glass', x - g, x + g, y0 + r, y1 - r, a, b); } };
    const post = (x, z) => m.box(part, 'frame', x - h, x + h, y0, y1, z - h, z + h);
    xs.forEach(x => { post(x, zs[0]); if (full) post(x, zs[T.zBays]); });
    zs.slice(1, full ? T.zBays : T.zBays).forEach(z => { if (full || z - h > zWall) post(xs[T.xBays], z); if (full) post(xs[0], z); });
    if (!full) m.box(part, 'frame', xs[T.xBays] - h, xs[T.xBays] + h, y0, y1, zWall, zWall + T.post);
    xRun(zs[0]); zRun(xs[T.xBays], full ? -Infinity : zWall + T.post);
    if (full) { xRun(zs[T.zBays]); zRun(xs[0], -Infinity); }
  };
  storey('ground', T.ground); storey('first', T.first); storey('roof', T.roof, true);
  const u0 = L.first, u1 = T.first.y0, xe = xs[T.xBays];                                    // sill under first-floor glazing
  m.box('Stair_glazing_first', 'slab', xs[0], xe + h - 0.05, u0, u1, zs[0] - h, zs[0] + h - 0.05);
  m.box('Stair_glazing_first', 'slab', xe - h, xe + h - 0.05, u0, u1, zWall, zs[0] - h);
  // glass roof with bay ribs
  const y = T.roof.y1, x0 = xs[0] - 0.05, x1 = xe + 0.05, z0 = zs[T.zBays] - h, z1 = zs[0] + h, e = 0.12;
  m.box('Stair_glazing_roof', 'frame', x0, x1, y, L.top, z1 - e, z1); m.box('Stair_glazing_roof', 'frame', x0, x1, y, L.top, z0, z0 + e);
  xs.forEach((x, i) => { const a = Math.max(x0, x - 0.05), b = Math.min(x1, x + 0.05); m.box('Stair_glazing_roof', 'frame', a, b, y, L.top, z0 + e, z1 - e);
    if (i < T.xBays) m.box('Stair_glazing_roof', 'glass', b, Math.max(x0, xs[i+1] - 0.05), y + 0.04, L.top - 0.04, z0 + e, z1 - e); });
}

function louverScreens(m, P) {
  const S = P.screens, zc = (S.z0 + S.z1) / 2;
  for (const s of S.items) {
    const part = 'Louver_screen_' + s.name, f = S.frame;
    m.box(part, 'louver', s.x0, s.x0 + f, s.y0, s.y1, S.z0, S.z1); m.box(part, 'louver', s.x1 - f, s.x1, s.y0, s.y1, S.z0, S.z1);
    m.box(part, 'louver', s.x0 + f, s.x1 - f, s.y0, s.y0 + f, S.z0, S.z1); m.box(part, 'louver', s.x0 + f, s.x1 - f, s.y1 - f, s.y1, S.z0, S.z1);
    const h = s.y1 - s.y0 - 2 * f, n = Math.floor(h / S.pitch), off = (h - (n - 1) * S.pitch) / 2;
    for (let i = 0; i < n; i++) { const y = s.y0 + f + off + i * S.pitch; m.box(part, 'louver', s.x0 + f, s.x1 - f, y - S.slatHeight / 2, y + S.slatHeight / 2, zc - S.slatDepth / 2, zc + S.slatDepth / 2); }
  }
}

// half-turn stair seen through the glazed tower
function stairs(m, P) {
  const s = P.stair;
  for (const f of s.flights) {
    const rise = (f.to - f.from) / (f.n1 + f.n2 + 2), g = s.going;
    const run = (dir, x, y, n, z0, z1) => {                          // stepped profile with sloping soffit
      const p = [[x, y - (y === f.from ? 0 : s.slab)], [x, y + rise]];
      for (let i = 1; i <= n; i++) { p.push([x + dir * g * i, y + rise * i]); if (i < n) p.push([x + dir * g * i, y + rise * (i + 1)]); }
      p.push([x + dir * g * n, y + rise * n - s.slab]);
      m.profile('Stairs', 'floor', dir > 0 ? p.reverse() : p, z0, z1);
    };
    const yl = f.from + rise * (f.n1 + 1);
    run(1, s.xLanding - g * f.n1, f.from, f.n1, s.zN, s.zMid);
    m.box('Stairs', 'floor', s.xLanding, s.xEnd, yl - s.slab, yl, s.zN, s.zS);
    run(-1, s.xLanding, yl, f.n2, s.zMid, s.zS);
  }
}

function railing(m, P, g) {
  const R = P.railing, part = 'Railing_' + g.name;
  for (const path of g.paths) for (let i = 0; i < path.length - 1; i++) {
    const a = path[i], b = path[i + 1], l = Math.hypot(b[0]-a[0], b[1]-a[1]), d = [(b[0]-a[0])/l, (b[1]-a[1])/l];
    const tube = (y, dia) => {                                         // lap at corners
      const e0 = i > 0 ? dia / 2 : 0, e1 = i < path.length - 2 ? dia / 2 : 0;
      m.tube(part, 'rail', [a[0]-d[0]*e0, a[1]-d[1]*e0], [b[0]+d[0]*e1, b[1]+d[1]*e1], y, dia, R.sides);
    };
    tube(g.base + g.hand, R.handrailDia);
    for (let q = 0; q < g.bars; q++) tube(g.base + g.firstBar + q * R.pitch, R.barDia);
  }
}

function rampAndPatio(m, P) {
  const r = P.ramp, w = P.retaining, L = P.level, T = w.thickness, pl = P.patio.level;
  const top = [[r.xWest, L.street], [r.xTop, L.street], [r.xBottom, pl]], bot = [[r.xBottom, L.base], [r.xTop, L.street - r.thickness], [r.xWest, L.street - r.thickness]];
  m.profile('Ramp', 'paving', [...top, ...bot].reverse(), r.z0, r.z1);
  m.plate('Patio', 'paving', P.patio.outline, L.base, pl);
  m.box('Ramp_drain', 'frame', r.xBottom, r.xBottom + r.drain, pl, pl + 0.02, r.z0, r.z1);
  const side = (z0, z1) => m.profile('Retaining_walls', 'concrete', [[r.xWest, w.top], [r.xBottom, w.top], ...bot].reverse(), z0, z1);
  side(w.zNorth - T, w.zNorth); side(w.zSouth, w.zSouth + T);
  m.box('Retaining_walls', 'concrete', r.xBottom, w.xHouse, L.base, w.top, 0, w.zNorth);
  m.box('Retaining_walls', 'concrete', r.xBottom, w.xEast + T, L.base, w.top, w.zSouth, w.zSouth + T);
  m.box('Retaining_walls', 'concrete', w.xEast, w.xEast + T, L.base, w.top, w.north.z1, w.zSouth);
  m.box('Retaining_walls', 'concrete', w.north.x0, w.north.x1, L.base, w.north.top, w.north.z0, w.north.z1);
}
