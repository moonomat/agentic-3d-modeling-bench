// Minimal browser shims so three's GLTFExporter can run in Node (PNG encoding via zlib).
import { deflateSync, crc32 } from 'node:zlib';
import * as THREE from 'three';
import { GLTFExporter } from 'three/examples/jsm/exporters/GLTFExporter.js';
function png(w, h, rgba) {
  const bpp = 3, raw = Buffer.alloc((w * bpp + 1) * h), cur = Buffer.alloc(w * bpp), prev = Buffer.alloc(w * bpp);
  for (let y = 0; y < h; y++) { for (let x = 0; x < w; x++) for (let k = 0; k < 3; k++) cur[x * 3 + k] = rgba[(y * w + x) * 4 + k];
    const o = y * (w * bpp + 1); raw[o] = 4; // Paeth filter
    for (let i = 0; i < cur.length; i++) { const a = i >= bpp ? cur[i - bpp] : 0, b = prev[i], c = i >= bpp ? prev[i - bpp] : 0, p = a + b - c, pa = Math.abs(p - a), pb = Math.abs(p - b), pc = Math.abs(p - c); raw[o + 1 + i] = cur[i] - (pa <= pb && pa <= pc ? a : pb <= pc ? b : c); }
    cur.copy(prev); }
  const chunk = (t, d) => { const b = Buffer.concat([Buffer.from(t), d]), l = Buffer.alloc(4), c = Buffer.alloc(4); l.writeUInt32BE(d.length); c.writeUInt32BE(crc32(b) >>> 0); return Buffer.concat([l, b, c]); };
  const hd = Buffer.alloc(13); hd.writeUInt32BE(w, 0); hd.writeUInt32BE(h, 4); hd.set([8, 2, 0, 0, 0], 8);
  return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', hd), chunk('IDAT', deflateSync(raw, { level: 9 })), chunk('IEND', Buffer.alloc(0))]);
}
globalThis.ImageData ??= class { constructor(data, width, height) { Object.assign(this, { data, width, height }); } };
globalThis.OffscreenCanvas ??= class { constructor(w, h) { this.width = w; this.height = h; }
  getContext() { const c = this; let flip = false; return { translate() {}, scale(x, y) { flip = y < 0; }, putImageData(i) { c.img = i; }, get flipped() { return flip; } }; }
  async convertToBlob() { return new Blob([png(this.img.width, this.img.height, this.img.data)], { type: 'image/png' }); } };
globalThis.FileReader ??= class { readAsArrayBuffer(b) { b.arrayBuffer().then((r) => { this.result = r; this.onloadend?.(); }); }
  readAsDataURL(b) { b.arrayBuffer().then((r) => { this.result = `data:${b.type};base64,` + Buffer.from(r).toString('base64'); this.onloadend?.(); }); } };
export async function toGLB(object) { const s = new THREE.Scene(); s.name = 'scene'; s.add(object); s.updateMatrixWorld(true); return Buffer.from(await new GLTFExporter().parseAsync(s, { binary: true, onlyVisible: true })); }
