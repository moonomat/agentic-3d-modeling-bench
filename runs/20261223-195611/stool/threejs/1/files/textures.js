// Procedural wood. Every pixel is computed here; no image input.
import * as THREE from 'three';

const hash = (x, y, s) => {
  let h = Math.imul(x, 374761393) ^ Math.imul(y, 668265263) ^ Math.imul(s, 1274126177);
  h = Math.imul(h ^ (h >>> 13), 1274126177); h = Math.imul(h ^ (h >>> 16), 2246822519);
  return ((h ^ (h >>> 15)) >>> 0) / 4294967296;
};
const mod = (a, n) => ((a % n) + n) % n;
// value noise, periodic with (px,py) cells
function noise(x, y, px, py, s) {
  const xi = Math.floor(x), yi = Math.floor(y); let fx = x - xi, fy = y - yi;
  fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy);
  const x0 = mod(xi, px), x1 = mod(xi + 1, px), y0 = mod(yi, py), y1 = mod(yi + 1, py);
  const a = hash(x0, y0, s), b = hash(x1, y0, s), c = hash(x0, y1, s), d = hash(x1, y1, s);
  return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy;
}
// u,v in 0..1 over the tile; px,py = base cells per tile
function fbm(u, v, px, py, s, oct = 4) {
  let r = 0, a = 0.5, n = 0;
  for (let i = 0; i < oct; i++) { r += a * noise(u * px, v * py, px, py, s + i * 17); n += a; a *= 0.5; px *= 2; py *= 2; }
  return r / n;
}
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const smooth = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const mix = (a, b, t) => a + (b - a) * t;
const mix3 = (a, b, t) => [mix(a[0], b[0], t), mix(a[1], b[1], t), mix(a[2], b[2], t)];

function bake(w, h, fn, { normal = 1, wrap = true } = {}) {
  const col = new Uint8ClampedArray(w * h * 4), orm = new Uint8ClampedArray(w * h * 4), nrm = new Uint8ClampedArray(w * h * 4);
  const H = new Float32Array(w * h);
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
    const r = fn((i + 0.5) / w, 1 - (j + 0.5) / h), k = (j * w + i) * 4; // v up
    col[k] = r.c[0]; col[k + 1] = r.c[1]; col[k + 2] = r.c[2]; col[k + 3] = 255;
    orm[k] = 255; orm[k + 1] = 255 * clamp(r.r); orm[k + 2] = 0; orm[k + 3] = 255;
    H[j * w + i] = r.h;
  }
  const at = (i, j) => H[mod(j, h) * w + mod(i, w)];
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
    const dx = (at(i + 1, j) - at(i - 1, j)) * normal, dy = (at(i, j - 1) - at(i, j + 1)) * normal;
    const l = 1 / Math.hypot(dx, dy, 1), k = (j * w + i) * 4;
    nrm[k] = (-dx * l * 0.5 + 0.5) * 255; nrm[k + 1] = (-dy * l * 0.5 + 0.5) * 255; nrm[k + 2] = (l * 0.5 + 0.5) * 255; nrm[k + 3] = 255;
  }
  const tex = (data, srgb, name) => {
    const c = document.createElement('canvas'); c.width = w; c.height = h;
    c.getContext('2d').putImageData(new ImageData(data, w, h), 0, 0);
    const t = new THREE.CanvasTexture(c); t.name = name;
    t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
    t.wrapS = t.wrapT = wrap ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping;
    t.anisotropy = 8; t.userData.mimeType = 'image/jpeg'; return t;
  };
  return { map: tex(col, true, 'color'), orm: tex(orm, false, 'roughness'), normal: tex(nrm, false, 'normal') };
}

// Solid acacia, grain along v. tile = metres covered. knots: [{u,v (m), a,b (m)}]
export function solidWood(size, tile, knots) {
  const dark = [70, 41, 18], mid = [122, 78, 36], light = [158, 107, 56];
  return bake(size, size, (u, v) => {
    let du = 0, k = 0, kMax = 1, ring = 0, halo = 0, crack = 0;
    for (const n of knots) {
      let x = u * tile - n.u; x -= Math.round(x / tile) * tile; const y = v * tile - n.v;
      const r0 = Math.hypot(x / n.a, y / n.b);
      if (r0 < 5) {
        const q = r0 * (1 + 0.9 * (fbm(u, v, 70, 45, 91, 3) - 0.5));       // irregular outline
        du += -Math.sign(x || 1) * n.a * 0.75 * Math.exp(-r0 * r0 * 0.35) * Math.min(1, Math.abs(x) / n.a * 2); // grain flows round
        const K = 1 - smooth(0.6, 1.1, q); if (K > k) { k = K; kMax = n.live ? 1 : 0.4; ring = fbm(u + q * 0.02, v, 260, 90, 92, 3) * 0.6 + 0.4 * smooth(0.25, 0.9, q); }
        halo = Math.max(halo, 1 - smooth(0.8, 2.6, q));
        if (n.live && y > -0.2 * n.b && x > 0) crack = Math.max(crack, (1 - smooth(0.05, 0.14, Math.abs(q - 0.93))) * smooth(0.35, 0.6, fbm(u, v, 90, 60, 93, 2)));
      }
    }
    const w = u + du / tile + (fbm(u, v, 9, 3, 1, 3) - 0.5) * 0.026 + (fbm(u, v, 40, 12, 9, 2) - 0.5) * 0.0025;
    const board = fbm(w, v, 14, 1, 2, 2);            // slow tone change
    const band = fbm(w, v, 70, 2, 3, 3);             // growth bands
    const fine = fbm(w, v, 380, 14, 4, 3);           // fibre
    const mottle = fbm(u, v, 46, 26, 10, 3);         // interlocked-grain mottling
    const pore = smooth(0.74, 0.95, noise(w * 1300, v * 100, 1300, 100, 5)) * smooth(0.35, 0.65, fbm(w, v, 40, 10, 6, 2));
    const t = clamp(0.5 + (board - 0.5) * 0.85 + (band - 0.5) * 0.85 + (fine - 0.5) * 0.95 + (mottle - 0.5) * 0.35);
    let c = t < 0.5 ? mix3(dark, mid, smooth(-0.15, 0.5, t)) : mix3(mid, light, (t - 0.5) * 1.7);
    c = mix3(c, [124, 68, 30], 0.35 * smooth(0.5, 0.75, fbm(w, v, 11, 2, 7, 2)));   // reddish zones
    c = mix3(c, [94, 74, 38], 0.35 * smooth(0.5, 0.75, fbm(w, v, 8, 2, 8, 2)));     // olive zones
    c = mix3(c, [50, 29, 13], pore * 0.45);
    c = mix3(c, [74, 36, 14], halo * 0.6);
    k = Math.min(k, kMax); c = mix3(c, mix3([24, 12, 6], [104, 54, 23], smooth(0.3, 0.75, ring)), k * 0.9);
    c = mix3(c, [22, 12, 6], crack * 0.8);
    return { c, r: 0.88 + 0.2 * (1 - t) + pore * 0.1, h: fine * 0.7 - pore * 0.12 - crack * 1.2 };
  }, { normal: 0.9 });
}

// Rotary/sliced veneer face, grain along v. u = across the seat (0 = -X), v = 0 at front edge .. 1 at lip.
export function veneer(w, h, face) {
  const dark = [98, 58, 25], mid = [142, 91, 42], light = [168, 115, 57], streakC = [194, 141, 72];
  const S = face === 'top' ? 100 : 200;
  return bake(w, h, (u, v) => {
    const wv = u + (fbm(u, v, 5, 2, S, 3) - 0.5) * 0.045;
    const board = fbm(wv, v, 7, 1, S + 1, 2), band = fbm(wv, v, 26, 2, S + 2, 3);
    const fine = fbm(wv, v, 220, 11, S + 3, 3), fleck = noise(wv * 760, v * 70, 760, 70, S + 4), mottle = fbm(u, v, 26, 18, S + 7, 3);
    const pore = smooth(0.82, 0.96, fleck);
    let t = clamp(0.5 + (board - 0.5) * 0.7 + (band - 0.5) * 0.85 + (fine - 0.5) * 0.9 + (mottle - 0.5) * 0.35);
    let streak = 0, shade = 0;
    const e = (fbm(u, v, 30, 14, S + 5, 3) - 0.5) * 0.007;
    if (face === 'top') {
      // sapwood streak: full width on the lip, tapering to a point before the front edge
      const p = clamp((v - 0.13) / 0.50);
      const right = mix(0.532, 0.515, smooth(0.5, 1, v)), left = right - 0.053 * Math.pow(p, 0.8);
      streak = v > 0.13 ? smooth(left - 0.002, left + 0.003, u + e) * (1 - smooth(right - 0.003, right + 0.002, u + e)) : 0;
      shade += 0.13 * (1 - smooth(0.0, 0.012, Math.abs(u + e - 0.215) - 0.014)) * smooth(0.35, 0.8, v);
      shade += 0.13 * smooth(0.77, 0.80, u + e) * (1 - smooth(0.86, 0.90, u + e));
      shade -= 0.10 * smooth(right, right + 0.01, u + e) * (1 - smooth(right + 0.05, right + 0.2, u));
    } else {
      streak = 0.75 * smooth(0.170, 0.174, u + e * 0.4) * (1 - smooth(0.222, 0.226, u + e * 0.4));
      shade -= 0.16 * smooth(0.818, 0.822, u + e * 0.4);
      shade -= 0.12 * smooth(0.226, 0.23, u) * (1 - smooth(0.25, 0.33, u));
    }
    t = clamp(t + shade);
    let c = t < 0.5 ? mix3(dark, mid, smooth(-0.1, 0.5, t)) : mix3(mid, light, (t - 0.5) * 1.6);
    c = mix3(c, [136, 76, 33], 0.35 * smooth(0.45, 0.7, fbm(wv, v, 6, 2, S + 6, 2)) * (1 - streak));
    c = mix3(c, mix3(streakC, [162, 110, 52], clamp((0.62 - fine) * 1.6)), streak * 0.85);
    c = mix3(c, [72, 42, 19], pore * 0.32);
    return { c, r: 0.88 + 0.18 * (1 - t) + pore * 0.1, h: fine * 0.6 - pore * 0.1 };
  }, { normal: 0.9, wrap: false });
}

// Plywood edge: u along the perimeter (tileable), v through the thickness (0 = underside, 1 = top)
export function plyEdge(w, h, plies = 7) {
  return bake(w, h, (u, v) => {
    const y = v + (fbm(u, 0.5, 40, 2, 300, 3) - 0.5) * 0.035;
    const p = clamp(y, 0, 0.9999) * plies, i = Math.floor(p), f = p - i;
    const glue = 1 - smooth(0.05, 0.17, Math.min(f, 1 - f));
    const cross = i % 2;                             // alternate end grain / long grain plies
    const fib = cross ? fbm(u, v, 700, 6, 310 + i, 2) : fbm(u, v, 90, 40, 330 + i, 3);
    let c = cross ? [168, 113, 55] : [196, 142, 79];
    c = mix3(c, [136, 86, 38], clamp((0.62 - fib) * 1.7));
    c = mix3(c, [96, 57, 25], glue * (0.45 + 0.5 * fbm(u, v, 60, 3, 350, 2)));
    const pit = smooth(0.86, 0.95, fbm(u, v, 170, 10, 360, 2)); c = mix3(c, [70, 40, 18], pit);
    c = mix3(c, [144, 93, 44], 0.35 * fbm(u, 0.2, 14, 2, 370, 2));
    return { c, r: 0.9 + 0.1 * glue, h: -glue * 0.8 + fib * 0.5 - pit };
  }, { normal: 0.8 });
}
