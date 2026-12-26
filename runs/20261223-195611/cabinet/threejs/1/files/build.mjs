// Parametric drawer cabinet -> result.glb   (run: node build.mjs [name=value ...], e.g. node build.mjs width=900 rows=5)
// Drawing units are mm; the exported model is in metres, Y up, front = +Z,
// origin at the centre of the footprint on the floor.
import * as THREE from 'three';
import { GLTFExporter } from 'three/addons/exporters/GLTFExporter.js';
import { toCreasedNormals } from 'three/addons/utils/BufferGeometryUtils.js';
import { writeFileSync } from 'node:fs';

// ---------------------------------------------------------------- dimensions
const P = {
  width: 800, height: 700, depth: 400,   // frame, outside
  board: 18,                             // board thickness (sides, divider, backboard)
  rebateIn: 5,                           // front groove: cut into board thickness
  rebateDepth: 7.5,                      // front groove: cut back from the front edge
  backRecess: 18,                        // backboard set in from the rear edge
  frontHeight: 166, frontThickness: 2, frontRadius: 9,
  frontGap: 2,                           // clearance either side of a front (383 opening - 379 front)
  rows: 4,
  arcSegments: 16,                       // per 90 degree corner
};
let out = 'result.glb';
for (const a of process.argv.slice(2)) {
  const [k, v] = a.split('=');
  if (k === 'out') out = v;
  else if (k in P && Number.isFinite(+v)) P[k] = +v;
  else throw new Error(`Unknown parameter: ${a}`);
}

// ------------------------------------------------------------ derived values
const innerW = P.width - 2 * P.board;                 // 764 backboard width
const innerH = P.height - 2 * P.board;                // 664 backboard height, divider height
const lip = P.board - P.rebateIn;                     // 13  frame edge left visible at the front
const tongue = P.board - 2 * P.rebateIn;              // 8   divider front edge
const openW = P.width / 2 - lip - tongue / 2;         // 383 groove opening per column
const openH = P.height - 2 * lip;                     // 674 groove opening height
const frontW = openW - 2 * P.frontGap;                // 379
const gapY = (openH - P.rows * P.frontHeight) / (P.rows + 1);  // 2 between/above/below fronts
const zFront = P.depth / 2, zBack = -P.depth / 2, zStep = zFront - P.rebateDepth;
if (gapY < 0) throw new Error('Drawer fronts do not fit the frame height');
if (tongue <= 0 || frontW <= 2 * P.frontRadius) throw new Error('Invalid dimensions');

// ---------------------------------------------------------------- operations
/** Closed solid: profile `back` over z0..z1, profile `front` over z1..z2, `steps` = the shoulder faces at z1.
 *  Profiles are counter-clockwise [x, y] lists. */
function steppedPrism(back, front, steps, z0, z1, z2) {
  const pos = [];
  const cap = (poly, z, up) => {
    const pts = poly.map(p => new THREE.Vector2(...p));
    for (const t of THREE.ShapeUtils.triangulateShape(pts, []))
      for (const i of up ? t : [t[0], t[2], t[1]]) pos.push(pts[i].x, pts[i].y, z);
  };
  const walls = (poly, a, b) => poly.forEach((p, i) => {
    const q = poly[(i + 1) % poly.length];
    pos.push(...p, a, ...q, a, ...q, b, ...p, a, ...q, b, ...p, b);
  });
  cap(back, z0, false); walls(back, z0, z1);
  steps.forEach(s => cap(s, z1, true));
  walls(front, z1, z2); cap(front, z2, true);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.computeVertexNormals();
  return g;
}

/** Mitred frame board lying along X, outer face at y = 0, thickness towards +Y, grooved along the front inner edge.
 *  `tab` > 0 leaves the groove uncut over that width in the middle, where the divider lands. */
function frameBoard(length, tab) {
  const L = length / 2, t = P.board, m = lip, c = tab / 2;
  const mid = tab ? [[c, t], [-c, t]] : [];
  const back = [[-L, 0], [L, 0], [L - m, m], [L - t, t], ...mid, [-L + t, t], [-L + m, m]];
  const front = tab
    ? [[-L, 0], [L, 0], [L - m, m], [c, m], [c, t], [-c, t], [-c, m], [-L + m, m]]
    : [[-L, 0], [L, 0], [L - m, m], [-L + m, m]];
  const steps = tab
    ? [[[c, m], [L - m, m], [L - t, t], [c, t]], [[-L + m, m], [-c, m], [-c, t], [-L + t, t]]]
    : [[[-L + m, m], [L - m, m], [L - t, t], [-L + t, t]]];
  return steppedPrism(back, front, steps, zBack, zStep, zFront);
}

/** Vertical board from a plan profile of [x, z] points, extruded upwards. */
function planExtrude(points, h) {
  const s = new THREE.Shape(points.map(([x, z]) => new THREE.Vector2(x, -z)));
  return new THREE.ExtrudeGeometry(s, { depth: h, bevelEnabled: false }).rotateX(-Math.PI / 2);
}

function roundedPlate(w, h, r, t) {
  const x = w / 2, y = h / 2, s = new THREE.Shape();
  s.moveTo(-x + r, -y); s.lineTo(x - r, -y); s.absarc(x - r, -y + r, r, -Math.PI / 2, 0);
  s.lineTo(x, y - r); s.absarc(x - r, y - r, r, 0, Math.PI / 2);
  s.lineTo(-x + r, y); s.absarc(-x + r, y - r, r, Math.PI / 2, Math.PI);
  s.lineTo(-x, -y + r); s.absarc(-x + r, -y + r, r, Math.PI, 1.5 * Math.PI);
  return toCreasedNormals(
    new THREE.ExtrudeGeometry(s, { depth: t, bevelEnabled: false, curveSegments: P.arcSegments }), Math.PI / 6);
}

// ------------------------------------------------------------------ assembly
const wood = new THREE.MeshStandardMaterial({ name: 'frame', color: 0xc9a273, roughness: 0.7, metalness: 0 });
const plate = new THREE.MeshStandardMaterial({ name: 'drawer_front', color: 0xe9e6df, roughness: 0.5, metalness: 0 });

const cabinet = new THREE.Group(); cabinet.name = 'cabinet';
const frame = new THREE.Group(); frame.name = 'frame';
const fronts = new THREE.Group(); fronts.name = 'drawer_fronts';
cabinet.add(frame, fronts);

const MM = 0.001;
function part(parent, name, geometry, material, [x, y, z] = [0, 0, 0], rotZ = 0) {
  const m = new THREE.Mesh(geometry, material);
  m.name = name; m.position.set(x * MM, y * MM, z * MM); m.rotation.z = rotZ;
  parent.add(m);
}
const metres = g => g.scale(MM, MM, MM);

const horizontal = metres(frameBoard(P.width, tongue));
const vertical = metres(frameBoard(P.height, 0));
part(frame, 'bottom_side', horizontal, wood);
part(frame, 'top_side', horizontal, wood, [0, P.height, 0], Math.PI);
part(frame, 'left_side', vertical, wood, [-P.width / 2, P.height / 2, 0], -Math.PI / 2);
part(frame, 'right_side', vertical, wood, [P.width / 2, P.height / 2, 0], Math.PI / 2);

const backFace = zBack + P.backRecess, dividerBack = backFace + P.board, b = P.board / 2, c = tongue / 2;
part(frame, 'backboard', metres(new THREE.BoxGeometry(innerW, innerH, P.board)), wood,
  [0, P.height / 2, backFace + P.board / 2]);
part(frame, 'divider', metres(planExtrude(
  [[-b, dividerBack], [-b, zStep], [-c, zStep], [-c, zFront], [c, zFront], [c, zStep], [b, zStep], [b, dividerBack]],
  innerH)), wood, [0, P.board, 0]);

const frontGeo = metres(roundedPlate(frontW, P.frontHeight, P.frontRadius, P.frontThickness));
for (const [side, sx] of [['left', -1], ['right', 1]])
  for (let r = 0; r < P.rows; r++)
    part(fronts, `drawer_front_${side}_${r + 1}`, frontGeo, plate, [
      sx * (c + openW / 2),
      P.height - lip - gapY - P.frontHeight / 2 - r * (P.frontHeight + gapY),   // row 1 = top
      zFront - P.frontThickness,
    ]);

// -------------------------------------------------------------------- export
globalThis.FileReader ??= class {              // GLTFExporter needs this browser API in Node
  readAsArrayBuffer(blob) { blob.arrayBuffer().then(r => { this.result = r; this.onloadend?.(); }); }
};
cabinet.updateMatrixWorld(true);
const glb = await new GLTFExporter().parseAsync(cabinet, { binary: true });
writeFileSync(out, Buffer.from(glb));
const size = new THREE.Box3().setFromObject(cabinet, true).getSize(new THREE.Vector3());
console.log(out, glb.byteLength, 'bytes; size m:', size.toArray().map(v => +v.toFixed(5)));
console.log({ innerW, innerH, frontW, openW, openH, gapY, dividerDepth: zFront - dividerBack });
