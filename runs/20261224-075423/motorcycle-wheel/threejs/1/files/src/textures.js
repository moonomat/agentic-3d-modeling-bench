// Procedural, tileable PBR textures (no image files). Each returns three DataTextures: colour, rough/metal, normal.
import * as THREE from 'three';
function rng(seed) { let s = seed >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
function noise(seed, px, py) { const r = rng(seed), g = Float32Array.from({ length: px * py }, r), s = t => t * t * (3 - 2 * t);
  return (u, v) => { const x = u * px, y = v * py, i = Math.floor(x), j = Math.floor(y), a = s(x - i), b = s(y - j), q = (I, J) => g[((J % py + py) % py) * px + (I % px + px) % px];
    return (q(i, j) * (1 - a) + q(i + 1, j) * a) * (1 - b) + (q(i, j + 1) * (1 - a) + q(i + 1, j + 1) * a) * b; }; }
export function fbm(seed, px, py = px, oct = 5) { const L = Array.from({ length: oct }, (_, i) => noise(seed + i * 71, px << i, py << i)), n = L.reduce((s, _, i) => s + .5 ** i, 0); return (u, v) => L.reduce((s, f, i) => s + f(u, v) * .5 ** i, 0) / n; }
const sm = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const mix = (a, b, t) => a.map((x, i) => x + (b[i] - x) * t);
function tex(size, fn, name, srgb) { const d = new Uint8Array(size * size * 4); for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) { const c = fn((x + .5) / size, (y + .5) / size), o = (y * size + x) * 4; for (let k = 0; k < 3; k++) d[o + k] = Math.max(0, Math.min(255, Math.round(c[k]))); d[o + 3] = 255; }
  const t = new THREE.DataTexture(d, size, size, THREE.RGBAFormat); t.name = name; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.needsUpdate = true; return t; }
// recipe: surf(u,v) -> { c:[r,g,b] sRGB 0..255, r: roughness, m: metalness }, h(u,v) height
export function surface(name, { size = 512, surf, height, bump = 1 }) {
  const e = 1 / 256;
  return { map: tex(size, (u, v) => surf(u, v).c, name + '_color', true), rm: tex(size, (u, v) => { const s = surf(u, v); return [255, s.r * 255, s.m * 255]; }, name + '_roughmetal'),
    normal: tex(size / 2, (u, v) => { const x = (height(u - e, v) - height(u + e, v)) * bump, y = (height(u, v - e) - height(u, v + e)) * bump, l = Math.hypot(x, y, 1); return [127.5 + 127.5 * x / l, 127.5 - 127.5 * y / l, 127.5 + 127.5 / l]; }, name + '_normal') };
}
// c = clean colour, d = weathered colour; w(u,v) = 0..1 weathering
const R = (bump, height, w, c, d, r, m, grain = 0) => ({ bump, height, surf: (u, v) => { const k = w(u, v); return { c: mix(c, d, k).map(x => x + (grain ? (height(u, v) - .5) * grain : 0)), r: r[0] + (r[1] - r[0]) * k, m: m[0] + (m[1] - m[0]) * k }; } });
const blend = (s, p, q, lo, hi, k = .55) => { const a = fbm(s, p), b = fbm(s + 5, q, q, 4); return (u, v) => sm(lo, hi, a(u, v) * k + b(u, v) * (1 - k)); };
export const recipes = {
  rubber: () => R(.12, fbm(13, 64, 64, 2), blend(11, 4, 12, .2, .9), [80, 76, 69], [98, 88, 73], [.52, .8], [0, 0], 10), // darkened per vertex on the worn faces
  chrome() { const s = fbm(22, 28, 28, 3), z = fbm(25, 5, 5, 3), hz = blend(23, 3, 9, .3, .8), g = fbm(27, 24, 24, 3); return { bump: .06, height: g, surf: (u, v) => { const rust = sm(.74, .92, s(u, v) * .78 + z(u, v) * .3), h = hz(u, v); return { c: mix(mix([168, 167, 161], [146, 142, 132], h), [120, 86, 60], rust), r: .3 + .15 * h + .4 * rust, m: 1 - .75 * rust }; } }; },
  aluminium: () => R(.18, fbm(33, 64, 64, 2), blend(31, 3, 14, .28, .8), [160, 153, 142], [138, 129, 116], [.5, .66], [.68, .5], 12),
  plainSteel: () => R(.3, fbm(43, 40, 40, 3), blend(41, 3, 16, .28, .8), [84, 77, 68], [72, 62, 50], [.5, .64], [.5, .35], 10),
  greasySteel: () => R(.25, fbm(53, 30, 30, 3), blend(51, 4, 14, .28, .8), [50, 45, 37], [38, 33, 26], [.36, .55], [.45, .25], 10),
  spokeSteel() { const a = fbm(61, 1, 2, 4), b = fbm(62, 6, 40, 3); return R(.25, b, (u, v) => sm(.3, .75, a(u, v) * .65 + b(u, v) * .35), [126, 121, 110], [104, 84, 67], [.45, .68], [.8, .45], 14); },
  drumLiner() { const a = fbm(71, 1, 24, 4); return R(.15, a, blend(73, 2, 20, .28, .8), [122, 113, 99], [98, 85, 68], [.42, .6], [.8, .55], 14); },
};
