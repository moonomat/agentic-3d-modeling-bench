// node src/build.mjs [output.glb] [cell size in mm]   ->  parametric housing written by three.js
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
import './node-export.mjs';
import * as THREE from 'three';
import { GLTFExporter } from 'three/addons/exporters/GLTFExporter.js';
import { MeshoptSimplifier } from 'three/addons/libs/meshopt_simplifier.module.js';
import { P } from './params.mjs';
import { contour, vertexNormals, shade } from './mesher.mjs';
import { castAluminium, machinedAluminium, TILE } from './materials.mjs';

const out = process.argv[2] ?? fileURLToPath(new URL('../result.glb', import.meta.url)), cell = +(process.argv[3] ?? P.mesh.cell), T0 = Date.now(), log = (...a) => console.log(((Date.now() - T0) / 1000).toFixed(1) + 's', ...a);
const raw = await contour(cell); log('surface', raw.idx.length / 3, 'triangles');
await MeshoptSimplifier.ready;
const [idx, err] = MeshoptSimplifier.simplifyWithAttributes(raw.idx, raw.pos, 3, await vertexNormals(raw.pos), 3, Array(3).fill(P.mesh.normalWeight), null, 0, P.mesh.simplifyError, ['ErrorAbsolute']); log('merged to', idx.length / 3, 'max error mm', err.toFixed(4));
const { nor, mat } = await shade(raw.pos, idx); log('normals');

// weld corners: smooth inside the crease angle, box-projected UVs
const cosC = Math.cos(P.mesh.creaseAngle * Math.PI / 180);
function part(which) {
  const pos = [], nrm = [], uv = [], ind = [], table = new Map();
  for (let t = 0; t < mat.length; t++) { if (mat[t] !== which) continue;
    const v = [0, 1, 2].map(k => idx[3 * t + k]), p = v.map(i => [raw.pos[3 * i], raw.pos[3 * i + 1], raw.pos[3 * i + 2]]);
    const F = new THREE.Vector3(...p[1]).sub(new THREE.Vector3(...p[0])).cross(new THREE.Vector3(...p[2]).sub(new THREE.Vector3(...p[0]))).toArray().map(Math.abs), area = Math.hypot(...F) + 1e-9, ax = F[1] >= F[0] && F[1] >= F[2] ? 1 : F[0] >= F[2] ? 0 : 2;
    for (let c = 0; c < 3; c++) { const n = [0, 1, 2].map(k => nor[9 * t + 3 * c + k]), key = v[c] * 3 + ax; let l = table.get(key); if (!l) table.set(key, l = []);
      let hit = l.find(e => (e.s[0] * n[0] + e.s[1] * n[1] + e.s[2] * n[2]) / Math.hypot(...e.s) > cosC);
      if (!hit) { hit = { i: pos.length / 3, s: n.map(q => q * 1e-9) }; l.push(hit); pos.push(...p[c].map(q => q / 1000)); nrm.push(0, 0, 0); const [x, y, z] = p[c]; uv.push(...(ax === 1 ? [x, z] : ax === 0 ? [z, y] : [x, y]).map(q => q / TILE)); }
      for (let k = 0; k < 3; k++) hit.s[k] += n[k] * area; const L = Math.hypot(...hit.s); for (let k = 0; k < 3; k++) nrm[hit.i * 3 + k] = hit.s[k] / L; ind.push(hit.i); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nrm, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(ind); return g;
}
const scene = new THREE.Scene(), group = new THREE.Group(); scene.name = 'alternator'; group.name = 'alternator_end_housing'; scene.add(group);
[['housing_as_cast', castAluminium()], ['housing_machined_faces', machinedAluminium()]].forEach(([name, m], i) => { const mesh = new THREE.Mesh(part(i), m); mesh.name = name; group.add(mesh); log(name, mesh.geometry.index.count / 3, 'triangles'); });
const glb = await new GLTFExporter().parseAsync(scene, { binary: true, onlyVisible: false });
fs.writeFileSync(out, Buffer.from(glb)); log('wrote', out, (glb.byteLength / 1e6).toFixed(2), 'MB'); process.exit();
