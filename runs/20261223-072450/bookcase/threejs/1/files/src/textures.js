import * as THREE from 'three';
// Procedural stained-pine textures: everything below is computed from seeded value noise.
const hash = (x, y, s) => { let h = Math.imul(x, 374761393) ^ Math.imul(y, 668265263) ^ Math.imul(s, 1274126177);
  h = Math.imul(h ^ (h >>> 13), 1274126177); h = Math.imul(h ^ (h >>> 15), 2246822519); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
const mod = (a, n) => ((a % n) + n) % n;
/** value noise 0..1, periodic with integer periods px,py */
function noise(x, y, px, py, s) {
  const xi = Math.floor(x), yi = Math.floor(y); let fx = x - xi, fy = y - yi;
  fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy);
  const x0 = mod(xi, px), x1 = mod(xi + 1, px), y0 = mod(yi, py), y1 = mod(yi + 1, py);
  const a = hash(x0, y0, s), b = hash(x1, y0, s), c = hash(x0, y1, s), d = hash(x1, y1, s);
  return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy;
}
function fbm(x, y, px, py, s, o = 3) { let v = 0, a = 0.5, t = 0;
  for (let i = 0; i < o; i++) { v += a * noise(x, y, px, py, s + i * 17); t += a; a *= 0.5; x *= 2; y *= 2; px *= 2; py *= 2; } return v / t; }
const ss = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
const mix = (a, b, t) => a + (b - a) * t;

function toTexture(w, h, fill, srgb) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const ctx = c.getContext('2d'), im = ctx.createImageData(w, h);
  fill(im.data); ctx.putImageData(im, 0, 0);
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; t.flipY = false;
  t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
  t.userData.mimeType = 'image/jpeg';
  return t;
}

export const FRAME_TILE = [100, 30]; // cm covered by one tile (along grain, across)
export function frameTextures() {
  const W = 2048, H = 1024, hgt = new Float32Array(W * H);
  const map = toTexture(W, H, d => {
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const u = x / W, v = y / H, i = y * W + x;
      const wv = v + (fbm(u * 3, v * 4, 3, 4, 5, 2) - 0.5) * 0.05;
      const blotch = fbm(u * 9, v * 9, 9, 9, 11, 3) - 0.5;
      const tone = fbm(u * 4, v * 14, 4, 14, 23, 3);
      const streak = fbm(u * 7, wv * 70, 7, 70, 31, 3) - 0.5;
      const fine = noise(u * 40, wv * 300, 40, 300, 41) - 0.5;
      const ringT = mod(fbm(u * 2, wv * 6, 2, 6, 53, 2) * 7 + noise(u * 24, wv * 90, 24, 90, 59) * 0.12, 1);
      const ring = ss(0, 0.8, ringT) * (1 - ss(0.93, 1, ringT)) - 0.45;
      const dens = ss(0.42, 0.75, fbm(u * 12, v * 26, 12, 26, 61, 2));
      const pore = Math.max(ss(0.72, 0.95, noise(u * 48, wv * 430, 48, 430, 71)), 0.7 * ss(0.74, 0.95, noise(u * 110, wv * 512, 110, 512, 73))) * mix(0.15, 1, dens);
      const speck = hash(x, y, 83) - 0.5;
      const L = 1 + blotch * 0.24 + streak * 0.17 + fine * 0.05 - ring * 0.055 - pore * 0.30 + speck * 0.05;
      const k = ss(0.3, 0.7, tone);
      d[i * 4] = mix(141, 157, k) * L; d[i * 4 + 1] = mix(108, 115, k) * L; d[i * 4 + 2] = mix(87, 82, k) * L; d[i * 4 + 3] = 255;
      hgt[i] = -pore * 0.8 + fine * 0.35 + streak * 0.4;
    }
  }, true);
  const normalMap = toTexture(W, H, d => {
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const i = y * W + x, gx = hgt[y * W + (x + 1) % W] - hgt[y * W + (x + W - 1) % W],
        gy = hgt[((y + 1) % H) * W + x] - hgt[((y + H - 1) % H) * W + x];
      const nx = -gx * 0.13, ny = gy * 0.13, l = Math.hypot(nx, ny, 1);
      d[i * 4] = (nx / l * 0.5 + 0.5) * 255; d[i * 4 + 1] = (ny / l * 0.5 + 0.5) * 255; d[i * 4 + 2] = (1 / l * 0.5 + 0.5) * 255; d[i * 4 + 3] = 255;
    }
  }, false);
  return { map, normalMap };
}

/** Rotary-cut plywood: one image row-block per back panel, broad cathedral figure, optional knots. */
export function plywoodTexture(count, wcm, hcm) {
  const W = 1536, RH = Math.round(W * hcm / wcm), H = RH * count, BIG = 4096;
  const knots = { 2: [[0.33, 0.24, 1.4], [0.27, 0.62, 2.0], [0.40, 0.75, 1.5], [0.42, 0.13, 1.0]],
                  3: [[0.74, 0.06, 1.8], [0.75, 0.42, 1.6], [0.62, 0.50, 1.2]] };
  const tint = [1.02, 1.0, 1.0, 0.98, 0.97];
  return toTexture(W, H, d => {
    for (let k = 0; k < count; k++) for (let yy = 0; yy < RH; yy++) for (let x = 0; x < W; x++) {
      const X = x / W * wcm, Y = yy / RH * hcm, s = 100 + k * 37;
      let h = fbm(X / 42 + 3, Y / 9 + 5, BIG, BIG, s, 3) * 2.2 + Y * 0.016, dark = 0, swirl = 0;
      for (const [kx, ky, r] of knots[k] || []) {
        const dx = (X - kx * wcm) / 1.5, dy = Y - ky * hcm, q = Math.hypot(dx, dy), e = Math.exp(-q * q / (r * r * 5));
        const ang = Math.atan2(dy, dx);
        h += e * 0.9; dark += Math.exp(-q * q / (r * r * 1.4)) * (0.35 + 0.65 * noise(ang * 2.2 + 9, q * 0.9, BIG, BIG, s + 7));
        swirl += e * Math.sin(q * 5 + noise(ang * 3 + 9, q, BIG, BIG, s + 8) * 4) * 0.5;
      }
      h += (noise(X / 2.6, Y / 0.42, BIG, BIG, s + 3) - 0.5) * 0.075 + (noise(X / 0.7, Y / 0.16, BIG, BIG, s + 4) - 0.5) * 0.02;
      const t = mod(h * 3.6, 1);
      const ev = noise(X / 5, Y / 1.6, BIG, BIG, s + 25);                      // line strength varies along the contour
      const edge = ss(0, 0.012, t) * (1 - ss(0.02, 0.09, t)) * mix(0.1, 0.8, ev), warm = 1 - ss(0.0, 0.55, t), late = ss(0.55, 1, t);
      const on = ss(0.35, 0.65, fbm(X / 16, Y / 7, BIG, BIG, s + 9, 2));       // figure fades in and out
      const blotch = fbm(X / 9, Y / 6, BIG, BIG, s + 12, 3) - 0.5;
      const streak = fbm(X / 9, Y / 0.35, BIG, BIG, s + 15, 2) - 0.5;
      const dens = ss(0.45, 0.8, fbm(X / 8, Y / 3, BIG, BIG, s + 18, 2));
      const pore = ss(0.76, 0.95, noise(X / 1.3, Y / 0.06, BIG, BIG, s + 21)) * mix(0.08, 1, dens);
      const L = tint[k % tint.length] * (1 + blotch * 0.2 + streak * 0.07 + edge * 0.09 * on - late * 0.085 * on
        - pore * 0.17 - Math.min(1, dark) * 0.26 + swirl * 0.06 + (hash(x, yy, s) - 0.5) * 0.045);
      const w = Math.min(1, (warm * 0.5 + edge * 0.45) * on), i = ((k * RH + yy) * W + x) * 4;
      d[i] = mix(143, 163, w) * L; d[i + 1] = mix(112, 122, w) * L; d[i + 2] = mix(91, 82, w) * L; d[i + 3] = 255;
    }
  }, true);
}
