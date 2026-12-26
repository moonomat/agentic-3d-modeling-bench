// node build.mjs [output.glb]
import './src/node-canvas-shim.mjs';
import fs from 'node:fs';
import * as THREE from 'three';
import { GLTFExporter } from 'three/examples/jsm/exporters/GLTFExporter.js';
import { PARAMS } from './src/params.mjs';
import { buildStool } from './src/stool.mjs';

const out = process.argv[2] ?? 'result.glb', scene = new THREE.Scene(); scene.name = 'Scene';
const stool = buildStool(PARAMS); scene.add(stool);
const glb = await new GLTFExporter().parseAsync(scene, { binary: true, maxTextureSize: 4096 });
fs.writeFileSync(out, Buffer.from(glb));
const b = new THREE.Box3().setFromObject(stool, true); let tris = 0;
stool.traverse(o => { if (o.isMesh) tris += o.geometry.index.count / 3; });
const f = v => v.toArray().map(x => (x * 100).toFixed(2)).join(', ');
console.log(`${out}: ${(glb.byteLength / 1e6).toFixed(1)} MB, ${tris} triangles\nmin ${f(b.min)} cm\nmax ${f(b.max)} cm\nsize ${f(b.getSize(new THREE.Vector3()))} cm`);
