// Procedural wood: everything is computed from periodic gradient noise, no image input.
import * as THREE from 'three';

function noiseGen(seed) {
  const h = (x, y) => {
    let n = Math.imul(x, 374761393) ^ Math.imul(y, 668265263) ^ Math.imul(seed, 1274126177);
    n = Math.imul(n ^ (n >>> 13), 1274126177); n ^= n >>> 16; return (n >>> 0) / 4294967296;
  };
  const f = (t) => t * t * t * (t * (t * 6 - 15) + 10), m = (a, n) => ((a % n) + n) % n;
  /** gradient noise in about -1..1 with period (px,py) in lattice cells */
  return (x, y, px = 4096, py = 4096) => {
    const X = Math.floor(x), Y = Math.floor(y), u = x - X, v = y - Y;
    const g = (i, j) => {
      const a = h(m(X + i, px), m(Y + j, py)) * 6.283185307;
      return Math.cos(a) * (u - i) + Math.sin(a) * (v - j);
    };
    const s = f(u), t = f(v), a = g(0, 0), b = g(1, 0), c = g(0, 1), d = g(1, 1);
    return 1.5 * (a + (b - a) * s + (c + (d - c) * s - a - (b - a) * s) * t);
  };
}
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const mix = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t);

function texture(data, w, h, srgb, repeat) {
  const t = new THREE.DataTexture(data, w, h, THREE.RGBAFormat);
  t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
  t.wrapS = t.wrapT = repeat ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping;
  t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter;
  t.generateMipmaps = true; t.needsUpdate = true;
  return t;
}
function normalMap(H, w, h, k) {
  const d = new Uint8Array(w * h * 4);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = (y * w + x) * 4;
    const dx = (H[y * w + (x + 1) % w] - H[y * w + (x + w - 1) % w]) * k;
    const dy = (H[((y + 1) % h) * w + x] - H[((y + h - 1) % h) * w + x]) * k;
    const l = Math.hypot(dx, dy, 1);
    // v grows downwards in glTF image space, tangent-space +Y points up
    d[i] = 127.5 + 127.5 * (-dx / l); d[i + 1] = 127.5 + 127.5 * (dy / l); d[i + 2] = 127.5 + 127.5 / l; d[i + 3] = 255;
  }
  return texture(d, w, h, false, true);
}

/** Solid stained pine/rubberwood, fibres along u. Tileable. Returns {map, normalMap}. */
export function solidWood({ woodPx: [w, h], seed }) {
  const n = noiseGen(seed), n2 = noiseGen(seed + 11), n3 = noiseGen(seed + 23);
  const col = new Uint8Array(w * h * 4), H = new Float32Array(w * h);
  const base = [130, 93, 66], dark = [90, 61, 42], light = [150, 110, 79], pore = [66, 43, 30];
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const U = x / w, W = y / h;                                      // 0..1 of 1000 x 250 mm
    const warp = 0.9 * n(U * 3, W * 5, 3, 5) + 0.3 * n(U * 9, W * 9, 9, 9);
    const rings = n2(U * 2 + 0.15 * warp, W * 22 + warp * 1.6, 2, 22);        // broad early/late wood bands
    const fine = n3(U * 14, W * 150 + warp * 3, 14, 150);                    // fibres
    const blotch = n(U * 8 + 3, W * 3 + 5, 8, 3) * 0.6 + n(U * 20, W * 8, 20, 8) * 0.4; // uneven stain
    const pn = n2(U * 42, W * 300 + warp * 4, 42, 300);
    const gate = smooth(-0.1, 0.45, n3(U * 11 + 5, W * 14, 11, 14));
    const p = smooth(0.40, 0.80, pn) * gate;                         // short dark pores
    let c = mix(base, dark, clamp(0.10 + 0.42 * rings + 0.22 * fine - 0.30 * blotch, 0, 0.8));
    c = mix(c, light, clamp(0.45 * blotch - 0.25 * rings + 0.12 * fine, 0, 0.55));
    c = mix(c, pore, p * 0.5);
    const i = (y * w + x) * 4;
    col[i] = c[0]; col[i + 1] = c[1]; col[i + 2] = c[2]; col[i + 3] = 255;
    H[y * w + x] = 0.25 * fine - 0.9 * p;
  }
  return { map: texture(col, w, h, true, true), normalMap: normalMap(H, w, h, 0.32) };
}

/**
 * Rotary-cut plywood for the whole back: `count` sheets stacked in one atlas, fibres horizontal,
 * jagged contour figure with tan ring edges and a few knots. aspect = width / total height.
 */
export function plywood({ plyPx: [w, h], seed }, count, sizeMM, joint) {
  const n = noiseGen(seed + 101), n2 = noiseGen(seed + 131);
  const col = new Uint8Array(w * h * 4);
  const grey = [120, 90, 69], brown = [133, 97, 70], tan = [156, 113, 76], dark = [98, 70, 53], pore = [72, 49, 35];
  // knots: [sheet (0 = bottom), x mm, y mm above sheet bottom, radius mm]
  const knots = [[2, 200, 275, 15], [2, 186, 150, 19], [2, 270, 108, 15], [1, 520, 330, 16], [1, 505, 215, 15], [1, 415, 175, 11]];
  const sheetH = sizeMM[1] / count;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const X = x / w * sizeMM[0], Y = (1 - y / h) * sizeMM[1];
    const s = Math.min(count - 1, Math.floor(Y / sheetH)), yy = Y - s * sheetH, o = s * 37.3 + 11;
    // slowly varying cut height through the growth rings, strongly stretched along the fibres
    let f = 1.25 * n(X / 560 + o, yy / 120 + o) + 0.42 * n(X / 170 + o, yy / 42 + 9) + 0.10 * n(X / 55 + o, yy / 10)
          + yy / 210 * (s % 2 ? 1 : -1);
    let core = 0, halo = 0;
    for (const [ks, kx, ky, r] of knots) if (ks === s) {
      const dx = (X - kx) / 1.5, dy = yy - ky + 5 * n(X / 25, yy / 25), q = Math.hypot(dx, dy) / r;
      if (q < 7) {
        f += 1.9 * Math.exp(-q * 0.95);                                   // rings close up around the knot
        const swirl = 0.5 + 0.5 * Math.sin(q * 9 + 2.2 * Math.atan2(dy, dx) + 3 * n(X / 12, yy / 9));
        core = Math.max(core, Math.exp(-q * q * 2.6)); halo = Math.max(halo, Math.exp(-q * q * 0.42) * (0.25 + 0.6 * swirl));
      }
    }
    const jag = 0.030 * n2(X / 4 + o, yy / 1.5) + 0.05 * n2(X / 18, yy / 3 + o) + 0.05 * n2(X / 45 + 4, yy / 9 + o);
    const g = (f + jag) * 1.9, r = g - Math.floor(g);                     // ring phase, sharp at the wrap
    const strength = smooth(-0.55, 0.35, n2(X / 200 + o, yy / 100 + 3));  // figure fades in and out
    const fine = n2(X / 30 + o, yy / 1.2), streak = n(X / 220 + o, yy / 5 + 17), blotch = n(X / 130 + o, yy / 60 + 31);
    let c = mix(brown, grey, clamp(0.5 + 1.0 * (r - 0.45) * strength + 0.35 * blotch));
    c = mix(c, tan, clamp((smooth(0.11, 0.0, r) * 0.8 + smooth(0.985, 1, r) * 0.2) * strength * (0.8 + 0.6 * fine) + 0.22 * streak));
    c = mix(c, dark, clamp(0.08 + 0.20 * fine + 0.12 * blotch + 0.16 * streak + 0.26 * smooth(0.6, 1, r) * strength));
    const p = smooth(0.5, 0.8, n(X / 14 + o, yy / 1.4)) * smooth(0, 0.5, n2(X / 80 + 7, yy / 30 + o));
    c = mix(c, pore, 0.5 * p);
    c = mix(c, [76, 51, 38], clamp(halo * 0.62)); c = mix(c, [54, 36, 27], clamp(core * 0.75));
    const edge = Math.min(X, sizeMM[0] - X, yy, sheetH - yy);              // shadow line in the panel joints
    c = mix(c, [48, 33, 24], 0.8 * smooth(joint, joint * 0.35, edge));
    const i = (y * w + x) * 4;
    col[i] = c[0]; col[i + 1] = c[1]; col[i + 2] = c[2]; col[i + 3] = 255;
  }
  return { map: texture(col, w, h, true, false) };
}
