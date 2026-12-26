// node src/build.mjs [output.glb]
import './node-canvas-shim.mjs';
import fs from 'node:fs';
import * as THREE from 'three';
import { GLTFExporter } from 'three/addons/exporters/GLTFExporter.js';
import { params } from './params.mjs';
import { buildSprocketGeometry } from './sprocket.mjs';
import { buildSteelMaterial } from './material.mjs';

const out = process.argv[2] ?? new URL('../result.glb', import.meta.url).pathname;
const mesh = new THREE.Mesh(buildSprocketGeometry(params), buildSteelMaterial(params.finish));
mesh.name = `front_sprocket_${params.chain.teeth}T`;
const scene = new THREE.Scene(); scene.name = 'sprocket'; scene.add(mesh);
const glb = await new GLTFExporter().parseAsync(scene, { binary: true });
fs.writeFileSync(out, Buffer.from(glb));
console.log(out, glb.byteLength, 'bytes', mesh.geometry.index.count / 3, 'triangles');
