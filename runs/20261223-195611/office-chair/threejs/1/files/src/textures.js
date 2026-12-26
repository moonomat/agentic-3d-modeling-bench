// Procedural, tileable surface textures (no image files involved).
import * as THREE from 'three';
function rng(seed) { return () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
// tileable cellular pattern: returns F2-F1 per pixel (0 in the creases between cells)
function cellular(N, cells, seed, stretch = 1) {
  const r = rng(seed), px = [], out = new Float32Array(N * N), id = new Float32Array(N * N);
  for (let i = 0; i < cells * cells; i++) px.push([r(), r(), r()]);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const u = x / N * cells, v = y / N * cells, cx = Math.floor(u), cy = Math.floor(v); let a = 9, b = 9, w = 0;
    for (let j = -2; j <= 2; j++) for (let i = -2; i <= 2; i++) {
      const c = px[((cy + j + cells) % cells) * cells + (cx + i + cells) % cells];
      const dx = cx + i + c[0] - u, dy = (cy + j + c[1] - v) * stretch, d = Math.sqrt(dx * dx + dy * dy);
      if (d < a) { b = a; a = d; w = c[2]; } else if (d < b) b = d;
    }
    out[y * N + x] = b - a; id[y * N + x] = w;
  }
  return [out, id];
}
function smoothNoise(N, cells, seed) { // tileable value noise
  const r = rng(seed), g = Array.from({ length: cells * cells }, () => r()), o = new Float32Array(N * N), s = (t) => t * t * (3 - 2 * t);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const u = x / N * cells, v = y / N * cells, i = u | 0, j = v | 0, a = s(u - i), b = s(v - j), q = (p, k) => g[(k % cells) * cells + p % cells]; o[y * N + x] = (q(i, j) * (1 - a) + q(i + 1, j) * a) * (1 - b) + (q(i, j + 1) * (1 - a) + q(i + 1, j + 1) * a) * b; }
  return o;
}
function toTexture(N, fn, srgb) {
  const c = document.createElement('canvas'); c.width = c.height = N; const x = c.getContext('2d'), im = x.createImageData(N, N);
  for (let i = 0; i < N * N; i++) { const p = fn(i % N, (i / N) | 0); im.data[i * 4] = p[0]; im.data[i * 4 + 1] = p[1]; im.data[i * 4 + 2] = p[2]; im.data[i * 4 + 3] = 255; }
  x.putImageData(im, 0, 0); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = 8; return t;
}
const normalFrom = (N, h, k) => toTexture(N, (x, y) => {
  const at = (a, b) => h[((b + N) % N) * N + (a + N) % N], dx = (at(x + 1, y) - at(x - 1, y)) * k, dy = (at(x, y + 1) - at(x, y - 1)) * k; // canvas y down, flipY on upload
  const l = Math.hypot(dx, dy, 1); return [127.5 - 127.5 * dx / l, 127.5 + 127.5 * dy / l, 127.5 + 127.5 / l].map(Math.round);
});
const roughFrom = (N, f) => toTexture(N, (x, y) => { const v = Math.round(255 * Math.min(1, Math.max(0, f(y * N + x)))); return [255, v, 0]; });
export function leather({ cells, relief, roughness }) {
  const N = 1024, [c, id] = cellular(N, cells, 11, 1.12), broad = smoothNoise(N, 9, 5), fine = smoothNoise(N, 256, 8), h = new Float32Array(N * N);
  for (let i = 0; i < N * N; i++) { const e = Math.min(1, c[i] / 0.32); h[i] = (1 - (1 - e) ** 2) * (0.86 + 0.12 * broad[i]) + 0.22 * id[i] + 0.12 * fine[i]; }
  return { normal: normalFrom(N, h, 1.05 * relief), rough: roughFrom(N, (i) => roughness + 0.12 * (1 - Math.min(1, c[i] / 0.3)) + 0.03 * (broad[i] - 0.5)) };
}
export function plastic({ cells, relief, roughness }) {
  const N = 512, [c, id] = cellular(N, cells, 23), broad = smoothNoise(N, 12, 6), h = new Float32Array(N * N);
  for (let i = 0; i < N * N; i++) h[i] = Math.min(1, c[i] / 0.5) * (0.5 + 0.5 * id[i]) + 0.1 * broad[i];
  return { normal: normalFrom(N, h, relief), rough: roughFrom(N, (i) => roughness + 0.1 * (id[i] - 0.5)) };
}
export function fabric() {
  const N = 256, h = new Float32Array(N * N), t = 16;
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const a = (x / N * t), b = (y / N * t), over = ((a | 0) + (b | 0)) % 2; h[y * N + x] = over ? Math.sin(Math.PI * (b % 1)) : Math.sin(Math.PI * (a % 1)); }
  return { normal: normalFrom(N, h, 1.6) };
}
