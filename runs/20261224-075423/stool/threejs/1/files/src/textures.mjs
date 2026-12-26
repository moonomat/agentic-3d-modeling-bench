import * as THREE from 'three';
/* Procedural wood: value noise only, no image input. */
const hex = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const mix = (a, b, t) => a + (b - a) * t;
function hash(x, y, s) { let h = Math.imul(x, 374761393) ^ Math.imul(y, 668265263) ^ Math.imul(s, 2147483647 ^ 0x5bd1e995); h = Math.imul(h ^ (h >>> 13), 1274126177); h = Math.imul(h ^ (h >>> 16), 0x85ebca6b); return ((h ^ (h >>> 13)) >>> 0) / 4294967295; }
function noise(x, y, s) { const i = Math.floor(x), j = Math.floor(y), f = x - i, g = y - j, u = f * f * (3 - 2 * f), v = g * g * (3 - 2 * g);
  return mix(mix(hash(i, j, s), hash(i + 1, j, s), u), mix(hash(i, j + 1, s), hash(i + 1, j + 1, s), u), v); }

/** Wood at (across, along) in mm. Returns tone 0..1 (dark..light), pore depth 0..1 and knot amount 0..1. */
export function wood(a, l, seed, { stripe = 1, knots = [] } = {}) {
  let knot = 0, rings = 0;
  for (const k of knots) { const dx = (a - k.a) / k.r, dy = (l - k.l) / (k.r * 1.8), r = Math.hypot(dx, dy) + (noise(a * .16, l * .08, seed) - .5) * .5;
    a -= k.r * .9 * dx / (0.35 + r * r) * Math.exp(-r * .55);       // grain flows round the knot
    knot = Math.max(knot, k.k * smooth(1.15, .7, r));
    rings = Math.max(rings, k.k * (smooth(1.15, .98, r) * smooth(.78, .95, r) * .4 * noise(dx * 1.5 + 9, dy * 1.5, seed) * 1.5 + smooth(1, .7, r) * (.2 + .1 * Math.sin(r * 17)) + smooth(.5, .1, r) * .38)); }
  const x = a + (noise(a / 60, l / 260, seed + 1) - .5) * 14 + (noise(a / 14, l / 90, seed + 2) - .5) * 2;
  const broad = noise(x / 27, l / 700, seed + 3), band = noise(x / 8, l / 420, seed + 4), line = noise(x / 2.3, l / 150, seed + 5);
  const fine = noise(x / 1.1, l / 34, seed + 6), fibre = noise(x / .8, l / 9, seed + 11), cloud = noise(a / 30, l / 70, seed + 12);
  let tone = .5 + stripe * ((broad - .5) * .42 + (band - .5) * .24) + (cloud - .5) * .16 + (line - .5) * .2 + (fine - .5) * .2 + (fibre - .5) * .13;
  tone -= smooth(.72, .95, noise(x / 5, l / 330, seed + 7)) * .24 * stripe; // occasional dark growth lines
  tone += (noise(a / 7, l / 5, seed + 8) - .5) * .06;                       // faint ripple figure
  const pore = smooth(.78, .97, noise(x / .9, l / 5, seed + 9)) * noise(a / 7, l / 50, seed + 10);
  tone -= pore * .3;
  return { tone, pore, knot, rings };
}
const ramp = (c, t) => { t = Math.min(1, Math.max(0, t)); const [a, b, k] = t < .5 ? [c.dark, c.mid, t * 2] : [c.mid, c.light, t * 2 - 1]; return [0, 1, 2].map((i) => mix(a[i], b[i], k)); };
const pal = (m) => Object.fromEntries(['dark', 'mid', 'light'].filter((k) => m[k]).map((k) => [k, hex(m[k])]));

function texture(w, h, data, srgb, name, wrap) {
  const t = new THREE.DataTexture(data, w, h, THREE.RGBAFormat); t.name = name; t.needsUpdate = true;
  t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true;
  t.wrapS = wrap ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping; t.wrapT = THREE.ClampToEdgeWrapping; t.anisotropy = 8; return t;
}
/** Fills a colour map and a half-resolution normal map from fn(u,v) -> {rgb, depth}. Row 0 is v=0 (glTF layout,
 *  so the normal map's green axis points towards -v and is used with a negative normalScale.y). */
function bake(w, h, fn, name, strength) {
  const c = new Uint8Array(w * h * 4), H = new Float32Array(w * h);
  for (let y = 0, i = 0; y < h; y++) for (let x = 0; x < w; x++, i++) { const r = fn((x + .5) / w, (y + .5) / h); for (let k = 0; k < 3; k++) c[i * 4 + k] = Math.max(0, Math.min(255, Math.round(r.rgb[k]))); c[i * 4 + 3] = 255; H[i] = -r.depth; }
  const nw = w >> 1, nh = h >> 1, n = new Uint8Array(nw * nh * 4), at = (x, y) => H[Math.min(h - 1, Math.max(0, y)) * w + Math.min(w - 1, Math.max(0, x))];
  for (let y = 0, i = 0; y < nh; y++) for (let x = 0; x < nw; x++, i++) { const X = x * 2, Y = y * 2, dx = (at(X + 2, Y) - at(X - 1, Y)) * strength, dy = (at(X, Y + 2) - at(X, Y - 1)) * strength, l = Math.hypot(dx, dy, 1);
    n[i * 4] = Math.round((-dx / l * .5 + .5) * 255); n[i * 4 + 1] = Math.round((dy / l * .5 + .5) * 255); n[i * 4 + 2] = Math.round((1 / l * .5 + .5) * 255); n[i * 4 + 3] = 255; }
  return { map: texture(w, h, c, true, name), normalMap: texture(nw, nh, n, false, name + '_normal') };
}

/** Atlas for solid parts. cells: [{x,y,w,h (mm in atlas), seed, bias, knots}] */
export function solidWood(M, atlas, cells) {
  const c = pal(M.solid), S = M.textureSize;
  const grid = (u, v) => { const x = u * atlas.w, y = v * atlas.h; return cells.find((q) => x >= q.x && x < q.x + q.w && y >= q.y && y < q.y + q.h) ?? cells[0]; };
  return bake(S, S, (u, v) => { const q = grid(u, v), a = u * atlas.w - q.x, l = v * atlas.h - q.y, r = wood(a, l, M.seed * 100 + q.seed * 20, { knots: q.knots });
    const rgb = ramp(c, r.tone + q.bias);
    if (r.knot || r.rings) { const f = 1 - Math.min(.86, r.rings), kc = [118, 62, 26]; for (let k = 0; k < 3; k++) rgb[k] = mix(rgb[k], kc[k], r.knot * .75) * f; }
    return { rgb, depth: r.pore * .5 }; }, 'solid_acacia', .7);
}

/** Seat veneer: left half = top face, right half = underside. v=1 at the front edge. */
export function seatVeneer(M, width, length) {
  const c = pal(M.veneer), S = M.textureSize;
  return bake(S, S >> 1, (u, v) => {
    const under = u >= .5, x = ((u * 2) % 1) * width, s = (1 - v) * length, cx = x - width / 2;
    const r = wood(x, s, M.seed * 100 + (under ? 900 : 700), { stripe: .7 }); let t = r.tone;
    const wob = (noise(s / 110, 3, 11) - .5) * 3 + (noise(s / 9, 3, 13) - .5) * .8;
    const band = (at, half, soft, gain) => { const q = Math.abs(cx - at - wob); return gain * smooth(half + soft, half - soft * .3, q); };
    if (!under) { // pale sapwood streak: full width at the lip, tapering to a point near the front
      const k = smooth(70, length * .62, s), at = mix(9, -5, smooth(60, length, s));
      if (s > 62) t += band(at, .5 + 10.5 * k, 2.2, .40);
      t += band(-103, 15, 9, .20) + band(118, 13, 9, .17) - band(24, 9, 8, .16) - band(-66, 24, 20, .06);
    } else t += band(-107, 9, 2, .36) + band(132, 9, 5, .16) - band(28, 14, 12, .10) - .10;
    return { rgb: ramp(c, t), depth: r.pore * .4 };
  }, 'seat_veneer', .7);
}

/** Plywood edge: plies across the thickness (v), 400 mm of run per repeat (u). */
export function plyEdge(M, plies) {
  const d = hex(M.edge.dark), l = hex(M.edge.light), w = 1024, h = 128, c = new Uint8Array(w * h * 4);
  for (let y = 0, i = 0; y < h; y++) for (let x = 0; x < w; x++, i++) {
    const a = x / w, wrapN = (f, s, sd) => mix(noise(a * f, s, sd), noise((a - 1) * f, s, sd), smooth(.9, 1, a));
    const p = (y + .5) / h * plies + (wrapN(9, 1, 3) - .5) * .12, k = Math.min(plies - 1, Math.max(0, Math.floor(p))), f = p - k;
    const cross = k % 2 === 1; // cross plies show end grain and read darker
    let t = cross ? .38 + (wrapN(7, k * 9.7, 25) - .5) * .7 + (wrapN(200, k * 7.3, 21) - .5) * .35 : .78 + (wrapN(26, y / 3.2, 22) - .5) * .4 + (wrapN(8, k * 3.1, 24) - .5) * .25;
    t -= .22 * (1 - smooth(0, .14, Math.min(f, 1 - f)));               // glue line
    t += (noise(x / 1.3, y / 1.3, 23) - .5) * .12;
    for (let j = 0; j < 3; j++) c[i * 4 + j] = Math.max(0, Math.min(255, Math.round(mix(d[j], l[j], t)))); c[i * 4 + 3] = 255;
  }
  return { map: texture(w, h, c, true, 'ply_edge', true) };
}
