// Procedural wood textures. No image files are read; every texel is computed here.
import * as THREE from 'three';

export function rng(seed) {
  let a = seed >>> 0;
  return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
const hash = (x, y, s) => { let h = Math.imul(x, 374761393) ^ Math.imul(y, 668265263) ^ Math.imul(s, 1274126177);
  h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
const sm = t => t * t * (3 - 2 * t);
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const step = (a, b, x) => sm(clamp((x - a) / (b - a)));
const mix = (a, b, t) => a + (b - a) * t;
const mix3 = (a, b, t) => [mix(a[0], b[0], t), mix(a[1], b[1], t), mix(a[2], b[2], t)];
// value noise on [0,1)^2, periodic with nx * ny lattice cells
function noise(u, v, nx, ny, s) {
  const x = u * nx, y = v * ny, x0 = Math.floor(x), y0 = Math.floor(y), fx = sm(x - x0), fy = sm(y - y0);
  const w = (i, n) => ((i % n) + n) % n, X0 = w(x0, nx), X1 = w(x0 + 1, nx), Y0 = w(y0, ny), Y1 = w(y0 + 1, ny);
  return mix(mix(hash(X0, Y0, s), hash(X1, Y0, s), fx), mix(hash(X0, Y1, s), hash(X1, Y1, s), fx), fy);
}

// Open pores: short dark dashes along the grain (v)
function pores(w, h, tpcU, tpcV, density, rand) {
  const p = new Float32Array(w * h), n = Math.round(density * (w / tpcU) * (h / tpcV));
  for (let i = 0; i < n; i++) {
    let x = rand() * w; const y0 = rand() * h, len = (0.2 + 1.1 * rand() ** 2) * tpcV, a = 0.15 + 0.85 * rand() ** 3, dr = (rand() - .5) * .06;
    for (let k = 0; k < len; k++) { x += dr; const f = a * Math.sin(Math.PI * (k + .5) / len);
      const xi = Math.floor(x), fx = x - xi, yi = Math.floor(y0 + k) % h;
      for (const [q, c] of [[xi, 1 - fx], [xi + 1, fx]]) { const j = yi * w + ((q % w) + w) % w; p[j] = Math.max(p[j], f * c); } }
  }
  return p;
}

function toTextures(name, w, h, colour, height, rough, normalStrength, repeat) {
  const mk = (data, suffix, srgb) => {
    const t = new THREE.DataTexture(data, w, h, THREE.RGBAFormat);
    t.name = `${name}_${suffix}`; t.flipY = false; t.generateMipmaps = true;
    t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = 8;
    t.wrapS = t.wrapT = repeat ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping;
    t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.needsUpdate = true; return t;
  };
  const c = new Uint8ClampedArray(w * h * 4), n = new Uint8ClampedArray(w * h * 4), r = new Uint8ClampedArray(w * h * 4);
  const H = (x, y) => height[((y + h) % h) * w + (x + w) % w];
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, j = i * 4;
    c[j] = colour[i * 3]; c[j + 1] = colour[i * 3 + 1]; c[j + 2] = colour[i * 3 + 2]; c[j + 3] = 255;
    const dx = (H(x + 1, y) - H(x - 1, y)) * normalStrength, dy = (H(x, y + 1) - H(x, y - 1)) * normalStrength, l = Math.hypot(dx, dy, 1);
    // glTF: +Y of the normal map points towards decreasing v
    n[j] = 127.5 - 127.5 * dx / l; n[j + 1] = 127.5 + 127.5 * dy / l; n[j + 2] = 127.5 + 127.5 / l; n[j + 3] = 255;
    r[j] = 255; r[j + 1] = 255 * rough[i]; r[j + 2] = 0; r[j + 3] = 255;
  }
  return { map: mk(c, 'color', true), normalMap: mk(n, 'normal', false), rough: mk(r, 'roughness', false) };
}

// ---- solid acacia for legs, aprons and stretchers: tiling sheet, grain along v -------------
export const SOLID_SHEET = { w: 20.48, h: 81.92, knot: { u: 1.3, v: 3.1, ru: 0.75, rv: 1.45 } };
export function solidWood(F) {
  const T = F.texelsPerCm.solid, w = Math.round(SOLID_SHEET.w * T), h = Math.round(SOLID_SHEET.h * T / 2), s = F.seed * 100;
  const tv = h / SOLID_SHEET.h, rand = rng(s + 1), P = pores(w, h, T, tv, 30, rand);
  const col = new Float32Array(w * h * 3), hgt = new Float32Array(w * h), rgh = new Float32Array(w * h);
  const dark = [84, 52, 18], mid = [135, 91, 34], light = [168, 121, 53], red = [142, 82, 27], K = SOLID_SHEET.knot;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    let u = (x + .5) / w, v = (y + .5) / h; const i = y * w + x;
    const cu = u * SOLID_SHEET.w, cv = v * SOLID_SHEET.h;
    let kd = 9, dvK = 0;
    if (cu < 4.6 && cv < 16) { // stripes flow around the knot
      const du = cu - K.u + (noise(u, v, 22, 60, s + 13) - .5) * .5, dv = cv - K.v - .3 * Math.sin(cu * 2.3) + (noise(u, v, 26, 50, s + 14) - .5) * 1.1; kd = Math.hypot(du / K.ru, dv / K.rv); dvK = dv / K.rv;
      const fall = Math.exp(-((dv / (K.rv * 1.9)) ** 2)) * Math.exp(-((du / 1.7) ** 2));
      u -= Math.sign(du) * fall * K.ru * .85 * (1 - Math.exp(-Math.abs(du) * 2.2)) / SOLID_SHEET.w;
    }
    const drift = (noise(u, v, 5, 3, s + 2) - .5) * .035 + (noise(u, v, 9, 9, s + 3) - .5) * .008;
    const q = u + drift;
    const wide = noise(q, v, 15, 2, s + 4), stripe = noise(q, v, 62, 2, s + 5), fine = noise(q, v, 190, 5, s + 6), fibre = noise(u, v, 512, 44, s + 7);
    const cloud = noise(u, v, 8, 14, s + 8);
    let t = .5 + (wide - .5) * .7 + (stripe - .5) * .5 + (fine - .5) * .42 + (cloud - .5) * .32;
    let c = t < .5 ? mix3(dark, mid, step(-.15, .5, t)) : mix3(mid, light, step(.5, 1.1, t));
    c = mix3(c, red, .3 * step(.45, .8, noise(q, v, 11, 3, s + 9)));
    const seam = step(.72, .8, noise(q, v, 48, 1, s + 10)) * step(.35, .6, noise(u, v, 6, 5, s + 11)); // dark growth lines
    c = mix3(c, [82, 52, 30], seam * .32);
    let g = 1 + (fibre - .5) * .2 - P[i] * .42;
    if (kd < 2.4) {
      const ring = .5 + .5 * Math.sin(kd * 13 + noise(u, v, 50, 110, s + 12) * 7);
      const body = 1 - step(.75, 1.25, kd);
      c = mix3(c, mix3([54, 28, 12], [96, 52, 22], ring), body * .95);
      c = mix3(c, [44, 24, 14], (1 - step(.1, .55, kd)) * .7);
      c = mix3(c, [58, 30, 15], .75 * step(-.5, .9, dvK) * Math.exp(-(((kd - 1.12) / .16) ** 2)));
      c = mix3(c, [96, 52, 24], .4 * (1 - step(1.1, 2.4, kd)));
    }
    for (let k = 0; k < 3; k++) col[i * 3 + k] = c[k] * g;
    hgt[i] = -P[i] * .7 + (fibre - .5) * .25; rgh[i] = clamp(F.solidRoughness + P[i] * .22 + (fine - .5) * .08 + (cloud - .5) * .06);
  }
  return toTextures('acacia_solid', w, h, col, hgt, rgh, F.normalStrength, true);
}

// ---- seat veneer: covers the developed sheet once, u = width, v = arc length from the front ----
export function veneer(F, widthCm, lengthCm, side) {
  const T = F.texelsPerCm.veneer, w = Math.round(widthCm * T), h = Math.round(lengthCm * T), top = side === 'top', s = F.seed * 100 + (top ? 40 : 70);
  const P = pores(w, h, T, T, 34, rng(s)); const col = new Float32Array(w * h * 3), hgt = new Float32Array(w * h), rgh = new Float32Array(w * h);
  const dark = [88, 53, 18], mid = [145, 96, 36], light = [172, 122, 52], sap = [198, 147, 70], red = [152, 89, 29];
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const u = (x + .5) / w, v = (y + .5) / h, i = y * w + x, X = (u - .5) * widthCm, S = v * lengthCm;
    const wob = (noise(u, v, 3, 4, s + 1) - .5);
    const q = u + wob * .022 + (noise(u, v, 12, 7, s + 2) - .5) * .006;
    const wide = noise(q, v, 11, 2, s + 3), str = noise(q, v, 58, 3, s + 4), fine = noise(q, v, 260, 7, s + 5), fibre = noise(u, v, 640, 34, s + 6), cloud = noise(u, v, 6, 7, s + 7);
    const mott = noise(u, v, 420, 330, s + 8);
    let t = .5 + (wide - .5) * .6 + (str - .5) * .46 + (fine - .5) * .44 + (cloud - .5) * .34;
    let c = t < .5 ? mix3(dark, mid, step(-.1, .5, t)) : mix3(mid, light, step(.5, 1.1, t));
    c = mix3(c, red, .32 * step(.4, .8, noise(q, v, 7, 3, s + 9)));
    let sapw = 0, pale = 0;
    if (top) {
      // pale sapwood streak: sharp joint on its right, tapering to a point towards the front
      const n = .3 * wob, right = .95 - .55 * v + n * .3, L = clamp((S - 4.2) / 12) ** .8, left = right - 1.95 * L * (.85 + .15 * step(16, 40, S)) + n * .7 * L + (noise(u, v, 2, 9, s + 10) - .5) * .35 * L;
      sapw = S > 4.2 ? step(left - .12, left + .12, X) * (1 - step(right - .05, right + .05, X)) : 0;
      c = mix3(c, [118, 72, 34], .35 * Math.exp(-Math.max(0, X - right) / 1.3) * (X > right ? 1 : 0)); // darker heartwood beside the joint
      pale = .5 * step(-12.8, -11.6, X) * (1 - step(-10.45, -10.35, X)) + .5 * step(11.6, 12.6, X) * (1 - step(15, 15.12, X));
    } else {
      pale = .95 * step(-12.62, -12.55, X) * (1 - step(-10.6, -10.45, X)) + .3 * step(12.2, 12.4, X) * (1 - step(13, 13.05, X));
      c = mix3(c, dark, .3 * (1 - step(-14.6, -13.2, X)));
    }
    c = mix3(c, sap, sapw * .9); c = mix3(c, light, pale * .75);
    if (sapw > 0) c = c.map(k => k * (1 + (mott - .5) * .22 * sapw));
    const g = 1 + (fibre - .5) * .2 - P[i] * .42 * (1 - .65 * sapw);
    for (let k = 0; k < 3; k++) col[i * 3 + k] = c[k] * g;
    hgt[i] = -P[i] * .6 + (fibre - .5) * .2; rgh[i] = clamp(F.seatRoughness + P[i] * .2 + (cloud - .5) * .07);
  }
  if (top) for (const [px, ps, r] of [[-5.2, 17.5, .16], [-1.9, 30.5, .1], [6.3, 9, .08]]) // tiny pin knots
    for (let y = Math.floor((ps - 1) * T); y < (ps + 1) * T; y++) for (let x = Math.floor((px + widthCm / 2 - 1) * T); x < (px + widthCm / 2 + 1) * T; x++) {
      const d = Math.hypot((x / T - widthCm / 2 - px) / r, (y / T - ps) / (r * 2.2)), f = Math.exp(-d * d) * .75, j = (y * w + x) * 3;
      col[j] *= 1 - f; col[j + 1] *= 1 - f; col[j + 2] *= 1 - f; }
  return toTextures(`veneer_${side}`, w, h, col, hgt, rgh, F.normalStrength * .8, false);
}

// ---- plywood edge: u runs once around the seat outline, v across the thickness ----------------
export function plyEdge(F, perimeterCm, thickCm, plies, spotU) {
  const w = Math.min(4096, Math.round(perimeterCm * F.texelsPerCm.edge)), h = 64, s = F.seed * 100 + 90, wrap = Math.round(perimeterCm / 4);
  const col = new Float32Array(w * h * 3), hgt = new Float32Array(w * h), rgh = new Float32Array(w * h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const u = (x + .5) / w, v = (y + .5) / h, i = y * w + x;
    const p = v * plies + (noise(u, v, wrap, 4, s) - .5) * .22, k = Math.floor(p), f = p - k;
    let c = k % 2 ? [168, 116, 58] : [192, 141, 78];
    c = mix3(c, [212, 162, 97], .35 * noise(u, v, wrap * 2, 24, s + 1));
    const glue = Math.exp(-((Math.min(f, 1 - f) / .13) ** 2)) * (k >= 0 ? 1 : 0) * step(.12, .5, noise(u, v, wrap * 2, plies, s + 2) + .22);
    c = mix3(c, [118, 74, 36], glue * .72);
    const streak = step(.62, .85, noise(u, v, Math.round(perimeterCm / 1.6), 30, s + 3));
    c = mix3(c, [136, 88, 44], streak * .5);
    const g = 1 + (noise(u, v, w >> 1, 32, s + 4) - .5) * .16;
    const d = Math.hypot((u - spotU) * perimeterCm / .55, (v - .62) * thickCm / .22), sp = Math.exp(-d * d) * .7; // small knot
    for (let q = 0; q < 3; q++) col[i * 3 + q] = c[q] * g * (1 - sp);
    hgt[i] = -glue * .5 - streak * .2; rgh[i] = clamp(F.edgeRoughness + glue * .12);
  }
  const t = toTextures('plywood_edge', w, h, col, hgt, rgh, F.normalStrength * .6, false);
  for (const k of Object.values(t)) k.wrapS = THREE.RepeatWrapping;
  return t;
}
