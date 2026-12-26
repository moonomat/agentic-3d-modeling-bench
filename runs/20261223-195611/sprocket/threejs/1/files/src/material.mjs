import * as THREE from 'three';
// Procedural satin steel: tileable multi-octave value noise -> colour, roughness/metalness and normal maps.
export function buildSteelMaterial(f) {
  const n = f.textureSize; let s = f.seed >>> 0;
  const rnd = () => { s = (s + 0x6d2b79f5) >>> 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const noise = (cells) => { // periodic, smooth interpolated lattice noise in [-1,1]
    const g = Float32Array.from({ length: cells * cells }, () => rnd() * 2 - 1), out = new Float32Array(n * n), fade = (t) => t * t * (3 - 2 * t);
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
      const u = x / n * cells, v = y / n * cells, i = u | 0, j = v | 0, a = fade(u - i), b = fade(v - j), i1 = (i + 1) % cells, j1 = (j + 1) % cells;
      out[y * n + x] = (g[j * cells + i] * (1 - a) + g[j * cells + i1] * a) * (1 - b) + (g[j1 * cells + i] * (1 - a) + g[j1 * cells + i1] * a) * b;
    }
    return out;
  };
  const fine = noise(256), mid = noise(128), coarse = noise(40), blotch = noise(7);
  const tex = (fn, srgb) => {
    const d = new Uint8Array(n * n * 4);
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const c = fn(x, y); for (let k = 0; k < 3; k++) d[4 * (y * n + x) + k] = Math.max(0, Math.min(255, Math.round(c[k] * 255))); d[4 * (y * n + x) + 3] = 255; }
    const t = new THREE.DataTexture(d, n, n, THREE.RGBAFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true;
    if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t;
  };
  const enc = (c) => c <= 0.0031308 ? 12.92 * c : 1.055 * c ** (1 / 2.4) - 0.055;
  const at = (a, x, y) => a[((y + n) % n) * n + (x + n) % n], hgt = (x, y) => 0.4 * at(fine, x, y) + at(mid, x, y) + 0.8 * at(coarse, x, y);
  const map = tex((x, y) => { const k = 1 + f.colorVariation * (0.6 * at(blotch, x, y) + 0.4 * at(coarse, x, y) + 0.3 * at(mid, x, y)); return f.color.map((c) => enc(c * k)); }, true);
  const orm = tex((x, y) => [1, f.roughness + f.roughnessVariation * (0.4 * at(blotch, x, y) + 0.35 * at(coarse, x, y) + 0.3 * at(fine, x, y)), f.metalness]);
  const nrm = tex((x, y) => {
    const dx = -(hgt(x + 1, y) - hgt(x - 1, y)) * f.grain, dy = -(hgt(x, y + 1) - hgt(x, y - 1)) * f.grain, l = Math.hypot(dx, dy, 1);
    return [dx / l * 0.5 + 0.5, dy / l * 0.5 + 0.5, 1 / l * 0.5 + 0.5];
  });
  map.name = 'steel_color'; orm.name = 'steel_roughness_metalness'; nrm.name = 'steel_grain_normal';
  return new THREE.MeshStandardMaterial({ name: 'satin_steel', map, roughnessMap: orm, metalnessMap: orm, normalMap: nrm, normalScale: new THREE.Vector2(1, 1), roughness: 1, metalness: 1 });
}
