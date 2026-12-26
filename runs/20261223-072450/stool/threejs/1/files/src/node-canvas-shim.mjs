// GLTFExporter expects a browser canvas to encode textures as PNG; this supplies the few calls it uses.
import zlib from 'node:zlib';
import { promisify } from 'node:util';
const deflate = promisify(zlib.deflate); // runs on the thread pool, so images compress in parallel
const crcT = Array.from({ length: 256 }, (_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xedb88320 ^ (n >>> 1) : n >>> 1; return n >>> 0; });
const crc = b => { let c = ~0 >>> 0; for (const x of b) c = crcT[(c ^ x) & 255] ^ (c >>> 8); return ~c >>> 0; };
async function png(rgba, w, h) {
  const bpp = 3, stride = w * bpp, raw = Buffer.alloc((stride + 1) * h); let prev = new Uint8Array(stride);
  for (let y = 0; y < h; y++) {
    const cur = new Uint8Array(stride); for (let x = 0; x < w; x++) for (let k = 0; k < 3; k++) cur[x * 3 + k] = rgba[(y * w + x) * 4 + k];
    let best = null, score = Infinity, type = 0;
    for (const t of [1, 2, 4]) { const o = new Uint8Array(stride); let s = 0;
      for (let i = 0; i < stride; i++) { const a = i >= bpp ? cur[i - bpp] : 0, b = prev[i], c = i >= bpp ? prev[i - bpp] : 0; let p;
        if (t === 1) p = a; else if (t === 2) p = b; else { const q = a + b - c, pa = Math.abs(q - a), pb = Math.abs(q - b), pc = Math.abs(q - c); p = pa <= pb && pa <= pc ? a : pb <= pc ? b : c; }
        o[i] = cur[i] - p; s += o[i] < 128 ? o[i] : 256 - o[i]; }
      if (s < score) { score = s; best = o; type = t; } }
    raw[y * (stride + 1)] = type; raw.set(best, y * (stride + 1) + 1); prev = cur;
  }
  const chunk = (t, d) => { const b = Buffer.concat([Buffer.from(t), d]), o = Buffer.alloc(b.length + 8); o.writeUInt32BE(d.length, 0); b.copy(o, 4); o.writeUInt32BE(crc(b), b.length + 4); return o; };
  const ih = Buffer.alloc(13); ih.writeUInt32BE(w, 0); ih.writeUInt32BE(h, 4); ih.set([8, 2, 0, 0, 0], 8);
  return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', ih), chunk('IDAT', await deflate(raw, { level: 6 })), chunk('IEND', Buffer.alloc(0))]);
}
globalThis.ImageData ??= class { constructor(data, width, height) { Object.assign(this, { data, width, height }); } };
globalThis.OffscreenCanvas ??= class {
  constructor(w, h) { this.width = w; this.height = h; }
  getContext() { return { putImageData: d => { this.img = d; }, translate() {}, scale() {} }; }
  async convertToBlob() { return new Blob([await png(this.img.data, this.img.width, this.img.height)], { type: 'image/png' }); }
};
globalThis.FileReader ??= class { readAsArrayBuffer(b) { b.arrayBuffer().then(r => { this.result = r; this.onloadend?.(); }); } };
