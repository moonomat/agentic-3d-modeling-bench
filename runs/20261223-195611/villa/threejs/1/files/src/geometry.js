import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';

function dropDegenerate(geo) {
  const p = geo.attributes.position, v = [0, 1, 2].map(() => new THREE.Vector3()), keep = [];
  for (let i = 0; i < p.count; i += 3) {
    v.forEach((q, k) => q.fromBufferAttribute(p, i + k));
    if (v[1].sub(v[0]).cross(v[2].sub(v[0])).length() > 1e-6) for (let k = 0; k < 9; k++) keep.push(p.array[i * 3 + k]);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(keep, 3));
  g.computeVertexNormals();
  return g;
}

// Collects geometry (feet) into named parts; one mesh per part + material.
export class Model {
  constructor(P) { this.P = P; this.parts = new Map(); }
  add(part, mat, geo) {
    const key = part + '|' + mat;
    if (geo.index) geo = geo.toNonIndexed();
    geo.deleteAttribute('uv');
    geo = dropDegenerate(geo);
    if (!this.parts.has(key)) this.parts.set(key, []);
    this.parts.get(key).push(geo);
  }
  box(part, mat, x0, x1, y0, y1, z0, z1) {
    if (x1 - x0 < 1e-6 || y1 - y0 < 1e-6 || z1 - z0 < 1e-6) throw new Error(`empty box in ${part}: ${[x0,x1,y0,y1,z0,z1]}`);
    const g = new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0);
    g.translate((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2);
    this.add(part, mat, g);
  }
  // horizontal plate from a plan outline [[x,z]..], optional rectangular holes
  plate(part, mat, outline, y0, y1, holes = []) {
    const s = new THREE.Shape(outline.map(([x, z]) => new THREE.Vector2(x, -z)));
    for (const h of holes) s.holes.push(new THREE.Path([[h.x0,h.z0],[h.x1,h.z0],[h.x1,h.z1],[h.x0,h.z1]].map(([x,z]) => new THREE.Vector2(x,-z))));
    const g = new THREE.ExtrudeGeometry(s, { depth: y1 - y0, bevelEnabled: false });
    g.rotateX(-Math.PI / 2); g.translate(0, y0, 0);
    this.add(part, mat, g);
  }
  // vertical x-y profile extruded along z
  profile(part, mat, pts, z0, z1) {
    const g = new THREE.ExtrudeGeometry(new THREE.Shape(pts.map(p => new THREE.Vector2(...p))), { depth: z1 - z0, bevelEnabled: false });
    g.translate(0, 0, z0);
    this.add(part, mat, g);
  }
  // round tube between two plan points
  tube(part, mat, a, b, y, dia, sides) {
    const d = new THREE.Vector3(b[0] - a[0], 0, b[1] - a[1]), L = d.length();
    const g = new THREE.CylinderGeometry(dia / 2, dia / 2, L, sides);
    g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()));
    g.translate((a[0] + b[0]) / 2, y, (a[1] + b[1]) / 2);
    this.add(part, mat, g);
  }
  // Mitred wall run along an outline (interior on the right) with rectangular openings cut through.
  // openings: {side, at, a, b, y0, y1}; an opening reaching y0/y1 of the run is left open there.
  walls(part, mat, pts, y0, y1, t, openings, closed) {
    const n = pts.length, E = closed ? n : n - 1, at = i => pts[(i + n) % n];
    const dir = i => { const a = at(i), b = at(i + 1), l = Math.hypot(b[0]-a[0], b[1]-a[1]); return [(b[0]-a[0])/l, (b[1]-a[1])/l]; };
    const inn = i => { const d = dir(i); return [-d[1], d[0]]; };
    const inner = pts.map((p, i) => {
      const hasPrev = closed || i > 0, hasNext = closed || i < n - 1;
      const n1 = hasPrev ? inn((i - 1 + n) % n) : [0, 0], n2 = hasNext ? inn(i) : [0, 0];
      return [p[0] + t * (n1[0] + n2[0]), p[1] + t * (n1[1] + n2[1])];   // right-angled corners
    });
    const pos = [];
    const quad = (a, b, c, d) => pos.push(...a, ...b, ...c, ...a, ...c, ...d);
    const edges = [...Array(E).keys()].map(i => {
      const a = at(i), b = at(i + 1), d = dir(i), L = Math.hypot(b[0]-a[0], b[1]-a[1]), nn = inn(i);
      const side = nn[0] > .5 ? 'W' : nn[0] < -.5 ? 'E' : nn[1] > .5 ? 'N' : 'S', plane = side === 'W' || side === 'E' ? a[0] : a[1];
      const ax = side === 'W' || side === 'E' ? 1 : 0, sg = d[ax];
      const lo = Math.min(a[ax], b[ax]), hi = Math.max(a[ax], b[ax]);
      const ops = openings.filter(o => o.side === side && Math.abs(o.at - plane) < 0.02 && o.a >= lo - 1e-6 && o.b <= hi + 1e-6 && o.y1 > y0 && o.y0 < y1)
        .map(o => { const u = [(o.a - a[ax]) * sg, (o.b - a[ax]) * sg].sort((p, q) => p - q); o.used = true; return { u0: u[0], u1: u[1], v0: Math.max(o.y0, y0), v1: Math.min(o.y1, y1) }; });
      return { a, d, L, nn, ops, ia: inner[i], ib: inner[(i + 1) % n] };
    });
    const uniq = arr => [...arr].sort((p, q) => p - q).filter((v, i, r) => !i || v - r[i - 1] > 1e-6);
    const V = uniq([y0, y1, ...edges.flatMap(e => e.ops.flatMap(o => [o.v0, o.v1]))]);   // shared so corners match
    for (const e of edges) {
      e.U = uniq([0, e.L, ...e.ops.flatMap(o => [o.u0, o.u1])]);
      e.solid = (i, j) => { const u = (e.U[i] + e.U[i+1]) / 2, v = (V[j] + V[j+1]) / 2; return !e.ops.some(o => u > o.u0 && u < o.u1 && v > o.v0 && v < o.v1); };
    }
    edges.forEach((e, k) => {
      const out = (i, y) => [e.a[0] + e.d[0]*e.U[i], y, e.a[1] + e.d[1]*e.U[i]];
      const ins = (i, y) => i === 0 ? [e.ia[0], y, e.ia[1]] : i === e.U.length - 1 ? [e.ib[0], y, e.ib[1]]
        : [e.a[0] + e.d[0]*e.U[i] + e.nn[0]*t, y, e.a[1] + e.d[1]*e.U[i] + e.nn[1]*t];
      const m = e.U.length - 1;
      const nbSolid = (q, last, j) => { if (!closed && (q < 0 || q >= E)) return false; const x = edges[(q + E) % E]; return x.solid(last ? x.U.length - 2 : 0, j); };
      for (let i = 0; i < m; i++) for (let j = 0; j < V.length - 1; j++) {
        if (!e.solid(i, j)) continue;
        const a = V[j], b = V[j + 1];
        quad(out(i+1, a), out(i, a), out(i, b), out(i+1, b));           // outside
        quad(ins(i, a), ins(i+1, a), ins(i+1, b), ins(i, b));           // inside
        if (j === 0 || !e.solid(i, j-1)) quad(out(i, a), out(i+1, a), ins(i+1, a), ins(i, a));
        if (j === V.length-2 || !e.solid(i, j+1)) quad(out(i+1, b), out(i, b), ins(i, b), ins(i+1, b));
        if (i === 0 ? !nbSolid(k-1, true, j) : !e.solid(i-1, j)) quad(out(i, a), ins(i, a), ins(i, b), out(i, b));
        if (i === m-1 ? !nbSolid(k+1, false, j) : !e.solid(i+1, j)) quad(ins(i+1, a), out(i+1, a), out(i+1, b), ins(i+1, b));
      }
    });
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.computeVertexNormals();
    this.add(part, mat, g);
  }
  toScene() {
    const { P } = this, root = new THREE.Group(); root.name = 'House';
    const mats = {};
    for (const [k, c] of Object.entries(P.color)) {
      mats[k] = new THREE.MeshStandardMaterial({ name: k, color: c, roughness: k === 'glass' ? 0.08 : 0.8, metalness: ['frame','rail','louver'].includes(k) ? 0.3 : 0 });
    }
    Object.assign(mats.glass, { transparent: true, opacity: 0.4, side: THREE.DoubleSide, depthWrite: false });
    const M = new THREE.Matrix4().makeScale(P.unit, P.unit, P.unit).multiply(new THREE.Matrix4().makeTranslation(-P.origin.x, 0, -P.origin.z));
    for (const [key, geos] of this.parts) {
      const [part, mat] = key.split('|');
      const mesh = new THREE.Mesh(mergeGeometries(geos).applyMatrix4(M), mats[mat]);
      mesh.name = `${part}_${mat}`;
      root.add(mesh);
    }
    return root;
  }
}
