// node src/export.mjs [out.glb]
import { writeFileSync } from 'node:fs'; import { deflateSync } from 'node:zlib';
// ---- minimal browser shims so three's GLTFExporter can write PNG textures under Node
const crcT = Array.from({ length: 256 }, (_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xEDB88320 ^ n >>> 1 : n >>> 1; return n >>> 0; });
const crc = b => { let c = ~0; for (const x of b) c = crcT[(c ^ x) & 255] ^ c >>> 8; return ~c >>> 0; };
function png(d, w, h) {
  const raw = Buffer.alloc((w * 3 + 1) * h); // RGB, 'up' filter
  for (let y = 0; y < h; y++) { const o = y * (w * 3 + 1); raw[o] = 2; for (let x = 0; x < w; x++) for (let k = 0; k < 3; k++) raw[o + 1 + x * 3 + k] = d[(y * w + x) * 4 + k] - (y ? d[((y - 1) * w + x) * 4 + k] : 0) & 255; }
  const ch = (t, b) => { const o = Buffer.alloc(12 + b.length); o.writeUInt32BE(b.length); o.write(t, 4); b.copy(o, 8); o.writeUInt32BE(crc(o.subarray(4, 8 + b.length)), 8 + b.length); return o; };
  const H = Buffer.alloc(13); H.writeUInt32BE(w); H.writeUInt32BE(h, 4); H[8] = 8; H[9] = 2;
  return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), ch('IHDR', H), ch('IDAT', deflateSync(raw, { level: 9 })), ch('IEND', Buffer.alloc(0))]);
}
globalThis.ImageData ??= class { constructor(d, w, h) { this.data = d; this.width = w; this.height = h; } };
globalThis.OffscreenCanvas ??= class {
  constructor(w, h) { this.width = w; this.height = h; }
  getContext() { return { translate() { }, scale() { }, putImageData: i => { this.img = i; }, drawImage: s => { const i = s.img ?? s; this.img = new ImageData(new Uint8ClampedArray(i.data), i.width, i.height); }, getImageData: () => this.img }; }
  async convertToBlob() { return new Blob([png(this.img.data, this.width, this.height)], { type: 'image/png' }); }
};
globalThis.FileReader ??= class { readAsArrayBuffer(b) { b.arrayBuffer().then(r => { this.result = r; this.onloadend?.(); this.onload?.(); }); } };

const THREE = await import('three');
const { GLTFExporter } = await import('three/examples/jsm/exporters/GLTFExporter.js');
const { solveChair } = await import('./chair.mjs');
const out = process.argv[2] ?? new URL('../result.glb', import.meta.url).pathname, over = process.argv[3] ? JSON.parse(process.argv[3]) : {};
const { root, box, params } = solveChair(over);
let tris = 0; root.traverse(o => { if (o.isMesh) tris += o.geometry.index.count / 3; });
const glb = await new GLTFExporter().parseAsync(root, { binary: true, onlyVisible: true });
writeFileSync(out, Buffer.from(glb));
const s = box.getSize(new THREE.Vector3());
console.log(`${out}: ${(glb.byteLength / 1e6).toFixed(1)} MB, ${tris} triangles, size ${[s.x, s.y, s.z].map(v => (v * 100).toFixed(2)).join(' x ')} cm, lift ${params.lift?.toFixed(4)}, depthScale ${params.depthScale?.toFixed(4)}`);
console.log('min', box.min.toArray().map(v => +v.toFixed(4)), 'max', box.max.toArray().map(v => +v.toFixed(4)));
