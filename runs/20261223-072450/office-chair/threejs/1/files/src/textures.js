// Procedural, tileable grain maps computed from scratch (no images).
import * as THREE from 'three';
function rng(seed) { return () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
// pebbled leather: cellular pattern, rounded cells separated by fine creases
function leatherHeight(n, cells, seed) {
  const r = rng(seed), pts = Array.from({ length: cells * cells }, () => [r(), r(), r()]), h = new Float32Array(n * n);
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    const u = x / n * cells, v = y / n * cells, i = Math.floor(u), j = Math.floor(v); let a = 9, b = 9, id = 0;
    for (let dj = -1; dj <= 1; dj++) for (let di = -1; di <= 1; di++) {
      const c = ((j + dj + cells) % cells) * cells + (i + di + cells) % cells, p = pts[c], d = Math.hypot(i + di + p[0] - u, j + dj + p[1] - v);
      if (d < a) { b = a; a = d; id = c; } else if (d < b) b = d;
    }
    const e = Math.min(1, (b - a) / .38); h[y * n + x] = (1 - (1 - e) ** 2) * (.7 + .3 * pts[id][2]);
  }
  return h;
}
// moulded plastic: blurred white noise
function plasticHeight(n, seed) {
  const r = rng(seed); let h = Float32Array.from({ length: n * n }, () => r());
  for (let pass = 0; pass < 3; pass++) { const o = new Float32Array(n * n); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { let s = 0; for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) s += h[((y + j + n) % n) * n + (x + i + n) % n]; o[y * n + x] = s / 9; } h = o; }
  return h.map((v) => (v - .5) * 5 + .5);
}
function canvasTex(n, px) {
  const c = document.createElement('canvas'); c.width = c.height = n; const g = c.getContext('2d'), im = g.createImageData(n, n);
  for (let i = 0; i < n * n; i++) { const p = px(i % n, i / n | 0); im.data[i * 4] = p[0]; im.data[i * 4 + 1] = p[1]; im.data[i * 4 + 2] = p[2]; im.data[i * 4 + 3] = 255; }
  g.putImageData(im, 0, 0); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.flipY = false; t.anisotropy = 8; return t;
}
function maps(n, h, k, r0, r1) {
  const at = (x, y) => h[((y + n) % n) * n + (x + n) % n];
  const normal = canvasTex(n, (x, y) => { const dx = (at(x + 1, y) - at(x - 1, y)) * k, dy = (at(x, y + 1) - at(x, y - 1)) * k, l = Math.hypot(dx, dy, 1); return [(-dx / l * .5 + .5) * 255, (dy / l * .5 + .5) * 255, (1 / l * .5 + .5) * 255]; });
  const rough = canvasTex(n, (x, y) => { const v = Math.max(0, Math.min(1, at(x, y))); return [255, (r1 + (r0 - r1) * v) * 255, 0]; });
  return { normal, rough };
}
export const leatherMaps = () => maps(768, leatherHeight(768, 30, 7), 1.6, .86, 1);
export const plasticMaps = () => maps(512, plasticHeight(512, 11), .9, .9, 1);
