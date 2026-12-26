// Parametric model of Connector_v9 (PEEK) -> result.glb        run: node build.mjs
// Working units: mm.  X = width, Y = up (0 = underside), Z = front.  Origin in plan = square passage.
import * as THREE from 'three';
import { GLTFExporter } from 'three/addons/exporters/GLTFExporter.js';
import { mergeVertices, toCreasedNormals } from 'three/addons/utils/BufferGeometryUtils.js';
import Module from 'manifold-3d';
import { writeFileSync } from 'node:fs';

// ------------------------------------------------------------------ parameters
export const P = {
  height: 11,                  // overall
  padStep: 0.5,                // centre pad stands proud of the wings
  centre: { width: 15, depth: 14 },
  outline: {                   // plan of the wings at their upper face
    width: 38.23, back: 11, front: 10,           // back + front = 21
    tipZ: -1.5, backCornerX: 11.76, frontCornerX: 14.74,
    draftAngle: 72.5,          // end faces against the horizontal, in the XZ-parallel section
  },
  mountHole: { d: 2.4, x: 10, z: 0 },
  pinHole: { d: 1, x: 0, z: 5 },
  squarePassage: { size: 2, r: 0.5 },
  ringGroove: { dOut: 10.36, dIn: 8.16, depth: 0.6, z: -0.9 },
  gasHole: { d: 1, x: 1.92, z: -1.34 },          // 2.68 pitch in Z
  spotface: { d: 1.9, depth: 0.25, x: 2.1, z: 1.05 },
  feedHole: { d: 0.5, depth: 3, x: 1.92, z: 1.34 },
  pocket: { width: 6.5, depth: 5.5, r: 1, floor: 4.5 },     // from underside
  sealGroove: { outW: 8.5, outD: 7.5, r: 0.25, inW: 7.5, inD: 6.5, depth: 0.25 },
  m5: { d: 4.2, chamfer: 0.8, y: 3.5, pocketWall: 5.5 / 2 },             // on the back, core diameter
  port: {                      // 4x 1/4-28 UNF, square to the end faces, aimed at the feed holes
    d: 5.4, depth: 6, chamfer: 0.8, boreD: 2,
    axisDepth: 2.08,           // where the axis meets the feed-hole axis, below the pad
    frontBore: 7.87, backBore: 8.39,
  },
  segments: 96, cornerSegments: 12,
  color: 0xcbb489,
};

// ------------------------------------------------------------------ helpers
const wasm = await Module(); wasm.setup();
const { Manifold, Mesh } = wasm;
const EPS = 0.5; // cutter overshoot

function solid(geo) {                       // three.js geometry -> manifold solid
  let g = geo.index ? geo.toNonIndexed() : geo.clone();
  for (const k of Object.keys(g.attributes)) if (k !== 'position') g.deleteAttribute(k);
  g = mergeVertices(g, 1e-5);
  const ix = g.index.array, tri = [];
  for (let i = 0; i < ix.length; i += 3) {
    const [a, b, c] = [ix[i], ix[i + 1], ix[i + 2]];
    if (a !== b && b !== c && a !== c) tri.push(a, b, c);
  }
  const m = new Manifold(new Mesh({ numProp: 3, vertProperties: new Float32Array(g.attributes.position.array), triVerts: new Uint32Array(tri) }));
  if (m.volume() <= 0) throw new Error('inside-out solid');
  return m;
}
// plan shape in (x, z) extruded from y0 to y1
function prism(shape, y0, y1) {
  const g = new THREE.ExtrudeGeometry(shape, { depth: y1 - y0, bevelEnabled: false, curveSegments: P.cornerSegments });
  g.rotateX(Math.PI / 2);                   // (x, y, depth) -> (x, -depth, y)
  return g.translate(0, y1, 0);
}
function roundRect(w, d, r = 0) {
  const s = new THREE.Shape(), x = w / 2, z = d / 2;
  if (!r) return s.setFromPoints([[-x, -z], [x, -z], [x, z], [-x, z]].map(p => new THREE.Vector2(...p)));
  s.moveTo(-x + r, -z).lineTo(x - r, -z).absarc(x - r, -z + r, r, -Math.PI / 2, 0)
    .lineTo(x, z - r).absarc(x - r, z - r, r, 0, Math.PI / 2)
    .lineTo(-x + r, z).absarc(-x + r, z - r, r, Math.PI / 2, Math.PI)
    .lineTo(-x, -z + r).absarc(-x + r, -z + r, r, Math.PI, Math.PI * 1.5);
  return s;
}
const box = (w, d, r, y0, y1) => solid(prism(roundRect(w, d, r), y0, y1));
const cyl = (d, x, z, y0, y1) =>
  solid(new THREE.CylinderGeometry(d / 2, d / 2, y1 - y0, P.segments).translate(x, (y0 + y1) / 2, z));
// revolved cutter: profile [[radius, distance along axis]...] from `origin` along `dir`
function revolve(profile, origin, dir) {
  const g = new THREE.LatheGeometry(profile.map(p => new THREE.Vector2(...p)), P.segments);
  g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir));
  return solid(g.translate(origin.x, origin.y, origin.z));
}

// ------------------------------------------------------------------ body
const H = P.height, wingTop = H - P.padStep, O = P.outline, C = P.centre;
const slope = 1 / Math.tan(THREE.MathUtils.degToRad(O.draftAngle)); // inward X per mm downwards
const half = [[C.width / 2, -C.depth / 2], [C.width / 2, -O.back], [O.backCornerX, -O.back], [O.width / 2, O.tipZ],
  [O.frontCornerX, O.front], [C.width / 2, O.front], [C.width / 2, C.depth / 2]];
const plan = [...half, ...half.slice().reverse().map(([x, z]) => [-x, z])].map(p => new THREE.Vector2(...p));
const wingsGeo = prism(new THREE.Shape(plan), 0, wingTop);
const pos = wingsGeo.attributes.position;
for (let i = 0; i < pos.count; i++) {       // lean the end faces inwards towards the underside
  const x = pos.getX(i);
  if (Math.abs(x) > C.width / 2 + 1e-3) pos.setX(i, x - Math.sign(x) * slope * (wingTop - pos.getY(i)));
}
const body = solid(wingsGeo).add(box(C.width, C.depth, 0, wingTop - 2, H));

// ------------------------------------------------------------------ cutters
const cut = [];
const pocketTop = P.pocket.floor;
const g = P.ringGroove, sg = P.sealGroove, m5 = P.m5, port = P.port;

for (const s of [1, -1]) {
  cut.push(cyl(P.mountHole.d, s * P.mountHole.x, P.mountHole.z, -EPS, H + EPS));
  cut.push(cyl(P.gasHole.d, s * P.gasHole.x, P.gasHole.z, pocketTop - EPS, H + EPS));
  cut.push(cyl(P.spotface.d, s * P.spotface.x, P.spotface.z, H - P.spotface.depth, H + EPS));
  cut.push(cyl(P.feedHole.d, s * P.feedHole.x, P.feedHole.z, H - P.feedHole.depth, H + EPS));
}
cut.push(cyl(P.pinHole.d, P.pinHole.x, P.pinHole.z, -EPS, H + EPS));
cut.push(box(P.squarePassage.size, P.squarePassage.size, P.squarePassage.r, pocketTop - EPS, H + EPS));
cut.push(cyl(g.dOut, 0, g.z, H - g.depth, H + EPS).subtract(cyl(g.dIn, 0, g.z, H - g.depth - EPS, H + 2 * EPS)));
cut.push(box(P.pocket.width, P.pocket.depth, P.pocket.r, -EPS, pocketTop));
cut.push(box(sg.outW, sg.outD, sg.r, -EPS, sg.depth).subtract(box(sg.inW, sg.inD, 0, -2 * EPS, sg.depth + EPS)));

// threaded entry: core bore + 45deg chamfer, `len` = distance from origin to the outer face
const entry = (d, start, len, ch) => [[0, start], [d / 2, start], [d / 2, len - ch], [d / 2 + ch + EPS, len + EPS], [0, len + EPS]];
cut.push(revolve(entry(m5.d, m5.pocketWall - 0.01, C.depth / 2, m5.chamfer),
  new THREE.Vector3(0, m5.y, 0), new THREE.Vector3(0, 0, -1)));

for (const s of [1, -1]) for (const end of ['front', 'back']) {
  const tip = new THREE.Vector3(s * O.width / 2, wingTop, O.tipZ);
  const corner = end === 'front' ? new THREE.Vector3(s * O.frontCornerX, wingTop, O.front) : new THREE.Vector3(s * O.backCornerX, wingTop, -O.back);
  const lean = new THREE.Vector3(-s * slope, -1, 0);
  const n = corner.clone().sub(tip).cross(lean).normalize();
  if (n.x * s < 0) n.negate();              // outward normal of the end face
  const aim = new THREE.Vector3(s * P.feedHole.x, H - port.axisDepth, P.feedHole.z);
  const len = tip.clone().sub(aim).dot(n);
  const start = len - port.depth, bore = end === 'front' ? port.frontBore : port.backBore;
  cut.push(revolve(entry(port.d, start, len, port.chamfer), aim, n));
  cut.push(revolve([[0, start - bore], [port.boreD / 2, start - bore], [port.boreD / 2, start + 0.1], [0, start + 0.1]], aim, n));
}

// ------------------------------------------------------------------ result
const part = body.subtract(Manifold.union(cut));
const mm = part.getMesh();
const bb = part.boundingBox();
console.log({ status: part.status(), genus: part.genus(), bodies: part.decompose().length, volume_mm3: +part.volume().toFixed(2), tris: mm.numTri, min: bb.min, max: bb.max });

let geo = new THREE.BufferGeometry();
geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(mm.vertProperties), 3));
geo.setIndex(new THREE.BufferAttribute(new Uint32Array(mm.triVerts), 1));
geo = mergeVertices(toCreasedNormals(geo, THREE.MathUtils.degToRad(14)), 1e-5);
geo.scale(1e-3, 1e-3, 1e-3);                // mm -> m
const mesh = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ name: 'PEEK', color: P.color, roughness: 0.55, metalness: 0 }));
mesh.name = 'Connector_v9';
const scene = new THREE.Scene(); scene.name = 'Connector'; scene.add(mesh);

globalThis.FileReader ??= class {           // GLTFExporter needs this in Node
  readAsArrayBuffer(b) { b.arrayBuffer().then(r => { this.result = r; this.onloadend?.(); }); }
};
const glb = await new GLTFExporter().parseAsync(scene, { binary: true });
writeFileSync(new URL('./result.glb', import.meta.url), Buffer.from(glb));
console.log('result.glb', glb.byteLength, 'bytes');
