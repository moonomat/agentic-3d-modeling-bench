// node build.mjs  ->  result.glb
import fs from 'node:fs';
import zlib from 'node:zlib';
import * as THREE from 'three';
import { createSprocket } from './sprocket.mjs';

// Minimal browser API for GLTFExporter: canvas -> PNG, FileReader
globalThis.ImageData ??= class { constructor(data, width, height) { Object.assign(this, { data, width, height }); } };
globalThis.OffscreenCanvas ??= class {
  constructor(w, h) { this.width = w; this.height = h; }
  getContext() { return { translate() {}, scale() {}, putImageData: d => { this.img = d; } }; }
  async convertToBlob() {
    const { data, width: w, height: h } = this.img, raw = Buffer.alloc(h * (w * 3 + 1));
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) for (let c = 0; c < 3; c++) raw[y * (w * 3 + 1) + 1 + x * 3 + c] = data[(y * w + x) * 4 + c];
    const chunk = (t, d) => { const b = Buffer.concat([Buffer.from(t), d]), o = Buffer.alloc(d.length + 12); o.writeUInt32BE(d.length); b.copy(o, 4); o.writeUInt32BE(zlib.crc32(b), d.length + 8); return o; };
    const head = Buffer.alloc(13); head.writeUInt32BE(w, 0); head.writeUInt32BE(h, 4); head.set([8, 2, 0, 0, 0], 8);
    return new Blob([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', head), chunk('IDAT', zlib.deflateSync(raw, { level: 9 })), chunk('IEND', Buffer.alloc(0))], { type: 'image/png' });
  }
};
globalThis.FileReader ??= class {
  async readAsArrayBuffer(b) { this.result = await b.arrayBuffer(); this.onloadend?.(); }
  async readAsDataURL(b) { this.result = `data:${b.type};base64,${Buffer.from(await b.arrayBuffer()).toString('base64')}`; this.onloadend?.(); }
};
const { GLTFExporter } = await import('three/addons/exporters/GLTFExporter.js');

const model = createSprocket(), scene = new THREE.Scene(); scene.name = 'Scene'; scene.add(model); scene.updateMatrixWorld(true);
const glb = await new GLTFExporter().parseAsync(scene, { binary: true });
fs.writeFileSync(new URL('./result.glb', import.meta.url), Buffer.from(glb));

// checks: watertight, size
const edges = new Map(), key = (g, i) => [0, 1, 2].map(k => Math.round(g.attributes.position.array[3 * i + k] * 1e7)).join(); let tris = 0;
model.traverse(m => { if (!m.isMesh) return; const g = m.geometry, I = g.index.array; tris += I.length / 3; console.log(m.name.padEnd(18), I.length / 3, 'tris');
  if ([...g.attributes.position.array, ...g.attributes.normal.array].some(v => !Number.isFinite(v))) throw new Error('NaN in ' + m.name);
  for (let t = 0; t < I.length; t += 3) for (let e = 0; e < 3; e++) { const a = key(g, I[t + e]), b = key(g, I[t + (e + 1) % 3]); if (a === b) continue; const s = a < b ? 1 : -1, k = s > 0 ? a + '|' + b : b + '|' + a, v = edges.get(k) ?? [0, 0]; v[0]++; v[1] += s; edges.set(k, v); } });
const bad = [...edges.values()].filter(v => v[0] !== 2 || v[1] !== 0).length, box = new THREE.Box3().setFromObject(model);
console.log({ tris, badEdges: bad, min: box.min.toArray(), max: box.max.toArray(), bytes: glb.byteLength });
