import * as THREE from 'three';
import { box, prism, outline, loft, woodMap, splitHorizontal } from './geometry.js';
import { frameTextures, plywoodTexture, FRAME_TILE } from './textures.js';

const X = new THREE.Vector3(1, 0, 0), Y = new THREE.Vector3(0, 1, 0), Z = new THREE.Vector3(0, 0, 1);
const neg = v => v.clone().negate();

export function buildBookcase(P) {
  const root = new THREE.Group(); root.name = 'Bookcase';
  // ---- derived dimensions ------------------------------------------------------------------
  const H = P.height, y = d => H - d;                         // d = distance below top
  const back = -P.depth / 2 + P.back.screwProud, z = d => back + d;               // d = distance in front of back plane
  const xo = P.width / 2 - P.top.sideOverhang;                // outer face of posts
  const xi = xo - P.post.width;                               // inner face of posts
  const depth = P.depth - P.back.screwProud;                  // wood only
  const postFront = depth - P.top.frontOverhang;            // depth of post front face
  const rearPostFront = P.post.depth, frontPostBack = postFront - P.post.depth;
  const railOut = xo - P.sideRail.recess, railIn = railOut - P.sideRail.thickness;
  const topY = P.top.thickness;
  const shelfY = Array.from({ length: P.shelves.count }, (_, i) => P.shelves.firstTopY + i * P.shelves.pitch);
  const backHalf = xo - P.back.inset;
  const panelBottom = shelfY.at(-1) + P.shelves.boardThickness;
  const backFront = P.back.setback + P.back.thickness;

  // ---- materials ---------------------------------------------------------------------------
  const M = P.materials, { map, normalMap } = frameTextures();
  const std = (name, o) => Object.assign(new THREE.MeshStandardMaterial({ metalness: 0, ...o }), { name });
  const wood = std('Stained wood', { map, normalMap, vertexColors: true, ...M.frame });
  const dark = std('Stained wood, shelf surface', { map, normalMap, vertexColors: true, ...M.shelf });
  const rows = P.shelves.count;
  const ply = std('Stained plywood', { map: plywoodTexture(rows, 2 * backHalf, P.shelves.pitch), vertexColors: true, ...M.ply });
  const blackScrew = std('Black screw', { color: 0x1b1917, roughness: 0.5, metalness: 0.6 });
  const brass = std('Brass screw', { color: 0xc9a04e, roughness: 0.3, metalness: 1 });
  const slot = std('Screw recess', { color: 0x2a1f12, roughness: 0.8, metalness: 0.3 });

  const group = n => { const g = new THREE.Group(); g.name = n; root.add(g); return g; };
  const finish = g => g.scale(0.01, 0.01, 0.01);              // cm -> m
  let seed = 0;
  const add = (parent, name, geo, grain, mat = wood) => {
    const o = [(++seed * 37.3) % 100, (seed * 14.7) % 40];
    woodMap(geo, grain, o, FRAME_TILE, M.edgeGlaze);
    const m = new THREE.Mesh(finish(geo), mat); m.name = name; m.castShadow = m.receiveShadow = true; parent.add(m); return m;
  };
  const sides = [['left', -1], ['right', 1]];
  const span = (s, a, b) => s > 0 ? [a, b] : [-b, -a];        // mirrored x-interval

  // ---- top with crown profile --------------------------------------------------------------
  {
    const T = P.top, prof = [], r = T.edgeRadius, [ce, cy] = T.coveEnd, f = T.filletRadius;
    for (let i = 0; i <= 4; i++) { const t = i / 4 * Math.PI / 2; prof.push([r * (1 - Math.sin(t)), r * (1 - Math.cos(t))]); }
    for (let i = 0; i <= 3; i++) { const t = i / 3 * Math.PI / 4; prof.push([r * (1 - Math.cos(t)), T.bandHeight - r * 0.7 + r * Math.sin(t)]); }
    const a = prof.at(-1), l = Math.hypot(ce - a[0], cy - a[1]);
    for (let i = 1; i <= 8; i++) { const t = i / 8, sag = T.coveSag * 4 * t * (1 - t);   // hollow of the cove
      prof.push([a[0] + (ce - a[0]) * t + sag * (cy - a[1]) / l, a[1] + (cy - a[1]) * t - sag * (ce - a[0]) / l]); }
    for (let i = 0; i <= 3; i++) { const t = i / 3 * Math.PI / 2; prof.push([ce + f * (1 - Math.cos(t)), T.thickness - f + f * Math.sin(t)]); }
    const w = P.width / 2, lv = prof.map(([d, h]) => ({ y: y(h), pts: outline([[-w + d, back], [-w + d, z(depth) - d], [w - d, z(depth) - d], [w - d, back]]) }));
    const g = group('Top');
    add(g, 'Top board', loft(lv, { capBottom: false, smooth: 0.88 }), X);
    const e = lv.at(-1).pts, u = outline([[e[0][0], back], [e[0][0], z(depth) - prof.at(-1)[0]], [-e[0][0], z(depth) - prof.at(-1)[0]], [-e[0][0], back]]);
    const under = loft([{ y: y(topY) + 0.01, pts: u }, { y: y(topY), pts: u }], { capTop: false });
    add(g, 'Top underside', under, X, dark);
  }

  // ---- posts with grooved, curved feet ------------------------------------------------------
  {
    const F = P.foot, g = group('Posts'), R = P.post.radius, fh = H - F.grooveY;
    // rectangle [x0,x1]x[d0,d1] reduced by e all round and by tx/tz on its two inner faces
    const rect = (s, front, e, tx = 0, tz = 0) => {
      const [x0, x1] = s > 0 ? [xi + tx + e, xo - e] : [-xo + e, -xi - tx - e];
      const d0 = (front ? frontPostBack + tz : 0) + e, d1 = (front ? postFront : rearPostFront - tz) - e, r = Math.max(0.05, R - e * 0.5);
      return outline([[x0, z(d0), r], [x0, z(d1), r], [x1, z(d1), r], [x1, z(d0), r]]);
    };
    const footLevels = (s, front) => { const L = [], gh = F.grooveHeight, tw = F.taperX * P.post.width, td = F.taperZ * P.post.depth;
      const put = (d, e, t = 0) => L.push({ y: y(d), pts: rect(s, front, e, tw * t, td * t) });
      put(F.grooveY - gh / 2, 0); put(F.grooveY - gh * 0.12, F.grooveDepth); put(F.grooveY + gh * 0.12, F.grooveDepth); put(F.grooveY + gh / 2, 0);
      for (const [t, k] of F.curve) put(F.grooveY + t * fh, 0, k);
      put(H - F.bottomChamfer * 0.5, F.bottomChamfer * 0.3, 0.99); put(H, F.bottomChamfer, 1); return L; };
    for (const [n, s] of sides) {
      add(g, `Front post ${n}`, loft([{ y: y(topY), pts: rect(s, true, 0) }, ...footLevels(s, true)]), Y);
      add(g, `Rear post ${n} lower`, loft([{ y: y(panelBottom), pts: rect(s, false, 0) }, ...footLevels(s, false)]), Y);
      // rebated (L-shaped) section that receives the back panels
      const xb = backHalf, zb = z(backFront);
      const c = s > 0 ? [[xi, zb], [xi, z(rearPostFront), R], [xo, z(rearPostFront), R], [xo, back, R], [xb, back], [xb, zb]]
                      : [[-xo, back, R], [-xo, z(rearPostFront), R], [-xi, z(rearPostFront), R], [-xi, zb], [-xb, zb], [-xb, back]];
      seed--;                                                  // same grain offset as the lower part
      add(g, `Rear post ${n}`, loft([{ y: y(topY), pts: outline(c) }, { y: y(panelBottom), pts: outline(c) }]), Y);
    }
  }

  // ---- rails and cleats under the top --------------------------------------------------------
  const sideRails = {};                                        // key -> [top, bottom]
  {
    const T = P.topRail, g = group('Top rails'), f1 = postFront - P.shelves.lipRecess;
    add(g, 'Front top rail', box(-xi, xi, y(topY + T.frontHeight), y(topY), z(f1 - T.thickness), z(f1), 0.12), X);
    add(g, 'Rear top rail', box(-xi, xi, y(topY + T.rearHeight), y(topY), z(backFront), z(backFront + T.thickness), 0.12), X);
    sideRails.top = [topY, topY + T.sideHeight];
    const C = P.cleat, head = [[0.001, 0.10], [0.38, 0.10], [0.62, 0.17], [0.88, 0.15], [1, 0.04], [1, 0]]
      .map(([a, b]) => new THREE.Vector2(a * C.screwRadius, b)).reverse();   // bottom-up = outward faces
    const headG = finish(new THREE.LatheGeometry(head, 24).rotateZ(-Math.PI / 2));   // axis +X
    const crossG = [[0.36, 0.09], [0.09, 0.36]].map(([a, b]) => finish(new THREE.BoxGeometry(0.03, a, b).translate(0.105, 0, 0)));
    for (const [n, s] of sides) {
      const x0 = railIn - C.thickness, [a, b] = span(s, x0, railIn);
      add(g, `Cleat ${n}`, box(a, b, y(topY + C.height), y(topY), z(rearPostFront), z(frontPostBack), 0.1), Z);
      for (const d of [rearPostFront + C.screwInset, frontPostBack - C.screwInset]) {
        const sc = new THREE.Group(); sc.name = `Cleat screw ${n}`;
        sc.add(new THREE.Mesh(headG, brass), ...crossG.map(q => new THREE.Mesh(q, slot)));
        sc.position.set(s * x0 / 100, y(topY + C.height / 2) / 100, z(d) / 100); if (s > 0) sc.rotation.y = Math.PI; g.add(sc);
      }
    }
  }

  // ---- side rails and X braces ----------------------------------------------------------------
  {
    const S = P.sideRail, B = P.brace, g = group('Side frames');
    for (const i of S.atShelves) sideRails[i] = [shelfY[i] - S.aboveShelf, shelfY[i] - S.aboveShelf + S.height];
    const zb = z(rearPostFront), zf = z(frontPostBack), w = B.cutWidth, r = B.radius;
    for (const [n, s] of sides) {
      const [a, b] = span(s, railIn, railOut);
      for (const [k, [t, u]] of Object.entries(sideRails)) add(g, `Side rail ${n} ${k}`, box(a, b, y(u), y(t), zb, zf, S.radius), Z);
      for (const [up, lo] of B.bays) {
        const yt = y(sideRails[up][1]) + r, yb = y(sideRails[lo][0]) - r;    // ends sink by the edge radius
        const hit = (p, q, u, v) => { const d1 = [q[0] - p[0], q[1] - p[1]], d2 = [v[0] - u[0], v[1] - u[1]];
          const t = ((u[0] - p[0]) * d2[1] - (u[1] - p[1]) * d2[0]) / (d1[0] * d2[1] - d1[1] * d2[0]); return [p[0] + d1[0] * t, p[1] + d1[1] * t]; };
        const m1 = [[zb, yt], [zf - w, yb]], m2 = [[zb + w, yt], [zf, yb]], l1 = [[zf - w, yt], [zb, yb]], l2 = [[zf, yt], [zb + w, yb]];
        const pieces = { 'brace': [m1[0], m1[1], m2[1], m2[0]],
          'counter-brace upper': [l1[0], hit(...l1, ...m2), hit(...l2, ...m2), l2[0]],
          'counter-brace lower': [hit(...l1, ...m1), l1[1], l2[1], hit(...l2, ...m1)] };
        for (const [k, poly] of Object.entries(pieces)) {
          const q = poly.map(([zz, yy]) => [-zz, yy]);         // basis (-Z, Y, X)
          let ar = 0; q.forEach((c, i) => { const e = q[(i + 1) % 4]; ar += c[0] * e[1] - e[0] * c[1]; }); if (ar < 0) q.reverse();
          const dir = k === 'brace' ? new THREE.Vector3(0, yb - yt, zf - w - zb) : new THREE.Vector3(0, yb - yt, zb - zf + w);
          add(g, `X ${k} ${n} ${up}-${lo}`, prism(q, a, b, r, neg(Z), Y, X), dir);
        }
      }
    }
  }

  // ---- shelves: notched board + thicker front lip ----------------------------------------------
  {
    const S = P.shelves, c = S.clearance, xe = railIn - c, lf = postFront - S.lipRecess, lb = lf - S.lipDepth;
    shelfY.forEach((t, i) => { const g = group(`Shelf ${i + 1}`);
      const d0 = backFront, d1 = rearPostFront + c, d2 = frontPostBack - c, d3 = lb, xn = xi - c;
      const o = [[-xn, d0], [xn, d0], [xn, d1], [xe, d1], [xe, d2], [xn, d2], [xn, d3], [-xn, d3], [-xn, d2], [-xe, d2], [-xe, d1], [-xn, d1]]
        .map(([px, d]) => [px, -z(d)]).reverse();              // basis (X, -Z, Y)
      const [faces, edges] = splitHorizontal(prism(o, y(t + S.boardThickness), y(t), 0.05, X, neg(Z), Y, 1));
      add(g, `Shelf board ${i + 1}`, faces, X, dark);
      add(g, `Shelf board edges ${i + 1}`, edges, Z);              // cut ends keep the frame tone
      add(g, `Shelf lip ${i + 1}`, box(-xi, xi, y(t + S.lipHeight), y(t), z(lb), z(lf), S.lipRadius, 3), X);
    });
  }

  // ---- back panels and their screws --------------------------------------------------------------
  {
    const B = P.back, g = group('Back'), seams = [topY, ...shelfY.slice(0, -1).map(t => t + B.seamBelowShelfTop), panelBottom];
    const sg = finish(new THREE.LatheGeometry([[0.001, 0.006], [0.4, 0.008], [0.5, 0.8 * B.screwProud], [0.85, B.screwProud], [1, 0.25 * B.screwProud], [1, -0.03]]
      .map(([a, b]) => new THREE.Vector2(a * B.screwRadius, b)).reverse(), 20).rotateX(-Math.PI / 2)); // axis -Z
    const screw = (sx, d) => { const m = new THREE.Mesh(sg, blackScrew); m.name = 'Back screw'; m.position.set(sx / 100, y(d) / 100, z(B.setback) / 100); g.add(m); };
    // inside faces show another sheet of veneer than the outside faces: [row, flipU, flipV]
    const inner = [[1, 1, 0], [0, 0, 1], [4, 1, 1], [1, 0, 1], [0, 1, 0]];
    for (let i = 0; i + 1 < seams.length; i++) {
      const t = seams[i] + (i ? B.seamGap / 2 : 0), u = seams[i + 1] - B.seamGap / 2, w = backHalf - 0.03, geo =
        prism([[-w, y(u)], [w, y(u)], [w, y(t)], [-w, y(t)]], z(B.setback), z(backFront), 0.03, X, Y, Z, 1);
      const p = geo.attributes.position, n = geo.attributes.normal, uv = new Float32Array(p.count * 2), col = new Float32Array(p.count * 3);
      for (let k = 0; k < p.count; k++) { const [row, fu, fv] = n.getZ(k) > 0.5 ? inner[i % 5] : [i, 0, 0];
        let a = 0.5 + p.getX(k) / (2 * w) * 0.998, b = 0.002 + 0.996 * (y(t) - p.getY(k)) / (u - t);
        if (fu) a = 1 - a; if (fv) b = 1 - b; uv[k * 2] = a; uv[k * 2 + 1] = (row + b) / rows;
        col.fill(Math.abs(n.getZ(k)) > 0.99 ? 1 : 0.18, k * 3, k * 3 + 3); }                  // dark joint lines
      geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); geo.setAttribute('color', new THREE.BufferAttribute(col, 3));
      const m = new THREE.Mesh(finish(geo), ply); m.name = `Back panel ${i + 1}`; m.castShadow = m.receiveShadow = true; g.add(m);
      for (const f of B.sideScrews) for (const s of [-1, 1]) screw(s * (backHalf - B.screwEdge), t + f * (u - t));
      for (const f of i ? [0.5] : B.topScrews) screw((f * 2 - 1) * backHalf, t + 0.55);
      if (i + 2 === seams.length) for (const f of B.bottomScrews) screw((f * 2 - 1) * backHalf, u - 0.55);
    }
  }
  return root;
}
