import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { prism, rect, box, loft, clip, grainUV } from './geometry.js';
import { solidWood, plywood } from './textures.js';

/** Split a geometry into several by classifying the normal of each triangle. */
function splitFaces(g, classify) {
  const p = g.getAttribute('position'), q = g.getAttribute('normal'), parts = {}, n = new THREE.Vector3(), t = new THREE.Vector3();
  for (let i = 0; i < p.count; i += 3) {
    n.set(0, 0, 0); for (let k = 0; k < 3; k++) n.add(t.fromBufferAttribute(q, i + k));
    const d = (parts[classify(n.normalize())] ??= [[], []]);
    for (let k = i; k < i + 3; k++) { d[0].push(p.getX(k), p.getY(k), p.getZ(k)); d[1].push(q.getX(k), q.getY(k), q.getZ(k)); }
  }
  return Object.fromEntries(Object.entries(parts).map(([key, [pos, nor]]) => {
    const o = new THREE.BufferGeometry();
    o.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    o.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
    return [key, o];
  }));
}

export function buildBookcase(P) {
  const { overall: O, crown: C, leg: L, rail: R, brace: X, shelf: S, apron: A, backRail: BR, cleat: K, back: B, screws: SC, finish: F } = P;

  // ---- derived datums ----
  const hx = O.width / 2 - C.overhang;                // outer face of the legs
  const zB = -O.depth / 2, zF = O.depth / 2 - C.overhang; // back / front face of the legs
  const yT = O.height - C.height;                     // top of the legs, underside of the crown
  const lx = hx - L.size;                             // inner face of the legs
  const zBi = zB + L.size, zFi = zF - L.size;         // inner faces, depth direction
  const rO = hx - R.recess, rI = rO - R.thickness;    // rail / brace outer and inner faces
  const zP = zB + B.inset + B.thickness;                        // front face of the back panel
  const zN = zF - S.nosing.recess, zNb = zN - S.nosing.depth;
  const low = S.tops[S.tops.length - 1];

  // ---- materials ----
  const wood = solidWood(P.texture.solid, F.solid);
  const lin = (c) => new THREE.Color().setRGB(c[0] / 255, c[1] / 255, c[2] / 255, THREE.SRGBColorSpace);
  const tint = (() => { const a = lin(F.shelf), b = lin(F.solid); return new THREE.Color(a.r / b.r, a.g / b.g, a.b / b.b); })();
  const std = (name, o) => Object.assign(new THREE.MeshStandardMaterial({ metalness: 0, ...o }), { name });
  const M = {
    solid: std('stained_solid_wood', { map: wood.map, normalMap: wood.normalMap, roughness: F.roughness.solid }),
    shelf: std('dark_satin_shelf', { map: wood.map, normalMap: wood.normalMap, normalScale: new THREE.Vector2(0.4, 0.4), color: tint, roughness: F.roughness.shelf }),
    black: std('black_screw', { color: lin([38, 34, 32]), metalness: 0.7, roughness: 0.5 }),
    brass: std('brass_screw', { color: lin([212, 165, 84]), metalness: 1, roughness: 0.32 }),
    slot: std('screw_recess', { color: lin([14, 12, 11]), roughness: 0.9 }),
  };

  const root = new THREE.Group(); root.name = 'bookcase';
  const groups = {};
  let seed = 0;
  const add = (group, name, geo, mat) => {
    geo.scale(0.001, 0.001, 0.001);
    const m = new THREE.Mesh(geo, mat); m.name = name;
    if (!groups[group]) { groups[group] = new THREE.Group(); groups[group].name = group; root.add(groups[group]); }
    groups[group].add(m);
    return m;
  };
  const wooden = (group, name, geo, grain, mat = M.solid) => add(group, name, grainUV(geo, grain, P.texture.solid, ++seed), mat);

  // ---- crown: moulded profile swept round front and sides, mitred, flush at the back ----
  {
    const pts = []; // [overhang, y] from bottom to top
    const o = C.overhang, h = C.height, n = C.segments;
    const yN = O.height - h * C.nose, yC = yN - h * C.cove, oF = o * C.fillet, oN = o * 0.88;
    pts.push([oF, yT], [oF, yC - 0.8], [oF + 1.0, yC]);
    for (let i = 1; i <= n; i++) { // concave quarter ellipse
      const t = (i / n) * Math.PI / 2;
      pts.push([oF + 1 + (oN - oF - 1) * (1 - Math.cos(t)), yC + (yN - yC) * Math.sin(t)]);
    }
    const ry = (h * C.nose) / 2, rx = 2.6;
    for (let i = 0; i <= n; i++) { // rounded nose
      const t = -Math.PI / 2 + (i / n) * Math.PI;
      pts.push([o - rx + rx * Math.cos(t), yN + ry + ry * Math.sin(t)]);
    }
    const ring = ([e, y]) => [[-hx - e, y, zB], [-hx - e, y, zF + e], [hx + e, y, zF + e], [hx + e, y, zB]];
    const g = loft(pts.map(ring), { capBottom: false, angle: 0.75 });
    // grain follows each side: split by facing direction
    const Ppos = g.getAttribute('position'), N = g.getAttribute('normal');
    const part = { along: [[], []], left: [[], []], right: [[], []] };
    for (let i = 0; i < Ppos.count; i += 3) {
      const xs = [0, 1, 2].map((k) => Ppos.getX(i + k)), zs = [0, 1, 2].map((k) => Ppos.getZ(i + k)), ys = [0, 1, 2].map((k) => Ppos.getY(i + k));
      const top = ys.every((y) => y > O.height - 1e-3);
      const spanX = Math.max(...xs) - Math.min(...xs) > O.width / 2;
      const key = top || spanX ? 'along' : xs[0] < 0 ? 'left' : 'right';
      for (let k = 0; k < 3; k++) { part[key][0].push(xs[k], ys[k], zs[k]); part[key][1].push(N.getX(i + k), N.getY(i + k), N.getZ(i + k)); }
    }
    for (const [key, [p, nn]] of Object.entries(part)) {
      const q = new THREE.BufferGeometry();
      q.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
      q.setAttribute('normal', new THREE.Float32BufferAttribute(nn, 3));
      wooden('crown', `crown_${key}`, q, key === 'along' ? [1, 0, 0] : [0, 0, 1]);
    }
    const e = oF; // underside of the top board
    const under = new THREE.BufferGeometry();
    const v = [[-hx - e, yT, zB], [hx + e, yT, zB], [hx + e, yT, zF + e], [-hx - e, yT, zF + e]];
    under.setAttribute('position', new THREE.Float32BufferAttribute([...v[0], ...v[1], ...v[2], ...v[0], ...v[2], ...v[3]], 3));
    under.setAttribute('normal', new THREE.Float32BufferAttribute(Array(6).fill([0, -1, 0]).flat(), 3));
    wooden('crown', 'crown_underside', under, [1, 0, 0], M.shelf);
  }

  // ---- legs: lofted post with V-groove and a foot tapering on its two inner faces ----
  const legGeo = (sx, front) => {
    const xo = hx, zo = front ? zF : zB, sz = front ? 1 : -1;
    const ring = (y, inset, size, edge, notch) => {
      // local frame: a = distance from the outer x face, b = distance from the outer z face
      const a0 = inset, a1 = size - inset, e = edge, c = [];
      const arc = (ca, cb, t0) => { for (let i = 0; i <= 3; i++) { const t = t0 + (i / 3) * Math.PI / 2; c.push([ca + e * Math.cos(t), cb + e * Math.sin(t)]); } };
      arc(a0 + e, a0 + e, Math.PI);                       // outer/outer
      if (notch) c.push([a1 - notch[0], a0], [a1 - notch[0], a0 + notch[1] / 2], [a1 - notch[0], a0 + notch[1]], [a1, a0 + notch[1]]);
      else arc(a1 - e, a0 + e, -Math.PI / 2);             // inner x / outer z
      arc(a1 - e, a1 - e, 0);                             // inner/inner
      arc(a0 + e, a1 - e, Math.PI / 2);
      let pts = c.map(([a, b]) => [sx * (xo - a), y, zo - sz * b]);
      // ring order must be counter-clockwise seen from above
      let area = 0; pts.forEach((p, i) => { const q = pts[(i + 1) % pts.length]; area += p[0] * -q[2] - q[0] * -p[2]; });
      return area < 0 ? pts.reverse() : pts;
    };
    const { groove: gr, foot: ft, size, edge } = L, r = [];
    r.push(ring(0, 0, ft.bottom - 1.2, ft.edge, null).map((p) => [p[0], 0, p[2]]));
    const gy = gr.y - gr.height / 2;
    for (let i = 0; i <= ft.steps; i++) {
      const t = i / ft.steps;                               // convex sweep, vertical at the groove
      r.push(ring(1.2 + (gy - 1.2) * t, 0, size - (size - ft.bottom) * (1 - t) ** 1.7, edge + (ft.edge - edge) * (1 - t), null));
    }
    r.push(ring(gr.y, gr.depth, size, edge, null), ring(gr.y + gr.height / 2, 0, size, edge, null));
    if (!front) { // rebate for the back panel
      const y = low - B.bottomBelowShelf;
      r.push(ring(y, 0, size, edge, null), ring(y, 0, size, edge, [B.legRebate, B.inset + B.thickness]), ring(yT, 0, size, edge, [B.legRebate, B.inset + B.thickness]));
    } else r.push(ring(yT - 0.6, 0, size, edge, null), ring(yT, 0.6, size, edge, null));
    return loft(r);
  };
  for (const [sx, s] of [[-1, 'left'], [1, 'right']])
    for (const front of [true, false]) wooden('legs', `leg_${front ? 'front' : 'back'}_${s}`, legGeo(sx, front), [0, 1, 0]);

  // ---- side frames: rails and X braces ----
  const railed = S.tops.filter((_, i) => S.withRails[i]).map((t) => ({ hi: t + R.lip, lo: t + R.lip - R.height }));
  const rails = [{ hi: yT, lo: yT - R.topHeight, top: true }, ...railed];
  const bays = [[rails[0], rails[1]], [rails[2], rails[3]]]; // bays carrying an X; the middle bay stays open
  for (const [sx, s] of [[-1, 'left'], [1, 'right']]) {
    const xa = Math.min(sx * rO, sx * rI), xb = Math.max(sx * rO, sx * rI);
    rails.forEach((q, i) => wooden('side_frames', `rail_${s}_${i + 1}`, box(xa, q.lo, zBi, xb, q.hi, zFi, R.edge), [0, 0, 1]));
    bays.forEach(([up, dn], b) => {
      const y0 = dn.hi, y1 = up.lo, h = y1 - y0, d = zFi - zBi;
      // brace axis: outer long edge starts `cornerCut` outside the bay corner
      let th = Math.atan2(d, h);
      for (let i = 0; i < 20; i++) th = Math.atan2(d + 2 * X.cornerCut - X.width / Math.cos(th), h);
      const cz = (zBi + zFi) / 2, cy = (y0 + y1) / 2, w = X.width / 2, far = h;
      const bar = (sgn) => { // sgn -1: back-top to front-bottom
        const u = [sgn * Math.sin(th), Math.cos(th)], n = [u[1], -u[0]];
        let poly = [[-1, -far], [1, -far], [1, far], [-1, far]].map(([a, t]) => [cz + n[0] * w * a + u[0] * t, cy + n[1] * w * a + u[1] * t]);
        for (const [m, k] of [[[0, 1], y1], [[0, -1], -y0], [[1, 0], zFi], [[-1, 0], -zBi]]) poly = clip(poly, m, k);
        return { poly, u, n };
      };
      const one = bar(-1), two = bar(1), c = one.n[0] * cz + one.n[1] * cy;
      const put = (name, poly, u) => wooden('side_frames', `brace_${s}_${b ? 'lower' : 'upper'}_${name}`, prism(poly, 'x', xa, xb, X.edge), [0, u[1], u[0]]);
      put('a', one.poly, one.u);
      put('b1', clip(two.poly, one.n, c - w), two.u);                       // half-lapped: second bar stops
      put('b2', clip(two.poly, one.n.map((v) => -v), -(c + w)), two.u);     // against the first on both sides
    });
  }

  // ---- shelves: board notched round the legs + deeper front nosing between the legs ----
  S.tops.forEach((t, i) => {
    const e = rI - 0.4, g = 0.3, l = lx - g;
    const outline = [[-l, zP], [l, zP], [l, zBi + g], [e, zBi + g], [e, zFi - g], [l, zFi - g], [l, zNb], [-l, zNb], [-l, zFi - g], [-e, zFi - g], [-e, zBi + g], [-l, zBi + g]];
    const parts = splitFaces(prism(outline, 'y', t - S.board, t, S.boardEdge), (n) => (Math.abs(n.y) > 0.5 ? 'faces' : 'edges'));
    wooden('shelves', `shelf_${i + 1}_board_faces`, parts.faces, [1, 0, 0], M.shelf); // dark satin top and underside
    wooden('shelves', `shelf_${i + 1}_board_edges`, parts.edges, [0, 0, 1]);          // edges in the frame colour
    const nose = splitFaces(box(-lx, t - S.nosing.height, zNb, lx, t, zN, S.nosing.edge), (n) => (n.y > 0.95 ? 'top' : 'body'));
    wooden('shelves', `shelf_${i + 1}_nosing_top`, nose.top, [1, 0, 0], M.shelf);
    wooden('shelves', `shelf_${i + 1}_nosing`, nose.body, [1, 0, 0]);
  });

  // ---- top frame: apron, back rail, side cleats with brass screws ----
  const zA = zF - A.recess, zAb = zA - A.depth, zR = zP + BR.depth;
  wooden('top_frame', 'apron', box(-lx, yT - A.height, zAb, lx, yT, zA, A.edge), [1, 0, 0]);
  wooden('top_frame', 'back_rail', box(-lx, yT - BR.height, zP, lx, yT, zR, BR.edge), [1, 0, 0]);
  const kI = rI - K.thickness;
  for (const [sx, s] of [[-1, 'left'], [1, 'right']]) {
    const poly = [[kI, zR], [lx, zR], [lx, zBi], [rI, zBi], [rI, zFi], [lx, zFi], [lx, zAb], [kI, zAb]].map(([x, z]) => [sx * x, z]);
    wooden('top_frame', `cleat_${s}`, prism(sx < 0 ? poly.reverse() : poly, 'y', yT - K.height, yT, K.edge), [0, 0, 1]);
  }

  // ---- screws: countersunk head with a real cross recess ----
  const screw = (d) => {
    const r = d / 2, a = r * 0.55, b = r * 0.16, N = 20;
    const disc = Array.from({ length: N }, (_, i) => [r * Math.cos((i / N) * 2 * Math.PI), r * Math.sin((i / N) * 2 * Math.PI)]);
    const cross = [[a, b], [b, b], [b, a], [-b, a], [-b, b], [-a, b], [-a, -b], [-b, -b], [-b, -a], [b, -a], [b, -b], [a, -b]];
    return { head: prism(disc, 'z', 0, 0.9, 0.35, [cross]), slot: prism(cross.map(([x, y]) => [x * 1.15, y * 1.3]), 'z', 0.02, 0.15, 0) };
  };
  const place = (group, name, list, d, mat) => { // list of {p:[x,y,z], ry, rz}
    const H = [], T = [];
    for (const { p, ry, rz } of list) {
      const s = screw(d), m = new THREE.Matrix4().makeRotationY(ry).multiply(new THREE.Matrix4().makeRotationZ(rz)).setPosition(...p);
      H.push(s.head.applyMatrix4(m)); T.push(s.slot.applyMatrix4(m));
    }
    add(group, `${name}_heads`, mergeGeometries(H), mat);
    add(group, `${name}_recesses`, mergeGeometries(T), M.slot);
  };
  const cs = [];
  for (const sx of [-1, 1]) for (const z of [zBi + K.screwInset, zFi - K.screwInset])
    cs.push({ p: [sx * kI, yT - K.height / 2, z], ry: -sx * Math.PI / 2, rz: 0.4 + cs.length * 1.1 });
  place('top_frame', 'cleat_screws', cs, SC.cleat.diameter, M.brass);

  // ---- back: one plywood panel per bay, joints hidden behind the shelf boards ----
  const bw = lx + B.legRebate, yB = low - B.bottomBelowShelf;
  const cuts = [yT, ...S.tops.slice(0, -1).map((t) => t - B.seamDrop), yB];
  const H = yT - yB;
  const panels = (off, knots) => cuts.slice(0, -1).map((hi, i) => ({ y0: yT - hi, y1: yT - cuts[i + 1], seed: off + i, knots: knots[i] }));
  const ply = (name, base, off, knots) => std(name, { map: plywood(P.texture.ply, 2 * bw, H, panels(off, knots), base), roughness: F.roughness.ply });
  M.plyFront = ply('plywood_inside', F.plyFront, 11, {});
  M.plyBack = ply('plywood_back', F.plyBack, 41, { // x from the left as seen from behind
    2: [{ x: 510, y: 78, r: 17 }, { x: 517, y: 212, r: 24 }, { x: 428, y: 250, r: 19 }],
    3: [{ x: 188, y: 22, r: 20 }, { x: 192, y: 140, r: 19 }, { x: 283, y: 178, r: 14 }],
  });
  const ss = SC.back, bs = [];
  cuts.slice(0, -1).forEach((hi, i) => {
    const y1 = hi - (i ? B.gap / 2 : 0), y0 = cuts[i + 1] + (i < cuts.length - 2 ? B.gap / 2 : 0), ph = hi - cuts[i + 1];
    const g = prism(rect(-bw + 0.3, y0, bw - 0.3, y1), 'z', zB + B.inset, zP, B.edge);
    const pos = g.getAttribute('position'), nr = g.getAttribute('normal'), faces = { front: [[], [], []], back: [[], [], []] };
    for (let k = 0; k < pos.count; k += 3) {
      const f = faces[nr.getZ(k) + nr.getZ(k + 1) + nr.getZ(k + 2) > 0.5 ? 'front' : 'back'];
      for (let q = k; q < k + 3; q++) {
        const x = pos.getX(q), y = pos.getY(q);
        f[0].push(x, y, pos.getZ(q)); f[1].push(nr.getX(q), nr.getY(q), nr.getZ(q));
        f[2].push(f === faces.front ? (x + bw) / (2 * bw) : (bw - x) / (2 * bw), (yT - y) / H);
      }
    }
    for (const [side, [p, n, u]] of Object.entries(faces)) {
      const q = new THREE.BufferGeometry();
      q.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
      q.setAttribute('normal', new THREE.Float32BufferAttribute(n, 3));
      q.setAttribute('uv', new THREE.Float32BufferAttribute(u, 2));
      add('back', `back_panel_${i + 1}_${side}`, q, side === 'front' ? M.plyFront : M.plyBack);
    }
    const at = (x, y) => bs.push({ p: [x, y, zB + 0.95], ry: Math.PI, rz: bs.length * 0.77 });
    for (const sx of [-1, 1]) for (const f of ss.rows) at(sx * (bw - ss.sideInset), hi - ph * f);
    at(0, hi - ss.topInset);
    if (i === 0) for (const sx of [-1, 1]) at(sx * (bw - ss.cornerInset), hi - ss.topInset);
    if (i === cuts.length - 2) { at(0, y0 + ss.topInset); for (const sx of [-1, 1]) at(sx * (bw - ss.bottomCornerInset), y0 + ss.topInset); }
  });
  place('back', 'back_screws', bs, ss.diameter, M.black);

  return root;
}
