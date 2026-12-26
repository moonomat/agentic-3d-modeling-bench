// Minimal browser shims so that three's GLTFExporter can embed DataTextures from Node.
import zlib from 'node:zlib';
const crcT = new Uint32Array(256).map((_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xedb88320 ^ (n >>> 1) : n >>> 1; return n; });
const crc = (b) => { let c = ~0; for (const x of b) c = crcT[(c ^ x) & 255] ^ (c >>> 8); return ~c >>> 0; };
const chunk = (type, d) => {
  const o = Buffer.alloc(d.length + 12); o.writeUInt32BE(d.length, 0); o.write(type, 4, 'latin1'); Buffer.from(d).copy(o, 8);
  o.writeUInt32BE(crc(o.subarray(4, d.length + 8)), d.length + 8); return o;
};
export function encodePNG(rgba, w, h) {                                   // RGB, up filter
  const s = w * 3, raw = Buffer.alloc((s + 1) * h);
  const at = (x, y, c) => (y < 0 ? 0 : rgba[(y * w + x) * 4 + c]);
  for (let y = 0; y < h; y++) {
    raw[y * (s + 1)] = 2;
    for (let x = 0; x < w; x++) for (let c = 0; c < 3; c++) raw[y * (s + 1) + 1 + x * 3 + c] = at(x, y, c) - at(x, y - 1, c);
  }
  const hd = Buffer.alloc(13); hd.writeUInt32BE(w, 0); hd.writeUInt32BE(h, 4); hd.set([8, 2, 0, 0, 0], 8);
  return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', hd), chunk('IDAT', zlib.deflateSync(raw, { level: 9 })), chunk('IEND', Buffer.alloc(0))]);
}
globalThis.ImageData ??= class { constructor(data, width, height) { Object.assign(this, { data, width, height }); } };
globalThis.OffscreenCanvas ??= class {
  constructor(w, h) { this.width = w; this.height = h; }
  getContext() { return { translate() {}, scale() {}, putImageData: (d) => { this.d = d; } }; }
  async convertToBlob() { return new Blob([encodePNG(this.d.data, this.d.width, this.d.height)], { type: 'image/png' }); }
};
globalThis.FileReader ??= class {
  async readAsArrayBuffer(b) { this.result = await b.arrayBuffer(); this.onloadend?.(); }
  async readAsDataURL(b) { this.result = `data:${b.type};base64,` + Buffer.from(await b.arrayBuffer()).toString('base64'); this.onloadend?.(); }
};
