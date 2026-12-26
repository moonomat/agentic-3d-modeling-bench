// Procedural, tileable surface textures (no image files): value-noise based casting skin and turned grooves.
import * as THREE from 'three';
const hash = (x, y, s) => { let h = (x * 374761393 + y * 668265263 + s * 1274126177) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967295; };
const f = t => t * t * (3 - 2 * t);
function noise(u, v, n, s) { // periodic value noise, n cells per tile
  const x = u * n, y = v * n, i = Math.floor(x), j = Math.floor(y), a = f(x - i), b = f(y - j), w = k => ((k % n) + n) % n;
  const g = (p, q) => hash(w(p), w(q), s);
  return (g(i, j) * (1 - a) + g(i + 1, j) * a) * (1 - b) + (g(i, j + 1) * (1 - a) + g(i + 1, j + 1) * a) * b;
}
const tex = (n, fn, srgb) => {
  const d = new Uint8Array(n * n * 4); let k = 0;
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const c = fn(x, y); for (let i = 0; i < 3; i++) d[k++] = Math.max(0, Math.min(255, Math.round(c[i] * 255))); d[k++] = 255; }
  const t = new THREE.DataTexture(d, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true;
  if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t;
};
function set(n, height, bump, rough, color) {
  const H = new Float32Array(n * n); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) H[y * n + x] = height(x / n, y / n);
  const h = (x, y) => H[((y + n) % n) * n + (x + n) % n];
  return {
    normalMap: tex(n, (x, y) => { const v = new THREE.Vector3((h(x - 1, y) - h(x + 1, y)) * bump, (h(x, y - 1) - h(x, y + 1)) * bump, 1).normalize(); return [v.x * .5 + .5, v.y * .5 + .5, v.z * .5 + .5]; }),
    roughnessMap: tex(n, (x, y) => [1, rough(x / n, y / n, h(x, y)), 1]),
    map: tex(n, (x, y) => { const c = color(x / n, y / n, h(x, y)); return [c, c, c]; }, true),
  };
}
export const castSkin = () => set(512,
  (u, v) => .5 * noise(u, v, 48, 1) + .3 * noise(u, v, 110, 2) + .2 * noise(u, v, 14, 3), 1.5,
  (u, v, h) => .50 + .14 * h + .08 * noise(u, v, 7, 5), (u, v, h) => .93 + .05 * h + .02 * noise(u, v, 5, 6));
export const turnedSkin = () => set(256, // grooves run along u
  (u, v) => .7 * noise(u * .0 + .13, v, 64, 7) + .3 * noise(u, v, 24, 8), .55,
  (u, v, h) => .24 + .14 * h, (u, v, h) => .95 + .05 * h);
