// Procedural, tileable surface textures (periodic value noise). No image files involved.
import * as THREE from 'three';
const S = 512;
function noise(cells, seed) { // periodic value noise with cells x cells lattice
  let s = seed; const rnd = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
  const L = Float32Array.from({ length: cells * cells }, rnd), out = new Float32Array(S * S), f = t => t * t * (3 - 2 * t);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const X = x / S * cells, Y = y / S * cells, i = X | 0, j = Y | 0, u = f(X - i), v = f(Y - j), I = (i + 1) % cells, J = (j + 1) % cells;
    out[y * S + x] = (L[j * cells + i] * (1 - u) + L[j * cells + I] * u) * (1 - v) + (L[J * cells + i] * (1 - u) + L[J * cells + I] * u) * v;
  }
  return out;
}
const fbm = (list, seed) => { const o = new Float32Array(S * S); let w = 0; list.forEach(([c, a], k) => { w += a; noise(c, seed + k * 977).forEach((v, i) => { o[i] += v * a; }); }); return o.map(v => v / w); };
const tex = (px, srgb) => { const t = new THREE.DataTexture(px, S, S, THREE.RGBAFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.needsUpdate = true; return t; };

const RECIPES = {
  rubber: { height: [[128, 1], [64, .6]], blot: [[4, 1], [9, .6], [30, .3]], tint: [1, .98, .95], spread: .08, rough: .10, bump: .2 },
  cast:   { height: [[90, 1], [180, .7]], blot: [[5, 1], [12, .7], [40, .4]], tint: [1, .99, .965], spread: .10, rough: .16, bump: .16 },
  steel:  { height: [[60, 1], [150, .6]], blot: [[6, 1], [15, .8], [45, .5]], tint: [1, .97, .93], spread: .13, rough: .18, bump: .14 },
  chrome: { height: [[40, 1], [120, .3]], blot: [[4, 1], [11, .6], [60, .3]], tint: [1, .99, .97], spread: .06, rough: .22, bump: .03 },
};
export function makeTextures(name) {
  const R = RECIPES[name], h = fbm(R.height, 11), b = fbm(R.blot, 71), c = new Uint8Array(S * S * 4), m = new Uint8Array(S * S * 4), n = new Uint8Array(S * S * 4);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const i = y * S + x, k = Math.min(1, Math.max(0, (b[i] - .5) * 2.2 + .5)); // 0 = clean, 1 = tarnished
    for (let q = 0; q < 3; q++) c[i * 4 + q] = 255 * (1 - R.spread * k) * (1 - (1 - R.tint[q]) * k);
    m[i * 4] = 255; m[i * 4 + 1] = 255 * (1 - R.rough * (1 - k)); m[i * 4 + 2] = 255;
    const dx = (h[y * S + (x + 1) % S] - h[y * S + (x + S - 1) % S]) * R.bump, dy = (h[((y + 1) % S) * S + x] - h[((y + S - 1) % S) * S + x]) * R.bump, l = 1 / Math.hypot(dx, dy, 1);
    n[i * 4] = 127.5 + 127.5 * -dx * l; n[i * 4 + 1] = 127.5 + 127.5 * -dy * l; n[i * 4 + 2] = 127.5 + 127.5 * l;
    c[i * 4 + 3] = m[i * 4 + 3] = n[i * 4 + 3] = 255;
  }
  const orm = tex(m); return { map: tex(c, true), roughnessMap: orm, metalnessMap: orm, normalMap: tex(n) };
}
