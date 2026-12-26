// Parametric mid-back leather office chair. Metres, Y up, front = +Z.
// Heights of the seat/back/arms are given at the reference lift position (lift = 0,
// as photographed) and the whole upper assembly is raised by the gas-lift travel.
import * as THREE from 'three';
import * as G from './geom.mjs';
import { leather, plasticGrain } from './textures.mjs';
const { V, clamp, lerp, smooth, table, path2, roundPoly, loft, lathe, extrudeX, mirrorX, warp, tube, beads, drape, finish, wob, mergeGeometries } = G;

export const DEFAULTS = {
  overall: { width: .576, height: .998, depth: .641 },
  lift: .07,            // gas-lift travel above the photographed position (solved from overall.height)
  depthScale: 1.05,     // fore-aft scale of back/seat/arms behind the column (solved from overall.depth)
  back: { halfW: .2425, bottom: .413, top: .877, corner: .045, bow: .030, rearBulge: .007, lumbarHalfW: .2385 },
  head: { halfW: .2420, topHalfW: .2335, edgeThick: .0145, centreThick: .045, puffC: .0045, puffW: .004, groove: .0065 },
  seat: { halfW: .232, padHalfW: .2355, flapHalfW: .249, bodyBottom: .407, bodyTop: .468, bow: .023, edgeThick: .014 },
  arm: { inner: .239, postW: .049, panelIn: .2365, panelT: .0165, padOver: .0015, boltR: .0092 },
  column: { chromeR: .0140, collarR: .0162, upTop: .0250, upBot: .0275, lowTop: .0340, lowBot: .0362, hubTop: .102, lowTopY: .200, upTopY: .289 },
  base: { legs: 5, tipR: .2992, stemR: .281, topHub: .104, topTip: .077, botHub: .048, botTip: .0445, wHub: .047, fillet: .015, wMid: .043, wTip: .036, angle0: 0 },
  caster: { wheelR: .025, wheelW: .0155, gap: .0135, trail: .022, hoodR: .0168, swivel: [0, -28, -16, 20, 25] },
  knob: { top: [.079, .352], bottom: [.0915, .2735], shaftR: .0222, r: .0288, len: .046, ribs: 44 },
  lever: { rodR: .0034, reach: .208, z: -.036, y: .3555 },
  stitch: { pitch: .0046, len: .0032 },
};

/** Upholstery block: rings of (x,h) stacked along t, mapped to world by map(x,h,t). */
function cushion({ t0, t1, n = 60, nu = 72, hw, top, bot, disp = () => 0, rT = .015, rB = .008, end0 = 0, end1 = 0, shrinkW = 0, shrinkH0 = 0, shrinkH1 = 0, map, crease = 60, dense, seam }) {
  const ts = []; for (let i = 0; i <= n; i++) { const s = i / n; ts.push(lerp(t0, t1, dense ? dense(s) : s)); }
  // extra stations in the rounded ends
  const add = []; for (let k = 0; k <= 8; k++) { const c = 1 - Math.cos(k / 8 * Math.PI / 2); if (end0) add.push(t0 + end0 * c); if (end1) add.push(t1 - end1 * c); }
  const T = [...new Set([...ts.filter(t => t > t0 + end0 && t < t1 - end1), ...add, t0, t1])].sort((a, b) => a - b).filter((t, i, a) => !i || t - a[i - 1] > 1e-6);
  const f = t => { let e = 0, w = 0; if (end0 && t < t0 + end0) { e = 1 - Math.sqrt(Math.max(0, 1 - ((t0 + end0 - t) / end0) ** 2)); w = 0; } if (end1 && t > t1 - end1) { e = 1 - Math.sqrt(Math.max(0, 1 - ((t - t1 + end1) / end1) ** 2)); w = 1; } return [e, w]; };
  const dims = (t, x) => { const [e, w] = f(t), s = w ? shrinkH1 : shrinkH0; return { h: hw(t) - shrinkW * e, a: top(t, x) - s * e, b: bot(t, x) + s * e * .6 }; };
  const topAt = (t, x, off = 0) => { const { h, a } = dims(t, x), hi = h - rT; const d = Math.abs(x) <= hi ? 0 : rT - Math.sqrt(Math.max(0, rT * rT - (Math.abs(x) - hi) ** 2)); return a + disp(x, t) - d + off; };
  const us = [...Array(nu + 1).keys()].map(j => j / nu * 2 - 1);
  const rings = T.map(t => {
    const h = dims(t, 0).h, hi = h - rT, r = [];
    for (const x of seam ? G.seamColumns(seam(t), hi) : us.map(u => u * hi)) r.push(map(x, topAt(t, x), t));
    const side = s => { const tp = topAt(t, s * hi), bt = dims(t, s * (h - rB)).b, q = []; const rt = Math.min(rT, (tp - bt) * .6), rb = Math.min(rB, (tp - bt) * .3);
      for (let k = 1; k <= 6; k++) { const a = k / 6 * Math.PI / 2; q.push([s * (hi + rT * Math.sin(a)), tp - rt * (1 - Math.cos(a))]); }
      q.push([s * h, (tp - rt + bt + rb) / 2]);
      for (let k = 0; k <= 4; k++) { const a = k / 4 * Math.PI / 2; q.push([s * (h - rB * (1 - Math.cos(a))), bt + rb * (1 - Math.sin(a))]); } return q; };
    for (const q of side(1)) r.push(map(q[0], q[1], t));
    for (let j = 1; j < 24; j++) { const x = lerp(h - rB, -h + rB, j / 24); r.push(map(x, dims(t, x).b, t)); }
    for (const q of side(-1).reverse()) r.push(map(q[0], q[1], t));
    return r;
  });
  const nrm = (p, a, b) => b.clone().sub(p).cross(a.clone().sub(p)).normalize();
  return {
    geo: loft(rings, { crease }),
    at(t, x) { const p = map(x, topAt(t, x), t), q = map(x, topAt(t, x, .001), t); return { p, n: q.sub(p).normalize() }; },
    side(t, s, h) { const w = dims(t, 0).h, p = map(s * w, h, t), q = map(s * (w + .001), h, t); return { p, n: q.sub(p).normalize() }; },
  };
}
const seq = (a, b, n, f) => [...Array(n + 1).keys()].map(i => f(lerp(a, b, i / n)));

export function buildChair(user = {}) {
  const P = structuredClone(DEFAULTS); for (const k in user) typeof user[k] === 'object' && !Array.isArray(user[k]) ? Object.assign(P[k], user[k]) : P[k] = user[k];
  const kz = P.depthScale, hwAll = P.overall.width / 2;
  const L = { leather: [], thread: [], cloth: [] };            // upholstery
  // only the part behind the column is stretched (soft transition), the front keeps its measured position
  const zMap = z => z - (kz - 1) * .015 * Math.log1p(Math.exp(-z / .015));
  const zs = g => { const p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, zMap(p.getZ(i))); return g; };
  const parts = {}; const put = (name, mat, geo) => { ((parts[name] ??= {})[mat] ??= []).push(geo); };
  const st = P.stitch, sew = (name, line, o = {}) => put(name, 'thread', zs(beads(line, { ...st, ...o })));

  // ───────────────────────── backrest shell
  const B = P.back;
  const rearZ = table([[.413, -.180], [.446, -.197], [.52, -.206], [.594, -.217], [.668, -.231], [.741, -.249], [.815, -.268], [.851, -.278], [.877, -.284]]);
  const frontZ = table([[.413, -.132], [.48, -.135], [.55, -.138], [.613, -.146], [.668, -.170], [.705, -.184], [.741, -.197], [.778, -.208], [.814, -.213], [.851, -.217], [.877, -.229]]);
  const bow = (x, y) => y - B.bow * (1 - Math.min(1, (x / .24) ** 2)) * (1 - smooth(.41, .52, y)) + .007 * (1 - Math.min(1, (x / .24) ** 2)) * smooth(.80, .88, y);
  const bhw = y => { let h = B.halfW - .004 * smooth(.80, .88, y) - .003 * (1 - smooth(.45, .62, y)); const c = B.corner, d = B.bottom + c - y; if (d > 0) h -= c * (1 - Math.sqrt(Math.max(0, 1 - (d / c) ** 2))); return h; };
  const shell = cushion({
    t0: B.bottom, t1: B.top, n: 60, nu: 40, hw: bhw, rT: .024, rB: .010, end0: .012, end1: .010, shrinkW: .006, shrinkH0: .010, shrinkH1: .008,
    top: (y, x) => -rearZ(y) + B.rearBulge * (1 - Math.min(1, (x / B.halfW) ** 4)) * smooth(.41, .5, y) * (1 - .6 * smooth(.8, .88, y)), bot: y => -frontZ(y),
    disp: (x, y) => .0006 * wob(y / .05, x / .06, 2), map: (x, h, y) => V(x, bow(x, y), -h), dense: s => s < .3 ? s * .7 : .21 + (s - .3) * .79 / .7,
  });
  put('Backrest_shell', 'leather', zs(shell.geo));
  // rear panel seam: stitched down the sides + along the top, zip around the lower part
  const seamX = .2195;
  for (const s of [-1, 1]) {
    sew('Backrest_shell', seq(.865, .545, 60, y => shell.at(y, s * seamX)));
    sew('Backrest_shell', seq(.855, .47, 80, y => shell.side(y, s, -frontZ(y) + .010)));
  }
  sew('Backrest_shell', seq(-seamX, seamX, 60, x => shell.at(.866, x)));
  const zipPath = []; const zy = .4235, zc = .046;
  for (const y of seq(.543, zy + zc, 14, y => y)) zipPath.push([seamX + .003, y]);
  for (let k = 1; k <= 12; k++) { const a = k / 12 * Math.PI / 2; zipPath.push([seamX + .003 - zc * (1 - Math.cos(a)), zy + zc * (1 - Math.sin(a))]); }
  for (let k = 1; k <= 24; k++) zipPath.push([(seamX + .003 - zc) * (1 - k / 24), zy]);
  const zipLine = [...zipPath, ...zipPath.slice(0, -1).reverse().map(p => [-p[0], p[1]])].map(([x, y]) => shell.at(y, x));
  const tape = zipLine.map(q => q.p.clone().addScaledVector(q.n, -.0006));
  put('Zip', 'cloth', zs(warp(tube(tape, .0030, 8, false, 160), () => { }, 80)));
  put('Zip', 'metalBlack', zs(beads(zipLine, { pitch: .0019, len: .0012, wid: .0034, hgt: .0011, lift: .0019, side: .0007 })));
  for (const s of [-1, 1]) { // two sliders with ring pulls, meeting at the centre
    const q = shell.at(zy, s * .011), g = extrudeX(roundPoly([[-.0042, -.0035], [.0042, -.0035], [.0042, .0035], [-.0042, .0035]], .0015), -.0018, .0018, .0006, 2).rotateY(Math.PI / 2);
    put('Zip', 'metalBlack', zs(g.translate(q.p.x, q.p.y, q.p.z - .0035)));
    put('Zip', 'metalBlack', zs(finish(new THREE.TorusGeometry(.0052, .0011, 8, 24).scale(1.35, .8, 1).translate(q.p.x + s * .009, q.p.y - .001, q.p.z - .0052), 80)));
  }

  // ───────────────────────── lumbar cushion (backrest front)
  const lumZ = table([[.44, -.146], [.48, -.134], [.518, -.1235], [.556, -.1155], [.593, -.1160], [.63, -.1235], [.66, -.134], [.686, -.1435], [.70, -.152], [.725, -.172], [.745, -.193], [.762, -.208]]);
  const lumSeam = table([[.44, .124], [.49, .128], [.54, .134], [.60, .143], [.66, .152], [.73, .163], [.765, .167]]);
  const hwL = P.back.lumbarHalfW;
  const lumbar = cushion({
    t0: .445, t1: .762, n: 70, seam: lumSeam, hw: y => hwL - .004 * smooth(.7, .76, y), rT: .020, rB: .004, top: (y, x) => lumZ(y + .020 * (1 - Math.min(1, (x / .235) ** 2)) * smooth(.60, .70, y)) - .005 * Math.abs(x / hwL) ** 5, bot: y => frontZ(y) - .012,
    disp: (x, y) => { const a = Math.abs(x), s = lumSeam(y), hh = hwL - .012; let d = a < s ? .0045 * (1 - (a / s) ** 4) : .0060 * Math.max(0, Math.sin(Math.PI * clamp((a - s) / (hh - s)))) ** .6;
      d -= .0065 * Math.exp(-(((a - s) / .0024) ** 2)); d += .0011 * smooth(.64, .73, y) * wob(x / .012 + y / .05, y / .03, 1) + .0007 * Math.exp(-Math.abs(a - s) / .03) * wob(y / .011, x / .03, x > 0 ? 0 : 3); return d; },
    map: (x, h, y) => V(x, y - .010 * (1 - (x / .24) ** 2) * (1 - smooth(.45, .55, y)), h),
  });
  put('Backrest_cushion', 'leather', zs(lumbar.geo));
  for (const s of [-1, 1]) {
    sew('Backrest_cushion', seq(.745, .47, 80, y => lumbar.side(y, s, lumZ(y) - .0265)));
    sew('Backrest_cushion', seq(.735, .47, 80, y => { const z = lerp(lumZ(y) - .0265, frontZ(y), .55); return lumbar.side(y, s, Math.min(z, lumZ(y) - .030)); }));
    const pipe = seq(.742, .465, 40, y => { const q = lumbar.side(y, s, lumZ(y) - .0225); return q.p.addScaledVector(q.n, -.0004); });
    put('Backrest_cushion', 'leather', zs(tube(pipe, .0017, 8, false, 70)));
  }

  // ───────────────────────── headrest draped over the top
  const H = P.head;
  const hSeam = table([[0, .172], [.25, .173], [.4, .167], [.6, .155], [.85, .137], [1, .127]]);
  const head = drape({
    center: [[-.283, .876], [-.287, .889], [-.281, .905], [-.268, .9185], [-.254, .9225], [-.237, .9165], [-.218, .902], [-.203, .884], [-.192, .857], [-.1865, .826], [-.1845, .793], [-.1865, .762], [-.1925, .735], [-.204, .714], [-.222, .704]],
    edge: [[-.285, .874], [-.281, .884], [-.267, .891], [-.251, .8935], [-.229, .889], [-.207, .874], [-.189, .849], [-.1785, .814], [-.177, .778], [-.180, .758], [-.189, .742], [-.202, .733], [-.217, .728]],
    hw: s => lerp(H.topHalfW, H.halfW, smooth(.05, .45, s)) - .003 * smooth(.85, 1, s), seam: hSeam, k: u => u ** 2.6, thickC: H.centreThick, thickE: H.edgeThick,
    puffC: H.puffC, puffW: H.puffW, groove: H.groove, nS: 96, wrinkle: .0008,
  });
  put('Headrest', 'leather', zs(head.geo));
  for (const s of [-1, 1]) {
    const inX = H.halfW - H.edgeThick * .5 - .001;
    sew('Headrest', seq(.03, .97, 90, t => head.at(t, s * (inX - .0085 * (1 - smooth(.05, .45, t)))))); // visible top-stitch beside the piped edge
    const pipe = seq(.03, .985, 60, t => { const h = lerp(H.topHalfW, H.halfW, smooth(.05, .45, t)) - .003 * smooth(.85, 1, t), q = head.at(t, s * (h - H.edgeThick * .5)); return V(s * (h + .0002), q.p.y - q.n.y * H.edgeThick * .55, q.p.z - q.n.z * H.edgeThick * .55); });
    put('Headrest', 'leather', zs(tube(pipe, .0018, 8, false, 100)));
  }

  // ───────────────────────── seat
  const S = P.seat;
  const sBow = x => S.bow * (1 - Math.min(1, (x / S.halfW) ** 2));
  const seatBody = cushion({
    t0: -.153, t1: .249, n: 40, nu: 40, hw: z => S.halfW - .006 * (1 - smooth(-.155, -.12, z)), rT: .010, rB: .018, end0: .012, end1: .030, shrinkW: .008, shrinkH0: .010, shrinkH1: .030,
    top: () => S.bodyTop, bot: (z, x) => S.bodyBottom - sBow(x), disp: (x, z) => .0008 * smooth(.18, .23, z) * wob(z / .006, x / .02, 1), map: (x, h, z) => V(x, h, z),
  });
  put('Seat_body', 'leather', zs(seatBody.geo));
  for (const s of [-1, 1]) {
    const ln = path2([[-.14, .455], [.0, .4585], [.17, .4595], [.222, .458], [.236, .447], [.2385, .430], [.234, .418]], 100);
    sew('Seat_body', ln.map(([z, y]) => ({ p: V(s * (S.halfW + .0001 - .0079 * (z > .219 ? 1 - Math.sqrt(Math.max(0, 1 - ((z - .219) / .03) ** 2)) : 0)), y, z), n: V(s, 0, 0) })));
  }
  const pan = cushion({ // black non-woven dust cover with its loose hem
    t0: -.143, t1: .232, n: 90, nu: 60, hw: z => S.halfW - .0035 + .0012 * Math.sin(z / .011), rT: .002, rB: .007, end0: .022, end1: .010, shrinkW: .020, shrinkH0: .003, shrinkH1: .003,
    top: (z, x) => S.bodyBottom - sBow(x) + .004, bot: (z, x) => S.bodyBottom - .0120 - sBow(x) + .0016 * wob(z / .014, x / .05, 2) * Math.min(1, Math.abs(x / .22) ** 6), map: (x, h, z) => V(x, h, z),
  });
  put('Seat_underside', 'cloth', zs(pan.geo));

  // rear seat cushion: two puffed side panels + flatter middle
  const wing = table([[-.155, .470], [-.135, .480], [-.108, .4935], [-.071, .5030], [-.015, .5085], [.04, .5050], [.077, .4965], [.100, .4860], [.114, .4740]]);
  const mid = table([[-.155, .474], [-.12, .4825], [-.05, .4875], [.04, .4880], [.10, .4870], [.114, .4800]]);
  const pSeam = z => .134 + .012 * smooth(-.02, .11, z);
  const pad = cushion({
    t0: -.152, t1: .114, n: 60, seam: pSeam, hw: z => S.padHalfW - .010 * smooth(.09, .114, z), rT: .018, rB: .006, end0: .010, end1: .010, shrinkW: .004, shrinkH0: .010, shrinkH1: .008,
    top: (z, x) => { const a = Math.abs(x), q = smooth(pSeam(z) - .05, pSeam(z) + .045, a); return lerp(mid(z), wing(z), q); }, bot: () => .4585,
    disp: (x, z) => { const a = Math.abs(x), s = pSeam(z); return -.0055 * Math.exp(-(((a - s) / .0024) ** 2)) - .006 * smooth(.19, .24, a) ** 2 + .0008 * Math.exp(-Math.abs(a - .215) / .02) * wob(z / .009, x / .03, x > 0 ? 2 : 5) + .0006 * wob(x / .03, z / .012, 3) * smooth(-.09, -.14, z); },
    map: (x, h, z) => V(x, h, z),
  });
  put('Seat_cushion', 'leather', zs(pad.geo));
  const padEdge = z => lerp(wing(z), .4585, .52);
  for (const s of [-1, 1]) {
    const inset = z => S.padHalfW - .010 * smooth(.09, .114, z);
    sew('Seat_cushion', seq(-.138, .100, 60, z => ({ p: V(s * (inset(z) + .0001), padEdge(z) - .006, z), n: V(s, 0, 0) })));
    sew('Seat_cushion', seq(-.138, .100, 60, z => ({ p: V(s * (inset(z) + .0001), .4635, z), n: V(s, 0, 0) })));
    put('Seat_cushion', 'leather', zs(tube(seq(-.140, .104, 30, z => V(s * (inset(z) - .0002), padEdge(z) - .0015, z)), .0016, 8, false, 50)));
    put('Seat_cushion', 'leather', zs(tube(seq(-.146, .108, 20, z => V(s * (inset(z) - .0015), .4600, z)), .0022, 8, false, 40)));
  }

  // waterfall front: a second sheet draped over the front edge, flaps hang free at the sides
  const roll = drape({
    center: [[.080, .470], [.097, .4835], [.116, .4885], [.148, .4925], [.181, .4960], [.216, .4945], [.247, .4845], [.271, .4650], [.2815, .4420], [.2830, .4180], [.273, .3940], [.251, .3815], [.222, .3790]],
    edge: [[.098, .465], [.118, .4820], [.150, .4965], [.176, .5000], [.208, .4995], [.238, .4915], [.257, .4740], [.2655, .4470], [.2650, .4180], [.256, .4030], [.243, .3965], [.224, .3950]],
    hw: s => lerp(.2370, S.flapHalfW, smooth(.18, .48, s)), seam: table([[0, .143], [.3, .152], [.6, .178], [.8, .187], [1, .189]]), k: u => u ** 3, thickC: .030, thickE: S.edgeThick,
    puffC: .003, puffW: .0045, groove: .0060, nS: 100, wrinkle: .0008, dips: (s, x) => .0016 * smooth(.78, .96, s) * Math.sin(x / .0085) * (1 - Math.abs(x) / .3),
  });
  put('Seat_front', 'leather', zs(roll.geo));
  for (const s of [-1, 1]) {
    const hw = t => lerp(.2370, S.flapHalfW, smooth(.18, .48, t));
    sew('Seat_front', seq(.06, .97, 90, t => roll.at(t, s * (hw(t) - S.edgeThick * .5 - .001))));
    const pipe = seq(.04, .985, 60, t => { const q = roll.at(t, s * (hw(t) - S.edgeThick * .5)); return V(s * (hw(t) + .0002), q.p.y - q.n.y * S.edgeThick * .55, q.p.z - q.n.z * S.edgeThick * .55); });
    put('Seat_front', 'leather', zs(tube(pipe, .0018, 8, false, 100)));
  }

  // ───────────────────────── arms (built for +X, mirrored)
  const A = P.arm, xi = A.inner, xo = hwAll - A.padOver * 0;
  const Opts = [[-.206, .608], [-.175, .630], [-.149, .6485], [-.130, .6535], [-.100, .6555], [-.027, .6565], [.045, .6560], [.099, .6540], [.146, .6490], [.172, .6400], [.188, .6280], [.196, .6120], [.198, .5980], [.1965, .5840], [.189, .5610], [.171, .5280], [.146, .4890], [.117, .4520], [.099, .4310]];
  const Ipts = [[-.1935, .5935], [-.163, .6150], [-.139, .6305], [-.122, .6365], [-.095, .6395], [-.027, .6415], [.045, .6410], [.094, .6395], [.131, .6365], [.152, .6305], [.166, .6225], [.1735, .6115], [.1765, .6000], [.1760, .5890], [.1705, .5740], [.156, .5455], [.132, .5100], [.108, .4740], [.081, .4310]];
  const nB = 190, cum = pts => { const c = new THREE.CatmullRomCurve3(pts.map(p => V(p[0], p[1], 0)), false, 'centripetal'); return seq(0, 1, nB, t => { const v = c.getPoint(t); return [v.x, v.y]; }); };
  const Oc = cum(Opts), Ic = cum(Ipts), band = [];
  for (let i = 0; i <= nB; i++) {
    const t = i / nB, o = Oc[i], q = Ic[i];
    // plan-view rounding of the free rear tip and of the foot of the front post
    const r0 = clamp(1 - t / .085), r1 = clamp((t - .945) / .055);
    const w = A.postW * (1 - .55 * (1 - Math.sqrt(1 - r0 * r0 * .98))) * (1 - .45 * (1 - Math.sqrt(1 - r1 * r1 * .98)));
    const x1 = xi + (xo - xi) * w / A.postW, d = V(0, q[1] - o[1], q[0] - o[0]), T = d.length(); d.normalize();
    const c = roundPoly([[xi, 0, .002], [x1, 0, .005], [x1, T, .0045], [xi, T, .002]], 0, 5);
    band.push(c.map(([x, h]) => V(x, o[1] + d.y * h, o[0] + d.z * h)));
  }
  const armBand = loft(band, { crease: 50 });
  // side plate: rear upright + lower rail, bolted to seat and back
  const plate = [...path2([[-.150, .640], [-.170, .6200], [-.187, .5960], [-.185, .5590], [-.176, .5040], [-.1665, .4560], [-.155, .4350], [-.136, .4240], [-.103, .4210], [-.030, .4210], [.025, .4240], [.081, .4312], [.097, .4320]], 60),
  ...path2([[.108, .4720], [.098, .4690], [.044, .4620], [-.030, .4580], [-.099, .4580], [-.118, .4630], [-.132, .4830], [-.143, .5120], [-.148, .5590], [-.149, .5960], [-.145, .6200], [-.133, .6350]], 60)].map(p => [p[0], p[1]]);
  const armPlate = extrudeX(plate, A.panelIn, A.panelIn + A.panelT, .0022, 3);
  const padTop = [[-.1495, .6525], [-.147, .6570], [-.138, .6620], [-.118, .6680], [-.090, .6725], [-.027, .6770], [.026, .6780], [.080, .6760], [.131, .6705], [.171, .6585], [.189, .6460], [.1955, .6360], [.1950, .6305]];
  const padBot = [[-.1490, .6490], [-.144, .6510], [-.134, .6530], [-.115, .6545], [-.090, .6555], [-.027, .6560], [.026, .6560], [.078, .6545], [.124, .6515], [.155, .6460], [.174, .6370], [.184, .6300], [.1905, .6250]];
  const nP = 80, res = pts => { const c = new THREE.CatmullRomCurve3(pts.map(p => V(p[0], p[1], 0)), false, 'centripetal'); return seq(0, 1, nP, t => { const e = .5 - .5 * Math.cos(Math.PI * t); const v = c.getPoint(e); return [v.x, v.y]; }); };
  const Pt = res(padTop), Pb = res(padBot), pads = [], cxP = (xi + xo) / 2, hP = (xo - xi) / 2;
  for (let i = 0; i <= nP; i++) {
    const s = .5 - .5 * Math.cos(Math.PI * i / nP), en = Math.pow(1 - Math.pow(Math.abs(2 * s - 1), 6), .5), w = hP * lerp(.45, 1, en), T = lerp(.35, 1, Math.min(1, en * 1.15));
    const b = Pb[i], t = [lerp(b[0], Pt[i][0], T), lerp(b[1], Pt[i][1], T)], r = [];
    for (let k = 0; k < 40; k++) { const a = k / 40 * 2 * Math.PI, ca = Math.cos(a), sa = Math.sin(a), e = sa > 0 ? .62 : .35; const u = Math.sign(ca) * Math.abs(ca) ** (sa > 0 ? .62 : .5), v = sa > 0 ? .30 + .70 * sa ** e * 1 : .30 - .30 * (-sa) ** e; r.push(V(cxP + u * w, lerp(b[1], t[1], v), lerp(b[0], t[0], v))); }
    pads.push(r);
  }
  const armPad = loft(pads, { crease: 70 });
  const bolts = [[-.165, .591], [-.1585, .514], [-.085, .4395], [.0586, .4465]].map(([z, y]) => {
    const g = lathe([[0, .0030], [.0070, .0030], [.0085, .0024], [A.boltR, .0012], [A.boltR, -.001]], 32).rotateZ(-Math.PI / 2), ring = lathe([[A.boltR + .0003, .0002], [A.boltR + .0012, .0008], [A.boltR + .0024, .0006], [A.boltR + .0030, -.0004]], 32).rotateZ(-Math.PI / 2);
    return mergeGeometries([g, ring]).translate(A.panelIn + A.panelT, y, zMap(z));
  });
  for (const [side, f] of [['Arm_left', g => g], ['Arm_right', mirrorX]]) {
    put(side, 'plastic', f(zs(armBand.clone()))); put(side, 'plastic', f(zs(armPlate.clone())));
    for (const b of bolts) put(side, 'plastic', f(b.clone()));
    put(side + '_pad', 'leather', f(zs(armPad.clone())));
  }

  // ───────────────────────── tilt mechanism, tension knob, lift lever
  const sideP = roundPoly([[.108, .3835], [.103, .378], [.095, .3745], [.090, .3665], [.076, .3665], [.064, .359], [.058, .346], [.050, .3405], [-.020, .338], [-.029, .345], [-.033, .355], [-.046, .3625], [-.064, .3605], [-.071, .3675], [-.084, .374], [-.090, .3835]], .004, 4);
  for (const [a, b] of [[.0445, .0480], [-.0480, -.0445]]) put('Mechanism', 'metalBlack', extrudeX(sideP, a, b, .0008, 2));
  put('Mechanism', 'metalBlack', extrudeX(roundPoly([[.050, .385], [.044, .341], [.030, .3335], [-.028, .3335], [-.039, .341], [-.040, .352], [-.036, .356], [-.036, .385]], .005, 5), -.039, .039, .004, 3));
  put('Mechanism', 'metalBlack', extrudeX(roundPoly([[-.092, .3800], [.112, .3800], [.112, .3855], [-.092, .3855]], .001, 2), -.068, .068, .001, 2));
  for (const [z, y] of [[.0256, .3540], [-.0138, .3535]]) for (const s of [-1, 1]) {
    const g = lathe([[0, .0006], [.0030, .0006], [.0032, .0020], [.0050, .0020], [.0056, .0012], [.0056, -.001]], 28).rotateZ(-s * Math.PI / 2); put('Mechanism', 'metalBlack', g.translate(s * .048, y, z));
  }
  for (const z of [.103, -.082]) for (const s of [-1, 1]) put('Mechanism', 'metalBlack', lathe([[0, -.0045], [.0050, -.0045], [.0068, -.003], [.0070, 0], [0, .0001]], 24).translate(s * .058, .3805, z));
  const K = P.knob, k0 = V(0, K.top[1], K.top[0]), k1 = V(0, K.bottom[1], K.bottom[0]), kd = k1.clone().sub(k0), kl = kd.length(), kq = new THREE.Quaternion().setFromUnitVectors(V(0, -1, 0), kd.normalize());
  const kp = g => g.applyQuaternion(kq).translate(k0.x, k0.y, k0.z);
  put('Tension_knob', 'plastic', kp(lathe([[0, .010], [K.shaftR - .001, .010], [K.shaftR - .001, 0], [K.shaftR, -.001], [K.shaftR, -kl + .008], [0, -kl + .008]], 48)));
  const kr = []; const nk = K.ribs * 6, kprof = [[.0230, 0], [K.r - .0012, 0], [K.r, .0010], [K.r, .0045], [K.r - .0002, .0050], [K.r - .0008, K.len - .008], [K.r - .0024, K.len - .003], [K.r - .0062, K.len], [.004, K.len + .0004]];
  kprof.forEach(([r, h], i) => kr.push([...Array(nk).keys()].map(j => { const a = j / nk * 2 * Math.PI, rib = i >= 4 && i <= 5 ? -.0011 * smooth(.35, .75, Math.abs(((j / 6) % 1) * 2 - 1)) : 0; return V(Math.cos(a) * (r + rib), -(kl - K.len) - h, Math.sin(a) * (r + rib)); })));
  put('Tension_knob', 'plastic', kp(loft(kr, { crease: 35 })));
  put('Tension_knob', 'metalBlack', extrudeX(roundPoly([[.058, .384], [.104, .384], [.1045, .363], [.099, .3555], [.060, .347], [.055, .352]], .004, 4), -.026, .026, .002, 2));

  const Q = P.lever, rod = path2([[-.036, 0], [-.10, 0], [-(Q.reach - .02), .0004], [-(Q.reach - .006), -.0010], [-Q.reach - .0005, -.0072], [-Q.reach - .004, -.020], [-Q.reach - .0135, -.046]], 60);
  put('Lift_lever', 'metalBlack', tube(rod.map(([x, y], i) => V(x, Q.y + y, Q.z - .006 * smooth(-.01, -.046, y))), Q.rodR, 12, false, 80));
  // paddle: stations [y, xCentre, halfWidth, zCentre, halfThickness]
  const pd = [[.3150, .2262, .0066, -.0420, .0062], [.3135, .2262, .0080, -.0420, .0074], [.3080, .2262, .0085, -.0418, .0080], [.3000, .2258, .0078, -.0418, .0078], [.2930, .2262, .0080, -.0425, .0074], [.2850, .2290, .0100, -.0440, .0070], [.2760, .2298, .0122, -.0465, .0066], [.2660, .2275, .0148, -.0500, .0062], [.2560, .2272, .0166, -.0532, .0060], [.2480, .2285, .0164, -.0556, .0060], [.2420, .2300, .0140, -.0570, .0058], [.2385, .2308, .0100, -.0578, .0048], [.2372, .2310, .0050, -.0580, .0030]];
  const F = [1, 2, 3, 4].map(k => table(pd.map(r => [r[0], r[k]]))), yh = seq(0, 1, 44, t => lerp(.3150, .2372, .5 - .5 * Math.cos(Math.PI * t)));
  put('Lift_lever', 'plastic', loft(yh.map(y => [...Array(36).keys()].map(j => { const a = j / 36 * 2 * Math.PI, c = Math.cos(a), s = Math.sin(a), x = Math.sign(c) * Math.abs(c) ** .85 * F[1](y); let z = Math.sign(s) * Math.abs(s) ** .75 * F[3](y); if (s < 0) z += .0022 * Math.exp(-((x / .0085) ** 2) - (((y - .254) / .0085) ** 2)); return V(-F[0](y) + x, y, F[2](y) + z); })), { crease: 70 }));

  // ───────────────────────── gas lift + telescopic cover
  const C = P.column, up = P.lift;
  put('Mechanism', 'metalBlack', lathe([[0, .3345], [.0225, .3345], [.0215, .3300], [.0185, .3240], [.0168, .3185], [.0150, .3178], [0, .3178]], 48));
  put('Mechanism', 'metalBlack', lathe([[0, .3180], [C.collarR - .001, .3180], [C.collarR, .3170], [C.collarR, .3095], [C.collarR - .001, .3085], [0, .3085]], 48));
  put('Gas_lift', 'chrome', lathe([[0, .312], [C.chromeR, .312], [C.chromeR, .262], [0, .262]], 48));
  const col = g => g, yt = C.upTopY + up;
  const fixed = {}; const putF = (name, mat, geo) => { ((fixed[name] ??= {})[mat] ??= []).push(geo); };
  putF('Column_cover_upper', 'plastic', lathe([[C.chromeR + .0014, yt - .012], [C.chromeR + .0014, yt - .0005], [C.chromeR + .002, yt], [C.upTop - .0008, yt], [C.upTop, yt - .0008], [C.upBot, C.lowTopY - .012], [C.chromeR + .0014, C.lowTopY - .012]], 64));
  putF('Column_cover_lower', 'plastic', lathe([[C.upBot + .0010, C.lowTopY - .012], [C.upBot + .0010, C.lowTopY - .001], [C.upBot + .0018, C.lowTopY], [C.upBot + .0034, C.lowTopY], [C.upBot + .0036, C.lowTopY - .0016], [C.lowTop - .0014, C.lowTopY - .0016], [C.lowTop, C.lowTopY - .003], [C.lowBot, C.hubTop - .002], [C.lowBot - .001, C.hubTop - .003], [C.upBot, C.hubTop - .003], [C.upBot + .001, C.lowTopY - .012]], 64));

  // ───────────────────────── five-star base
  const D = P.base;
  putF('Base', 'plastic', lathe([[0, .0255], [.0088, .0255], [.0098, .0265], [.0100, .0440], [.0330, .0462], [.0395, .0490], [.0420, .0560], [.0415, .0860], [.0400, .0960], [.0388, .1005], [.0374, C.hubTop], [0, C.hubTop]], 64));
  const topY = r => lerp(D.topHub - .004, D.topTip, clamp((r - .04) / (D.tipR - .056))) + .004 * (1 - smooth(.035, .08, r)), botY = r => lerp(D.botHub, D.botTip, clamp((r - .04) / .24)), wid = table([[.02, D.wHub], [.045, D.wHub], [.07, .0480], [.11, D.wMid + .0025], [.18, D.wMid - .002], [.28, D.wTip], [.31, D.wTip - .0005]]);
  // concave fillet between neighbouring legs: circle tangent to both leg flanks
  const hfA = Math.PI / D.legs, fd = (D.wHub / 2 + D.fillet) / Math.sin(hfA), fr = fd * Math.cos(hfA), halfW = r => r >= fr ? wid(r) / 2 : Math.min(r * Math.tan(hfA), fd * Math.sin(hfA) - Math.sqrt(Math.max(0, D.fillet ** 2 - (fr - r) ** 2)));
  const legR = [...seq(.018, .064, 24, r => r), ...seq(.072, D.tipR - .016, 26, r => r)]; for (let k = 1; k <= 10; k++) legR.push(D.tipR - .016 * (1 - Math.sin(k / 10 * Math.PI / 2)));
  const leg = loft(legR.map(r => {
    const e = clamp((r - D.tipR + .016) / .016), c = 1 - Math.sqrt(Math.max(0, 1 - e * e)), yT = topY(r) - .0145 * c, yB = botY(r) + .0010 * c, w = halfW(r) - .0085 * c, wt = w * lerp(lerp(.90, .72, smooth(.035, .10, r)), .78, smooth(.1, .28, r)) - .001 * c;
    return roundPoly([[-w, yB, .0022], [w, yB, .0022], [wt, yT, .0095], [-wt, yT, .0095]], 0, 6).map(([x, y]) => V(x, y, r - (y - yB) * .10 * e));
  }), { crease: 50 });

  // twin-wheel caster (stem at origin, trailing towards +Z)
  const W = P.caster, wr = W.wheelR, half = W.gap / 2, tz = W.trail;
  const wheel = lathe([[0, 0], [wr - .0035, 0], [wr - .0012, .0006], [wr, .0022], [wr, W.wheelW * .55], [wr - .0008, W.wheelW * .78], [wr - .0030, W.wheelW * .93], [wr - .0032, W.wheelW * .90], [wr - .0040, W.wheelW * .955], [wr * .6, W.wheelW * 1.02], [wr * .3, W.wheelW * 1.05], [0, W.wheelW * 1.06]], 56, 32).rotateZ(-Math.PI / 2);
  const wheels = [wheel.clone().translate(half, wr, tz), mirrorX(wheel).translate(-half, wr, tz)];
  // hood: arch between/over the wheels, merging into the vertical stem housing
  const arch = [], ro = wr + .0024; for (let k = 0; k <= 20; k++) { const a = lerp(12, 130, k / 20) * Math.PI / 180; arch.push([tz + Math.cos(a) * ro, wr + Math.sin(a) * ro]); }
  const hood = [...arch.filter(p => p[1] < .0465), [-W.hoodR + .002, .0475], [-W.hoodR, .0455], [-W.hoodR + .0002, .024], [-W.hoodR + .0015, .0172], [-W.hoodR + .006, .0117], [-W.hoodR + .013, .0090], [tz - .004, .0090], [tz + .010, .014]];
  const hoodG = extrudeX(hood, -half + .0006, half - .0006, .001, 2);
  const lip = []; for (let k = 0; k <= 16; k++) lip.push(lerp(70, 158, k / 16) * Math.PI / 180);
  const lipG = loft(lip.map(a => { const w = half + .0095 * smooth(64, 120, a * 180 / Math.PI); return roundPoly([[-w, wr + .0008], [w, wr + .0008], [w, wr + .0030], [-w, wr + .0030]], .0008, 2).map(([x, r]) => V(x, Math.min(.0478, wr + Math.sin(a) * r), tz + Math.cos(a) * r)); }), { crease: 50 });
  const house = lathe([[0, .0085], [.0040, .0088], [.0076, .0098], [.0108, .0117], [.0134, .0142], [.0153, .0172], [.0164, .0205], [W.hoodR, .0240], [W.hoodR, .0412], [W.hoodR - .0010, .0424], [0, .0426]], 40);
  const stemG = lathe([[0, .040], [.0112, .040], [.0112, .0480], [0, .0480]], 24);
  for (let i = 0; i < D.legs; i++) {
    const a = D.angle0 * Math.PI / 180 + i * 2 * Math.PI / D.legs; putF('Base', 'plastic', leg.clone().rotateY(a));
    const sw = (W.swivel[i % W.swivel.length]) * Math.PI / 180, place = g => g.clone().rotateY(sw).translate(Math.sin(a) * D.stemR, 0, Math.cos(a) * D.stemR), nm = 'Caster_' + (i + 1);
    for (const w of wheels) putF(nm, 'wheel', place(w)); for (const h of [hoodG, lipG, house]) putF(nm, 'casterHood', place(h)); putF(nm, 'metalBlack', place(stemG));
  }
  return { P, upper: parts, fixed };
}

export function makeMaterials() {
  const lt = leather({}), pl = plasticGrain({}), M = (name, o) => { const m = new THREE.MeshPhysicalMaterial(o); m.name = name; return m; }, S = (name, o) => { const m = new THREE.MeshStandardMaterial(o); m.name = name; return m; };
  const c = h => new THREE.Color(h);
  const mats = {
    leather: S('Black_bonded_leather', { color: c('#202023'), roughness: 1, metalness: 0, ...lt, normalScale: new THREE.Vector2(.55, .55) }),
    thread: S('Black_thread', { color: c('#0c0c0d'), roughness: .62 }),
    cloth: S('Black_nonwoven_cloth', { color: c('#191919'), roughness: .95, normalMap: pl.normalMap, normalScale: new THREE.Vector2(1, 1) }),
    plastic: S('Black_textured_nylon', { color: c('#1f1e1d'), roughness: 1, metalness: 0, ...pl, normalScale: new THREE.Vector2(.5, .5) }),
    casterHood: S('Caster_hood_nylon', { color: c('#232325'), roughness: .52 }),
    wheel: S('Caster_wheel_nylon', { color: c('#2a2b2e'), roughness: .60 }),
    metalBlack: S('Black_painted_steel', { color: c('#121213'), roughness: .38, metalness: .35 }),
    chrome: S('Chrome', { color: c('#d8dadd'), roughness: .14, metalness: 1 }),
  };
  mats.leather.userData.tile = .11; mats.plastic.userData.tile = mats.cloth.userData.tile = .05;
  // metres -> texture repeats are baked into the UVs so no texture-transform extension is needed
  for (const m of Object.values(mats)) for (const k of ['map', 'normalMap', 'roughnessMap']) if (m[k]) m[k].repeat.set(1, 1);
  // glTF stores roughness (G) and metalness (B) in one texture: reference the same map twice
  for (const m of Object.values(mats)) if (m.roughnessMap) m.metalnessMap = m.roughnessMap;
  return mats;
}

export function assemble(built, mats) {
  const root = new THREE.Group(); root.name = 'Office_chair'; const up = new THREE.Group(); up.name = 'Upper_assembly'; up.position.y = built.P.lift; const lo = new THREE.Group(); lo.name = 'Base_assembly'; root.add(up, lo);
  for (const [src, grp] of [[built.upper, up], [built.fixed, lo]]) for (const [name, by] of Object.entries(src)) {
    const list = Object.entries(by), holder = list.length > 1 ? new THREE.Group() : grp; if (holder !== grp) { holder.name = name; grp.add(holder); }
    for (const [mat, geos] of list) {
      const g = mergeGeometries(geos.map(q => { const o = q.clone(); for (const k of Object.keys(o.attributes)) if (!['position', 'normal', 'uv'].includes(k)) o.deleteAttribute(k); return o; }), false), t = mats[mat].userData.tile;
      if (t) { const u = g.attributes.uv; for (let i = 0; i < u.count; i++) u.setXY(i, u.getX(i) / t, u.getY(i) / t); } else g.deleteAttribute('uv');
      const m = new THREE.Mesh(g, mats[mat]); m.name = holder === grp ? name : `${name}_${mat}`; holder.add(m);
    }
  }
  root.updateMatrixWorld(true); return root;
}

/** Solve lift travel and fore-aft scale so the bounding box equals P.overall exactly. */
export function solveChair(user = {}, mats = makeMaterials()) {
  let p = structuredClone(user), root, box; const O = { ...DEFAULTS.overall, ...(user.overall || {}) };
  for (let it = 0; it < 6; it++) {
    const b = buildChair(p); root = assemble(b, mats); box = new THREE.Box3().setFromObject(root, true);
    const eh = O.height - (box.max.y - box.min.y), ed = O.depth - (box.max.z - box.min.z);
    if (Math.abs(eh) < 1e-6 && Math.abs(ed) < 1e-6) break;
    p.lift = b.P.lift + eh; p.depthScale = b.P.depthScale + ed / Math.max(.2, -box.min.z / b.P.depthScale);
  }
  root.userData = { lift: p.lift, depthScale: p.depthScale }; return { root, box, params: p };
}
