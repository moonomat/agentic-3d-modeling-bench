import * as THREE from 'three';
import { writeFileSync } from 'node:fs';
import { GLTFExporter } from 'three/examples/jsm/exporters/GLTFExporter.js';
import { P } from './params.js';
import { buildHouse } from './house.js';

// minimal FileReader for GLTFExporter in node
globalThis.FileReader ??= class { readAsArrayBuffer(b) { b.arrayBuffer().then(r => { this.result = r; this.onloadend?.(); }); } };

const scene = new THREE.Scene(); scene.name = 'Scene';
const house = buildHouse(P); scene.add(house);
const glb = await new GLTFExporter().parseAsync(scene, { binary: true });
const out = new URL('../result.glb', import.meta.url);
writeFileSync(out, Buffer.from(glb));
const bb = new THREE.Box3().setFromObject(house), s = bb.getSize(new THREE.Vector3());
let tris = 0; house.traverse(o => { if (o.isMesh) tris += o.geometry.attributes.position.count / 3; });
console.log('size m', s.toArray().map(v => v.toFixed(3)), 'min', bb.min.toArray().map(v => v.toFixed(3)), 'max', bb.max.toArray().map(v => v.toFixed(3)), 'tris', tris, 'KB', (glb.byteLength/1024)|0);
