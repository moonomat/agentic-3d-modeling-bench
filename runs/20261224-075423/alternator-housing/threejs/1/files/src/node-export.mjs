// Lets three's GLTFExporter write PNG textures and binaries in plain Node.
import zlib from 'node:zlib';
export function png(w, h, data) {
  const T = new Uint32Array(256).map((_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xEDB88320 ^ n >>> 1 : n >>> 1; return n; }), crc = b => { let c = ~0; for (const v of b) c = T[(c ^ v) & 255] ^ c >>> 8; return ~c >>> 0; };
  const chunk = (t, d) => { const o = Buffer.alloc(12 + d.length); o.writeUInt32BE(d.length); o.write(t, 4, 'latin1'); d.copy(o, 8); o.writeUInt32BE(crc(o.subarray(4, 8 + d.length)), 8 + d.length); return o; };
  const raw = Buffer.alloc(h * (w * 3 + 1)); for (let y = 0, o = 0; y < h; y++) { raw[o++] = 1; for (let x = 0; x < w; x++) for (let k = 0; k < 3; k++) { const i = (y * w + x) * 4 + k; raw[o++] = data[i] - (x ? data[i - 4] : 0); } }
  const H = Buffer.alloc(13); H.writeUInt32BE(w); H.writeUInt32BE(h, 4); H[8] = 8; H[9] = 2;
  return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', H), chunk('IDAT', zlib.deflateSync(raw, { level: 9 })), chunk('IEND', Buffer.alloc(0))]);
}
globalThis.ImageData ??= class { constructor(data, width, height) { Object.assign(this, { data, width, height }); } };
globalThis.OffscreenCanvas ??= class { constructor(w, h) { this.width = w; this.height = h; this.flip = false; }
  getContext() { const c = this; c.px ??= new Uint8ClampedArray(c.width * c.height * 4); return { translate() {}, scale(x, y) { if (y < 0) c.flip = true; },
    putImageData(d) { c.px = new Uint8ClampedArray(d.data); }, getImageData() { c.px = c.px.length === c.width * c.height * 4 ? c.px : new Uint8ClampedArray(c.width * c.height * 4); return new ImageData(c.px, c.width, c.height); },
    drawImage(s) { c.px = new Uint8ClampedArray(s.data ?? s.px); } }; }
  async convertToBlob() { return new Blob([png(this.width, this.height, this.px)], { type: 'image/png' }); } };
globalThis.FileReader ??= class { readAsArrayBuffer(b) { b.arrayBuffer().then(r => { this.result = r; this.onloadend?.(); }); } readAsDataURL(b) { b.arrayBuffer().then(r => { this.result = `data:${b.type};base64,` + Buffer.from(r).toString('base64'); this.onloadend?.(); }); } };
