// Parametric drawer cabinet -> result.glb.  Run: node build.mjs
// Dimensions in mm; exported in metres, Y up, front = +Z, standing on y = 0, centred on X and Z.
import * as THREE from 'three';
import { GLTFExporter } from 'three/examples/jsm/exporters/GLTFExporter.js';
import { toCreasedNormals } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { writeFileSync } from 'node:fs';

// ---------------------------------------------------------------- parameters
const P = {
  width: 800, height: 700, depth: 400,   // outside of frame
  board: 18,                             // frame / divider board thickness
  groove: { inset: 5, depth: 7.5 },      // front rebate: into the board, back from the front edge
  back: { thickness: 18, recess: 18 },   // backboard, set in from the rear edge
  front: { width: 379, height: 166, thickness: 2, radius: 9, setback: 0 }, // setback 0 = flush
  rows: 4,
  arcSegments: 16,                       // per 90° corner
  colors: { frame: 0xc9a36b, back: 0xb98f58, front: 0xe8e6e1 },
};

// ------------------------------------------------------------------- derived
const T = P.board, G = P.groove;
const innerW = P.width - 2 * T, innerH = P.height - 2 * T;        // 764 x 664
const tongue = T - 2 * G.inset;                                   // 8, divider's front edge
const dividerDepth = P.depth - P.back.recess - P.back.thickness;  // 364
const bayW = (P.width - tongue) / 2 - (T - G.inset);              // 383, between groove walls
const bayH = P.height - 2 * (T - G.inset);                        // 674
const gapX = (bayW - P.front.width) / 2;                          // 2
const gapY = (bayH - P.rows * P.front.height) / (P.rows + 1);     // 2
if (gapX < 0 || gapY < 0 || dividerDepth <= 0 || tongue <= 0) throw new Error('parameters do not fit together');

// ---------------------------------------------------------------- operations
/**
 * Board blank of length L (u) x thickness t (v, 0 = outer face) x depth d (w, d = front edge)
 * minus box cuts [[u0,u1],[v0,v1],[w0,w1]]. Optional 45° mitres on both ends.
 * Returns a closed solid without internal faces or T-junctions.
 */
function boardGeometry(L, t, d, { cuts = [], mitre = false } = {}) {
  const lim = [L, t, d];
  const br = lim.map((m, a) => [...new Set([0, m, ...cuts.flatMap(c => c[a])])]
    .filter(x => x >= 0 && x <= m).sort((x, y) => x - y));
  const filled = c => {
    if (c.some((i, a) => i < 0 || i >= br[a].length - 1)) return false;
    const m = c.map((i, a) => (br[a][i] + br[a][i + 1]) / 2);
    return !cuts.some(k => k.every(([lo, hi], a) => m[a] > lo && m[a] < hi));
  };
  const point = ([i, j, k]) => {
    let u = br[0][i]; const v = br[1][j];
    if (mitre && i === 0) u = v;
    if (mitre && i === br[0].length - 1) u = L - v;
    return [u, v, br[2][k]];
  };
  const pos = [];
  for (let i = 0; i < br[0].length - 1; i++)
    for (let j = 0; j < br[1].length - 1; j++)
      for (let k = 0; k < br[2].length - 1; k++) {
        const c = [i, j, k];
        if (!filled(c)) continue;
        for (let a = 0; a < 3; a++) for (const s of [0, 1]) {
          const n = [...c]; n[a] += s ? 1 : -1;
          if (filled(n)) continue;
          const b = (a + 1) % 3, e = (a + 2) % 3;
          const q = [[0, 0], [1, 0], [1, 1], [0, 1]].map(([x, y]) => {
            const p = [...c]; p[a] += s; p[b] += x; p[e] += y; return point(p);
          });
          if (!s) q.reverse();
          pos.push(...q[0], ...q[1], ...q[2], ...q[0], ...q[2], ...q[3]);
        }
      }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  return g;
}

/** Rounded-rectangle plate centred on x/y, z from 0 to t. */
function plateGeometry(w, h, t, r) {
  const x = w / 2, y = h / 2, s = new THREE.Shape();
  s.moveTo(-x + r, -y).lineTo(x - r, -y).absarc(x - r, -y + r, r, -Math.PI / 2, 0)
    .lineTo(x, y - r).absarc(x - r, y - r, r, 0, Math.PI / 2)
    .lineTo(-x + r, y).absarc(-x + r, y - r, r, Math.PI / 2, Math.PI)
    .lineTo(-x, -y + r).absarc(-x + r, -y + r, r, Math.PI, 1.5 * Math.PI);
  return new THREE.ExtrudeGeometry(s, { depth: t, bevelEnabled: false, curveSegments: P.arcSegments });
}

/** Place a board: images of the u, v, w axes plus origin (right-handed), in cabinet mm. */
const place = (g, u, v, w, o) => g.applyMatrix4(new THREE.Matrix4()
  .makeBasis(new THREE.Vector3(...u), new THREE.Vector3(...v), new THREE.Vector3(...w)).setPosition(...o));

/** mm -> m with normals. */
function finish(g) {
  g.scale(1e-3, 1e-3, 1e-3);
  g.deleteAttribute('uv');
  return toCreasedNormals(g, Math.PI / 6);
}

// --------------------------------------------------------------------- parts
const mat = (name, color) => Object.assign(
  new THREE.MeshStandardMaterial({ color, roughness: 0.7, metalness: 0 }), { name });
const M = { frame: mat('Frame', P.colors.frame), back: mat('Backboard', P.colors.back), front: mat('DrawerFront', P.colors.front) };

const cabinet = new THREE.Group(); cabinet.name = 'Cabinet';
const add = (name, g, m, pos = [0, 0, 0]) => {
  const mesh = new THREE.Mesh(g, m); mesh.name = name;
  mesh.position.set(...pos).multiplyScalar(1e-3); cabinet.add(mesh);
};
const W2 = P.width / 2, H = P.height, D2 = P.depth / 2;
const X = [1, 0, 0], Y = [0, 1, 0], Z = [0, 0, 1], nX = [-1, 0, 0], nY = [0, -1, 0];
const grooveW = [P.depth - G.depth, P.depth], grooveV = [T - G.inset, T];

// Top/bottom: groove stops either side of the divider tongue.
const long = () => boardGeometry(P.width, T, P.depth, { mitre: true, cuts: [
  [[0, W2 - tongue / 2], grooveV, grooveW], [[W2 + tongue / 2, P.width], grooveV, grooveW]] });
const side = () => boardGeometry(H, T, P.depth, { mitre: true, cuts: [[[0, H], grooveV, grooveW]] });
add('Bottom side', finish(place(long(), X, Y, Z, [-W2, 0, -D2])), M.frame);
add('Top side', finish(place(long(), nX, nY, Z, [W2, H, -D2])), M.frame);
add('Left side', finish(place(side(), nY, X, Z, [-W2, H, -D2])), M.frame);
add('Right side', finish(place(side(), Y, nX, Z, [W2, 0, -D2])), M.frame);

const tongueW = [dividerDepth - G.depth, dividerDepth];
add('Divider', finish(place(boardGeometry(innerH, T, dividerDepth, { cuts: [
  [[0, innerH], [0, G.inset], tongueW], [[0, innerH], grooveV, tongueW]] }),
  Y, nX, Z, [T / 2, T, D2 - dividerDepth])), M.frame);

add('Backboard', finish(place(boardGeometry(innerW, innerH, P.back.thickness),
  X, Y, Z, [-innerW / 2, T, -D2 + P.back.recess])), M.back);

const F = P.front, frontGeo = finish(plateGeometry(F.width, F.height, F.thickness, F.radius));
for (const [c, sx] of [['left', -1], ['right', 1]])
  for (let r = 0; r < P.rows; r++)
    add(`Drawer front ${c} ${r + 1}`, frontGeo, M.front, [
      sx * (tongue / 2 + bayW / 2),
      H - (T - G.inset) - gapY - F.height / 2 - r * (F.height + gapY),
      D2 - F.setback - F.thickness]);

// -------------------------------------------------------------------- export
globalThis.FileReader ??= class { // GLTFExporter needs this in Node
  readAsArrayBuffer(b) { b.arrayBuffer().then(r => { this.result = r; this.onloadend(); }); }
};
const scene = new THREE.Scene(); scene.name = 'Scene'; scene.add(cabinet);
const glb = await new GLTFExporter().parseAsync(scene, { binary: true });
writeFileSync(new URL('./result.glb', import.meta.url), Buffer.from(glb));
console.log(`result.glb ${glb.byteLength} bytes; gaps x ${gapX} mm, y ${gapY} mm`);
