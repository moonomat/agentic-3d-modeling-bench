import './src/node-canvas.mjs';
import fs from 'node:fs';
import * as THREE from 'three';
import { GLTFExporter } from 'three/addons/exporters/GLTFExporter.js';
import { P } from './src/params.mjs';
import { buildBookcase } from './src/bookcase.mjs';

const root = buildBookcase(P);
const scene = new THREE.Scene(); scene.name = 'scene'; scene.add(root);
const glb = await new GLTFExporter().parseAsync(scene, { binary: true });
const out = new URL('./result.glb', import.meta.url);
fs.writeFileSync(out, Buffer.from(glb));

const box = new THREE.Box3().setFromObject(root), s = box.getSize(new THREE.Vector3());
let tris = 0, meshes = 0;
root.traverse((o) => { if (o.isMesh) { meshes++; tris += o.geometry.index.count / 3; } });
console.log(`result.glb ${(glb.byteLength / 1e6).toFixed(1)} MB, ${meshes} meshes, ${tris} triangles`);
console.log('size m', s.toArray().map((v) => v.toFixed(4)).join(' x '), 'min', box.min.toArray().map((v) => v.toFixed(4)).join(' '));
