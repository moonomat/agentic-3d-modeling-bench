// Procedural PBR materials (textures are computed here, nothing is loaded).
import * as THREE from 'three';
const N = 512;
function rng(seed) { return () => { seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t ^= t + Math.imul(t ^ t >>> 7, 61 | t); return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
// tileable value noise with fx * fz lattice cells
function noise(fx, fz, seed) { const r = rng(seed), L = Float32Array.from({ length: fx * fz }, () => r() * 2 - 1), o = new Float32Array(N * N), s = t => t * t * (3 - 2 * t);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const u = x / N * fx, v = y / N * fz, i = u | 0, j = v | 0, a = s(u - i), b = s(v - j), g = (p, q) => L[(p % fx) + fx * (q % fz)]; o[y * N + x] = (g(i, j) * (1 - a) + g(i + 1, j) * a) * (1 - b) + (g(i, j + 1) * (1 - a) + g(i + 1, j + 1) * a) * b; } return o; }
const mix = (...l) => { const o = new Float32Array(N * N); for (const [w, a] of l) for (let i = 0; i < o.length; i++) o[i] += w * a[i]; return o; };
function texture(fn, srgb, name) { const d = new Uint8Array(N * N * 4); for (let i = 0; i < N * N; i++) { const c = fn(i); for (let k = 0; k < 3; k++) d[4 * i + k] = Math.max(0, Math.min(255, Math.round(c[k] * 255))); d[4 * i + 3] = 255; }
  const t = new THREE.DataTexture(d, N, N, THREE.RGBAFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.name = name; t.needsUpdate = true; return t; }
const normals = (h, k, name) => texture(i => { const x = i % N, y = i / N | 0, a = (h[y * N + (x + 1) % N] - h[y * N + (x + N - 1) % N]) * k, b = (h[((y + 1) % N) * N + x] - h[((y + N - 1) % N) * N + x]) * k, l = Math.hypot(a, b, 1); return [.5 - a / l / 2, .5 - b / l / 2, .5 + .5 / l]; }, false, name);
function make(name, { grain, stain, color, metal, rough, roughVar, stainVar, bump }) {
  return new THREE.MeshStandardMaterial({ name, color: 0xffffff, metalness: 1, roughness: 1,
    map: texture(i => { const k = 1 + stainVar * stain[i] + 0.02 * grain[i]; return color.map(c => c * k); }, true, name + '_colour'),
    ...(() => { const t = texture(i => [1, rough + roughVar * (0.6 * stain[i] + 0.4 * grain[i]), metal], false, name + '_roughness_metalness'); return { roughnessMap: t, metalnessMap: t }; })(),
    normalMap: normals(grain, bump, name + '_normal') });
}
export const TILE = 24; // mm covered by one texture repeat
export function castAluminium() {
  return make('die_cast_aluminium', { grain: mix([.55, noise(96, 96, 1)], [.3, noise(48, 48, 2)], [.35, noise(170, 170, 3)]), stain: mix([.6, noise(5, 5, 4)], [.3, noise(12, 12, 5)], [.2, noise(30, 30, 6)]),
    color: [.725, .728, .725], metal: .85, rough: .5, roughVar: .07, stainVar: .028, bump: .4 });
}
export function machinedAluminium() {
  return make('machined_aluminium', { grain: mix([.7, noise(4, 200, 11)], [.4, noise(8, 100, 12)], [.12, noise(60, 60, 13)]), stain: mix([.7, noise(6, 6, 14)], [.3, noise(20, 20, 15)]),
    color: [.845, .85, .855], metal: .95, rough: .33, roughVar: .07, stainVar: .025, bump: .3 });
}
