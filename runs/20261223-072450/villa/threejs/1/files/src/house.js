import * as THREE from 'three';
import { mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';
import { P as DEFAULTS, FT } from './params.js';
import { box, solid, boxes, profileXY, bars } from './solid.js';

export function buildHouse(P = DEFAULTS) {
  const { X, Z, level: L, slab: S, wall: T } = P;
  const M = (name, color, roughness, metalness = 0, extra = {}) =>
    Object.assign(new THREE.MeshStandardMaterial({ color, roughness, metalness, ...extra }), { name });
  const mat = {
    render: M('white_render', 0xf2f1ed, 0.85),
    slab: M('slab_edge', 0xe6e5e0, 0.8),
    concrete: M('concrete', 0xb4b3ae, 0.9),
    paver: M('permeable_pavers', 0x9da38f, 0.95),
    frame: M('dark_aluminium', 0x35383b, 0.45, 0.6),
    door: M('door_panel', 0x8d9092, 0.6, 0.2),
    louvre: M('louvre', 0x74787b, 0.5, 0.5),
    steel: M('railing_steel', 0x9a9ea1, 0.35, 0.8),
    glass: M('glass', 0x8fb0bd, 0.08, 0, { transparent: true, opacity: 0.45, side: THREE.DoubleSide, depthWrite: false }),
  };
  const root = new THREE.Group(); root.name = 'house';
  const groups = {};
  const put = (group, name, geo, material) => {
    if (!groups[group]) { groups[group] = new THREE.Group(); groups[group].name = group; root.add(groups[group]); }
    geo.translate(-P.origin.x, 0, -P.origin.z); geo.scale(FT, FT, FT);
    geo.computeVertexNormals();
    const m = new THREE.Mesh(mergeVertices(geo, 1e-5), material); m.name = name;
    groups[group].add(m); return m;
  };

  // ---------- wall-local boxes: u along the wall, y up, d = depth behind the outer face ----------
  const wallBox = (o, u0, u1, y0, y1, d0, d1) => {
    const s = o.dir[0] === '+' ? -1 : 1, a = o.face + s * d0, b = o.face + s * d1, lo = Math.min(a, b), hi = Math.max(a, b);
    return o.dir[1] === 'z' ? box(u0, u1, y0, y1, lo, hi) : box(lo, hi, y0, y1, u0, u1);
  };
  const cuts = floor => [...P.windows, ...P.doors].filter(o => o.on === floor)
    .map(o => wallBox(o, o.u[0], o.u[1], o.y[0], o.y[1], -0.5, T + 0.02));

  const g0 = L.ground - L.terraceDrop, g1 = L.upperGround - L.terraceDrop, f1 = L.first - L.terraceDrop;
  const under1 = L.first - S.first, patioY = L.basement - L.patioDrop;

  // ---------- basement (outside walls, floor and the +3/+5 deck on top) ----------
  put('basement', 'basement_walls', solid([
    box(X.west, X.base, L.basement, L.stairBase, Z.south - T, Z.south),
    box(X.west, X.west + T, L.basement, g0, Z.officeN, Z.south),
    box(X.west, X.floorStep, L.basement, g0, Z.south - T, Z.south),
    box(X.floorStep, X.stairW, L.basement, g1, Z.south - T, Z.south),
    box(X.west, X.step1 + T, L.basement, g0, Z.officeN, Z.officeN + T),
    box(X.step1, X.step1 + T, L.basement, g1, Z.kitchenN, Z.officeN + T),
    box(X.step1, X.step2 + T, L.basement, g1, Z.kitchenN, Z.kitchenN + T),
    box(X.step2, X.step2 + T, L.basement, g1, Z.basementN, Z.kitchenN + T),
    box(X.step2, X.basementE, L.basement, g1, Z.basementN, Z.basementN + T),
    box(X.basementE - T, X.basementE, L.basement, g1, Z.basementN, Z.garageS),
    box(X.base - T, X.basementE, L.basement, g1, Z.garageS - T, Z.garageS),
    box(X.base - T, X.base, L.basement, L.stairBase, Z.garageS, Z.south),
    // floors
    box(X.west, X.floorStep, g0 - S.floor, g0, Z.officeN, Z.south),
    box(X.floorStep, X.stairW, g1 - S.floor, g1, Z.kitchenN, Z.south),
    box(X.step1, X.stairW, g1 - S.floor, g1, Z.kitchenN, Z.officeN),
    box(X.stairW, X.basementE, g1 - S.floor, g1, Z.kitchenN, Z.garageS),
    box(X.step2, X.basementE, g1 - S.floor, g1, Z.basementN, Z.kitchenN),
    box(X.stairW, X.base, L.stairBase - S.floor, L.stairBase, Z.garageS, Z.south),
    // floor strip beside the stair glazing
    box(X.stairE, X.slabStairE, L.upperGround - S.floor, L.upperGround, Z.garageS, Z.beam),
    // basement floor
    box(X.west, X.base, L.basement - S.patio, L.basement, Z.officeN, Z.south),
    box(X.step1, X.step2, L.basement - S.patio, L.basement, Z.kitchenN, Z.officeN),
    box(X.step2, X.basementE, L.basement - S.patio, L.basement, Z.basementN, Z.garageS),
  ], cuts('basement')), mat.render);

  // ---------- ground floor walls ----------
  put('ground_floor', 'ground_walls', solid([
    box(X.west, X.west + T, g0, under1, Z.officeN, Z.south),
    box(X.west, X.floorStep, g0, under1, Z.south - T, Z.south),
    box(X.floorStep, X.stairW, g1, under1, Z.south - T, Z.south),
    box(X.west, X.step1 + T, g0, under1, Z.officeN, Z.officeN + T),
    box(X.step1, X.step1 + T, g1, under1, Z.kitchenN, Z.officeN + T),
    box(X.step1, X.kitchenE, g1, under1, Z.kitchenN, Z.kitchenN + T),
    box(X.kitchenE - T, X.kitchenE, g1, under1, Z.kitchenN, Z.livingN + T),
    box(X.kitchenE - T, X.east, g1, under1, Z.livingN, Z.livingN + T),
    box(X.east - T, X.east, g1, under1, Z.livingN, Z.livingS),
    box(X.notchE, X.east, L.upperGround, under1, Z.livingS - T, Z.livingS),
    box(X.stairE - 0.17, X.notchE + 0.01, g1, under1, Z.garageS - P.thinWall, Z.garageS),
    box(X.stairE - 0.17, X.base, L.stairBase, under1, Z.garageS - P.thinWall, Z.garageS),
  ], cuts('ground')), mat.render);
  const F = P.fin, C = P.chimney;
  put('ground_floor', 'fin_wall', boxes([box(F.x0, F.x1, L.basement - S.patio, F.top, F.z0, F.z1)]), mat.render);
  put('ground_floor', 'chimney', boxes([box(C.x0, C.x1, L.basement - S.patio, C.top, C.z0, C.z1)]), mat.render);

  // ---------- first floor slab with terraces ----------
  put('first_floor', 'floor_slab_terraces', solid([
    box(X.slabW, X.slabStairE, under1, f1, Z.slabMidN, Z.upperS),
    box(X.slabStairE, X.east, under1, f1, Z.slabMidN, Z.livingS),
    box(X.step1, X.east, under1, f1, Z.neN, Z.slabMidN),
  ]), mat.slab);

  // ---------- first floor walls ----------
  const W1 = L.roof, st = P.stair;
  put('first_floor', 'upper_walls', solid([
    box(X.upperW, X.upperW + T, f1, W1, Z.masterN, Z.upperS),
    box(X.upperW, X.stairW, f1, W1, Z.upperS - T, Z.upperS),
    box(X.stairW - T, X.stairW, f1, W1, Z.stairGlass, Z.upperS),
    box(X.upperW, X.midW + T, f1, W1, Z.masterN, Z.masterN + T),
    box(X.midW, X.midW + T, f1, W1, Z.midN, Z.masterN + T),
    box(X.midW, X.neW + T, f1, W1, Z.midN, Z.midN + T),
    box(X.neW, X.neW + T, f1, W1, Z.neN, Z.midN + T),
    box(X.neW, X.east, f1, W1, Z.neN, Z.neN + T),
    box(X.east - T, X.east, f1, W1, Z.neN, Z.livingS),
    box(X.notchE, X.east, f1, W1, Z.livingS - T, Z.livingS),
    box(X.stairE - 0.17, X.notchE + 0.01, f1, W1, Z.garageS - P.thinWall, Z.garageS),
    // dropped beam over the stair glazing and the wall recess
    box(X.stairW - T, X.slabStairE, st.beamBottom, W1, Z.garageS, Z.beam),
    box(X.slabStairE, X.notchE + 0.01, st.beamBottom, W1, Z.garageS, Z.livingS),
  ], cuts('upper')), mat.render);

  // ---------- roof ----------
  const R1 = L.roof + S.roof;
  put('roof', 'roof_slab', solid([
    box(X.roofW, X.notchE, L.roof, R1, Z.roofN1, Z.upperS),
    box(X.notchE, X.east, L.roof, R1, Z.roofN1, Z.livingS),
    box(X.roofStep1, X.east, L.roof, R1, Z.roofN2, Z.roofN1),
    box(X.roofStep2, X.east, L.roof, R1, Z.neN, Z.roofN2),
  ]), mat.slab);

  // ---------- windows ----------
  const w = P.window, lv = P.louvre;
  for (const o of P.windows) {
    const [a, b] = o.u, [c, d] = o.y, f = w.frame, frame = [], glass = [], slats = [];
    const lo = o.corner === 'lo' ? 0 : f;                 // no jamb at an open corner
    const d0 = 0.03, d1 = w.liningDepth;
    const ring = (u0, u1, y0, y1, t, e0, e1, left = t) => {
      if (left) frame.push(wallBox(o, u0, u0 + left, y0, y1, e0, e1));
      frame.push(wallBox(o, u1 - t, u1, y0, y1, e0, e1), wallBox(o, u0, u1, y0, y0 + t, e0, e1), wallBox(o, u0, u1, y1 - t, y1, e0, e1));
    };
    ring(a, b, c, d, f, d0, d1, lo);
    if (o.transom) frame.push(wallBox(o, a, b, o.transom - f / 2, o.transom + f / 2, d0, d1));
    const rows = o.transom ? [[c + f, o.transom - f / 2, o.louvre === 'below'], [o.transom + f / 2, d - f, o.louvre === 'above']] : [[c + f, d - f, false]];
    // corner glazing: the pane line stops behind the pane of the other side
    const inset = o.corner === 'lo' ? (o.dir[1] === 'z' ? w.depthInner : w.depthInner + w.sashDepth + 0.02) : f;
    const n = o.panes.length, pw = (b - f - a - inset) / n;
    for (const [y0, y1, louvred] of rows) for (let i = 0; i < n; i++) {
      const u0 = a + inset + i * pw, u1 = u0 + pw, e = o.panes[i] === 'o' ? w.depthOuter : w.depthInner, s = w.sash;
      ring(u0, u1, y0, y1, s, e, e + w.sashDepth);
      const m = e + w.sashDepth / 2;
      glass.push(wallBox(o, u0 + s, u1 - s, y0 + s, y1 - s, m, m + w.glass));
      if (louvred) {
        const h = y1 - y0 - 2 * s, k = Math.round(h / lv.pitch), p = h / k;
        for (let j = 0; j < k; j++) slats.push(wallBox(o, u0 + s, u1 - s, y0 + s + (j + 0.5) * p - lv.height / 2, y0 + s + (j + 0.5) * p + lv.height / 2, m - lv.depth, m - 0.01));
      }
    }
    put('windows', `${o.name}_frame`, solid(frame), mat.frame);
    put('windows', `${o.name}_glass`, boxes(glass), mat.glass);
    if (slats.length) put('windows', `${o.name}_louvres`, boxes(slats), mat.louvre);
  }

  // ---------- doors ----------
  for (const o of P.doors) {
    const [a, b] = o.u, [c, d] = o.y, f = P.door.frame;
    put('doors', `${o.name}_frame`, solid([wallBox(o, a, a + f, c, d, 0.03, o.depth + P.door.leaf + 0.05), wallBox(o, b - f, b, c, d, 0.03, o.depth + P.door.leaf + 0.05),
      wallBox(o, a, b, d - f, d, 0.03, o.depth + P.door.leaf + 0.05)]), mat.frame);
    put('doors', `${o.name}_leaf`, boxes([wallBox(o, a + f, b - f, c, d - f, o.depth, o.depth + P.door.leaf)]), mat.door);
  }

  // ---------- glazed stair tower ----------
  {
    const h = st.post / 2, r = st.rail, xs = [...Array(st.bays + 1)].map((_, i) => st.x0 + (st.x1 - st.x0) * i / st.bays);
    const tower = (name, y0, y1, zs, closed) => {
      const fr = [], gl = [], zf = st.zFront, zb = zs.at(-1);
      const post = (x, z) => fr.push(box(x - h, x + h, y0, y1, z - h, z + h));
      const wallX = z => {                                 // glazed wall along x
        xs.forEach(x => post(x, z));
        for (const y of [y0, y1 - r]) fr.push(box(st.x0, st.x1, y, y + r, z - h * 0.7, z + h * 0.7));
        for (let i = 0; i < st.bays; i++) gl.push(box(xs[i] + h, xs[i + 1] - h, y0 + r, y1 - r, z - 0.02, z + 0.02));
      };
      const wallZ = x => {                                 // glazed wall along z
        zs.forEach(z => post(x, z));
        for (const y of [y0, y1 - r]) fr.push(box(x - h * 0.7, x + h * 0.7, y, y + r, zb, zf));
        const line = closed ? zs : [...zs.slice(0, -1), zb];
        for (let i = 0; i < line.length - 1; i++) gl.push(box(x - 0.02, x + 0.02, y0 + r, y1 - r, line[i + 1] + h, line[i] - h));
      };
      wallX(zf); wallZ(st.x1);
      if (closed) {
        wallX(zb); wallZ(st.x0);
        for (const x of xs) fr.push(box(x - h, x + h, y1 - r, y1, zb, zf));                    // glass roof with bars
        for (let i = 0; i < st.bays; i++) gl.push(box(xs[i] + h, xs[i + 1] - h, y1 - 0.09, y1 - 0.05, zb + h, zf - h));
      }
      put('stair_tower', `${name}_frame`, solid(fr), mat.frame);
      put('stair_tower', `${name}_glass`, boxes(gl), mat.glass);
    };
    const back = Z.garageS + h;
    tower('ground', L.stairBase, under1, [st.zFront, st.sideMid, back], false);
    const sill = L.first + st.upperSill;
    tower('first', sill, st.beamBottom, [st.zFront, st.sideMid, back], false);
    put('stair_tower', 'first_sill', solid([
      box(X.stairW, st.x1 - h, f1, sill, st.zFront - h - 0.1, st.zFront - 0.02),
      box(st.x1 - h - 0.1, st.x1 - 0.02, f1, sill, Z.garageS, st.zFront - 0.02)]), mat.render);
    const zr = [...Array(st.sideBaysRoof + 1)].map((_, i) => st.zFront + (st.zRoofBack - st.zFront) * i / st.sideBaysRoof);
    tower('roof', R1, L.top, zr, true);
  }

  // ---------- louvred sun screens ----------
  {
    const s = P.screen;
    for (const [name, x, y0, y1] of [['ground', s.x.ground, L.stairBase, under1], ['first', s.x.first, f1, L.roof], ['roof', s.x.roof, R1, s.topRoof]]) {
      const x1 = x + s.width, z = s.z0, k = Math.floor((y1 - y0) / s.pitch), p = (y1 - y0) / k, zc = z + s.depth / 2;
      const list = [box(x, x + s.stile, y0, y1, z, z + s.depth), box(x1 - s.stile, x1, y0, y1, z, z + s.depth)];
      for (let i = 0; i < k; i++) { const y = y0 + (i + 0.5) * p; list.push(box(x + s.stile, x1 - s.stile, y - s.slatH / 2, y + s.slatH / 2, zc - s.slatD / 2, zc + s.slatD / 2)); }
      put('sun_screens', `screen_${name}`, boxes(list), mat.louvre);
    }
  }

  // ---------- railings ----------
  {
    const r = P.rail;
    const railing = (name, base, paths, hideBelow = -Infinity) => {
      const bar = [], post = [];
      for (const path of paths) for (let i = 0; i < path.length - 1; i++) {
        const [xa, za] = path[i], [xb, zb] = path[i + 1], len = Math.hypot(xb - xa, zb - za);
        const y = base + r.height; bar.push([[xa, y, za], [xb, y, zb], r.tube]);
        for (let j = 0; j < r.rods; j++) { const yr = base + r.firstRod + j * r.rodPitch; if (yr > hideBelow) bar.push([[xa, yr, za], [xb, yr, zb], r.rodD]); }
        const k = Math.max(1, Math.round(len / r.postSpacing));
        if (r.post) for (let j = i ? 1 : 0; j <= k; j++) {
          let t = j / k; const e = 0.06 / len; t = Math.min(1 - e, Math.max(e, t));
          const x = xa + (xb - xa) * t, z = za + (zb - za) * t, q = r.post / 2;
          post.push(box(x - q, x + q, Math.max(base, hideBelow) - 0.03, y, z - q, z + q));
        }
      }
      put('railings', `${name}_bars`, bars(bar, 8), mat.steel);
      if (post.length) put('railings', `${name}_posts`, boxes(post), mat.steel);
    };
    const c = P.chimney, gx = X.basementE - 0.35, gz = Z.basementN + 0.33;
    railing('ground_terrace', g1 + L.terraceDrop, [
      [[X.step2 + 0.32, Z.kitchenN + 0.28], [X.step2 + 0.32, gz], [c.x0, gz]],
      [[c.x1, gz], [gx, gz], [gx, -5.66], [X.east, -5.66]]]);
    railing('north_terrace', L.first, [[[X.step1 + 0.02, F.z0], [X.step1 + 0.02, -29.61], [c.x0, -29.61]]]);
    railing('west_terrace', L.first, [[[F.x0, Z.slabMidN], [X.slabW, Z.slabMidN], [X.slabW, Z.upperS], [X.upperW, Z.upperS]]]);
    railing('roof_terrace', L.roof, [[[st.x0 - 0.1, -1.1], [22.3, -1.1], [22.3, -19.58], [50.27, -19.58], [50.27, st.zRoofBack - 0.1]]], R1);
  }

  // ---------- patio, ramp and retaining walls ----------
  {
    const { patio: p, ramp: r, retaining: q } = P, bot = patioY - S.patio;
    const xTop = r.x0 - (L.street - patioY) / r.slope;
    put('ramp_patio', 'patio', solid([
      box(X.base, p.x1, bot, patioY, Z.garageS, p.z1),
      box(r.x0 + r.drain, X.base, bot, patioY, r.z0, p.z1)]), mat.paver);
    put('ramp_patio', 'drain_channel', boxes([box(r.x0, r.x0 + r.drain, bot, patioY - 0.02, r.z0, p.z1)]), mat.frame);
    put('ramp_patio', 'ramp', profileXY([[r.lotX, L.street - S.patio], [xTop, L.street - S.patio], [r.x0, bot], [r.x0, patioY], [xTop, L.street], [r.lotX, L.street]], r.z0, p.z1), mat.paver);
    const prof = xe => [[r.lotX, L.street - S.patio], [xTop, L.street - S.patio], [r.x0, bot], [xe, bot], [xe, q.top], [r.lotX, q.top]];
    put('ramp_patio', 'ramp_wall_north', profileXY(prof(X.base), r.z0 - q.t, r.z0), mat.concrete);
    put('ramp_patio', 'ramp_wall_south', profileXY(prof(p.x1 + q.t), p.z1, p.z1 + q.t), mat.concrete);
    put('ramp_patio', 'patio_walls', solid([
      box(X.base - q.t, X.base, bot, q.top, Z.south, r.z0 - q.t),
      box(p.x1, p.x1 + q.t, bot, q.top, Z.garageS - q.t, p.z1),
      box(X.basementE, p.x1 + q.t, bot, q.topNE, Z.garageS - q.t, Z.garageS)]), mat.concrete);
  }
  return root;
}
