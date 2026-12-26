// The few browser APIs GLTFExporter needs, so that it runs in plain Node.
import { deflateSync, crc32 } from 'node:zlib';

function png({ width, height, data }) {
  const bpp = 3, raw = Buffer.alloc((width * bpp + 1) * height), line = Buffer.alloc(width * bpp), prev = Buffer.alloc(width * bpp);
  for (let y = 0, o = 0; y < height; y++) {
    for (let x = 0; x < width; x++) for (let c = 0; c < 3; c++) line[x * 3 + c] = data[(y * width + x) * 4 + c];
    raw[o++] = 4; // Paeth filter
    for (let i = 0; i < line.length; i++) {
      const a = i >= bpp ? line[i - bpp] : 0, b = prev[i], c = i >= bpp ? prev[i - bpp] : 0, p = a + b - c;
      const pa = Math.abs(p - a), pb = Math.abs(p - b), pc = Math.abs(p - c);
      raw[o++] = (line[i] - (pa <= pb && pa <= pc ? a : pb <= pc ? b : c)) & 255;
    }
    line.copy(prev);
  }
  const chunk = (type, body) => {
    const b = Buffer.alloc(body.length + 12); b.writeUInt32BE(body.length, 0); b.write(type, 4, 'latin1'); body.copy(b, 8);
    b.writeUInt32BE(crc32(b.subarray(4, body.length + 8)), body.length + 8); return b;
  };
  const ihdr = Buffer.alloc(13); ihdr.writeUInt32BE(width, 0); ihdr.writeUInt32BE(height, 4); ihdr.set([8, 2, 0, 0, 0], 8);
  return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', ihdr), chunk('IDAT', deflateSync(raw, { level: 9 })), chunk('IEND', Buffer.alloc(0))]);
}
globalThis.ImageData ??= class { constructor(data, width, height) { Object.assign(this, { data, width, height }); } };
globalThis.OffscreenCanvas ??= class {
  constructor(w, h) { this.width = w; this.height = h; }
  getContext() {
    return {
      translate() {}, scale() {}, // only used for flipY, which these textures do not set
      putImageData: (d) => { this.image = d; },
      getImageData: () => this.image,
      drawImage: (src) => { const i = src.image ?? src; this.image = new ImageData(new Uint8ClampedArray(i.data), i.width, i.height); },
    };
  }
  async convertToBlob() { return new Blob([png(this.image)], { type: 'image/png' }); }
};
globalThis.FileReader ??= class {
  readAsArrayBuffer(blob) { blob.arrayBuffer().then((r) => { this.result = r; this.onloadend?.(); }); }
};
