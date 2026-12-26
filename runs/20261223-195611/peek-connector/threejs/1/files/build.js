// Parametric model of "Connector_v9-PEEK-EPDM" -> result.glb
// Modelled in mm, in drawing axes (x right, y = up on the upper-left view, z = height),
// then converted to glTF axes: X = x, Y = z, Z = -y (front = lower edge of that view), metres.
import * as THREE from 'three';
import { GLTFExporter } from 'three/addons/exporters/GLTFExporter.js';
import Module from 'manifold-3d';
import { writeFileSync } from 'node:fs';

// ───────────── parameters (mm / degrees); "~" = scaled from the drawing, not dimensioned
export const P = {
  body: {
    width: 38.23, height: 11, step: 0.5,      // overall width, height incl. raised centre, centre step
    yBack: 11, yFront: -10,                   // 21 overall; ~offset from the hole axis
    tipY: 1.5, xBack: 11.77, xFront: 14.72,   // ~wing corner positions at the top face
    sideAngle: 72.5,                          // side faces against the top face
    webWidth: 15, webDepth: 14,
  },
  mountHoles: { d: 2.4, pitch: 20 },
  ring: { dIn: 8.16, dOut: 10.36, depth: 0.6, y: 0.9 },       // ~y
  centreHole: { size: 2, r: 0.5 },
  smallHoles: { d: 1, x: 1.92, y: 1.34 },                     // 2.68 / 2
  feedHoles: { d: 0.5, x: 1.92, y: -1.34, depth: 3 },
  feedRecess: { d: 1.9, x: 2.1, y: -1.05, depth: 0.25 },
  pilotHole: { d: 1, x: 0, y: -5 },
  pocket: { w: 6.5, d: 5.5, r: 1, depth: 4.5 },               // ~depth
  sealGroove: { wOut: 8.5, dOut: 7.5, r: 0.25, wIn: 7.5, dIn: 6.5, depth: 0.25 },
  rearPort: { d: 4.2, z: 3.5, depth: 4.25, chamfer: 0.8 },    // M5 core hole, ends at the pocket wall; ~z
  sidePorts: {                                                // 1/4-28 UNF core hole, 4x
    d: 5.41, depth: 6, chamfer: 0.8, boreD: 2,
    targetDepth: 2,                           // ~axes meet the feed holes this far below the top
    tipAngle: 118, tipOvershoot: 0.08,        // ~drill-point end of the Ø2 bore
  },
};

const wasm = await Module(); wasm.setup();
const { Manifold, CrossSection } = wasm;
const EPS = 0.5;                                              // cutter overrun outside the part
const seg = d => Math.max(32, Math.min(128, 8 * Math.ceil(d * 2.2)));

// ───────────── operations
const prism = (cs, z0, z1) => cs.extrude(z1 - z0).translate([0, 0, z0]);
const cyl = (d, x, y, z0, z1) =>
  Manifold.cylinder(z1 - z0, d / 2, d / 2, seg(d)).translate([x, y, z0]);
function roundRect(w, h, r) {
  if (!r) return CrossSection.square([w, h], true);
  const s = new THREE.Shape(), a = w / 2 - r, b = h / 2 - r;
  s.absarc(a, b, r, 0, Math.PI / 2); s.absarc(-a, b, r, Math.PI / 2, Math.PI);
  s.absarc(-a, -b, r, Math.PI, 1.5 * Math.PI); s.absarc(a, -b, r, 1.5 * Math.PI, 2 * Math.PI);
  return new CrossSection([s.getPoints(16).slice(0, -1).map(p => [p.x, p.y])], 'NonZero');
}
// stepped hole: profile [[radius, depth], ...] drilled from `face` along the unit vector `dir`
function drill(profile, face, dir, n) {
  const pts = [[0, profile[0][1]], ...profile.map(([r, t]) => [r, t])];
  if (profile.at(-1)[0] > 0) pts.push([0, profile.at(-1)[1]]);
  const tool = Manifold.revolve(new CrossSection([pts], 'NonZero'), n);
  const m = new THREE.Matrix4().makeRotationFromQuaternion(
    new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 0, 1), dir)).setPosition(face);
  return tool.transform(m.elements);
}
const threadedPort = (d, c, depth) =>
  [[d / 2 + c + EPS, -EPS], [d / 2, c], [d / 2, depth]];

function build(p) {
  const b = p.body, H = b.height, wingTop = H - b.step;
  const lean = 1 / Math.tan(THREE.MathUtils.degToRad(b.sideAngle));   // x per mm of height
  const cutters = [], solids = [];

  for (const s of [1, -1]) {
    // wing: top outline with the side faces leaning inward towards the bottom
    const xi = b.webWidth / 2, xo = b.width / 2, sh = lean * wingTop;
    const outline = o => [[0, b.yFront], [b.xFront - o, b.yFront], [xo - o, b.tipY], [b.xBack - o, b.yBack], [0, b.yBack]];
    const pts = [...outline(sh).map(([x, y]) => [s * x, y, 0]), ...outline(0).map(([x, y]) => [s * x, y, wingTop])];
    const keep = Manifold.cube([40, 60, 40], true).translate([s * (20 + xi), 0, 0]);
    solids.push(Manifold.hull(pts).intersect(keep));

    // the two threaded ports: normal to their side face, aimed under the feed hole
    const f = p.feedHoles, q = p.sidePorts;
    const target = new THREE.Vector3(s * f.x, f.y, H - q.targetDepth);
    const tip = new THREE.Vector3(s * xo, b.tipY, wingTop);
    for (const [cx, cy] of [[b.xBack, b.yBack], [b.xFront, b.yFront]]) {
      const edge = new THREE.Vector3(s * cx, cy, wingTop).sub(tip);
      const n = edge.cross(new THREE.Vector3(s * lean, 0, 1)).normalize();
      if (n.x * s < 0) n.negate();                                    // outward normal
      const len = tip.clone().sub(target).dot(n);                     // face -> target
      const face = target.clone().addScaledVector(n, len);
      const r = q.boreD / 2, apex = len + q.tipOvershoot;
      const cone = r / Math.tan(THREE.MathUtils.degToRad(q.tipAngle / 2));
      cutters.push(drill([...threadedPort(q.d, q.chamfer, q.depth), [r, q.depth], [r, apex - cone], [0, apex]],
        face, n.clone().negate(), seg(q.d)));
    }
    cutters.push(
      cyl(p.mountHoles.d, s * p.mountHoles.pitch / 2, 0, -EPS, H + EPS),
      cyl(p.smallHoles.d, s * p.smallHoles.x, p.smallHoles.y, p.pocket.depth - EPS, H + EPS),
      cyl(f.d, s * f.x, f.y, H - f.depth, H + EPS),
      cyl(p.feedRecess.d, s * p.feedRecess.x, p.feedRecess.y, H - p.feedRecess.depth, H + EPS));
  }
  solids.push(prism(CrossSection.square([b.webWidth, b.webDepth], true), 0, H));

  const g = p.sealGroove, k = p.pocket, m = p.rearPort, r = p.ring;
  cutters.push(
    cyl(r.dOut, 0, r.y, H - r.depth, H + EPS).subtract(cyl(r.dIn, 0, r.y, 0, H + 1)),
    prism(roundRect(p.centreHole.size, p.centreHole.size, p.centreHole.r), k.depth - EPS, H + EPS),
    cyl(p.pilotHole.d, p.pilotHole.x, p.pilotHole.y, -EPS, H + EPS),
    prism(roundRect(k.w, k.d, k.r), -EPS, k.depth),
    prism(roundRect(g.wOut, g.dOut, g.r).subtract(roundRect(g.wIn, g.dIn, 0)), -EPS, g.depth),
    drill(threadedPort(m.d, m.chamfer, m.depth), new THREE.Vector3(0, b.webDepth / 2, m.z),
      new THREE.Vector3(0, -1, 0), seg(m.d)));

  return Manifold.union(solids).subtract(Manifold.union(cutters)).simplify(1e-4);
}

// ───────────── manifold -> BufferGeometry (metres, Y up) with crease-aware normals
function toGeometry(solid, creaseDeg = 30) {
  const mesh = solid.getMesh(), np = mesh.numProp, T = mesh.triVerts;
  const canon = [...Array(mesh.numVert).keys()];
  mesh.mergeFromVert?.forEach((v, i) => { canon[v] = mesh.mergeToVert[i]; });
  const pos = i => { const o = i * np, v = mesh.vertProperties; return new THREE.Vector3(v[o], v[o + 2], -v[o + 1]); };
  const V = canon.map((_, i) => pos(i)), faces = [], at = new Map();
  for (let t = 0; t < T.length; t += 3) {
    const id = [T[t], T[t + 1], T[t + 2]].map(i => canon[i]), [a, b, c] = id.map(i => V[i]);
    const n = b.clone().sub(a).cross(c.clone().sub(a)).normalize(), f = { id, n, ang: [] };
    id.forEach((v, j) => {
      const e1 = V[id[(j + 1) % 3]].clone().sub(V[v]), e2 = V[id[(j + 2) % 3]].clone().sub(V[v]);
      f.ang[j] = e1.angleTo(e2);
      if (!at.has(v)) at.set(v, []); at.get(v).push([f, f.ang[j]]);
    });
    faces.push(f);
  }
  const cos = Math.cos(THREE.MathUtils.degToRad(creaseDeg)), P3 = [], N3 = [], I = [], seen = new Map();
  for (const f of faces) for (const v of f.id) {
    const n = new THREE.Vector3();
    for (const [g, w] of at.get(v)) if (g.n.dot(f.n) > cos) n.addScaledVector(g.n, w);
    if (n.lengthSq() < 1e-12) n.copy(f.n); n.normalize();
    const key = v + '|' + n.toArray().map(x => x.toFixed(4));
    if (!seen.has(key)) { seen.set(key, P3.length / 3); P3.push(...V[v].clone().multiplyScalar(1e-3).toArray()); N3.push(...n.toArray()); }
    I.push(seen.get(key));
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(P3, 3));
  geo.setAttribute('normal', new THREE.Float32BufferAttribute(N3, 3));
  geo.setIndex(I);
  return geo;
}

const solid = build(P);
const mesh = new THREE.Mesh(toGeometry(solid),
  new THREE.MeshStandardMaterial({ name: 'PEEK', color: 0xc9ad83, roughness: 0.55, metalness: 0 }));
mesh.name = 'Connector_PEEK';
const scene = new THREE.Scene(); scene.name = 'Connector'; scene.add(mesh);

globalThis.FileReader ??= class {                             // used by GLTFExporter, missing in Node
  readAsArrayBuffer(b) { b.arrayBuffer().then(r => { this.result = r; this.onloadend?.(); }); }
};
const glb = await new GLTFExporter().parseAsync(scene, { binary: true });
writeFileSync(new URL('./result.glb', import.meta.url), Buffer.from(glb));

const bb = solid.boundingBox();
console.log('status', solid.status(), '| genus', solid.genus(), '| parts', solid.decompose().length,
  '| volume mm3', solid.volume().toFixed(1), '| tris', solid.numTri(),
  '\nbbox mm', bb.min.map(v => +v.toFixed(3)), bb.max.map(v => +v.toFixed(3)), '| glb bytes', glb.byteLength);
