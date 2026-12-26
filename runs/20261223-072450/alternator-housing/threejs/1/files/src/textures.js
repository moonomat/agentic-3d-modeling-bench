// Procedural, tileable surface textures (no image files): value-noise fields -> normal / roughness / tint maps.
import * as THREE from 'three';
const hash = (x, y, s) => { let h = Math.imul(x, 374761393) ^ Math.imul(y, 668265263) ^ Math.imul(s, 1274126177); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
function noise(u, v, f, s) { // periodic value noise, f cells per tile
  const x = u * f, y = v * f, i = Math.floor(x), j = Math.floor(y), q = (t) => t * t * t * (t * (t * 6 - 15) + 10), a = q(x - i), b = q(y - j), m = (n) => ((n % f) + f) % f;
  const g = (p, r) => hash(m(p), m(r), s);
  return (g(i, j) * (1 - a) + g(i + 1, j) * a) * (1 - b) + (g(i, j + 1) * (1 - a) + g(i + 1, j + 1) * a) * b;
}
const fbm = (u, v, octaves) => { let s = 0, w = 0; for (const [f, a, seed] of octaves) { s += a * noise(u, v, f, seed); w += a; } return s / w; };
function field(n, fn) { const a = new Float32Array(n * n); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) a[y * n + x] = fn(x / n, y / n); return a; }
function tex(n, fn, srgb = false) {
  const d = new Uint8ClampedArray(n * n * 4); for (let i = 0; i < n * n; i++) { const c = fn(i % n, (i / n) | 0); for (let k = 0; k < 3; k++) d[i * 4 + k] = Math.round(255 * Math.min(1, Math.max(0, c[k]))); d[i * 4 + 3] = 255; }
  const t = new THREE.DataTexture(d, n, n, THREE.RGBAFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.flipY = false; t.needsUpdate = true; return t;
}
/** @param o {size, grain:[[freq,amp,seed]..], strength, roughness:[min,max], tint:[min,max]} */
export function surface(o) {
  const n = o.size, h = field(n, (u, v) => fbm(u, v, o.grain)), big = field(n, (u, v) => fbm(u, v, o.mottle)), at = (x, y) => h[((y + n) % n) * n + (x + n) % n];
  return {
    normalMap: tex(n, (x, y) => { const v = new THREE.Vector3((at(x - 1, y) - at(x + 1, y)) * o.strength, (at(x, y - 1) - at(x, y + 1)) * o.strength, 1).normalize(); return [v.x / 2 + 0.5, v.y / 2 + 0.5, v.z / 2 + 0.5]; }),
    roughnessMap: tex(n, (x, y) => { const t = big[y * n + x] * 0.7 + h[y * n + x] * 0.3; const r = o.roughness[0] + (o.roughness[1] - o.roughness[0]) * t; return [1, r, 1]; }),
    map: tex(n, (x, y) => { const t = big[y * n + x] * 0.65 + h[y * n + x] * 0.35, g = o.tint[0] + (o.tint[1] - o.tint[0]) * t; return [g, g, g]; }, true),
  };
}
