// node src/build.mjs  ->  writes result.glb (metres, Y up, south front towards +Z)
import { writeFileSync } from 'node:fs';
import * as THREE from 'three';
import { GLTFExporter } from 'three/addons/exporters/GLTFExporter.js';
import { P } from './params.mjs';
import { buildHouse } from './house.mjs';

globalThis.FileReader ??= class {           // GLTFExporter needs this browser class
  readAsArrayBuffer(b) { b.arrayBuffer().then(r => { this.result = r; this.onloadend?.(); }); }
};
const scene = new THREE.Scene(); scene.name = 'scene';
scene.add(buildHouse(P));
const out = new URL('../result.glb', import.meta.url);
const glb = await new GLTFExporter().parseAsync(scene, { binary: true });
writeFileSync(out, Buffer.from(glb));
let tris = 0, n = 0; scene.traverse(o => { if (o.isMesh) { n++; tris += (o.geometry.index?.count ?? o.geometry.attributes.position.count) / 3; } });
const b = new THREE.Box3().setFromObject(scene);
console.log(`${n} meshes, ${tris} triangles, ${(glb.byteLength / 1e6).toFixed(2)} MB`, 'min', b.min.toArray().map(v => v.toFixed(3)), 'max', b.max.toArray().map(v => v.toFixed(3)));
