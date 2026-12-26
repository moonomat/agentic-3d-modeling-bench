// node src/build.mjs  ->  result.glb
import fs from 'node:fs'; import zlib from 'node:zlib'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import * as THREE from 'three'; import { GLTFExporter } from 'three/addons/exporters/GLTFExporter.js';
import { PARAMS } from './params.js'; import { buildWheel } from './wheel.js';

// --- the few browser classes GLTFExporter needs, for running in Node
function png(w, h, rgba) {
  const raw = Buffer.alloc((w * 3 + 1) * h); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) for (let c = 0; c < 3; c++) raw[y * (w * 3 + 1) + 1 + x * 3 + c] = rgba[(y * w + x) * 4 + c];
  const chunk = (t, d) => { const b = Buffer.concat([Buffer.from(t), d]), o = Buffer.alloc(b.length + 8); o.writeUInt32BE(d.length); b.copy(o, 4); o.writeUInt32BE(zlib.crc32(b), b.length + 4); return o; };
  const ih = Buffer.alloc(13); ih.writeUInt32BE(w); ih.writeUInt32BE(h, 4); ih[8] = 8; ih[9] = 2;
  return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', ih), chunk('IDAT', zlib.deflateSync(raw, { level: 9 })), chunk('IEND', Buffer.alloc(0))]);
}
globalThis.ImageData ??= class { constructor(d, w, h) { this.data = d; this.width = w; this.height = h; } };
globalThis.OffscreenCanvas ??= class { constructor(w, h) { this.width = w; this.height = h; } getContext() { return { translate() {}, scale() {}, putImageData: d => { this.img = d; } }; } async convertToBlob() { return new Blob([png(this.width, this.height, this.img.data)], { type: 'image/png' }); } };
globalThis.FileReader ??= class { readAsArrayBuffer(b) { b.arrayBuffer().then(r => { this.result = r; this.onloadend(); }); } readAsDataURL(b) { b.arrayBuffer().then(r => { this.result = `data:${b.type};base64,` + Buffer.from(r).toString('base64'); this.onloadend(); }); } };

const scene = buildWheel(PARAMS); let tris = 0; scene.traverse(m => { if (m.isMesh) { const p = m.geometry.attributes.position.array; for (const v of p) if (!Number.isFinite(v)) throw new Error('NaN in ' + m.name); tris += m.geometry.index.count / 3; } });
const out = path.resolve(process.argv[2] ?? path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'result.glb'));
const glb = await new GLTFExporter().parseAsync(scene, { binary: true }); fs.writeFileSync(out, Buffer.from(glb));
const box = new THREE.Box3().setFromObject(scene, true); console.log(out, (glb.byteLength / 1e6).toFixed(1) + ' MB', Math.round(tris) + ' triangles', box.min.toArray().map(v => v.toFixed(4)), box.max.toArray().map(v => v.toFixed(4)));
