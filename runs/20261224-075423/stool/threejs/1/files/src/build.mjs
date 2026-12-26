// node src/build.mjs [out.glb] ['{"seat":{"width":400}}']   -> writes the stool, optional JSON overrides
import { writeFileSync } from 'node:fs'; import { fileURLToPath } from 'node:url';
import * as THREE from 'three';
import { PARAMS } from './params.mjs'; import { buildStool } from './stool.mjs'; import { toGLB } from './export-node.mjs';
const merge = (a, b) => { for (const k in b) { if (!(k in a)) throw new Error(`unknown parameter: ${k}`); if (b[k] && typeof b[k] === 'object') merge(a[k], b[k]); else a[k] = b[k]; } return a; };
const out = process.argv[2] ?? fileURLToPath(new URL('../result.glb', import.meta.url));
const P = merge(structuredClone(PARAMS), JSON.parse(process.argv[3] ?? '{}'));
const stool = buildStool(P), box = new THREE.Box3().setFromObject(stool, true), size = box.getSize(new THREE.Vector3());
let tris = 0; stool.traverse((o) => { if (o.isMesh) tris += o.geometry.index.count / 3; });
const glb = await toGLB(stool); writeFileSync(out, glb);
console.log(`${out}: ${(glb.length / 1e6).toFixed(1)} MB, ${tris} triangles, W ${(size.x * 1000).toFixed(1)} H ${(size.y * 1000).toFixed(1)} D ${(size.z * 1000).toFixed(1)} mm, min`, box.min.toArray().map((v) => +v.toFixed(4)));
