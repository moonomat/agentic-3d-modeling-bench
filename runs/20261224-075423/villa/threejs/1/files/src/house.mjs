import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { OrthoSolid, sweepTube, prismXY } from './ortho.mjs';

const FT = 0.3048;
const mat = (name, color, roughness, metalness = 0, extra = {}) => Object.assign(new THREE.MeshStandardMaterial({ color, roughness, metalness, ...extra }), { name });
const M = {
  wall: mat('white_render', 0xf2f1ec, 0.85), slab: mat('slab_edge', 0xe4e3de, 0.8), base: mat('base_render', 0xf2f1ec, 0.85),
  frame: mat('dark_aluminium', 0x33363a, 0.45, 0.6), rail: mat('steel_tube', 0x9a9da1, 0.35, 0.8),
  louvre: mat('louvre_slats', 0x6d6259, 0.6), door: mat('door_panel', 0x5b5f63, 0.6),
  glass: mat('glass', 0x7f99a3, 0.05, 0, { transparent: true, opacity: 0.45 }),
  paver: mat('permeable_pavers', 0xb4b8a4, 0.95), concrete: mat('retaining_concrete', 0xc4c3be, 0.9),
};

export function buildHouse(P) {
  const root = new THREE.Group(); root.name = 'house';
  const put = (parent, name, geo, material) => {
    geo.translate(-P.origin.x, 0, -P.origin.z); geo.scale(FT, FT, FT);
    if (geo.attributes.uv) geo.deleteAttribute('uv');
    const m = new THREE.Mesh(geo, material); m.name = name; parent.add(m); return m;
  };
  const group = name => { const g = new THREE.Group(); g.name = name; root.add(g); return g; };
  const L = P.levels, T = P.wall, G = P.ground, B = P.basement, F = P.first, W = P.win, TW = P.tower, ch = P.chimney, ww = P.wingWall, S = P.site;
  const deckG = L.upperGround - L.deckDrop, deckF = L.first - L.deckDrop, patio = L.basement - L.deckDrop;
  const groundTop = L.first - P.slab, firstTop = L.roof - P.slab;

  // --- openings ---------------------------------------------------------------
  // local wall frame: u along wall, d inward from the face -> world box
  const wbox = (o, u0, u1, y0, y1, d0, d1) => ({
    S: [u0, u1, y0, y1, o.at - d1, o.at - d0], N: [u0, u1, y0, y1, o.at + d0, o.at + d1],
    W: [o.at + d0, o.at + d1, y0, y1, u0, u1], E: [o.at - d1, o.at - d0, y0, y1, u0, u1] })[o.face];
  const cutOpening = (solid, o, depth = T) => solid.cut(...wbox(o, ...o.a, ...o.y, 0, depth));
  const makeOpening = (parent, o) => {
    const [a0, a1] = o.a, [y0, y1] = o.y, c = W.casing, frame = new OrthoSolid(), glass = new OrthoSolid(), lou = new OrthoSolid();
    const [c0, c1] = o.casingD ?? [0, T], ring = (s, u0, u1, v0, v1, w, d0, d1, sill = true) => {
      s.add(...wbox(o, u0, u1, v0, v1, d0, d1)).cut(...wbox(o, u0 + w, u1 - w, sill ? v0 + w : v0, v1 - w, d0, d1)); };
    const u0 = o.open0 ? a0 + o.open0 : a0 + c, u1 = a1 - c;
    if (o.open0) {   // glazed corner: head, sill and one jamb only
      frame.add(...wbox(o, u0, a1, y0, y0 + c, 0, T)).add(...wbox(o, u0, a1, y1 - c, y1, 0, T)).add(...wbox(o, u1, a1, y0, y1, 0, T));
    } else ring(frame, a0, a1, y0, y1, c, c0, c1, !o.noSill);
    if (o.door) {
      put(parent, `${o.name}_frame`, frame.geometry(), M.frame);
      put(parent, `${o.name}_leaf`, new OrthoSolid().add(...wbox(o, u0, u1, o.noSill ? y0 : y0 + c, y1 - c, ...o.leaf)).geometry(), M.door);
      return;
    }
    const rows = o.rows ?? [[y0, y1, 'glass']], n = o.tracks.length;
    let hasLouvre = false; const parts = [frame.geometry()];
    const edge = [u0, ...(o.split ?? Array.from({ length: n - 1 }, (_, i) => u0 + (i + 1) * (u1 - u0) / n)), u1];
    rows.forEach(([r0, r1, fill, slat0], ri) => o.tracks.forEach((t, i) => {
      const v0 = ri === 0 ? r0 + c : r0, v1 = ri === rows.length - 1 ? r1 - c : r1, p0 = edge[i], p1 = edge[i + 1];
      const d0 = W.recess + t * W.sashDepth, d1 = d0 + W.sashDepth, s = W.sash, sash = new OrthoSolid();
      ring(sash, p0, p1, v0, v1, s, d0, d1); parts.push(sash.geometry());
      const g0 = fill === 'louvre' ? d1 - W.glass : (d0 + d1 - W.glass) / 2;
      glass.add(...wbox(o, p0 + s, p1 - s, v0 + s, v1 - s, g0, g0 + W.glass));
      if (fill === 'louvre') {
        hasLouvre = true; 
        for (let y = slat0; y + W.louvreH / 2 < v1 - s; y += W.louvrePitch) { lou.add(...wbox(o, p0 + s, p1 - s, y - W.louvreH / 2, y + W.louvreH / 2, d0, d0 + W.louvreD)); }
      }
    }));
    put(parent, `${o.name}_frame`, mergeGeometries(parts), M.frame);
    put(parent, `${o.name}_glass`, glass.geometry(), M.glass);
    if (hasLouvre) put(parent, `${o.name}_louvre`, lou.geometry(), M.louvre);
  };

  const cutChimney = s => s.cut(ch.x0, ch.x1, -50, 50, ch.z0, ch.z1);
  const cutWing = s => s.cut(ww.x0, ww.x1, ww.y0, ww.top, ww.z0, ww.z1);

  // --- basement, plinth and ground terrace ---------------------------------------
  const gB = group('basement'), b = new OrthoSolid(), y0 = patio;
  b.add(G.west, G.southEnd, y0, L.ground, G.north1, G.south).add(G.x2, G.southEnd, y0, L.ground, G.north2, G.north1);
  b.add(B.x3, B.east, y0, deckG, B.north3, B.patioFace);                                  // terrace level
  b.add(G.stepX, G.x3, y0, L.upperGround, G.north2, B.patioFace).add(G.stepX, G.southEnd, y0, L.upperGround, B.patioFace, G.south);
  b.add(G.x3, G.east, y0, L.upperGround, G.north3, B.patioFace);
  b.add(G.southEnd, B.towerEast, y0, B.plinthTop, B.patioFace, G.south);                  // tower plinth
  const r = P.garageRoom; b.cut(r.x0, r.x1, L.basement, r.top, r.z0, r.z1);
  P.openings.basement.forEach(o => cutOpening(b, o));
  cutChimney(b); cutWing(b);
  put(gB, 'basement_and_terrace', b.geometry(), M.base);
  P.openings.basement.forEach(o => makeOpening(gB, o));

  // --- ground floor walls -----------------------------------------------------------
  const gG = group('ground_floor'), g = new OrthoSolid(), gy = [L.ground, groundTop], t0 = TW.outerSouth - TW.post;
  g.add(G.west, G.southEnd, ...gy, G.north1, G.south).add(G.x2, G.x3, ...gy, G.north2, B.patioFace).add(G.x3 - T, G.east, ...gy, G.north3, B.patioFace)
    .add(G.livingWest, G.east, ...gy, B.patioFace, G.livingSouth);
  g.cut(G.west + T, G.southEnd, ...gy, G.north1 + T, t0).cut(G.x2 + T, G.x3 - T, ...gy, G.north2 + T, B.patioFace);
  g.cut(G.x3 - T, G.east - T, ...gy, G.north3 + T, B.patioFace - P.thinWall).cut(G.southEnd, TW.outerEast, ...gy, B.patioFace - P.thinWall, G.south);
  g.cut(G.stepX, 100, L.ground, L.upperGround, -50, 50);
  P.openings.ground.forEach(o => cutOpening(g, o)); cutWing(g);
  put(gG, 'ground_walls', g.geometry(), M.wall);
  P.openings.ground.forEach(o => makeOpening(gG, o));

  // --- first floor slab with terraces -------------------------------------------------
  const FS = P.firstSlab, gF = group('first_floor'), s = new OrthoSolid(), sy = [L.first - P.slab, deckF], full = [L.first - P.slab, L.first];
  s.add(FS.west, FS.stepX, ...sy, FS.north1, FS.south).add(FS.x2, FS.east, ...sy, FS.north2, FS.eastSouth);
  s.add(F.west, F.southEnd, ...full, F.north1, F.south).add(F.x2, F.east, ...full, F.north2, FS.eastSouth).add(F.x3, F.east, ...full, FS.north2, FS.eastSouth)
    .add(F.southEnd, FS.stepX, ...full, F.north2, FS.south);
  cutChimney(s); cutWing(s);
  put(gF, 'first_slab', s.geometry(), M.slab);

  // --- first floor walls ------------------------------------------------------------------
  const f = new OrthoSolid(), fy = [L.first, L.roof], fi = [L.first, firstTop];
  f.add(F.west, F.southEnd, ...fy, F.north1, F.south).add(F.x2, F.x3 + T, ...fy, F.north2, B.patioFace).add(F.x3, F.east, ...fy, F.north3, B.patioFace)
    .add(G.livingWest, F.east, ...fy, B.patioFace, G.livingSouth);
  f.cut(F.west + T, F.x2, ...fi, F.north1 + T, F.south - T);                               // master suite
  f.cut(F.x2 + T, F.southEnd, ...fi, F.north2 + T, t0).cut(F.southEnd - 0.01, F.x3, ...fi, F.north2 + T, t0);
  f.cut(F.x3 + T, F.east - T, ...fi, F.north3 + T, B.patioFace - P.thinWall);               // bedroom 3
  f.cut(F.southEnd, TW.outerEast, ...fy, t0 - 4, F.south);
  f.add(F.southEnd, P.soffit.east, firstTop, L.roof, B.patioFace - P.thinWall, P.soffit.south);
  P.openings.first.forEach(o => cutOpening(f, o));
  put(gF, 'first_walls', f.geometry(), M.wall);
  P.openings.first.forEach(o => makeOpening(gF, o));

  // --- roof -------------------------------------------------------------------------------
  const R = P.roofPlate, gR = group('roof'), ry = [L.roof, L.roofTop];
  put(gR, 'roof_plate', new OrthoSolid().add(R.west, R.stepX, ...ry, R.north1, R.south).add(R.x2, R.x3, ...ry, R.north2, R.eastSouth)
    .add(R.x3, R.east, ...ry, R.north3, R.eastSouth).geometry(), M.slab);

  // --- free-standing masonry -----------------------------------------------------------------
  const gM = group('masonry');
  put(gM, 'chimney_wall', new OrthoSolid().add(ch.x0, ch.x1, y0, ch.top, ch.z0, ch.z1).geometry(), M.wall);
  put(gM, 'terrace_wing_wall', new OrthoSolid().add(ww.x0, ww.x1, ww.y0, ww.top, ww.z0, ww.z1).geometry(), M.wall);

  // --- glazed stair tower -------------------------------------------------------------------------
  const gT = group('stair_tower'), p = TW.post, ox = TW.outerEast, oz = TW.outerSouth;
  const postX = i => ox - p / 2 - i * TW.bayX;
  const storey = (name, [v0, v1], bayZ, nz, closed) => {
    const [rb, rt] = TW.rails[name], fr = new OrthoSolid(), gl = new OrthoSolid(), h = p / 2, xw = closed ? postX(TW.bays) - h : TW.west, zn = oz - p - nz * bayZ, k = W.glass / 2;
    const sideZ = [oz - h, ...(closed ? [zn + h] : [])], sideX = [ox - h, ...(closed ? [xw + h] : [])];
    for (const z of sideZ) {
      for (let i = 0; i <= TW.bays; i++) fr.add(Math.max(postX(i) - h, xw), postX(i) + h, v0, v1, z - h, z + h);
      for (const [a, c] of [[v0, v0 + rb], [v1 - rt, v1]].filter(e => e[1] > e[0])) fr.add(xw, ox, a, c, z - h, z + h);
      gl.add(xw, ox, v0, v1, z - k, z + k);
    }
    for (const x of sideX) {
      for (let i = 0; i <= nz; i++) fr.add(x - h, x + h, v0, v1, oz - h - i * bayZ - h, oz - h - i * bayZ + h);
      for (const [a, c] of [[v0, v0 + rb], [v1 - rt, v1]].filter(e => e[1] > e[0])) fr.add(x - h, x + h, a, c, zn, oz);
      gl.add(x - k, x + k, v0, v1, zn, oz);
    }
    if (closed) {     // glass cap with bars over every bay
      const q = TW.capInset, c0 = v1, c1 = L.top;
      fr.add(xw + q, ox - q, c0, c1, zn + q, oz - q);
      for (let i = 0; i < TW.bays; i++) fr.cut(postX(i + 1) + h, postX(i) - h, c0 - rt, c1, zn + p, oz - p);
      gl.add(xw + p, ox - p, c1 - 0.08, c1 - 0.05, zn + p, oz - p);
    }
    put(gT, `tower_${name}_frame`, fr.geometry(), M.frame);
    // panes are trimmed to the clear openings
    const pane = new OrthoSolid(); pane.ops = gl.ops.concat(fr.ops.filter(o => o.on).map(o => ({ ...o, on: false })));
    if (closed) pane.ops = gl.ops.filter(o => o.hi[1] <= v1 + 1e-6).concat(fr.ops.filter(o => o.on && o.hi[1] <= v1 + 1e-6).map(o => ({ ...o, on: false })));
    put(gT, `tower_${name}_glass`, pane.geometry(), M.glass);
    if (closed) {
      const cap = new OrthoSolid();
      for (let i = 0; i < TW.bays; i++) cap.add(postX(i + 1) + h, postX(i) - h, L.top - 0.08, L.top - 0.05, zn + p, oz - p);
      put(gT, `tower_${name}_glass_cap`, cap.geometry(), M.glass);
    }
  };
  storey('ground', TW.ground, TW.lowerBayZ, TW.lowerBaysZ, false);
  storey('first', TW.first, TW.lowerBayZ, TW.lowerBaysZ, false);
  storey('roof', TW.roof, TW.roofBayZ, TW.roofBaysZ, true);
  put(gT, 'tower_first_kerb', new OrthoSolid().add(TW.west, ox - 0.03, L.first, L.first + TW.kerb, oz - p, oz - 0.03)
    .add(ox - p, ox - 0.03, L.first, L.first + TW.kerb, B.patioFace, oz - 0.03).geometry(), M.slab);

  // --- louvre screens -------------------------------------------------------------------------------
  const Sc = P.screens;
  for (const q of Sc.list) {
    const [x0, x1] = q.x, [v0, v1] = q.y, w = Sc.frame, zm = (Sc.z[0] + Sc.z[1]) / 2, so = new OrthoSolid();
    put(gT, `screen_${q.name}_frame`, new OrthoSolid().add(x0, x1, v0, v1, ...Sc.z).cut(x0 + w, x1 - w, v0 + w, v1 - w, ...Sc.z).geometry(), M.frame);
    for (let y = q.first; y + Sc.slatH / 2 < v1 - w; y += Sc.pitch) { so.add(x0 + w, x1 - w, y - Sc.slatH / 2, y + Sc.slatH / 2, zm - Sc.slatD / 2, zm + Sc.slatD / 2); }
    put(gT, `screen_${q.name}_slats`, so.geometry(), M.louvre);
  }

  // --- railings -------------------------------------------------------------------------------------------
  const gRl = group('railings'), RL = P.railing;
  for (const run of RL.runs) {
    const t = [sweepTube(run.pts, run.level + RL.handrail, RL.handrailR, RL.sides)];
    for (let i = 0; i < RL.tubes; i++) { const y = run.level + RL.first + i * RL.pitch; if (y > (run.min ?? -1e9)) t.push(sweepTube(run.pts, y, RL.tubeR, 8)); }
    put(gRl, `railing_${run.name}`, mergeGeometries(t), M.rail);
  }

  // --- ramp, patio and their retaining walls ------------------------------------------------------------------
  const gS = group('ramp_and_patio'), under = patio - S.slab, w = S.wallT, [z0, z1] = S.rampZ, xe = S.patioEast;
  put(gS, 'driveway_apron', new OrthoSolid().add(S.lotX, S.headX, -S.slab, 0, z0, z1).geometry(), M.paver);
  put(gS, 'ramp', prismXY([[S.headX, 0], [S.headX, -S.slab], [S.footX, under], [S.footX, patio]], z0, z1), M.paver);
  put(gS, 'ramp_foot_drain', new OrthoSolid().add(S.footX, S.footX + S.drain, under, patio, z0, z1).geometry(), M.frame);
  put(gS, 'patio', new OrthoSolid().add(B.towerEast, xe, under, patio, B.patioFace, z1).add(S.footX + S.drain, B.towerEast, under, patio, z0, z1).geometry(), M.paver);
  const side = xEnd => [[S.lotX, S.wallTop], [S.lotX, -S.slab], [S.headX, -S.slab], [S.footX, under], [xEnd, under], [xEnd, S.wallTop]];
  put(gS, 'ramp_wall_north', prismXY(side(B.towerEast), z0 - w, z0), M.concrete);
  put(gS, 'ramp_wall_south', prismXY(side(xe), z1, z1 + w), M.concrete);
  put(gS, 'patio_walls', new OrthoSolid()
    .add(xe, xe + w, under, S.wallTop, B.patioFace, z1 + w)
    .add(B.east, xe + w, under, S.northStubTop, B.patioFace - w, B.patioFace)
    .add(S.footX, B.towerEast, under, S.wallTop, G.south, z0 - w).geometry(), M.concrete);
  return root;
}
