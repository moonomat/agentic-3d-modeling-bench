import * as THREE from 'three';
// Boolean solid made of axis-aligned boxes: .add(box) / .cut(box) in order, then
// .geometry() gives one closed skin with no internal faces.  box = [x0,x1,y0,y1,z0,z1]
const R = v => Math.round(v * 1e5) / 1e5;
export class OrthoSolid {
  constructor() { this.ops = []; }
  add(...b) { return this._op(true, b); }
  cut(...b) { return this._op(false, b); }
  _op(on, b) {
    const [x0, x1, y0, y1, z0, z1] = b.map(R);
    if (!(x1 > x0 && y1 > y0 && z1 > z0)) throw new Error('empty box ' + b);
    this.ops.push({ on, lo: [x0, y0, z0], hi: [x1, y1, z1] }); return this;
  }
  geometry() {
    const C = [0, 1, 2].map(a => [...new Set(this.ops.flatMap(o => [o.lo[a], o.hi[a]]))].sort((p, q) => p - q));
    const N = C.map(c => c.length - 1), ix = C.map(c => new Map(c.map((v, i) => [v, i])));
    const g = new Uint8Array(N[0] * N[1] * N[2]);
    const at = (i, j, k) => i < 0 || j < 0 || k < 0 || i >= N[0] || j >= N[1] || k >= N[2] ? 0 : g[(i * N[1] + j) * N[2] + k];
    for (const o of this.ops) {
      const l = o.lo.map((v, a) => ix[a].get(v)), h = o.hi.map((v, a) => ix[a].get(v));
      for (let i = l[0]; i < h[0]; i++) for (let j = l[1]; j < h[1]; j++) g.fill(o.on ? 1 : 0, (i * N[1] + j) * N[2] + l[2], (i * N[1] + j) * N[2] + h[2]);
    }
    const pos = [], nor = [], idx = [];
    for (let a = 0; a < 3; a++) {
      const u = (a + 1) % 3, v = (a + 2) % 3;
      for (let s = 0; s <= N[a]; s++) for (const dir of [1, -1]) {
        const m = new Uint8Array(N[u] * N[v]); let any = false;
        for (let p = 0; p < N[u]; p++) for (let q = 0; q < N[v]; q++) {
          const c = [0, 0, 0]; c[u] = p; c[v] = q; c[a] = s - 1; const A = at(...c); c[a] = s; const B = at(...c);
          if (dir > 0 ? A && !B : B && !A) { m[p * N[v] + q] = 1; any = true; }
        }
        if (!any) continue;
        for (let p = 0; p < N[u]; p++) for (let q = 0; q < N[v]; q++) {
          if (!m[p * N[v] + q]) continue;
          let w = 1, h = 1;
          while (q + w < N[v] && m[p * N[v] + q + w]) w++;
          grow: while (p + h < N[u]) { for (let t = 0; t < w; t++) if (!m[(p + h) * N[v] + q + t]) break grow; h++; }
          for (let r = 0; r < h; r++) for (let t = 0; t < w; t++) m[(p + r) * N[v] + q + t] = 0;
          const b = pos.length / 3;
          for (const [pp, qq] of [[p, q], [p + h, q], [p + h, q + w], [p, q + w]]) {
            const c = [0, 0, 0], n = [0, 0, 0]; c[a] = C[a][s]; c[u] = C[u][pp]; c[v] = C[v][qq]; n[a] = dir; pos.push(...c); nor.push(...n);
          }
          idx.push(...(dir > 0 ? [b, b + 1, b + 2, b, b + 2, b + 3] : [b, b + 2, b + 1, b, b + 3, b + 2]));
        }
      }
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
    geo.setIndex(idx); return geo;
  }
}
// Tube swept along a plan polyline [[x,z],...] at height y with mitred corners and closed ends.
export function sweepTube(pts, y, r, sides) {
  const n = pts.length, P = pts.map(p => new THREE.Vector2(...p)), rings = [];
  const dirs = P.slice(1).map((p, i) => p.clone().sub(P[i]).normalize());
  for (let i = 0; i < n; i++) {
    const a = dirs[Math.max(i - 1, 0)], b = dirs[Math.min(i, n - 2)];
    const na = new THREE.Vector2(-a.y, a.x), nb = new THREE.Vector2(-b.y, b.x), m = na.clone().add(nb).normalize();
    rings.push({ c: P[i], m: m.divideScalar(m.dot(na)) });
  }
  const pos = [], tri = (...q) => q.forEach(v => pos.push(...v));
  const pt = (R, k) => { const t = 2 * Math.PI * k / sides, s = Math.cos(t) * r; return [R.c.x + R.m.x * s, y + Math.sin(t) * r, R.c.y + R.m.y * s]; };
  for (let i = 0; i < n - 1; i++) for (let k = 0; k < sides; k++) {
    const A = pt(rings[i], k), B = pt(rings[i], k + 1), C = pt(rings[i + 1], k + 1), D = pt(rings[i + 1], k);
    tri(A, C, B, A, D, C);
  }
  for (const [R, f] of [[rings[0], 0], [rings[n - 1], 1]]) for (let k = 0; k < sides; k++) {
    const c = [R.c.x, y, R.c.y]; f ? tri(c, pt(R, k + 1), pt(R, k)) : tri(c, pt(R, k), pt(R, k + 1));
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.computeVertexNormals(); return g;
}
// Prism: profile [[x,y],...] extruded from z0 to z1.
export function prismXY(profile, z0, z1) {
  const g = new THREE.ExtrudeGeometry(new THREE.Shape(profile.map(p => new THREE.Vector2(...p))), { depth: z1 - z0, bevelEnabled: false });
  g.translate(0, 0, z0); return g;
}
