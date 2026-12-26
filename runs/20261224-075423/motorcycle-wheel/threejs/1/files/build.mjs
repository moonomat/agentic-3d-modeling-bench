// node build.mjs  -> result.glb
import fs from 'fs'; import zlib from 'zlib';
// --- minimal browser shims so GLTFExporter can encode the procedural DataTextures as PNG in Node ---
const crcT = Uint32Array.from({ length: 256 }, (_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xedb88320 ^ (n >>> 1) : n >>> 1; return n >>> 0; });
const crc = b => { let c = ~0; for (const x of b) c = crcT[(c ^ x) & 255] ^ (c >>> 8); return ~c >>> 0; };
function png(w, h, d) { const ch = (t, b) => { const o = Buffer.alloc(12 + b.length); o.writeUInt32BE(b.length, 0); o.write(t, 4); b.copy(o, 8); o.writeUInt32BE(crc(o.subarray(4, 8 + b.length)), 8 + b.length); return o; };
  const raw = Buffer.alloc(h * (1 + w * 3)); for (let y = 0; y < h; y++) { const o = y * (1 + w * 3); raw[o] = 1; for (let x = 0; x < w; x++) for (let k = 0; k < 3; k++) raw[o + 1 + x * 3 + k] = d[(y * w + x) * 4 + k] - (x ? d[(y * w + x - 1) * 4 + k] : 0); }
  const ih = Buffer.alloc(13); ih.writeUInt32BE(w, 0); ih.writeUInt32BE(h, 4); ih.set([8, 2, 0, 0, 0], 8); return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), ch('IHDR', ih), ch('IDAT', zlib.deflateSync(raw, { level: 9 })), ch('IEND', Buffer.alloc(0))]); }
globalThis.ImageData = class { constructor(data, width, height) { Object.assign(this, { data, width, height }); } };
globalThis.OffscreenCanvas = class { constructor(w, h) { this.width = w; this.height = h; } getContext() { return { translate() { }, scale() { }, putImageData: d => { this.d = d; } }; } async convertToBlob() { return new Blob([png(this.d.width, this.d.height, this.d.data)], { type: 'image/png' }); } };
globalThis.FileReader = class { readAsArrayBuffer(b) { b.arrayBuffer().then(r => { this.result = r; this.onloadend(); }); } };
const { GLTFExporter } = await import('three/addons/exporters/GLTFExporter.js'); const { buildWheel } = await import('./src/wheel.js'); const { PARAMS } = await import('./src/params.js');
const root = buildWheel(PARAMS); root.updateMatrixWorld(true); let tris = 0; root.traverse(o => { if (o.isMesh) { const n = o.geometry.index.count / 3; tris += n; console.log(o.name.padEnd(20), n); } });
const glb = await new GLTFExporter().parseAsync(root, { binary: true }); fs.writeFileSync(process.argv[2] ?? 'result.glb', Buffer.from(glb)); console.log('triangles', tris, 'MB', (glb.byteLength / 1e6).toFixed(1));
