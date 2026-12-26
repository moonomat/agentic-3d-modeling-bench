import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { V, clamp, smooth, table, spread, curve2, noise, grid, lathe, bevelCyl, roundRect, tube, outlineNormals, insetOutline, plateX, boxUV, stitches } from './geom.js';
import { leatherMaps, plasticMaps } from './textures.js';

const DEG = Math.PI / 180;
const move = (g, x, y, z) => g.translate(x, y, z);
const mirrorX = (g) => { const h = g.clone().scale(-1, 1, 1), a = h.index.array; for (let i = 0; i < a.length; i += 3) { const t = a[i]; a[i] = a[i + 1]; a[i + 1] = t; } h.computeVertexNormals(); return h; };
const both = (g) => [g, mirrorX(g)];

// ------------------------------------------------------------------ upholstery
// Sewn pad: a front-to-back profile swept across the chair. The centre profile
// blends into the edge profile, two V-shaped seams split it into three panels and
// the edge turns over a stitched band.
function pad(p, NS = 84) {
  const C = curve2(p.centre), E = curve2(p.edge), seam = spread(p.seamX), crown = spread(p.crown);
  const width = (s) => p.halfWidth - p.taper[0] * smooth(.19, .05, s) - p.taper[1] * smooth(.86, 1, s);
  const nrm = (c, s) => { const t = c.getTangentAt(clamp(s, 0, 1)); return V(0, -t.z, t.y); };  // outward
  const top = (s, x) => {
    const hw = width(s), cr = crown(s), t = Math.min(1, Math.abs(x) / hw), sx = seam(s), d = Math.abs(x) - sx, ends = smooth(0, .06, s) * smooth(1, .94, s);
    const b = 1 - cr * t * t - (1 - cr) * Math.pow(t, p.pow);
    const q = E.getPointAt(s).lerp(C.getPointAt(s), b), n = nrm(E, s).lerp(nrm(C, s), b).normalize();
    let o = -p.seamDepth * Math.exp(-Math.abs(d) / .32) * (1 - .6 * smooth(.9, 1, t));
    if (d < 0) o += p.panelRaise * (1 - Math.exp(d / 1.4));
    else if (p.lobe) o += p.lobe * Math.sin(Math.PI * clamp(d / (hw - sx), 0, 1));
    // soft leather: broad unevenness plus short puckers running off the seams and the edge
    o += .10 * noise(x * .16 + 3, s * 7, p.halfWidth) * ends;
    o += .09 * noise(x * .12, s * 34, 5) * ends * (Math.exp(-Math.abs(d) / 1.6) * .6 + Math.exp(-(hw - Math.abs(x)) / 1.8));
    if (p.scallop) o += p.scallop * Math.sin(x * 1.9 + noise(x * .4) * 2) * smooth(.32, .2, s) * smooth(.05, .14, s);
    return V(x, q.y + n.y * o, q.z + n.z * o);
  };
  const band = (s, off, dx, side) => { const q = E.getPointAt(s).addScaledVector(nrm(E, s), -off); q.x = side * (width(s) + dx); return q; };
  const w = p.band, edgeCols = p.layered ? [[.10, .10], [.3, .2], [.5, .16], [.62, .08], [.8, .14], [1.05, .14], [1.14, -.06], [1.22, .12], [1.4, .2], [w - .25, .18], [w - .05, .05], [w, -.25], [w, -p.under]] : [[.10, .10], [.3, .2], [.5, .16], [.62, .08], [.8, .14], [w - .2, .14], [w - .05, .02], [w, -.25], [w, -p.under]];
  const segA = [0, .15, .3, .45, .58, .7, .8, .87, .92, .955, .98, .99, 1], segB = [.012, .03, .06, .1, .17, .27, .4, .53, .65, .76, .85, .91, .955, .98, 1];
  const rows = [];
  for (let i = 0; i <= NS; i++) {
    const s = i / NS, hw = width(s), sx = seam(s), half = [...segA.map((k) => k * sx), ...segB.map((k) => sx + k * (hw - sx))];
    const R = half.slice(1).map((x) => top(s, x)).concat(edgeCols.map(([o, d]) => band(s, o, d, 1)));
    const L = half.slice(1).map((x) => top(s, -x)).concat(edgeCols.map(([o, d]) => band(s, o, d, -1)));
    rows.push([...L.reverse(), top(s, 0), ...R]);
  }
  const line = (fn, up, s0 = .05, s1 = .95) => { const P = [], U = []; for (let i = 0; i <= 80; i++) { const s = s0 + (s1 - s0) * i / 80; P.push(fn(s)); U.push(up(s)); } return [P, U]; };
  const rowsOf = [];
  for (const m of [1, -1]) {
    rowsOf.push(line((s) => top(s, m * (width(s) - .45)), (s) => nrm(E, s).multiplyScalar(.6).add(V(m * .8, 0, 0))));
    rowsOf.push(line((s) => band(s, w - .42, .14, m), () => V(m, 0, 0)));
  }
  if (p.layered) for (const m of [1, -1]) rowsOf.push(line((s) => band(s, .72, .14, m), () => V(m, 0, 0)));
  // dark thread line at the bottom of each seam
  const seams = [1, -1].map((m) => grid(Array.from({ length: NS + 1 }, (_, i) => { const s = i / NS, sx = seam(s), n = nrm(C, s); return [-.07, -.03, .03, .07].map((d, k) => top(s, m * (sx + d)).addScaledVector(n, k % 3 ? .06 : -.02)); })));
  return { geo: grid(rows), stitchRows: rowsOf, seams };
}

function backShell(b) {
  const hw = table(b.halfWidth), zr = table(b.rearZ), zf = table(b.frontZ), W = 23;
  // outline in XY, half then mirrored, walking from bottom centre to top centre
  const yb = (x) => b.bottomY[0] + (b.bottomY[1] - b.bottomY[0]) * (x / W) ** 2, yt = (x) => b.topY[0] + (b.topY[1] - b.topY[0]) * (x / W) ** 2;
  const half = [], cb = b.cornerBottom, ct = b.cornerTop, xb = hw(yb(W) + cb) - cb, xt = hw(b.topY[1]) - ct;
  for (let i = 0; i <= 26; i++) { const x = xb * i / 26; half.push([x, yb(x)]); }
  for (let i = 1; i <= 7; i++) { const a = i / 8 * Math.PI / 2; half.push([xb + cb * Math.sin(a), yb(xb) + cb * (1 - Math.cos(a))]); }
  const y0 = yb(xb) + cb, y1 = yt(xt) - ct;
  for (let i = 0; i <= 60; i++) { const y = y0 + (y1 - y0) * i / 60; half.push([hw(y), y]); }
  for (let i = 1; i <= 5; i++) { const a = i / 6 * Math.PI / 2; half.push([xt + (hw(y1) - xt) * Math.cos(a), y1 + ct * Math.sin(a)]); }
  for (let i = 0; i <= 24; i++) { const x = xt * (1 - i / 24); half.push([x, yt(x)]); }
  const out = half.concat(half.slice(1, -1).reverse().map(([x, y]) => [-x, y])), nrm = outlineNormals(out), c = [0, 63];
  // deep insets shrink about the centre so rounded corners never fold over
  const cy = (b.topY[0] + b.bottomY[0]) / 2, Hy = (b.topY[0] - b.bottomY[0]) / 2, inset = (d) => d < .5 ? insetOutline(out, d, nrm) : out.map(([x, y]) => [x * (1 - d / 23.2), cy + (y - cy) * (1 - d / Hy)]);
  const ring = (d, z) => inset(d).map(([x, y]) => V(x, y, z(y, x)));
  const r = b.edgeR, rows = [];
  rows.push(ring(5, (y) => zf(y))); rows.push(ring(.6, (y) => zf(y))); rows.push(ring(.15, (y) => zf(y) - .15)); rows.push(ring(0, (y) => zf(y) - .5));
  for (const k of [.12, .3, .5, .7, .88]) rows.push(ring(-.18 * Math.sin(Math.PI * k), (y) => zf(y) - .5 + (zr(y) + r - zf(y) + .5) * k));
  rows.push(ring(0, (y) => zr(y) + r)); rows.push(ring(r * .3, (y) => zr(y) + r * .3)); rows.push(ring(r, (y) => zr(y)));
  const si = b.stitchInset, ym = (b.topY[0] + b.bottomY[0]) / 2, yh = (b.topY[0] - b.bottomY[0]) / 2 - si, xh = 22;
  const pil = (x, y) => { const f = (t) => 1 - Math.min(1, Math.abs(t)) ** 3.5; return b.rearBulge * f(x / xh) * f((y - ym) / yh); };
  rows.push(ring(si - .18, (y) => zr(y) - .02)); rows.push(ring(si, (y) => zr(y) + .1)); rows.push(ring(si + .25, (y) => zr(y) - .08));
  const inn = inset(2.2); rows.push(inn.map(([x, y]) => V(x, y, zr(y) - pil(x, y))));
  for (const k of [.93, .85, .76, .66, .55, .43, .3, .17, .06]) rows.push(inn.map(([x, y]) => {
    const X = c[0] + (x - c[0]) * k, Y = c[1] + (y - c[1]) * k;
    return V(X, Y, zr(Y) - pil(X, Y) + .05 * noise(X * .15, Y * .15, 9));
  }));
  const geo = grid(rows, { closeCols: true, capStart: true, capEnd: true, solid: true });
  // stitch rows: rear perimeter and the front seam of the side panels
  const rear = ring(si, (y) => zr(y) + .07); rear.push(rear[0].clone());
  const st = [[rear, rear.map(() => V(0, 0, -1))]];
  for (const m of [1, -1]) {
    const f = half.filter(([, y]) => y > 45 && y < b.topY[1] - .3).filter(([x]) => x > 20).map(([x, y]) => V(m * (x + .02), y, zf(y) - 1.0));
    st.push([f, f.map(() => V(m, 0, 0))]);
  }
  // zipper: runs round the bottom, up both sides to zipTopY, on the edge face
  const n = out.length, zp = [], zu = [];
  const order = [...Array(n).keys()].map((i) => (i + Math.floor(n / 2)) % n).filter((i) => out[i][1] < b.zipTopY);
  for (const i of order) { const [x, y] = out[i]; const k = smooth(b.bottomY[0] + .8, b.bottomY[0] + 7, y), q = b.zipInset[0] + (b.zipInset[1] - b.zipInset[0]) * k, h = .1 * k - .02; zp.push(V(x + nrm[i][0] * h, y + nrm[i][1] * h, zr(y) + q - .1 * (1 - k))); zu.push(V(nrm[i][0], nrm[i][1], -1.3 * (1 - k)).normalize()); }
  const zipDir = (i) => zp[Math.min(i + 1, zp.length - 1)].clone().sub(zp[Math.max(i - 1, 0)]).cross(zu[i]).normalize();
  const tape = grid(zp.map((p, i) => [[-.5, -.1], [-.42, .03], [.42, .03], [.5, -.1]].map(([z, h]) => p.clone().addScaledVector(zu[i], h).addScaledVector(zipDir(i), z))));
  const teeth = stitches(zp.map((p, i) => p.clone().addScaledVector(zu[i], .07)), zu, { pitch: .3, length: .17, r: .2 });
  const pulls = [.95, -.75].map((x) => { const g = grid([-.07, .07].map((h) => roundRect(.42, .2, .19, 5, 0).map(([u, v]) => V(x + u, b.bottomY[0] + .12 + v, zr(b.bottomY[0]) - .12 + h + v * .5))), { closeCols: true, capStart: true, capEnd: true, solid: true }); return g; });
  const tapeFix = tape; tapeFix.computeVertexNormals();
  return { geo, stitchRows: st, zipper: [tapeFix, teeth, ...pulls] };
}

function seatBox(b) {
  const c = curve2(b.outline, true), N = 150, out = c.getSpacedPoints(N).slice(0, N).map((p) => [p.z, p.y]), nrm = outlineNormals(out), H = b.halfWidth, r = b.edgeR;
  const ctr = [3.5, 42.5], sag = (x, y) => b.bottomSag * Math.max(0, 1 - (x / H) ** 2) * smooth(42.5, 39.8, y);
  const at = (d, x) => insetOutline(out, d, nrm).map(([z, y]) => V(x, y - sag(x, y), z));
  const capRing = (k, m) => insetOutline(out, 1.4, nrm).map(([z, y]) => V(m * (H + b.sideBulge * (1 - k * k)), ctr[1] + (y - ctr[1]) * k, ctr[0] + (z - ctr[0]) * k));
  const rows = [];
  const side = (m) => [...[.1, .4, .7, .92].map((k) => capRing(k, m)), at(1.4, m * H), at(b.stitchInset + .15, m * (H - .02)), at(b.stitchInset, m * (H - .12)), at(b.stitchInset - .2, m * (H - .02)), at(r * .3, m * (H - r * .3)), at(0, m * (H - r))];
  rows.push(...side(1)); for (let i = 1; i < 16; i++) rows.push(at(0, (H - r) * (1 - i / 8))); rows.push(...side(-1).reverse());
  const geo = grid(rows, { closeCols: true, capStart: true, capEnd: true, solid: true });
  const st = []; const ins = insetOutline(out, b.stitchInset, nrm);
  for (const m of [1, -1]) { const p = ins.filter((q, i) => out[i][1] > 40.6 && (out[i][0] > 21 || out[i][1] > 44) ).filter(([z]) => z > -14).sort((a, e) => Math.atan2(a[1] - 41, a[0] - 8) - Math.atan2(e[1] - 41, e[0] - 8)).map(([z, y]) => V(m * (H - .08), y, z)); st.push([p, p.map(() => V(m, 0, 0))]); }
  // black dust cover stapled under the seat
  const low = table(out.filter((q) => q[1] < 40.2 && q[0] < 22).map((q) => [q[0], q[1]])), rowsC = [];
  for (let i = 0; i <= 30; i++) { const z = -15.6 + 35 * i / 30; rowsC.push(Array.from({ length: 33 }, (_, j) => { const t = j / 16 - 1, x = t * (H - .15), e = Math.abs(t) > .97 ? .25 : 0; return V(x, low(z) - sag(x, low(z)) - .12 + e + .05 * noise(x * .5, z * .5, 2), z); })); }
  return { geo, stitchRows: st, cover: grid(rowsC, { flip: true }) };
}

// ------------------------------------------------------------------ armrests (left side, mirrored)
function armrest(a, X) {
  const ST = (arr) => { const c = arr[0].length ? curve2(arr) : null; return (u) => c.getPoint(u); };
  const O = ST(a.outer), I = ST(a.inner), ins = spread(a.insetOuter), wd = spread(a.width), N = 96, rows = [];
  const section = (u, shrink) => {
    const o = O(u), i = I(u), mid = o.clone().add(i).multiplyScalar(.5), v = o.clone().sub(i), t = v.length() / 2; v.normalize();
    const xo = X - ins(u), hx = wd(u) / 2; mid.x = xo - hx;
    return roundRect(Math.max(.05, hx - shrink), Math.max(.05, t - shrink), a.cornerR, 4, 3).map(([p, q]) => mid.clone().add(V(p, 0, 0)).addScaledVector(v, q));
  };
  const ends = (u, dir) => { const e = O(u).sub(I(u)).normalize(), d = V(0, -e.z, e.y).multiplyScalar(dir); return [[.42, .32], [.2, .24], [.06, .12]].map(([s, k]) => section(u, s).map((p) => p.addScaledVector(d, k))); };
  const tan0 = O(.01).sub(O(0)), d0 = O(0).sub(I(0)); const sgn = V(0, -d0.z, d0.y).dot(tan0) > 0 ? -1 : 1;
  rows.push(...ends(0, sgn)); for (let i = 0; i <= N; i++) rows.push(section(i / N, 0)); rows.push(...ends(1, -sgn).reverse());
  const strap = grid(rows, { closeCols: true, capStart: true, capEnd: true, solid: true });
  const po = curve2(a.plate.outline, true).getSpacedPoints(200).slice(0, 200).map((p) => [p.z, p.y]), px = X - a.plate.inset;
  const plate = plateX(po, px - a.plate.thickness, px, a.plate.bevel);
  const rivets = a.rivets.at.map(([z, y]) => { const { r, h } = a.rivets; return move(lathe([[0, h], [r * .6, h], [r - .12, h * .85], [r - .03, h * .5], [r, 0], [r, -.1]].reverse(), 32).rotateZ(-Math.PI / 2), px, y, z); });
  // padded top
  const s = a.pad.s, bt = curve2(s.map((q) => [q[0], q[1]])), tp = curve2(s.map((q) => [q[2], q[3]])), w = spread(s.map((q) => q[4])), cx = X - a.width[12] / 2 + .05, M = 34, pr = [];
  for (let i = 0; i <= 72; i++) {
    const u = i / 72, b = bt.getPoint(u), t = tp.getPoint(u), up = t.clone().sub(b);
    pr.push(Array.from({ length: M }, (_, j) => {
      const g = j / M * 2 * Math.PI, cs = Math.cos(g), sn = Math.sin(g), px2 = Math.sign(cs) * Math.abs(cs) ** (sn > 0 ? .8 : .5) * w(u);
      const k = sn >= 0 ? .28 + .72 * sn ** .85 : .28 * (1 - Math.abs(sn) ** .6);
      const q = b.clone().addScaledVector(up, k - .02); q.x = cx + px2; q.y += .04 * noise(q.x * .4, q.z * .35, 4) * Math.max(0, sn); return q;
    }));
  }
  const cushion = grid(pr, { closeCols: true, capStart: true, capEnd: true, solid: true });
  return { strap, plate, rivets, cushion };
}

// ------------------------------------------------------------------ base, column, controls
function baseLeg(b) {
  const L = b.stemRadius + b.tipOverhang, rows = [], M = [0, .02, .05, .1, .2, .35, .5, .65, .8, .9, .94, .965, .982, .993, 1];
  const lin = (p, t) => p[0] + (p[1] - p[0]) * t;
  for (const t of M) {
    const z = 2.5 + (L - 2.5) * t, d = L - z, round = d < 2.0 ? Math.sqrt(Math.max(0, 1 - (1 - d / 2.0) ** 2)) : 1;
    const y0 = lin(b.bottomY, t), y1 = y0 + (lin(b.topY, t) - y0) * (.62 + .38 * round), hw = b.halfWidth[1] + (b.halfWidth[0] - b.halfWidth[1]) * Math.max(0, 1 - t * 1.6) ** 1.6;
    const w = hw * (.5 + .5 * round), h = y1 - y0;
    // drafted section: wide flat foot, rounded crown
    const S = []; for (let i = 0; i <= 14; i++) { const a = i / 14 * Math.PI, c = Math.cos(a), s = Math.sin(a); S.push([w * .80 * Math.sign(c) * Math.abs(c) ** .7, y0 + h * .58 + h * .42 * s ** .8]); }
    S.push([-w * .9, y0 + h * .32], [-w * .98, y0 + .25], [-w * .9, y0], [-w * .3, y0], [w * .3, y0], [w * .9, y0], [w * .98, y0 + .25], [w * .9, y0 + h * .32]);
    rows.push(S.map(([x, y]) => V(x, y, z)));
  }
  return grid(rows, { closeCols: true, capStart: true, capEnd: true, solid: true });
}
function caster(c) {
  const { wheelR: R, wheelW: w, gap, trail, hoodR: h } = c, wheels = [], body = [];
  for (const m of [1, -1]) {
    const x0 = gap / 2, W = lathe([[R * .5, x0], [R - .15, x0], [R - .04, x0 + .06], [R, x0 + .2], [R, x0 + w - .35], [R - .08, x0 + w - .14], [R - .3, x0 + w], [R * .6, x0 + w + .13], [R * .25, x0 + w + .18], [0, x0 + w + .19]], 44).rotateZ(-Math.PI / 2);
    wheels.push(move(m > 0 ? W : mirrorX(W), 0, R, trail));
  }
  body.push(lathe([[0, c.hoodBottom], [h * .55, c.hoodBottom + .05], [h * .86, c.hoodBottom + .3], [h, c.hoodBottom + .9], [h, c.hoodTop - .25], [h - .07, c.hoodTop - .07], [h - .25, c.hoodTop], [c.neckR, c.hoodTop + .02]], 40));
  body.push(bevelCyl(c.neckR, c.neckR, c.hoodTop - .1, c.hoodTop + .6, .05, 24));
  // fender web between the wheels, closing over their top
  const arc = []; for (let i = 0; i <= 26; i++) { const a = (-15 + 200 * i / 26) * DEG; arc.push([trail + (R + .08) * Math.cos(a), R + (R + .08) * Math.sin(a)]); } arc.push([trail - 1.9, R - .9], [trail, R - .6]);
  body.push(plateX(arc, -gap / 2 - .16, gap / 2 + .16, .1));
  body.push(bevelCyl(.45, .45, -gap, gap, .05, 16).rotateZ(Math.PI / 2).translate(0, R, trail));
  return { wheels, body };
}

export function buildChair(P, mats) {
  const parts = [], S = [], lift = P.lift, put = (name, mat, geos) => parts.push({ name, mat, geos: [geos].flat() });
  const zo = P.seatOffsetZ, up = (g) => move(g, 0, lift, zo), upA = (g) => move(g, 0, lift, 0);
  const stitch = (rows) => rows.map(([p, u]) => stitches(p, u, P.stitch));

  // --- upholstery
  const bk = backShell(P.back), sb = seatBox(P.seatBox);
  put('Back_Shell', 'leather', up(bk.geo)); put('Back_Zipper', 'zipper', bk.zipper.map(up));
  put('Seat_Box', 'leather', up(sb.geo)); put('Seat_Dust_Cover', 'cambric', up(sb.cover));
  S.push(...stitch(bk.stitchRows), ...stitch(sb.stitchRows));
  for (const [n, k] of [['Headrest_Pad', 'headrest'], ['Back_Lumbar_Pad', 'backCushion'], ['Seat_Rear_Pad', 'seatRear'], ['Seat_Front_Roll', 'seatFront']]) {
    const q = pad(P[k]); put(n, 'leather', up(q.geo)); S.push(...stitch(q.stitchRows), ...q.seams);
  }
  put('Upholstery_Stitching', 'thread', S.map(up));

  // --- armrests
  const ar = armrest(P.arm, P.armOuterX);
  for (const [side, f] of [['L', (g) => g], ['R', mirrorX]]) {
    put(`Armrest_${side}_Frame`, 'plastic', [ar.strap, ar.plate].map((g) => up(f(g.clone()))));
    put(`Armrest_${side}_Bolt_Caps`, 'plastic', ar.rivets.map((g) => up(f(g.clone()))));
    put(`Armrest_${side}_Pad`, 'leather', up(f(ar.cushion.clone())));
  }

  // --- base with casters
  const legs = [], wh = [], bd = [], leg = baseLeg(P.base), cs = caster(P.caster), n = P.base.legs;
  for (let i = 0; i < n; i++) {
    const a = P.base.rotation * DEG + i * 2 * Math.PI / n, R = P.base.stemRadius, h = P.caster.headings[i % P.caster.headings.length] * DEG;
    legs.push(leg.clone().rotateY(a));
    const at = (g) => g.clone().rotateY(h).translate(R * Math.sin(a), 0, R * Math.cos(a));
    wh.push(...cs.wheels.map(at)); bd.push(...cs.body.map(at));
  }
  put('Base_Star', 'plastic', [...legs, lathe(P.base.hub, 64)]); put('Caster_Housings', 'caster', bd); put('Caster_Wheels', 'caster', wh);

  // --- gas lift: chrome keeps `liftChromeShare` of the travel, sleeve telescopes the rest
  const c = P.column, sl = lift * (1 - P.liftChromeShare), y1 = c.upper.y[1] + sl;
  put('Column_Lower_Sleeve', 'plastic', lathe([[c.upper.r[0] + .12, c.lower.y[1] - 1.2], [c.upper.r[0] + .12, c.lower.y[1] - .05], [c.upper.r[0] + .2, c.lower.y[1]], [c.lower.r[1] - .12, c.lower.y[1]], [c.lower.r[1], c.lower.y[1] - .12], [c.lower.r[1] + .02, c.lower.y[1] - .4], [c.lower.r[0], c.lower.y[0] + .1], [c.lower.r[0], c.lower.y[0] - .1]].reverse(), 64));
  put('Column_Upper_Sleeve', 'plastic', bevelCyl(c.upper.r[0], c.upper.r[1], c.upper.y[0], y1, .1, 64));
  put('Column_Gas_Lift', 'chrome', bevelCyl(c.chromeR, c.chromeR, c.upper.y[1], c.cone[0][1] + lift + .3, .05, 48));
  put('Column_Mount_Cone', 'painted', upA(lathe(c.cone, 48)));

  // --- tilt mechanism, tension knob, height lever
  const m = P.mechanism, mo = m.outline.map((q) => q), dens = []; mo.forEach((p, i) => { const q = mo[(i + 1) % mo.length], k = Math.max(1, Math.round(Math.hypot(q[0] - p[0], q[1] - p[1]) / .8)); for (let j = 0; j < k; j++) dens.push([p[0] + (q[0] - p[0]) * j / k, p[1] + (q[1] - p[1]) * j / k]); });
  const ear = dens.map(([z, y]) => [z * .96, Math.max(y, 33.75)]);
  put('Tilt_Mechanism', 'painted', [plateX(dens, -m.halfWidth, m.halfWidth, .45), ...both(plateX(ear, m.earX - .28, m.earX, .08)), ...both(plateX([[6, 34.6], [6, 36.5], [-5, 36.5], [-3, 34.6]], m.halfWidth - .6, m.earX - .1, .05))].map(upA));
  put('Mechanism_Bolts', 'bolt', m.bolts.flatMap(([z, y]) => both(move(lathe([[.5, -.4], [.5, .1], [.42, .18], [.26, .18], [.22, .05], [0, .05]], 20).rotateZ(-Math.PI / 2), m.earX, y, z))).map(upA));
  put('Seat_Screws', 'painted', m.screws.flatMap(([z, y]) => both(move(bevelCyl(.75, .75, -.2, .35, .08, 24), 5.2, y, z))).map(upA));
  const k = P.knob, dir = V(0, k.bottom[1] - k.top[1], k.bottom[0] - k.top[0]), len = dir.length(), qn = new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), dir.normalize());
  const orient = (g) => upA(move(g.applyQuaternion(qn), 0, k.top[1], k.top[0])), g0 = len - k.gripLen;
  const rib = (r, y, a) => (r > k.gripR - .02 && y > g0 + .45 && y < len - .2) ? r - .09 * (Math.sin(a * k.ribs) > .35 ? 1 : 0) : r;
  put('Tension_Knob', 'plastic', [orient(bevelCyl(k.shaftR * .96, k.shaftR, 0, g0 + .5, .08, 48)),
    orient(lathe([[k.shaftR, g0 + .1], [k.gripR - .1, g0], [k.gripR + .05, g0 + .1], [k.gripR + .05, g0 + .36], [k.gripR, g0 + .42], [k.gripR, g0 + .5], [k.gripR, len - .5], [k.gripR, len - .25], [k.gripR - .1, len - .08], [k.gripR - .35, len], [0, len]], k.ribs * 6, rib))]);
  const l = P.lever, yB = l.y - l.drop;
  put('Height_Lever_Rod', 'painted', upA(tube([V(l.xIn, l.y - .15, l.z), V((l.xIn + l.xOut) / 2, l.y, l.z), V(l.xOut + l.bendR * 1.4, l.y, l.z), V(l.xOut + l.bendR * .35, l.y - .2, l.z), V(l.xOut - .05, l.y - l.bendR, l.z - .02), V(l.handle[1][1] + .1, yB + 1, l.z - .2), V(l.handle[1][1], yB - .5, l.handle[1][2])], l.rodR, 14)));
  const hy = l.handle, hc = new THREE.CatmullRomCurve3(hy.map((q) => V(q[1], q[0], q[2])), false, 'centripetal'), hx = spread(hy.map((q) => q[3])), hz = spread(hy.map((q) => q[4])), hr = [];
  for (let i = 0; i <= 40; i++) { const u = i / 40, p = hc.getPoint(u); hr.push(roundRect(hx(u), hz(u), Math.min(hx(u), hz(u)) * .85, 5, 2).map(([a, b]) => V(p.x + a, p.y, p.z + b))); }
  put('Height_Lever_Handle', 'plastic', upA(grid(hr, { closeCols: true, capStart: true, capEnd: true, solid: true })));

  // --- to metres, UVs, meshes
  const root = new THREE.Group(); root.name = 'Office_Chair'; let id = 0;
  for (const { name, mat, geos } of parts) {
    const tile = P.materials[mat].tile || 5, gs = geos.map((g) => boxUV(g, tile)), g = gs.length > 1 ? mergeGeometries(gs) : gs[0];
    g.scale(.01, .01, .01); const mesh = new THREE.Mesh(g, mats[mat]); mesh.name = name; root.add(mesh); id++;
  }
  root.updateMatrixWorld(true); return root;
}

export function makeMaterials(P) {
  const lm = leatherMaps(), pm = plasticMaps(), out = {};
  for (const [name, m] of Object.entries(P.materials)) {
    const t = name === 'leather' ? lm : name === 'plastic' ? pm : null;
    const M = new THREE.MeshStandardMaterial({ name, color: m.color, roughness: m.roughness, metalness: m.metalness, side: ['leather', 'cambric', 'zipper'].includes(name) ? THREE.DoubleSide : THREE.FrontSide });
    if (t) { M.normalMap = t.normal; M.normalScale.set(m.grain, m.grain); M.roughnessMap = t.rough; M.metalnessMap = t.rough; if (m.metalness === 0) M.metalness = 0; }
    out[name] = M;
  }
  return out;
}

// Solve lift, seat offset and armrest spacing so the envelope matches params.overall.
export function solveAndBuild(P, mats) {
  let root; const box = new THREE.Box3(), size = V();
  for (let i = 0; i < 5; i++) {
    root = buildChair(P, mats); box.setFromObject(root, true); box.getSize(size).multiplyScalar(100);
    const o = P.overall, e = o ? [o.width - size.x, o.height - size.y, o.depth - size.z] : [0, 0, 0];
    if (Math.max(...e.map(Math.abs)) < 1e-3) break;
    P.armOuterX += e[0] / 2; P.lift += e[1]; P.seatOffsetZ -= e[2];
  }
  return { root, box: box.clone(), size: size.clone() };
}
