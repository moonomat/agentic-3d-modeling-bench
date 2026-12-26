import * as THREE from 'three';
import { derive, seatGeometries, legGeometry, railGeometry } from './geometry.mjs';
import { solidWood, seatVeneer, plyEdge } from './textures.mjs';

export function buildStool(P, { textures = true } = {}) {
  const d = derive(P), { seat: S, legs: L, apron: A, stretchers: T, material: M } = P;
  /* --- part list ---------------------------------------------------- */
  const parts = [];
  for (const [fz, sz] of [['front', 1], ['rear', -1]]) for (const [fx, sx] of [['left', -1], ['right', 1]]) parts.push({ name: `leg_${fz}_${fx}`, kind: 'leg', sx, sz });
  const midY = (y) => y + T.height / 2, apY = (A.bottomHeight + d.yu) / 2;
  const rail = (name, axis, side, y0, y1, face, thickness, radius) => parts.push({ name, kind: 'rail', axis, side, y0, y1, face, thickness, radius });
  for (const [n, s, y] of [['front', 1, T.frontBottom], ['rear', -1, T.rearBottom]]) {
    rail(`apron_${n}`, 'x', s, A.bottomHeight, d.yu, d.oz(d.yu) - A.setbackZ, A.thickness, A.edgeRadius);
    rail(`stretcher_${n}`, 'x', s, y, y + T.height, d.oz(midY(y)) - T.setback, T.thickness, T.edgeRadius);
  }
  for (const [n, s] of [['left', -1], ['right', 1]]) {
    rail(`apron_${n}`, 'z', s, A.bottomHeight, d.yu, d.ox(d.yu) - A.setbackX, A.thickness, A.edgeRadius);
    rail(`stretcher_${n}`, 'z', s, T.sideBottom, T.sideBottom + T.height, d.ox(midY(T.sideBottom)) - T.setback, T.thickness, T.edgeRadius);
  }
  /* --- atlas: each part gets its own piece of "timber" --------------- */
  const cells = []; let x = 0, half = null, seed = 0; const H = Math.max(d.yu * 1.06, 2 * (2 * d.X)) ;
  const bias = [.10, .02, .0, .06, -.02, .05, -.04, .0, -.03, .06, .0, .03];
  for (const p of parts) {
    const per = p.kind === 'leg' ? 2 * (d.ox(d.yu) - d.ix(d.yu) + d.oz(d.yu) - d.iz(d.yu)) : 2 * (p.y1 - p.y0 + p.thickness), w = per * 1.0 + 8;
    let c;
    if (p.kind === 'rail' && half && half.w >= w) { c = { x: half.x, y: H / 2, w: half.w, h: H / 2 }; half = null; }
    else { c = { x, y: 0, w, h: p.kind === 'leg' ? H : H / 2 }; x += w; if (p.kind === 'rail') half = c; }
    c.seed = ++seed; c.bias = bias[(seed - 1) % bias.length];
    // knots: a = position round the section (outer side, then outer front/rear, then the inner faces), l = height
    if (p.name === 'leg_front_left') c.knots = [{ a: 4 + per * .375, l: 42, r: 14, k: 1 }];
    if (p.name === 'leg_front_right') c.knots = [{ a: 4 + per * .43, l: 165, r: 4, k: .45 }];
    p.cell = c; cells.push(c);
  }
  const atlas = { w: x, h: H };
  /* --- materials ----------------------------------------------------- */
  const mat = (name, m, tex) => { const o = new THREE.MeshStandardMaterial({ name, roughness: m.roughness, metalness: 0, color: textures ? 0xffffff : (m.mid ?? m.light), ...tex });
    if (tex?.normalMap) o.normalScale.set(m.normalScale, -m.normalScale); return o; };
  const solid = mat('acacia_solid_satin', M.solid, textures ? solidWood(M, atlas, cells) : {});
  const veneer = mat('acacia_veneer_satin', M.veneer, textures ? seatVeneer(M, S.width, d.len) : {});
  const edge = mat('plywood_edge', M.edge, textures ? plyEdge(M, S.plies) : {});
  /* --- assembly ------------------------------------------------------ */
  const root = new THREE.Group(); root.name = 'counter_stool';
  const add = (name, g, m, parent) => { const o = new THREE.Mesh(g, m); o.name = name; parent.add(o); };
  const seat = new THREE.Group(); seat.name = 'seat'; root.add(seat);
  const sg = seatGeometries(P);
  add('seat_top_veneer', sg.top, veneer, seat); add('seat_under_veneer', sg.under, veneer, seat); add('seat_ply_edge', sg.edge, edge, seat);
  const frame = new THREE.Group(); frame.name = 'frame'; root.add(frame);
  for (const p of parts) { const c = p.cell, cell = (a, l) => [(c.x + 4 + a) / atlas.w, (c.y + 6 + l) / atlas.h];
    add(p.name, p.kind === 'leg' ? legGeometry(P, p.sx, p.sz, cell) : railGeometry(P, p, cell), solid, frame); }
  return root;
}
