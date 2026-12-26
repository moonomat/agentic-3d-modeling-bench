// Parametric drawer cabinet. Dimensions in mm; geometry is baked to metres on export.
// Run: node cabinet.mjs [out.glb]      Axes: X width, Y up (floor = 0), +Z front.
import * as THREE from 'three';
import { GLTFExporter } from 'three/examples/jsm/exporters/GLTFExporter.js';
import { mergeGeometries, toCreasedNormals } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

export const PARAMS = {
  width: 800, height: 700, depth: 400,
  board: 18,               // thickness of all frame boards
  rabbet: { into: 5, deep: 7.5 },  // front groove: into the board / back from the front edge
  backRecess: 18,          // backboard set in from the rear edge
  backboard: 18,           // backboard thickness
  columns: 2, rows: 4,     // columns are separated by dividers
  front: { thickness: 2, radius: 9, gap: 2 }, // gap: all round and between fronts
  arcSegments: 16,
  colors: { frame: 0xc8a272, back: 0xb58f60, front: 0xe9e6df },
};

export function derive(p) {
  const { width: W, height: H, depth: D, board: t, rabbet: r, front: f } = p;
  const innerW = W - 2 * t, innerH = H - 2 * t;
  const bay = (innerW - (p.columns - 1) * t) / p.columns;            // 373
  const columnX = i => -innerW / 2 + bay / 2 + i * (bay + t);        // bay centres
  const dividerX = Array.from({ length: p.columns - 1 }, (_, i) => columnX(i) + (bay + t) / 2);
  const grooveW = bay + 2 * r.into, grooveH = innerH + 2 * r.into;   // 383 x 674
  return {
    innerW, innerH, columnX, dividerX, grooveW, grooveH,
    dividerDepth: D - p.backRecess - p.backboard,                    // 364
    tongue: t - 2 * r.into,                                          // 8
    frontW: grooveW - 2 * f.gap,                                     // 379
    frontH: (grooveH - (p.rows + 1) * f.gap) / p.rows,               // 166
  };
}

// ---- operations -----------------------------------------------------------
const shapeOf = pts => new THREE.Shape(pts.map(([x, y]) => new THREE.Vector2(x, y)));

function cap(pts, z, facing) {
  const g = new THREE.ShapeGeometry(shapeOf(pts)).toNonIndexed();
  if (facing < 0) flip(g);
  g.deleteAttribute('uv'); g.deleteAttribute('normal');
  return g.translate(0, 0, z);
}
function flip(g) {                          // reverse triangle winding
  const a = g.attributes.position.array;
  for (let i = 0; i < a.length; i += 9)
    for (let k = 0; k < 3; k++) [a[i + 3 + k], a[i + 6 + k]] = [a[i + 6 + k], a[i + 3 + k]];
}
function walls(pts, z0, z1) {               // pts counter-clockwise seen from +Z
  const v = [];
  pts.forEach(([ax, ay], i) => {
    const [bx, by] = pts[(i + 1) % pts.length];
    v.push(ax, ay, z0, bx, by, z0, bx, by, z1, ax, ay, z0, bx, by, z1, ax, ay, z1);
  });
  return new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(v, 3));
}
const solid = parts => { const g = mergeGeometries(parts); g.computeVertexNormals(); return g; };

/** Board with 45° mitred ends; outer face on y=0, thickness towards -y, front edge at z=0.
 *  The inner front edge is rabbeted except at `tabs` (centres), where a divider tongue lands. */
function mitredBoard(length, p, tabs = []) {
  const L = length / 2, t = p.board, e = t - p.rabbet.into, zr = -p.rabbet.deep;
  const half = (t - 2 * p.rabbet.into) / 2;
  const edges = [...tabs].sort((a, b) => a - b).flatMap(c => [c - half, c + half]);
  const stops = [-(L - t), ...edges, L - t];
  // full section (extra collinear points keep the mesh watertight against the front section)
  const full = [[L, 0], [-L, 0], [-(L - e), -e], ...stops.map(x => [x, -t]), [L - e, -e]];
  const front = [[L, 0], [-L, 0], [-(L - e), -e],
    ...edges.flatMap((x, i) => i % 2 ? [[x, -t], [x, -e]] : [[x, -e], [x, -t]]), [L - e, -e]];
  const shelves = [];
  for (let i = 0; i < stops.length; i += 2) {
    const a = stops[i], b = stops[i + 1], first = i === 0, last = i + 2 === stops.length;
    shelves.push(cap([[a, -t], [b, -t], [last ? L - e : b, -e], [first ? -(L - e) : a, -e]], zr, 1));
  }
  return solid([cap(full, -p.depth, -1), walls(full, -p.depth, zr), ...shelves,
    walls(front, zr, 0), cap(front, 0, 1)]);
}

/** Upright divider: plan section with a tongue at the front, extruded over the inner height. */
function divider(p, d) {
  const a = p.board / 2, b = d.tongue / 2, zr = p.rabbet.deep, D = d.dividerDepth;
  const plan = [[-b, 0], [-b, zr], [-a, zr], [-a, D], [a, D], [a, zr], [b, zr], [b, 0]]; // (x, distance from front)
  return solid([cap(plan, 0, -1), walls(plan.slice().reverse(), 0, d.innerH), cap(plan, d.innerH, 1)])
    .rotateX(-Math.PI / 2);                 // plan y -> -z, extrusion -> +y
}

function drawerFront(p, d) {
  const x = d.frontW / 2, y = d.frontH / 2, r = p.front.radius, s = new THREE.Shape();
  s.absarc(x - r, y - r, r, 0, Math.PI / 2).absarc(-x + r, y - r, r, Math.PI / 2, Math.PI)
    .absarc(-x + r, -y + r, r, Math.PI, 1.5 * Math.PI).absarc(x - r, -y + r, r, 1.5 * Math.PI, 2 * Math.PI);
  const g = new THREE.ExtrudeGeometry(s, { depth: p.front.thickness, bevelEnabled: false, curveSegments: p.arcSegments });
  g.deleteAttribute('uv');
  return toCreasedNormals(g.translate(0, 0, -p.front.thickness), Math.PI / 6);   // front face at z=0
}

// ---- assembly -------------------------------------------------------------
export function buildCabinet(p = PARAMS) {
  const d = derive(p), { width: W, height: H, depth: D } = p, zF = D / 2;
  const mat = (name, color) => Object.assign(new THREE.MeshStandardMaterial({ color, roughness: 0.7, metalness: 0 }), { name });
  const M = { frame: mat('Frame', p.colors.frame), back: mat('Backboard', p.colors.back), front: mat('DrawerFront', p.colors.front) };
  const root = new THREE.Group(); root.name = 'Cabinet';
  const mm = 0.001;
  const add = (name, geo, m, x, y, z) => {
    const mesh = new THREE.Mesh(geo, m); mesh.name = name;
    mesh.position.set(x * mm, y * mm, z * mm); root.add(mesh);
  };
  const metres = g => g.scale(mm, mm, mm);
  const q = Math.PI / 2;

  add('Top side', metres(mitredBoard(W, p, d.dividerX)), M.frame, 0, H, zF);
  add('Bottom side', metres(mitredBoard(W, p, d.dividerX.map(x => -x)).rotateZ(2 * q)), M.frame, 0, 0, zF);
  add('Left side', metres(mitredBoard(H, p).rotateZ(q)), M.frame, -W / 2, H / 2, zF);
  add('Right side', metres(mitredBoard(H, p).rotateZ(-q)), M.frame, W / 2, H / 2, zF);
  add('Backboard', metres(new THREE.BoxGeometry(d.innerW, d.innerH, p.backboard).deleteAttribute('uv')), M.back,
    0, H / 2, -D / 2 + p.backRecess + p.backboard / 2);
  const divGeo = metres(divider(p, d));
  d.dividerX.forEach((x, i) => add(d.dividerX.length > 1 ? `Divider ${i + 1}` : 'Divider', divGeo, M.frame, x, p.board, zF));
  const fg = metres(drawerFront(p, d)), pitch = d.frontH + p.front.gap;
  const yTop = H - p.board + p.rabbet.into - p.front.gap - d.frontH / 2;
  for (let c = 0; c < p.columns; c++) for (let r = 0; r < p.rows; r++)
    add(`Drawer front C${c + 1} R${r + 1}`, fg, M.front, d.columnX(c), yTop - r * pitch, zF);
  return root;
}

export async function exportGLB(object, path) {
  globalThis.FileReader ??= class {         // minimal shim: GLTFExporter needs it under Node
    readAsArrayBuffer(b) { b.arrayBuffer().then(r => { this.result = r; this.onloadend?.(); }); }
  };
  object.updateMatrixWorld(true);
  writeFileSync(path, Buffer.from(await new GLTFExporter().parseAsync(object, { binary: true, trs: true })));
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const out = process.argv[2] ?? fileURLToPath(new URL('./result.glb', import.meta.url));
  const d = derive(PARAMS);
  console.log(`drawer front ${d.frontW} x ${d.frontH}, divider ${d.innerH} x ${d.dividerDepth}, backboard ${d.innerW} x ${d.innerH}`);
  await exportGLB(buildCabinet(), out);
  console.log('wrote', out);
}
