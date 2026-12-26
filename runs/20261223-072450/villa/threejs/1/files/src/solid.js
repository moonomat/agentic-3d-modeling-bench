// Boxes and orthogonal booleans -> one closed three.js geometry.
import * as THREE from 'three';

// box = [x0,x1,y0,y1,z0,z1]
export const box = (x0, x1, y0, y1, z0, z1) => [x0, x1, y0, y1, z0, z1];

const uniq = a => [...a].sort((p, q) => p - q).filter((v, i, s) => !i || v - s[i - 1] > 1e-6);

/** union(add) minus union(cut), returned as outer skin only */
export function solid(add, cut = []) {
  const ax = [0, 1, 2].map(k => {
    const lo = Math.min(...add.map(b => b[2 * k])), hi = Math.max(...add.map(b => b[2 * k + 1]));
    return uniq([...add, ...cut].flatMap(b => [b[2 * k], b[2 * k + 1]]).filter(v => v >= lo - 1e-9 && v <= hi + 1e-9));
  });
  const n = ax.map(a => a.length - 1);
  const mid = ax.map(a => a.slice(0, -1).map((v, i) => (v + a[i + 1]) / 2));
  const inB = (b, x, y, z) => x > b[0] && x < b[1] && y > b[2] && y < b[3] && z > b[4] && z < b[5];
  const F = new Uint8Array(n[0] * n[1] * n[2]);
  const id = (i, j, k) => (i * n[1] + j) * n[2] + k;
  for (let i = 0; i < n[0]; i++) for (let j = 0; j < n[1]; j++) for (let k = 0; k < n[2]; k++) {
    const x = mid[0][i], y = mid[1][j], z = mid[2][k];
    F[id(i, j, k)] = add.some(b => inB(b, x, y, z)) && !cut.some(b => inB(b, x, y, z)) ? 1 : 0;
  }
  const at = c => c.every((v, a) => v >= 0 && v < n[a]) && F[id(...c)];
  const pos = [];
  for (let a = 0; a < 3; a++) {
    const u = (a + 1) % 3, v = (a + 2) % 3;                // u x v = a
    for (const s of [1, -1]) for (let i = 0; i < n[a]; i++) {
      const M = [];                                        // exposed cells; kept unmerged so that no edge has T-junctions
      for (let p = 0; p < n[u]; p++) { M.push([]); for (let q = 0; q < n[v]; q++) {
        const c = []; c[a] = i; c[u] = p; c[v] = q; const d = [...c]; d[a] += s;
        M[p].push(at(c) && !at(d));
      } }
      for (let p = 0; p < n[u]; p++) for (let q = 0; q < n[v]; q++) {
        if (!M[p][q]) continue;
        const w = ax[a][s > 0 ? i + 1 : i];
        const pt = (U, V) => { const c = []; c[a] = w; c[u] = U; c[v] = V; return c; };
        const A = pt(ax[u][p], ax[v][q]), B = pt(ax[u][p + 1], ax[v][q]), C = pt(ax[u][p + 1], ax[v][q + 1]), D = pt(ax[u][p], ax[v][q + 1]);
        for (const t of s > 0 ? [A, B, C, A, C, D] : [A, C, B, A, D, C]) pos.push(...t);
      }
    }
  }
  return fromPositions(pos);
}

/** many separate boxes in one geometry */
export function boxes(list) {
  const pos = [];
  for (const b of list) pos.push(...solid([b]).attributes.position.array);
  return fromPositions(pos);
}

/** vertical profile [[x,y],...] extruded between z0 and z1 */
export function profileXY(pts, z0, z1) {
  const g = new THREE.ExtrudeGeometry(new THREE.Shape(pts.map(p => new THREE.Vector2(...p))), { depth: z1 - z0, bevelEnabled: false });
  g.translate(0, 0, z0);
  return fromPositions((g.index ? g.toNonIndexed() : g).attributes.position.array);
}

/** round bars [[from],[to],diameter] in one geometry */
export function bars(list, sides = 10) {
  const pos = [], up = new THREE.Vector3(0, 1, 0);
  for (const [a, b, d] of list) {
    const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), D = B.clone().sub(A);
    const g = new THREE.CylinderGeometry(d / 2, d / 2, D.length(), sides).toNonIndexed();
    g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(up, D.normalize()));
    g.translate(...A.add(B).multiplyScalar(0.5).toArray());
    pos.push(...g.attributes.position.array);
  }
  return fromPositions(pos);
}

export function fromPositions(pos) {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.computeVertexNormals();
  return g;
}
