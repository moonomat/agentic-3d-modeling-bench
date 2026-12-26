// Procedural, tileable surface textures (no image files).
import * as THREE from 'three';
const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
/** Wrapped Worley: returns {edge: distance F2-F1, id} height field in cells. */
function pebble(size, cells, seed) {
  const r = rng(seed), px = [], h = new Float32Array(size * size), id = new Float32Array(size * size);
  for (let i = 0; i < cells * cells; i++) px.push([r(), r(), r()]);
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
    const fx = x / size * cells, fy = y / size * cells, cx = Math.floor(fx), cy = Math.floor(fy); let a = 9, b = 9, k = 0;
    for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) {
      const q = px[((cy + j + cells) % cells) * cells + (cx + i + cells) % cells], d = Math.hypot(cx + i + .1 + .8 * q[0] - fx, cy + j + .1 + .8 * q[1] - fy);
      if (d < a) { b = a; a = d; k = q[2]; } else if (d < b) b = d;
    }
    const e = Math.min(1, (b - a) / .38); h[y * size + x] = 1 - (1 - e) * (1 - e); id[y * size + x] = k;
  }
  return { h, id };
}
function valueNoise(size, cells, seed) {
  const r = rng(seed), g = Float32Array.from({ length: cells * cells }, r), o = new Float32Array(size * size), s = t => t * t * (3 - 2 * t);
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
    const fx = x / size * cells, fy = y / size * cells, a = Math.floor(fx), b = Math.floor(fy), u = s(fx - a), v = s(fy - b), G = (i, j) => g[(j % cells) * cells + i % cells];
    o[y * size + x] = (G(a, b) * (1 - u) + G(a + 1, b) * u) * (1 - v) + (G(a, b + 1) * (1 - u) + G(a + 1, b + 1) * u) * v;
  }
  return o;
}
function tex(size, fn, srgb, repeat, name) {
  const d = new Uint8Array(size * size * 4);
  for (let i = 0; i < size * size; i++) { const c = fn(i % size, (i / size) | 0, i); for (let k = 0; k < 3; k++) d[i * 4 + k] = Math.max(0, Math.min(255, Math.round(c[k] * 255))); d[i * 4 + 3] = 255; }
  const t = new THREE.DataTexture(d, size, size, THREE.RGBAFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(repeat, repeat); t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true;
  t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.name = name; t.needsUpdate = true; return t;
}
const normalFrom = (h, size, k) => (x, y) => {
  const H = (i, j) => h[((j + size) % size) * size + (i + size) % size], dx = (H(x + 1, y) - H(x - 1, y)) * k, dy = (H(x, y + 1) - H(x, y - 1)) * k, l = Math.hypot(dx, dy, 1);
  return [.5 - dx / l / 2, .5 - dy / l / 2, .5 + 1 / l / 2];
};
/** UVs are in metres, so repeat = 1 / tile size. */
export function leather({ size = 1024, tile = .11, cells = 74, bump = .55, rough = [.44, .60] }) {
  const { h, id } = pebble(size, cells, 7), n = valueNoise(size, 18, 3), f = valueNoise(size, 256, 5), H = h.map((v, i) => v * (.75 + .5 * id[i]) + .35 * n[i] + .12 * f[i]);
  return {
    normalMap: tex(size, normalFrom(H, size, bump), false, 1 / tile, 'leather_normal'),
    roughnessMap: tex(size, (x, y, i) => { const r = rough[1] - (rough[1] - rough[0]) * h[i] * (.8 + .2 * n[i]); return [1, r, 0]; }, false, 1 / tile, 'leather_roughness'),
    map: tex(size, (x, y, i) => { const c = .86 + .10 * h[i] + .04 * id[i]; return [c, c, c]; }, true, 1 / tile, 'leather_color'),
  };
}
export function plasticGrain({ size = 512, tile = .05, bump = .8, rough = [.50, .66] }) {
  const a = valueNoise(size, 128, 11), b = valueNoise(size, 64, 12), c = valueNoise(size, 8, 13), H = a.map((v, i) => v * .6 + b[i] * .6);
  return {
    normalMap: tex(size, normalFrom(H, size, bump), false, 1 / tile, 'plastic_normal'),
    roughnessMap: tex(size, (x, y, i) => [1, rough[0] + (rough[1] - rough[0]) * (.5 * H[i] + .5 * c[i]), 0], false, 1 / tile, 'plastic_roughness'),
  };
}
