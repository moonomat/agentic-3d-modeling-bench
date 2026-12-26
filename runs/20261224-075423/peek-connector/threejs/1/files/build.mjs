// Connector_v9 (PEEK) - parametric model.  Run: node build.mjs  -> result.glb
// Plan coordinates: x = right, y = towards the back (up in the drawing's top view), origin = centre
// of the square channel. Depths are measured downwards from the raised top face. All values in mm;
// the export converts to metres, Y up, front = +Z, underside on Y = 0, square channel on X = Z = 0.
import fs from 'node:fs';
import * as THREE from 'three';
import { GLTFExporter } from 'three/examples/jsm/exporters/GLTFExporter.js';
import { mergeVertices, toCreasedNormals } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import Module from 'manifold-3d';

// ---------------------------------------------------------------- parameters
// (m) = not dimensioned on the sheet, measured from its linework
export const P = {
  height: 11,                    // raised top face to underside
  wingStep: 0.5,                 // wings sit this much below the raised face
  body: { width: 15, depth: 14 },
  outline: {
    width: 38.23,                // across the side tips, at wing top level
    back: 11, front: -10,        // 21 overall (m: split about the channel centre)
    tipY: 1.5,                   // (m) side tip
    backX: 11.745, frontX: 14.72,// (m) outer corners of the back / front edges
    faceAngle: 72.5,             // inclination of the side faces, seen in section B-B
  },
  mountHoles: { d: 2.4, spacing: 20 },
  pinHole: { d: 1, y: -5 },
  ringGroove: { od: 10.36, id: 8.16, depth: 0.6, y: 0.9 },       // y (m)
  square: { size: 2, r: 0.5 },                                   // top face to pocket
  smallHoles: { d: 1, x: 1.92, y: 1.34 },                        // top face to pocket
  spotfaces: { d: 1.9, x: 2.1, y: -1.05, depth: 0.25 },
  feedHoles: { d: 0.5, x: 1.92, y: -1.34, depth: 3 },
  pocket: { w: 6.5, h: 5.5, r: 1, depth: 4.5 },                  // from underside
  sealGroove: { ow: 8.5, oh: 7.5, r: 0.25, iw: 7.5, ih: 6.5, depth: 0.25 },
  m5: { d: 4.2, chamfer: 0.8, below: 7.5 },                      // tap drill; axis (m); runs into pocket
  // 1/4-28 UNF ports: perpendicular to the side faces, aimed at the feed-hole axis
  ports: { d: 5.41, depth: 6, chamfer: 0.8, boreD: 2, aimDepth: 2.06, // aimDepth (m)
           boreBack: 8.39, boreFront: 7.87,     // to where the drill point breaks into the feed hole
           pointAngle: 118, pointRun: 0.39 },// (m) full diameter ends pointRun before that
  segments: 128,
};

// ---------------------------------------------------------------- helpers
const { Manifold, Mesh: MMesh } = await (async () => { const m = await Module(); m.setup(); return m; })();
const EPS = 0.5;                                       // cutter overshoot through open faces
const Y = depth => P.height - depth;                   // depth below raised face -> model Y
const at = (x, y, depth) => new THREE.Vector3(x, Y(depth), -y);

function solid(geo) {                                  // three geometry -> manifold solid
  const g = geo.index ? geo.toNonIndexed() : geo.clone();
  g.deleteAttribute('normal'); g.deleteAttribute('uv');
  const m = mergeVertices(g, 1e-5);
  const s = new Manifold(new MMesh({ numProp: 3,
    vertProperties: new Float32Array(m.attributes.position.array),
    triVerts: new Uint32Array(m.index.array) }));
  if (s.volume() <= 0) throw new Error('inside-out solid');
  return s;
}
const polygon = pts => new THREE.Shape(pts.map(p => new THREE.Vector2(...p)));
function roundRect(w, h, r) {
  const s = new THREE.Shape(), a = w / 2, b = h / 2;
  if (!r) return polygon([[-a, -b], [a, -b], [a, b], [-a, b]]);
  s.absarc(a - r, -b + r, r, -Math.PI / 2, 0);     s.absarc(a - r, b - r, r, 0, Math.PI / 2);
  s.absarc(-a + r, b - r, r, Math.PI / 2, Math.PI); s.absarc(-a + r, -b + r, r, Math.PI, 1.5 * Math.PI);
  return s;
}
// plan shape extruded vertically between two depths
function prism(shape, top, bottom, edit) {
  const g = new THREE.ExtrudeGeometry(shape, { depth: bottom - top, bevelEnabled: false, curveSegments: P.segments / 4 });
  g.rotateX(-Math.PI / 2).translate(0, Y(bottom), 0);
  if (edit) edit(g.attributes.position);
  return solid(g);
}
const drill = (d, x, y, top, bottom) => solid(
  new THREE.CylinderGeometry(d / 2, d / 2, bottom - top, P.segments).translate(x, Y((top + bottom) / 2), -y));
// revolved tool: profile [[radius, distance along dir]...], placed at `origin`, pointing along `dir`
function turned(profile, origin, dir) {
  const g = new THREE.LatheGeometry(profile.map(p => new THREE.Vector2(...p)), P.segments);
  g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir));
  return solid(g.translate(origin.x, origin.y, origin.z));
}
// chamfered hole starting on a face, optionally followed by a thinner bore
function chamferedHole({ d, chamfer: c, depth, boreD = 0, boreLen = 0, pointAngle = 118 }, faceCentre, inward) {
  const r = d / 2, o = EPS, pts = [[0, -o], [r + c + o, -o], [r, c], [r, depth]];
  if (boreD) pts.push([boreD / 2, depth], [boreD / 2, depth + boreLen], [0, depth + boreLen + boreD / 2 / Math.tan(THREE.MathUtils.degToRad(pointAngle / 2))]);
  else pts.push([0, depth]);
  return turned(pts, faceCentre, inward);
}

// ---------------------------------------------------------------- blank
const H = P.height, O = P.outline, tip = O.width / 2, bx = P.body.width / 2, by = P.body.depth / 2;
const lean = (H - P.wingStep) / Math.tan(THREE.MathUtils.degToRad(O.faceAngle)); // inward shift at underside
const half = [[bx, -by], [bx, O.front], [O.frontX, O.front], [tip, O.tipY], [O.backX, O.back], [bx, O.back], [bx, by]];
const plan = polygon([...half, ...half.map(([x, y]) => [-x, y]).reverse()]);

const wings = prism(plan, P.wingStep, H, pos => {
  for (let i = 0; i < pos.count; i++)
    if (pos.getY(i) < 1e-6 && Math.abs(pos.getX(i)) > bx + 1e-3)
      pos.setX(i, pos.getX(i) - Math.sign(pos.getX(i)) * lean);
});
const blank = wings.add(prism(roundRect(P.body.width, P.body.depth, 0), 0, H));

// ---------------------------------------------------------------- cutters
const cut = [];
const floor = H - P.pocket.depth;
{ // top face
  const g = P.ringGroove, q = P.square, s = P.smallHoles, f = P.spotfaces, h = P.feedHoles;
  cut.push(drill(g.od, 0, g.y, -EPS, g.depth).subtract(drill(g.id, 0, g.y, -2 * EPS, g.depth + EPS)));
  cut.push(prism(roundRect(q.size, q.size, q.r), -EPS, floor + EPS));
  for (const k of [-1, 1]) {
    cut.push(drill(s.d, k * s.x, s.y, -EPS, floor + EPS));
    cut.push(drill(f.d, k * f.x, f.y, -EPS, f.depth));
    cut.push(drill(h.d, k * h.x, h.y, -EPS, h.depth));
    cut.push(drill(P.mountHoles.d, k * P.mountHoles.spacing / 2, 0, -EPS, H + EPS));
  }
  cut.push(drill(P.pinHole.d, 0, P.pinHole.y, -EPS, H + EPS));
}
{ // underside
  const p = P.pocket, g = P.sealGroove;
  cut.push(prism(roundRect(p.w, p.h, p.r), floor, H + EPS));
  cut.push(prism(roundRect(g.ow, g.oh, g.r), H - g.depth, H + EPS)
    .subtract(prism(roundRect(g.iw, g.ih, 0), H - g.depth - EPS, H + 2 * EPS)));
}
// M5 in the back face, through to the pocket's back wall
cut.push(chamferedHole({ ...P.m5, depth: by - P.pocket.h / 2 }, at(0, by, P.m5.below), new THREE.Vector3(0, 0, 1)));

// four 1/4-28 UNF ports
export const portInfo = [];
for (const k of [-1, 1]) for (const side of ['Back', 'Front']) {
  const A = at(k * tip, O.tipY, P.wingStep);
  const B = side === 'Back' ? at(k * O.backX, O.back, P.wingStep) : at(k * O.frontX, O.front, P.wingStep);
  const C = at(k * (tip - lean), O.tipY, H);
  const face = new THREE.Plane().setFromCoplanarPoints(A, B, C);
  const aim = at(k * P.feedHoles.x, P.feedHoles.y, P.ports.aimDepth);
  if (face.distanceToPoint(aim) > 0) face.negate();                 // normal points outwards
  const centre = face.projectPoint(aim, new THREE.Vector3());
  portInfo.push({ side, k, centre });
  cut.push(chamferedHole({ ...P.ports, boreLen: P.ports['bore' + side] - P.ports.pointRun }, centre, face.normal.clone().negate()));
}

// ---------------------------------------------------------------- result
const part = blank.subtract(Manifold.union(cut));
const out = part.getMesh();
let geo = new THREE.BufferGeometry();
geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(out.vertProperties), 3));
geo.setIndex([...out.triVerts]);
// toCreasedNormals matches vertices on a 0.01-unit grid, so run it enlarged, then scale mm -> m
geo = toCreasedNormals(geo.scale(100, 100, 100), THREE.MathUtils.degToRad(25));
geo = mergeVertices(geo, 1e-3).scale(1e-5, 1e-5, 1e-5);

const mesh = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ name: 'PEEK', color: 0xc9b184, roughness: 0.6, metalness: 0 }));
mesh.name = 'Connector';
const scene = new THREE.Scene(); scene.name = 'Connector_v9'; scene.add(mesh);

globalThis.FileReader ??= class {                      // minimal shim for GLTFExporter under Node
  readAsArrayBuffer(b) { b.arrayBuffer().then(r => { this.result = r; this.onloadend?.(); }); }
};
const glb = await new GLTFExporter().parseAsync(scene, { binary: true });
fs.writeFileSync(new URL('./result.glb', import.meta.url), Buffer.from(glb));

geo.computeBoundingBox();
const size = geo.boundingBox.getSize(new THREE.Vector3()).multiplyScalar(1000);
console.log('size mm', size.toArray().map(v => +v.toFixed(3)), '| min', geo.boundingBox.min.toArray(),
  '| volume mm3', part.volume().toFixed(1), '| status', part.status(), '| pieces', part.decompose().length,
  '| genus', part.genus(), '| tris', part.numTri());
for (const p of portInfo) console.log('port', p.side, p.k, 'centre', p.centre.toArray().map(v => +v.toFixed(2)));
