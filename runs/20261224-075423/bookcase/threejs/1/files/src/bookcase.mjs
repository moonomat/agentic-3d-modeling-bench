import * as THREE from 'three';
import { Builder, bar, plate, loft, woodUV, splitByNormal, finish } from './geometry.mjs';
import { solidWood, plywood } from './textures.mjs';

const X = [1, 0, 0], Y = [0, 1, 0], Z = [0, 0, 1];

export function buildBookcase(P) {
  const { cornice, post, foot, shelf, recess, sideRail, topRail, cleat, cross, back, screws, texture: T } = P;

  // ---- derived dimensions (mm) -------------------------------------------------------------
  const zRear = -P.depth / 2, zFront = P.depth / 2 - cornice.overhang;   // post faces
  const hw = P.width / 2 - cornice.overhang;                             // outer post faces, half width
  const yTop = P.height - cornice.height;                                // underside of the cornice
  const inX = hw - post.w;                                               // inner post faces
  const zfB = zFront - post.d, zrF = zRear + post.d;                     // post faces towards the side bays
  const lipY = (i) => shelf.firstBottom + i * shelf.pitch;
  const shelfTop = (i) => lipY(i) + shelf.lipH;
  const zPanel = zRear + back.recess + back.t;                           // inside of the back panels
  const railOut = hw - recess, railIn = railOut - sideRail.t;
  const lathOut = railOut - cross.setback, lathIn = lathOut - cross.t;

  // ---- materials ---------------------------------------------------------------------------
  const wood = solidWood(T);
  const plyW = 2 * (hw - post.w + back.rabbetW), plyH = yTop - back.bottom;
  const ply = plywood(T, shelf.count, [plyW, plyH], back.joint);
  const std = (name, m, tex = {}) => {
    const r = new THREE.MeshStandardMaterial({ name, color: m.tint ?? m.color, roughness: m.roughness, metalness: m.metalness ?? 0, ...tex });
    r.normalScale.set(1, -1);                                            // map is authored in glTF convention
    return r;
  };
  const M = {
    wood: std('stained_wood', P.materials.wood, wood),
    crown: std('stained_wood_cornice', P.materials.crown, wood),
    shelf: std('stained_wood_shelf', P.materials.shelf, wood),
    ply: std('stained_plywood', P.materials.ply, ply),
    black: std('black_screw', P.materials.black),
    brass: std('brass_screw', P.materials.brass),
  };

  // ---- scene helpers -----------------------------------------------------------------------
  const root = new THREE.Group(); root.name = 'bookcase';
  const groups = {};
  let serial = 0;
  const add = (group, name, g, mat) => {
    const m = new THREE.Mesh(finish(g), mat); m.name = name;
    (groups[group] ??= (() => { const q = new THREE.Group(); q.name = group; root.add(q); return q; })()).add(m);
    return m;
  };
  const addWood = (group, name, g, grain, side, mat = M.wood) => {
    serial++;                                                            // different board for every part
    return add(group, name, woodUV(g, grain, side, T.woodL, T.woodW, [(serial * 0.381) % 1, (serial * 0.618) % 1]), mat);
  };

  // ---- posts with tapered feet -------------------------------------------------------------
  // Local section: outer corner at (0,0), growing inwards to (w,d). `inset` is used by the groove.
  const N = 3;
  const section = (w, d, inset, notch) => {
    const r = Math.max(0.3, post.edgeR), pts = [];
    const corner = (cx, cz, a0) => {
      for (let i = 0; i <= N; i++) {
        const a = a0 + (i / N) * Math.PI / 2;
        pts.push([cx + r * Math.cos(a), cz + r * Math.sin(a)]);
      }
    };
    const a = inset, x1 = w - inset, z1 = d - inset;
    corner(a + r, a + r, Math.PI);                                       // outer corner
    const nx = post.w - back.rabbetW, nz = back.t + back.recess;
    if (notch) { pts.push([nx, a]); for (let i = 0; i <= N; i++) pts.push([nx, nz]); pts.push([x1, nz]); }
    else { pts.push([Math.min(nx, x1 - r), a]); corner(x1 - r, a + r, -Math.PI / 2); pts.push([x1, Math.max(nz, a + r)]); }
    corner(x1 - r, z1 - r, 0);
    corner(a + r, z1 - r, Math.PI / 2);
    return pts;
  };
  const makePost = (sx, rear) => {
    const s = [], g = foot.grooveH, fh = foot.height;
    s.push({ y: 0, pts: section(post.w - foot.taperW, post.d - foot.taperD, 0.8, false) });
    for (const [f, t] of foot.taper)
      s.push({ y: Math.max(0.8, f * fh), pts: section(post.w - foot.taperW * t, post.d - foot.taperD * t, 0, false) });
    for (const [f, k] of [[0, 0], [0.18, 0.6], [0.42, 1], [0.62, 1], [0.84, 0.6], [1, 0]])
      s.push({ y: fh + f * g, pts: section(post.w, post.d, k * foot.grooveDepth, false) });
    if (rear) {
      s.push({ y: back.bottom, pts: section(post.w, post.d, 0, false) });
      s.push({ y: back.bottom, pts: section(post.w, post.d, 0, true) });
    }
    s.push({ y: yTop, pts: section(post.w, post.d, 0, rear) });
    for (const q of s) q.pts = q.pts.map(([x, z]) => [sx * (hw - x), rear ? zRear + z : zFront - z]);
    // keep the plan orientation identical for all four mirrored posts
    if ((sx > 0) !== rear) for (const q of s) q.pts.reverse();
    return loft(s, 40);
  };
  for (const [sx, S] of [[-1, 'left'], [1, 'right']]) {
    addWood('posts', `post_front_${S}`, makePost(sx, false), Y, X);
    addWood('posts', `post_rear_${S}`, makePost(sx, true), Y, X);
  }

  // ---- cornice: profile swept round three sides with mitred corners -------------------------
  {
    const k = cornice.overhang / Math.max(...cornice.profile.map((q) => q[0]));
    const prof = cornice.profile.map(([o, y]) => [o * k, P.height - y * cornice.height / cornice.profile.at(-1)[1]]);
    const ring = ([o, y]) => [[-hw - o, y, zRear], [-hw - o, y, zFront + o], [hw + o, y, zFront + o], [hw + o, y, zRear]];
    const seg = [['left', Z, X], ['front', X, Z], ['right', Z, X]];
    seg.forEach(([S, grain, side], i) => {
      const b = new Builder();
      for (let j = 0; j + 1 < prof.length; j++) {
        const A = ring(prof[j]), B = ring(prof[j + 1]);
        b.quad(A[i], B[i], B[i + 1], A[i + 1]);
      }
      addWood('cornice', `cornice_moulding_${S}`, openShell(b), grain, side, M.crown);
    });
    const b = new Builder(), t = ring(prof[0]), u = ring(prof.at(-1));
    b.quad(t[0], t[1], t[2], t[3]); b.quad(u[3], u[2], u[1], u[0]);
    const outline = [...prof.map(([o, y]) => [-hw - o, y]), ...prof.map(([o, y]) => [hw + o, y]).reverse()];
    b.poly(outline, ([x, y]) => [x, y, zRear], true);
    addWood('cornice', 'cornice_board', openShell(b), X, Z, M.crown);
  }

  // ---- shelves -----------------------------------------------------------------------------
  const lipF = zFront - recess, lipB = lipF - shelf.lipDepth;
  for (let i = 0; i < shelf.count; i++) {
    const top = shelfTop(i), railed = shelf.railed.includes(i), n = i + 1;
    // the horizontal faces carry the darker, smoother shelf finish
    const [lipTop, lip] = splitByNormal(bar(-inX, inX, lipY(i), top, lipB, lipF, shelf.lipR, 3), (y) => y > 0.8);
    addWood('shelves', `shelf_${n}_front_lip`, lip, X, Y);
    addWood('shelves', `shelf_${n}_front_lip_top`, lipTop, X, Z, M.shelf);
    const bx = (railed ? railIn : lathIn) - shelf.gap, ix = inX - shelf.gap;
    const z0 = zPanel, z1 = zrF + shelf.gap, z2 = zfB - shelf.gap, z3 = lipB - shelf.seam;
    const plan = [[-ix, z0], [ix, z0], [ix, z1], [bx, z1], [bx, z2], [ix, z2], [ix, z3], [-ix, z3], [-ix, z2], [-bx, z2], [-bx, z1], [-ix, z1]];
    const [faces, edges] = splitByNormal(plate(plan, top - shelf.board, top - 0.2), (y) => Math.abs(y) > 0.8);
    addWood('shelves', `shelf_${n}_board`, faces, X, Z, M.shelf);
    addWood('shelves', `shelf_${n}_board_edges`, edges, Z, Y);
  }

  // ---- rails -------------------------------------------------------------------------------
  const topSideY = yTop - topRail.sideH;
  addWood('rails', 'top_rail_front', bar(-inX, inX, yTop - topRail.frontH, yTop, lipF - topRail.frontT, lipF, 1.2), X, Y);
  addWood('rails', 'top_rail_rear', bar(-inX, inX, yTop - topRail.rearH, yTop, zPanel, zPanel + topRail.rearT, 1), X, Y);
  for (const [sx, S] of [[-1, 'left'], [1, 'right']]) {
    const side = (a, b) => (sx > 0 ? [a, b] : [-b, -a]);
    for (const i of shelf.railed)
      addWood('rails', `side_rail_${i + 1}_${S}`, bar(...side(railIn, railOut), lipY(i), lipY(i) + sideRail.h, zrF, zfB, sideRail.r), Z, Y);
    addWood('rails', `top_rail_${S}`, bar(...side(railIn, railOut), topSideY, yTop, zrF, zfB, sideRail.r), Z, Y);
    addWood('rails', `top_cleat_${S}`, bar(...side(inX, railIn), yTop - cleat.h, yTop, zrF, zfB, 1), Z, Y);

    // ---- X braces ---------------------------------------------------------------------------
    cross.bays.forEach(([lo, hi], k) => {
      const y0 = lipY(lo) + sideRail.h, y1 = hi === 'top' ? topSideY : lipY(hi);
      for (const [dir, outer] of [[-1, true], [1, false]]) {             // outer lath runs rear-top to front-bottom
        const { g, axis } = lath(y0, y1, zrF, zfB, dir, cross.lathCut, sx * lathOut, sx * lathIn, outer);
        addWood('braces', `brace_${k ? 'upper' : 'lower'}_${S}_${outer ? 'a' : 'b'}`, g, axis, X);
      }
    });
  }

  // ---- back panels, joints just below the shelf tops, covered by the boards ------------------------------------------
  const seams = [back.bottom, ...Array.from({ length: shelf.count - 1 }, (_, i) => shelfTop(i + 1) - back.seamDrop), yTop];
  const px = plyW / 2 - back.sideGap;
  for (let i = 0; i < shelf.count; i++) {
    const y0 = seams[i] + (i ? back.gap / 2 : 0), y1 = seams[i + 1] - back.gap / 2;
    const g = bar(-px, px, y0, y1, zRear + back.recess, zPanel, 0.05, 1);
    const p = g.attributes.position, uv = new Float32Array(p.count * 2);
    for (let v = 0; v < p.count; v++) {                                   // position on the plywood atlas
      const m = 0.5 * shelf.count / T.plyPx[1], t = THREE.MathUtils.clamp((p.getY(v) - y0) / (y1 - y0), m, 1 - m);
      uv[v * 2] = p.getX(v) / plyW + 0.5; uv[v * 2 + 1] = 1 - (i + t) / shelf.count;
    }
    g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
    add('back', `back_panel_${i + 1}`, g, M.ply);
  }

  // ---- screws --------------------------------------------------------------------------------
  const zS = zRear + back.recess;
  let c = 0;
  const rearScrew = (x, y) => {
    const g = screwHead(screws.head, screws.proud); g.rotateY(Math.PI); g.translate(x, y, zS);
    add('screws', `back_screw_${++c}`, g, M.black);
  };
  screws.sideHeights.forEach((hs) => hs.forEach((y) => [-1, 1].forEach((s) => rearScrew(s * (plyW / 2 - screws.edge), y))));
  for (let i = 0; i < shelf.count; i++) rearScrew(0, shelfTop(i) - shelf.board / 2);
  rearScrew(0, yTop - screws.topDrop);
  for (const s of [-1, 1]) {
    rearScrew(s * (plyW / 2 - screws.topInset), yTop - screws.topDrop);
    rearScrew(s * (plyW / 2 - screws.bottomInset), shelfTop(0) - shelf.board / 2);
    for (const [k, z] of [zrF + screws.brassInset, zfB - screws.brassInset].entries()) {
      const g = screwHead(screws.brassHead, 0.9); g.rotateY(-s * Math.PI / 2); g.translate(s * inX, yTop - cleat.h / 2, z);
      add('screws', `cleat_screw_${s < 0 ? 'left' : 'right'}_${k + 1}`, g, M.brass);
    }
  }
  return root;
}

/** Outward orientation from the shape centre is not usable for open shells, so test by known winding. */
function openShell(b) {
  const p = b.p.slice(), g = b.geometry(38);
  // Builder flips by signed volume; restore the authored (outward) winding for this open shell
  const q = g.attributes.position.array; let same = true;
  for (let i = 0; i < p.length; i++) if (Math.abs(p[i] - q[i]) > 1e-3) { same = false; break; }
  if (!same) {
    const n = g.attributes.normal.array;
    for (let i = 0; i < q.length; i += 9) for (let k = 0; k < 3; k++) {
      [q[i + 3 + k], q[i + 6 + k]] = [q[i + 6 + k], q[i + 3 + k]];
      [n[i + 3 + k], n[i + 6 + k]] = [n[i + 6 + k], n[i + 3 + k]];
    }
    for (let i = 0; i < n.length; i++) n[i] = -n[i];
  }
  return g;
}

/**
 * Diagonal lath between two rails, ends cut horizontally, running corner to corner.
 * Half of the thickness is notched out where the opposite lath crosses.
 */
function lath(y0, y1, z0, z1, dir, cut, xOut, xIn, outer) {
  const H = y1 - y0, run = z1 - z0 - cut;
  // left edge z at height y for a lath leaning in direction d
  const L = (y, d) => (d > 0 ? z0 + run * (y - y0) / H : z0 + run * (1 - (y - y0) / H));
  const xm = (xOut + xIn) / 2;
  const xf = outer ? xOut : xIn, xb = outer ? xIn : xOut;                // full face / notched face
  // crossings of this lath's edges with the opposite lath's edges
  const yAt = (a, b) => {                                               // L(y,dir)+a = L(y,-dir)+b
    const s = 2 * run / H * dir; return (y0 + y1) / 2 + (b - a) / s;
  };
  const E = [0, cut].map((a) => [yAt(a, 0), yAt(a, cut)].sort((p, q) => p - q)); // per edge: notch start, end
  const pt = (x, y, a) => [x, y, L(y, dir) + a];
  const b = new Builder();
  const flip = dir * 0 + ((xf > xb) ? 1 : -1);
  const Q = (a, c, d, e, s) => (s * flip > 0 ? b.quad(a, c, d, e) : b.quad(e, d, c, a));
  // full face (normal towards xf)
  Q(pt(xf, y0, 0), pt(xf, y1, 0), pt(xf, y1, cut), pt(xf, y0, cut), 1);
  // notched face: two pieces, plus the notch floor at mid thickness
  Q(pt(xb, y0, 0), pt(xb, y0, cut), pt(xb, E[1][0], cut), pt(xb, E[0][0], 0), 1);
  Q(pt(xb, E[0][1], 0), pt(xb, E[1][1], cut), pt(xb, y1, cut), pt(xb, y1, 0), 1);
  Q(pt(xm, E[0][0], 0), pt(xm, E[1][0], cut), pt(xm, E[1][1], cut), pt(xm, E[0][1], 0), 1);
  // notch cheeks
  Q(pt(xb, E[0][0], 0), pt(xb, E[1][0], cut), pt(xm, E[1][0], cut), pt(xm, E[0][0], 0), 1);
  Q(pt(xm, E[0][1], 0), pt(xm, E[1][1], cut), pt(xb, E[1][1], cut), pt(xb, E[0][1], 0), 1);
  // long edges (with notch) and end cuts
  [[0, 1], [cut, -1]].forEach(([a, s], i) => {
    const [e0, e1] = E[i];
    Q(pt(xf, y0, a), pt(xm, y0, a), pt(xm, y1, a), pt(xf, y1, a), s);
    Q(pt(xm, y0, a), pt(xb, y0, a), pt(xb, e0, a), pt(xm, e0, a), s);
    Q(pt(xm, e1, a), pt(xb, e1, a), pt(xb, y1, a), pt(xm, y1, a), s);
  });
  Q(pt(xf, y0, 0), pt(xf, y0, cut), pt(xb, y0, cut), pt(xb, y0, 0), 1);
  Q(pt(xf, y1, 0), pt(xb, y1, 0), pt(xb, y1, cut), pt(xf, y1, cut), 1);
  return { g: b.geometry(20), axis: [0, H, dir * run] };
}

/** Pan head with a cross recess, facing +Z, standing on z = 0. */
function screwHead(d, proud) {
  const R = d / 2, n = 20, b = new Builder(), z1 = proud, z0 = proud * 0.45, zr = proud * 0.1;
  const c = (r, i, z) => [r * Math.cos(i / n * 2 * Math.PI), r * Math.sin(i / n * 2 * Math.PI), z];
  const a = R * 0.13, l = R * 0.58;                                      // half width / length of the cross
  const crossPts = [[a, a], [a, l], [-a, l], [-a, a], [-l, a], [-l, -a], [-a, -a], [-a, -l], [a, -l], [a, -a], [l, -a], [l, a]];
  const rim = Array.from({ length: n }, (_, i) => new THREE.Vector2(c(R * 0.8, i, 0)[0], c(R * 0.8, i, 0)[1]));
  const hole = crossPts.map((q) => new THREE.Vector2(...q)).reverse(), all = [...rim, ...hole];
  for (const [i, j, k] of THREE.ShapeUtils.triangulateShape(rim, [hole]))
    b.tri(...[i, j, k].map((q) => [all[q].x, all[q].y, z1]));
  crossPts.forEach((p, i) => {
    const q = crossPts[(i + 1) % 12];
    b.quad([p[0], p[1], z1], [q[0], q[1], z1], [q[0], q[1], zr], [p[0], p[1], zr]);
  });
  b.poly(crossPts, (q) => [q[0], q[1], zr]);
  for (let i = 0; i < n; i++) {
    b.quad(c(R, i, z0), c(R, i + 1, z0), c(R * 0.8, i + 1, z1), c(R * 0.8, i, z1));
    b.quad(c(R, i, 0), c(R, i + 1, 0), c(R, i + 1, z0), c(R, i, z0));
  }
  b.poly(Array.from({ length: n }, (_, i) => c(R, i, 0)), (q) => [q[0], q[1], 0], true);
  return b.geometry(50);
}
