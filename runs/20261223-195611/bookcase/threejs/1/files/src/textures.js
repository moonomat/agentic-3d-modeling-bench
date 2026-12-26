// Procedural wood: every pixel is computed here, no image input.
import * as THREE from 'three';

function hash(ix, iy, s) {
  let h = Math.imul(ix, 374761393) ^ Math.imul(iy, 668265263) ^ Math.imul(s, 1274126177);
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  h = Math.imul(h ^ (h >>> 16), 2246822519);
  return ((h ^ (h >>> 13)) >>> 0) / 4294967296;
}
// Value noise in 0..1; px/py = lattice period (0 = not periodic)
function noise(x, y, s, px = 0, py = 0) {
  const x0 = Math.floor(x), y0 = Math.floor(y);
  let fx = x - x0, fy = y - y0;
  fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy);
  const w = (v, p) => (p ? ((v % p) + p) % p : v);
  const xa = w(x0, px), xb = w(x0 + 1, px), ya = w(y0, py), yb = w(y0 + 1, py);
  const a = hash(xa, ya, s), b = hash(xb, ya, s), c = hash(xa, yb, s), d = hash(xb, yb, s);
  return a + (b - a) * fx + (c - a + (a - b - c + d) * fx) * fy;
}
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const smooth = (a, b, v) => { const t = clamp((v - a) / (b - a)); return t * t * (3 - 2 * t); };

function texture(data, w, h, srgb, repeat) {
  const t = new THREE.DataTexture(data, w, h, THREE.RGBAFormat);
  t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
  t.wrapS = t.wrapT = repeat ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping;
  t.magFilter = THREE.LinearFilter;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  t.generateMipmaps = true;
  t.anisotropy = 8;
  t.needsUpdate = true;
  return t;
}

/** Tileable straight-grain solid wood (grain along U): colour + normal map. */
export function solidWood({ lengthMm: L, widthMm: W, pxPerMm }, base) {
  const w = Math.round(L * pxPerMm), h = Math.round(W * pxPerMm);
  const rgb = new Uint8Array(w * h * 4), nrm = new Uint8Array(w * h * 4), hgt = new Float32Array(w * h);
  // periodic noise with cell size in mm, snapped so that it tiles
  const pn = (x, y, cx, cy, s) => {
    const nx = Math.max(1, Math.round(L / cx)), ny = Math.max(1, Math.round(W / cy));
    return noise((x / L) * nx, (y / W) * ny, s, nx, ny);
  };
  const rings = 40;
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
    const x = i / pxPerMm, y = j / pxPerMm;
    const blotch = pn(x, y, 170, 45, 1) * 0.6 + pn(x, y, 70, 20, 2) * 0.4 - 0.5;
    const warp = (pn(x, y, 340, 64, 3) - 0.5) * 5 + (pn(x, y, 90, 24, 4) - 0.5) * 0.9;
    const ph = (y / W) * rings + warp;
    const f = ph - Math.floor(ph);
    const ring = smooth(0, 0.75, f) * (1 - smooth(0.88, 1, f)); // slow early wood, sharp late wood edge
    const ringAmt = 0.25 + 0.75 * pn(x, y, 200, 60, 5);
    const fine = pn(x, y, 60, 1.5, 6) * 0.4 + pn(x, y, 24, 0.7, 7) * 0.35 + pn(x, y, 9, 0.5, 12) * 0.25 - 0.5;
    const pore = smooth(0.78, 0.96, pn(x, y, 17, 0.5, 8)) * smooth(0.45, 0.8, pn(x, y, 80, 7, 9));
    const speck = hash(i, j, 10) - 0.5;
    const v = 1 + blotch * 0.20 - (ring - 0.4) * 0.07 * ringAmt + fine * 0.20 - pore * 0.24 + speck * 0.03;
    const warm = clamp(blotch * 0.10 + (pn(x, y, 120, 30, 11) - 0.5) * 0.10, -0.08, 0.08);
    const k = (j * w + i) * 4;
    rgb[k] = clamp(base[0] * v * (1 + warm * 0.4), 0, 255);
    rgb[k + 1] = clamp(base[1] * v, 0, 255);
    rgb[k + 2] = clamp(base[2] * v * (1 - warm), 0, 255);
    rgb[k + 3] = 255;
    hgt[j * w + i] = fine * 0.35 - pore * 0.6;
  }
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
    const at = (a, b) => hgt[((b + h) % h) * w + ((a + w) % w)];
    const dx = (at(i + 1, j) - at(i - 1, j)) * 0.22, dy = (at(i, j + 1) - at(i, j - 1)) * 0.22;
    const l = 1 / Math.hypot(dx, dy, 1), k = (j * w + i) * 4;
    nrm[k] = Math.round((-dx * l * 0.5 + 0.5) * 255);
    nrm[k + 1] = Math.round((-dy * l * 0.5 + 0.5) * 255);
    nrm[k + 2] = Math.round((l * 0.5 + 0.5) * 255);
    nrm[k + 3] = 255;
  }
  return { map: texture(rgb, w, h, true, true), normalMap: texture(nrm, w, h, false, true) };
}

/**
 * Rotary-cut plywood with wandering cathedral figure, one image for the whole back.
 * `panels` = [{y0,y1,seed,knots:[{x,y,r}]}] in mm, measured from the image origin.
 */
export function plywood({ pxPerMm }, W, H, panels, base) {
  const w = Math.round(W * pxPerMm), h = Math.round(H * pxPerMm);
  const rgb = new Uint8Array(w * h * 4);
  for (let j = 0; j < h; j++) {
    const Y = (j + 0.5) / pxPerMm;
    const p = panels.find((q) => Y >= q.y0 && Y < q.y1) || panels[panels.length - 1];
    const s = p.seed * 100;
    for (let i = 0; i < w; i++) {
      const x = (i + 0.5) / pxPerMm, y = Y - p.y0;
      const wx = x + (noise(x / 130, y / 60, s + 1) - 0.5) * 120;
      const wy = y + (noise(x / 160, y / 90, s + 2) - 0.5) * 70;
      let f = noise(wx / 420, wy / 85, s + 3) * 0.70 + noise(wx / 150, wy / 30, s + 4) * 0.30;
      let knotDark = 0, swirl = 0;
      for (const n of p.knots || []) {
        const dx = (x - n.x) / 1.7, dy = y - n.y;
        const r = Math.hypot(dx, dy) * (0.85 + 0.3 * noise(x / 14, y / 9, s + 20)) / n.r;
        const g = Math.exp(-r * r * 0.35);
        f += 0.30 * g;
        swirl += Math.exp(-r * r * 0.9) * Math.sin(r * 9 + noise(x / 20, y / 8, s + 21) * 4);
        knotDark += Math.exp(-r * r * 3.5) * 0.20 + g * 0.12;
      }
      // jagged ring boundary, as on peeled veneer
      f += (noise(x / 30, y / 4, s + 5) - 0.5) * 0.034 + (noise(x / 11, y / 1.3, s + 6) - 0.5) * 0.016;
      const t = f * 9, band = Math.floor(t), fr = t - band;
      const vis = smooth(0.30, 0.72, noise(x / 130, y / 45, s + 7));            // figure fades in and out
      const line = (1 - smooth(0, 0.10, fr)) * vis;                             // light orange edge
      const tone = (hash(band, 3, s + 8) - 0.5) * 0.07 + (0.5 - fr) * 0.05;      // each ring has its own tone
      const cloud = noise(x / 190, y / 80, s + 9) * 0.6 + noise(x / 60, y / 28, s + 10) * 0.4 - 0.5;
      const fine = noise(x / 34, y / 1.5, s + 11) * 0.6 + noise(x / 12, y / 0.8, s + 12) * 0.4 - 0.5;
      const dash = smooth(0.84, 0.95, noise(x / 13, y / 1.0, s + 13)) * smooth(0.55, 0.8, noise(x / 70, y / 22, s + 14));
      const v = 1 + tone * (0.35 + 0.65 * vis) + cloud * 0.22 + fine * 0.10 - dash * 0.22
        + line * 0.09 - knotDark + swirl * 0.07 + (hash(i, j, 15) - 0.5) * 0.02;
      const warm = clamp(line * 0.11 + tone * 0.6 + (noise(x / 110, y / 45, s + 16) - 0.5) * 0.12, -0.1, 0.18);
      const k = (j * w + i) * 4;
      rgb[k] = clamp(base[0] * v * (1 + warm * 0.35), 0, 255);
      rgb[k + 1] = clamp(base[1] * v, 0, 255);
      rgb[k + 2] = clamp(base[2] * v * (1 - warm), 0, 255);
      rgb[k + 3] = 255;
    }
  }
  return texture(rgb, w, h, true, false);
}
