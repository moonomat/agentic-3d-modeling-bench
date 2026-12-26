// node build.js [out.glb]  – parametric alternator housing -> GLB (metres, Y up, scan.glb placement)
import './src/node-shim.js';
import fs from 'node:fs';
import * as THREE from 'three';
import { GLTFExporter } from 'three/addons/exporters/GLTFExporter.js';
import { P } from './src/params.js';
import { buildHousing } from './src/housing.js';
import { toGeometries } from './src/kernel.js';
import { surface } from './src/textures.js';

const out = process.argv[2] ?? 'result.glb', t0 = Date.now();
const { housing, machined, oring } = buildHousing(P);
const status = housing.status(); if (status !== 'NoError') throw new Error('kernel: ' + status);
const pieces = housing.decompose();
console.log('volume cm3', (housing.volume() / 1000).toFixed(1), 'genus', housing.genus(), 'pieces', pieces.map((q) => q.volume().toFixed(2)).join(' '));
const solid = pieces.sort((a, b) => b.volume() - a.volume())[0];

const TILE = 24; // mm covered by one texture tile
const cast = surface({ size: 512, grain: [[28, 1, 1], [60, 0.9, 2], [120, 0.6, 3]], mottle: [[4, 1, 4], [9, 0.6, 5], [22, 0.3, 6]], strength: 0.65, roughness: [0.54, 0.66], tint: [0.94, 1.0] });
const cut = surface({ size: 256, grain: [[50, 1, 11], [110, 0.7, 12]], mottle: [[5, 1, 13], [14, 0.5, 14]], strength: 0.12, roughness: [0.26, 0.36], tint: [0.93, 1.0] });
const materials = {
  cast: new THREE.MeshStandardMaterial({ name: 'Cast aluminium', color: new THREE.Color().setRGB(0.61, 0.615, 0.62), metalness: 0.85, roughness: 1, ...cast }),
  machined: new THREE.MeshStandardMaterial({ name: 'Machined aluminium', color: new THREE.Color().setRGB(0.77, 0.775, 0.78), metalness: 0.95, roughness: 1, ...cut }),
  rubber: new THREE.MeshStandardMaterial({ name: 'Nitrile rubber', color: new THREE.Color().setRGB(0.018, 0.018, 0.02), metalness: 0, roughness: 0.75 }),
};
for (const m of [materials.cast, materials.machined]) m.metalnessMap = m.roughnessMap;

const geo = toGeometries(solid, (id) => (machined.has(id) ? 'machined' : 'cast'), { tile: TILE });
const root = new THREE.Group(); root.name = 'Alternator_housing';
for (const [k, g] of Object.entries(geo)) { const m = new THREE.Mesh(g, materials[k]); m.name = k === 'cast' ? 'Housing_cast_surfaces' : 'Housing_machined_surfaces'; root.add(m); }
const ring = new THREE.Mesh(oring, materials.rubber); ring.name = 'Bearing_O_ring'; root.add(ring);
const scene = new THREE.Scene(); scene.name = 'Scene'; scene.add(root);
let tris = 0; root.traverse((o) => { if (o.isMesh) tris += o.geometry.index.count / 3; });
const bb = new THREE.Box3().setFromObject(root);
const glb = await new GLTFExporter().parseAsync(scene, { binary: true });
fs.writeFileSync(out, Buffer.from(glb));
console.log(out, (glb.byteLength / 1e6).toFixed(2), 'MB', tris, 'triangles', 'bbox', bb.min.toArray().map((v) => v.toFixed(4)), bb.max.toArray().map((v) => v.toFixed(4)), Date.now() - t0, 'ms');
