// node src/export.mjs [out.glb]
import { writeFileSync } from 'node:fs';
import * as THREE from 'three';
import { GLTFExporter } from 'three/addons/exporters/GLTFExporter.js';
import { buildHouse } from './house.js';
globalThis.FileReader ??= class { readAsArrayBuffer(b) { b.arrayBuffer().then(r => { this.result = r; this.onloadend(); }); } };
const scene = new THREE.Scene(); scene.name = 'scene';
const house = buildHouse(); scene.add(house); scene.updateMatrixWorld(true);
const out = process.argv[2] ?? new URL('../result.glb', import.meta.url).pathname;
const glb = await new GLTFExporter().parseAsync(scene, { binary: true });
writeFileSync(out, Buffer.from(glb));
let tris = 0, n = 0; house.traverse(o => { if (o.isMesh) { n++; tris += o.geometry.index.count / 3; } });
const b = new THREE.Box3().setFromObject(house);
console.log(out, glb.byteLength, 'bytes', n, 'meshes', tris, 'tris', 'min', b.min.toArray(), 'max', b.max.toArray());
