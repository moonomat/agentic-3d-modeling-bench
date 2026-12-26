// node build.mjs [out.glb]  -> builds the housing and writes the GLB with three.js' GLTFExporter
import fs from 'node:fs'; import zlib from 'node:zlib';
import * as THREE from 'three';
import { GLTFExporter } from 'three/examples/jsm/exporters/GLTFExporter.js';
import { P } from './src/params.js';
import { surfaceMaterial } from './src/kit.js';
import { buildHousing } from './src/housing.js';
import { castSkin, turnedSkin } from './src/textures.js';

// --- minimal browser stand-ins the exporter needs in node (canvas -> PNG, FileReader)
const crcT = Array.from({ length: 256 }, (_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xedb88320 ^ (n >>> 1) : n >>> 1; return n >>> 0; });
const crc = b => { let c = ~0; for (const x of b) c = crcT[(c ^ x) & 255] ^ (c >>> 8); return ~c >>> 0; };
const chunk = (t, d) => { const b = Buffer.concat([Buffer.from(t), d]), o = Buffer.alloc(b.length + 8); o.writeUInt32BE(d.length); b.copy(o, 4); o.writeUInt32BE(crc(b), b.length + 4); return o; };
const png = (w, h, px) => { const ih = Buffer.alloc(13); ih.writeUInt32BE(w); ih.writeUInt32BE(h, 4); ih.set([8, 2, 0, 0, 0], 8);
  const raw = Buffer.alloc((w * 3 + 1) * h); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) for (let i = 0; i < 3; i++) raw[y * (w * 3 + 1) + 1 + x * 3 + i] = px[(y * w + x) * 4 + i];
  return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', ih), chunk('IDAT', zlib.deflateSync(raw, { level: 9 })), chunk('IEND', Buffer.alloc(0))]); };
globalThis.ImageData ??= class { constructor(d, w, h) { this.data = d; this.width = w; this.height = h; } };
globalThis.OffscreenCanvas ??= class { constructor(w, h) { this.width = w; this.height = h; }
  getContext() { return { translate() {}, scale() {}, putImageData: d => { this.img = d; }, drawImage: im => { this.img = { data: Uint8ClampedArray.from(im.data ?? im.img.data) }; }, getImageData: () => this.img }; }
  async convertToBlob() { return new Blob([png(this.width, this.height, this.img.data)], { type: 'image/png' }); } };
globalThis.FileReader ??= class { async readAsArrayBuffer(b) { this.result = await b.arrayBuffer(); this.onloadend(); }
  async readAsDataURL(b) { this.result = `data:${b.type};base64,${Buffer.from(await b.arrayBuffer()).toString('base64')}`; this.onloadend(); } };

console.time('model'); const { housing, ring, info } = buildHousing(P); console.timeEnd('model'); console.log(info);

// --- manifold (nominal mm, x / v / h) -> three.js geometry (metres, Y up, scan pose), split by surface material
const pose = new THREE.Matrix4().makeRotationX(-Math.PI / 2)
  .multiply(new THREE.Matrix4().makeTranslation(P.place.x, P.place.v, 0)).multiply(new THREE.Matrix4().makeRotationZ(P.place.yaw * Math.PI / 180));
const toMetres = new THREE.Matrix4().makeScale(.001, .001, .001).multiply(pose);
function geometries(man, crease = 32) {
  const m = man.getMesh(), np = m.numProp, pos = m.vertProperties, tri = m.triVerts, nT = tri.length / 3;
  const rep = Uint32Array.from({ length: pos.length / np }, (_, i) => i); for (let i = 0; i < m.mergeFromVert.length; i++) rep[m.mergeFromVert[i]] = m.mergeToVert[i];
  const p = i => new THREE.Vector3(pos[i * np], pos[i * np + 1], pos[i * np + 2]);
  const mat = new Array(nT), axis = new Array(nT); for (let r = 0; r < m.runOriginalID.length; r++) for (let t = m.runIndex[r] / 3; t < m.runIndex[r + 1] / 3; t++) { const s = surfaceMaterial.get(m.runOriginalID[r]); mat[t] = s?.mat ?? 'cast'; axis[t] = s?.axis ?? [0, 0]; }
  const FN = [], area = [], ang = [], around = new Map();
  for (let t = 0; t < nT; t++) {
    const v = [0, 1, 2].map(k => p(tri[3 * t + k])), n = v[1].clone().sub(v[0]).cross(v[2].clone().sub(v[0])); area.push(n.length() / 2); FN.push(n.normalize());
    ang.push([0, 1, 2].map(k => v[(k + 1) % 3].clone().sub(v[k]).angleTo(v[(k + 2) % 3].clone().sub(v[k])) || 0));
    for (let k = 0; k < 3; k++) { const i = rep[tri[3 * t + k]]; (around.get(i) ?? around.set(i, []).get(i)).push(t, k); }
  }
  const cosC = Math.cos(crease * Math.PI / 180), out = {};
  for (let t = 0; t < nT; t++) {
    if (area[t] < 1e-9) continue;
    const o = out[mat[t]] ??= { pos: [], nor: [], uv: [], idx: [], map: new Map() }, M = P.materials[mat[t]], N = FN[t], ax = Math.abs(N.z) > .6 ? 2 : Math.abs(N.x) > Math.abs(N.y) ? 0 : 1;
    // machined faces get polar coordinates round their own axis (turning marks), castings a box projection
    const turnedUV = mat[t] === 'machined' && (() => {
      const c = axis[t], q = [0, 1, 2].map(k => p(tri[3 * t + k])), a = q.map(v => Math.atan2(v.y - c[1], v.x - c[0]) / (2 * Math.PI));
      for (let k = 1; k < 3; k++) a[k] -= Math.round(a[k] - a[0]);
      return q.map((v, k) => [a[k] * 6, (ax === 2 ? Math.hypot(v.x - c[0], v.y - c[1]) : v.z) / M.tile]);
    })();
    for (let k = 0; k < 3; k++) {
      const i = rep[tri[3 * t + k]], n = new THREE.Vector3(), L = around.get(i);
      for (let j = 0; j < L.length; j += 2) if (FN[L[j]].dot(N) > cosC) n.addScaledVector(FN[L[j]], area[L[j]] * ang[L[j]][L[j + 1]]);
      if (n.lengthSq() < 1e-20) n.copy(N); n.normalize();
      const q = p(i), s = M.tile ?? 20;
      const uv = turnedUV ? turnedUV[k] : ax === 2 ? [q.x / s, q.y / s] : ax === 0 ? [q.y / s, q.z / s] : [q.x / s, q.z / s];
      const key = i + '|' + (turnedUV ? uv.map(c => c.toFixed(4)).join() : ax) + '|' + n.toArray().map(c => Math.round(c * 500)).join();
      let id = o.map.get(key); if (id === undefined) { id = o.pos.length / 3; o.map.set(key, id); o.pos.push(...q); o.nor.push(...n); o.uv.push(...uv); }
      o.idx.push(id);
    }
  }
  return Object.fromEntries(Object.entries(out).map(([k, o]) => { const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(o.pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(o.nor, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(o.uv, 2));
    g.setIndex(o.idx); g.applyMatrix4(toMetres); g.normalizeNormals(); return [k, g]; }));
}
const skins = { cast: castSkin(), machined: turnedSkin(), steel: {} }, mats = {};
for (const [k, { tile, ...m }] of Object.entries(P.materials)) { const s = skins[k]; mats[k] = new THREE.MeshStandardMaterial({ name: { cast: 'cast aluminium', machined: 'machined aluminium', steel: 'spring steel' }[k], ...m, ...s, ...(s.roughnessMap ? { metalnessMap: s.roughnessMap, normalScale: new THREE.Vector2(.5, .5) } : {}) }); }
const root = new THREE.Group(); root.name = 'AlternatorEndHousing'; let tris = 0;
const housingGroup = new THREE.Group(); housingGroup.name = 'Housing'; root.add(housingGroup);
for (const [k, g] of Object.entries(geometries(housing))) { const me = new THREE.Mesh(g, mats[k]); me.name = `Housing_${k}`; housingGroup.add(me); tris += g.index.count / 3; }
for (const g of Object.values(geometries(ring))) { const me = new THREE.Mesh(g, mats.steel); me.name = 'BearingSnapRing'; root.add(me); tris += g.index.count / 3; }
const scene = new THREE.Scene(); scene.name = 'Scene'; scene.add(root);
const glb = await new GLTFExporter().parseAsync(scene, { binary: true });
const out = process.argv[2] ?? 'result.glb'; fs.writeFileSync(out, Buffer.from(glb)); console.log(out, (glb.byteLength / 1e6).toFixed(2) + ' MB', tris, 'triangles');
