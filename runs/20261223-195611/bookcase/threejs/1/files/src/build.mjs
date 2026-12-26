// node src/build.mjs [output.glb]
import './node-shims.js';
import { writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import * as THREE from 'three';
import { GLTFExporter } from 'three/addons/exporters/GLTFExporter.js';
import { P } from './params.js';
import { buildBookcase } from './model.js';

const out = process.argv[2] ?? fileURLToPath(new URL('../result.glb', import.meta.url));
const model = buildBookcase(P);
const s = new THREE.Box3().setFromObject(model);
let tris = 0; model.traverse((o) => { if (o.isMesh) tris += o.geometry.getAttribute('position').count / 3; });
console.log('size (mm):', s.getSize(new THREE.Vector3()).multiplyScalar(1000).toArray().map((v) => +v.toFixed(2)), 'min y', s.min.y, 'triangles', tris);
const glb = await new GLTFExporter().parseAsync(model, { binary: true });
writeFileSync(out, Buffer.from(glb));
console.log(out, (glb.byteLength / 1e6).toFixed(2), 'MB');
