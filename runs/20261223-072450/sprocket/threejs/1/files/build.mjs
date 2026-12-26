// Parametric 13-tooth motorcycle front sprocket -> result.glb
// Run:  node build.mjs [output.glb]
// Work space: millimetres, sprocket axis = +Z, rear face at z = 0. Converted to metres / Y-up on export.
import * as THREE from 'three';
import { GLTFExporter } from 'three/examples/jsm/exporters/GLTFExporter.js';
import fs from 'node:fs';
import { deflateSync } from 'node:zlib';

const D = Math.PI / 180;

// ───────────────────────────── PARAMETERS (mm, degrees) ─────────────────────────────
export const PARAMS = {
  body: { thickness: 5.835 },
  teeth: {
    count: 13,
    center: [0.044, 0.506],      // axis position in the scan's coordinate system
    phase: 7.656,                // angle of the first tooth
    outerRadius: 35.81,
    seatCenter: 33.65,           // radius on which the roller-seat arcs are centred
    seatRadius: 5.485,           // roller-seat arc
    flankAngle: 28.8,            // straight flank, relative to the gap centre line
    flankLength: 2.31,
    tipFlankRadius: 8.4,         // convex arc towards the tip
    tipCornerRadius: 0.2,
    crownStart: 29.05,           // side rounding of the teeth: turned arc beginning at this radius …
    crownRadius: 15.2,           // … with this radius (both faces)
    edgeBreak: { width: 0.35, depth: 0.18 }, // small chamfer along the flanks
  },
  scallop: {                     // milled relief at every tooth gap, both faces
    start: 25.62,                // radius at which the cutter leaves the face
    entryAngle: 35.1,            // slope at the start
    profileRadius: 7.0,          // concave radius along the gap centre line
    crossRadius: 5.24,           // concave radius across the gap
  },
  hub: { center: [-0.004, 0.473], radius: 16.99, height: 8.805, edgeRadius: 0.2, baseFillet: 0.95 },
  spline: {
    count: 15,
    center: [-0.030, 0.480],
    phase: 1.968,                // angle of the first groove
    minorRadius: 11.03, majorRadius: 12.533,
    grooveHalfAngle: 3.25,       // half width of a groove at the major radius
    flankAngle: 30.2,            // flank relative to the groove centre line
    landCorner: 0.7, grooveCorner: 0.15,
    chamferRadius: 13.13,        // conical lead-in, both ends
    chamferSlopeTop: 0.40, chamferSlopeBottom: 0.35, // dz/dr
  },
  holes: {
    count: 8,
    center: [0.228, 0.477], circleRadius: 21.04, phase: 77.52,
    radius: 2.497,
    chamfer: { width: 0.47, depth: 0.19 },
    // measured drilling scatter per hole, clockwise from the first; set to [] for a perfect pattern
    scatter: [[-.016, .091], [-.043, -.023], [.022, .005], [.018, -.036], [-.108, -.097], [.044, .073], [.213, -.016], [-.13, .003]],
  },
  mesh: { seamRadius: 25.0, toothStep: 0.2, splineStep: 0.12, crownRows: 14, scallopRows: 9, hubSegments: 192, holeSegments: 64, arcSegments: 7 },
  material: {
    face: { color: '#a9abad', metalness: 1, roughness: 0.46 },   // turned / ground faces
    cut: { color: '#9fa1a3', metalness: 1, roughness: 0.40 },    // hobbed flanks, bore, holes
    faceTexture: 2048, faceSpan: 74, faceBump: 0.05,
    cutTexture: 512, cutTile: 9, cutBump: 0.12,
    seed: 1901,
  },
};

// ───────────────────────────── 2D helpers ─────────────────────────────
const add = (a, b) => [a[0] + b[0], a[1] + b[1]];
const polar = (r, a, c = [0, 0]) => [c[0] + r * Math.cos(a), c[1] + r * Math.sin(a)];
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
const angle = (p, c = [0, 0]) => Math.atan2(p[1] - c[1], p[0] - c[0]);
const lerp = (a, b, t) => a + (b - a) * t;
const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

function arc(c, r, a0, a1, step) {           // sampled arc, both ends included
  const n = Math.max(2, Math.ceil(Math.abs(a1 - a0) * r / step));
  return Array.from({ length: n + 1 }, (_, i) => polar(r, lerp(a0, a1, i / n), c));
}
function segment(a, b, step) {
  const n = Math.max(1, Math.ceil(dist(a, b) / step));
  return Array.from({ length: n + 1 }, (_, i) => [lerp(a[0], b[0], i / n), lerp(a[1], b[1], i / n)]);
}
function join(...parts) {                    // concatenate, dropping coincident points
  const out = [];
  for (const p of parts.flat()) if (!out.length || dist(out.at(-1), p) > 1e-6) out.push(p);
  return out;
}
function circleCircle(c0, r0, c1, r1) {      // both intersections
  const d = dist(c0, c1), a = (d * d + r0 * r0 - r1 * r1) / (2 * d), h = Math.sqrt(r0 * r0 - a * a);
  const u = [(c1[0] - c0[0]) / d, (c1[1] - c0[1]) / d], m = [c0[0] + u[0] * a, c0[1] + u[1] * a];
  return [[m[0] - u[1] * h, m[1] + u[0] * h], [m[0] + u[1] * h, m[1] - u[0] * h]];
}
function lineCircle(p, d, r) {               // line p + t·d (unit d) with a circle about the origin, outer hit
  const b = p[0] * d[0] + p[1] * d[1], t = -b + Math.sqrt(b * b - (p[0] ** 2 + p[1] ** 2 - r * r));
  return [p[0] + d[0] * t, p[1] + d[1] * t];
}
const mirror = (half) => join(half.slice().reverse().map(([x, y]) => [x, -y]), half); // about +X
const rotate = ([x, y], a, c) => [c[0] + x * Math.cos(a) - y * Math.sin(a), c[1] + x * Math.sin(a) + y * Math.cos(a)];

// Tooth gap centred on +X, from the middle of one tooth to the middle of the next
function toothGapProfile() {
  const t = PARAMS.teeth, s = PARAMS.mesh.toothStep, f = t.flankAngle * D;
  const seatC = [t.seatCenter, 0];
  const p1 = [t.seatCenter - t.seatRadius * Math.sin(f), t.seatRadius * Math.cos(f)];
  const p2 = add(p1, [t.flankLength * Math.cos(f), t.flankLength * Math.sin(f)]);
  const c2 = add(p2, [-t.tipFlankRadius * Math.sin(f), t.tipFlankRadius * Math.cos(f)]);
  const rc = t.tipCornerRadius;
  const c3 = circleCircle([0, 0], t.outerRadius - rc, c2, t.tipFlankRadius - rc).sort((a, b) => b[0] - a[0])[0];
  const aTip = angle(c3);
  const aJoin = angle(c3, c2);               // tangent point direction flank arc / corner
  const half = Math.PI / t.count;
  return mirror(join(
    arc(seatC, t.seatRadius, Math.PI, Math.PI / 2 + f, s),
    segment(p1, p2, s),
    arc(c2, t.tipFlankRadius, f - Math.PI / 2, aJoin, s),
    arc(c3, rc, aJoin, aTip, rc / 4),
    arc([0, 0], t.outerRadius, aTip, half, s),
  ));
}

// Spline groove centred on +X, from land middle to land middle
function splineProfile() {
  const p = PARAMS.spline, s = PARAMS.mesh.splineStep, f = p.flankAngle * D;
  const P = polar(p.majorRadius, p.grooveHalfAngle * D);          // sharp groove corner
  const inward = [-Math.cos(f), Math.sin(f)], out = [-inward[0], -inward[1]];
  const nMetal = [Math.sin(f), Math.cos(f)];                       // flank normal into the metal
  const at = (k) => [P[0] + nMetal[0] * k, P[1] + nMetal[1] * k];
  const g = p.grooveCorner, l = p.landCorner;
  const cg = lineCircle(at(-g), out, p.majorRadius - g);
  const cl = lineCircle(at(l), out, p.minorRadius + l);
  const flankA = angle(nMetal);
  return mirror(join(
    arc([0, 0], p.majorRadius, 0, angle(cg), s),
    arc(cg, g, angle(cg), flankA, g / 3),
    segment(add(cg, polar(g, flankA)), add(cl, polar(l, flankA + Math.PI)), s),
    arc(cl, l, flankA - Math.PI, angle(cl) - Math.PI, s),
    arc([0, 0], p.minorRadius, angle(cl), Math.PI / p.count, s),
  ));
}
function repeat(profile, count, phase, c) {  // closed loop of rotated copies (shared end points dropped)
  const out = [];
  for (let i = 0; i < count; i++) for (const p of profile.slice(0, -1)) out.push(rotate(p, phase + i * 2 * Math.PI / count, c));
  return out;
}
const valueAt = (r, a) => (typeof r === 'function' ? r(a) : r);   // radii may depend on the angle
const circle = (c, r, n) => Array.from({ length: n }, (_, i) => { const a = i * 2 * Math.PI / n; return polar(valueAt(r, a), a, c); });

// ───────────────────────────── mesh builder ─────────────────────────────
class Surface {
  constructor() { this.pos = []; this.nor = []; this.uv = []; this.idx = []; }
  vertex(p, n, uv) {
    const l = Math.hypot(...n) || 1;
    this.pos.push(...p); this.nor.push(n[0] / l, n[1] / l, n[2] / l); this.uv.push(...uv);
    return this.pos.length / 3 - 1;
  }
  tri(a, b, c) {                             // drops slivers, orients along the vertex normals
    const P = (i) => new THREE.Vector3().fromArray(this.pos, i * 3), N = (i) => new THREE.Vector3().fromArray(this.nor, i * 3);
    const pa = P(a), g = P(b).sub(pa).cross(P(c).sub(pa));
    if (g.length() < 1e-9) return;
    if (g.dot(N(a).add(N(b)).add(N(c))) < 0) [b, c] = [c, b];
    this.idx.push(a, b, c);
  }
  grid(rows, wrap = false) {                 // rows[i][j] = {p,n,uv}
    const id = rows.map((r) => r.map((v) => this.vertex(v.p, v.n, v.uv)));
    for (let i = 0; i + 1 < id.length; i++) for (let j = 0; j + 1 < id[i].length; j++) {
      const [a, b, c, d] = [id[i][j], id[i][j + 1], id[i + 1][j + 1], id[i + 1][j]];
      this.tri(a, b, c); this.tri(a, c, d);
    }
  }
  flat(outer, holes, z, up) {                // planar region with openings
    const V = (l) => l.map((p) => new THREE.Vector2(...p));
    const o = V(outer), h = holes.map(V);
    if (THREE.ShapeUtils.isClockWise(o)) o.reverse();
    h.forEach((x) => { if (!THREE.ShapeUtils.isClockWise(x)) x.reverse(); });
    const base = [o, ...h].flat().map((p) => this.vertex([p.x, p.y, z], [0, 0, up], faceUV(p.x, p.y)));
    for (const [a, b, c] of THREE.ShapeUtils.triangulateShape(o, h)) this.tri(base[a], base[b], base[c]);
  }
  compact() {                                // remove vertices no triangle uses
    const map = new Map(), src = { pos: this.pos, nor: this.nor, uv: this.uv };
    this.pos = []; this.nor = []; this.uv = [];
    this.idx = this.idx.map((i) => {
      if (!map.has(i)) {
        map.set(i, map.size);
        this.pos.push(...src.pos.slice(i * 3, i * 3 + 3)); this.nor.push(...src.nor.slice(i * 3, i * 3 + 3)); this.uv.push(...src.uv.slice(i * 2, i * 2 + 2));
      }
      return map.get(i);
    });
  }
  mesh(name, material) {
    this.compact();
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.pos, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(this.nor, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2));
    g.setIndex(this.idx);
    g.rotateX(-Math.PI / 2).scale(1e-3, 1e-3, 1e-3);   // Z-up mm -> Y-up metres
    const m = new THREE.Mesh(g, material); m.name = name;
    return m;
  }
}
const faceUV = (x, y) => { const s = PARAMS.material.faceSpan, c = PARAMS.hub.center; return [0.5 + (x - c[0]) / s, 0.5 + (y - c[1]) / s]; };
const cutUV = (along, across) => [along / PARAMS.material.cutTile, across / PARAMS.material.cutTile]; // streaks run along u

// ───────────────────────────── tooth ring ─────────────────────────────
const crownDepth = (r) => {
  const { crownStart: r0, crownRadius: R } = PARAMS.teeth, d = Math.max(0, r - r0);
  return R - Math.sqrt(R * R - d * d);
};
const scallopDepth = (x, y) => {             // x along the gap centre line, y across it
  const s = PARAMS.scallop, a = s.entryAngle * D, u = x - s.start, Rc = s.crossRadius;
  if (Math.abs(y) >= Rc) return -1;
  const q = Math.sin(a) - u / s.profileRadius;
  const along = u < 0 ? u * Math.tan(a) : s.profileRadius * (Math.sqrt(1 - q * q) - Math.cos(a));
  return along - (Rc - Math.sqrt(Rc * Rc - y * y));
};

function buildToothRing(faces, walls) {
  const t = PARAMS.teeth, m = PARAMS.mesh, T = PARAMS.body.thickness, prof = toothGapProfile();
  const n = prof.length, step = 2 * Math.PI / t.count;
  // outward (into the gap) normals of the contour; end tangents are fixed by symmetry
  const normal = prof.map((p, j) => {
    if (j === 0 || j === n - 1) return polar(1, angle(p));
    const a = prof[j - 1], b = prof[j + 1], l = dist(a, b);
    return [(b[1] - a[1]) / l, -(b[0] - a[0]) / l];
  });
  const arcLen = [0]; for (let j = 1; j < n; j++) arcLen.push(arcLen[j - 1] + dist(prof[j - 1], prof[j]));

  // edge break only on the flanks: fades out inside the scallop and towards the tip
  const cols = prof.map((p, j) => {
    const k = smooth(2.4, 3.8, Math.abs(p[1])) * (1 - smooth(t.outerRadius - 2.2, t.outerRadius - 0.1, Math.hypot(...p)));
    const w = t.edgeBreak.width * k, depth = t.edgeBreak.depth * k;
    const inner = [p[0] - normal[j][0] * w, p[1] - normal[j][1] * w];     // face-side edge of the break
    const seam = polar(m.seamRadius, angle(inner));
    const at = (s) => [lerp(seam[0], inner[0], s), lerp(seam[1], inner[1], s)];
    const g = (s) => { const q = at(s); return scallopDepth(...q) - crownDepth(Math.hypot(...q)); };
    let crease = 1;
    if (g(1) > 0) { let lo = 0, hi = 1; for (let i = 0; i < 40; i++) { const c = (lo + hi) / 2; g(c) > 0 ? hi = c : lo = c; } crease = hi; }
    const h = (q) => Math.max(scallopDepth(...q), crownDepth(Math.hypot(...q)));
    return { p, inner, seam, at, crease, w, edgeDepth: h(p) + depth, h };
  });

  const gradNormal = (f, q, up) => {
    const e = 1e-4, gx = (f(q[0] + e, q[1]) - f(q[0] - e, q[1])) / (2 * e), gy = (f(q[0], q[1] + e) - f(q[0], q[1] - e)) / (2 * e);
    return [gx, gy, up];                     // depth grows downwards from the face
  };
  const crown = (x, y) => crownDepth(Math.hypot(x, y));
  for (let i = 0; i < t.count; i++) {
    const a = t.phase * D + (i + 0.5) * step;
    const vert = (q, z, nn, uv) => {
      const w = rotate(q, a, t.center), r = rotate(nn, a, [0, 0]);
      return { p: [...w, z], n: [r[0], r[1], nn[2]], uv: uv ?? faceUV(...w) };
    };
    for (const up of [1, -1]) {
      const z = (d) => up > 0 ? T - d : d;
      const zone = (rows, s0, s1, f) => Array.from({ length: rows + 1 }, (_, k) => cols.map((c) => {
        const q = c.at(lerp(s0(c), s1(c), k / rows)); return vert(q, z(f === crown ? f(...q) : c.h(q)), gradNormal(f, q, up));
      }));
      faces.grid(zone(m.crownRows, () => 0, (c) => c.crease, crown));
      faces.grid(zone(m.scallopRows, (c) => c.crease, () => 1, scallopDepth));
      // edge break strip
      const strip = (c, j, outer) => {
        const slope = c.w > 1e-6 ? Math.min(2, (c.edgeDepth - c.h(c.inner)) / c.w) : 0;
        return vert(outer ? c.p : c.inner, z(outer ? c.edgeDepth : c.h(c.inner)), outer
          ? [normal[j][0] * slope * 2.5, normal[j][1] * slope * 2.5, up]          // shaded as a rounded edge
          : gradNormal((x, y) => c.h([x, y]), c.inner, up));
      };
      faces.grid([cols.map((c, j) => strip(c, j, false)), cols.map((c, j) => strip(c, j, true))]);
    }
    walls.grid([0, 1].map((k) => cols.map((c, j) => {
      const zz = k ? T - c.edgeDepth : c.edgeDepth;
      return vert(c.p, zz, [...normal[j], 0], cutUV(zz, arcLen[j]));       // hobbing marks across the tooth
    })));
  }
  // seam loop towards the flat body
  const loop = [];
  for (let i = 0; i < t.count; i++) for (const c of cols.slice(0, -1)) loop.push(rotate(c.seam, t.phase * D + (i + 0.5) * step, t.center));
  return loop;
}

// ───────────────────────────── revolved strip ─────────────────────────────
// profile: [r, z, nr, nz]; radius may be a function of the angle
function revolve(surface, c, profile, segs, isFace) {
  let len = 0;
  surface.grid(profile.map(([radius, z, nr, nz], i) => {
    if (i) len += Math.hypot(valueAt(radius, 0) - valueAt(profile[i - 1][0], 0), z - profile[i - 1][1]);
    return Array.from({ length: segs + 1 }, (_, j) => {
      const a = (j % segs) * 2 * Math.PI / segs, r = valueAt(radius, a), q = polar(r, a, c), full = j * 2 * Math.PI / segs;
      const turns = Math.max(1, Math.round(2 * Math.PI * valueAt(radius, 0) / PARAMS.material.cutTile));
      return { p: [...q, z], n: [nr * Math.cos(a), nr * Math.sin(a), nz], uv: isFace ? faceUV(...q) : [full / (2 * Math.PI) * turns, len / PARAMS.material.cutTile] };
    });
  }));
}

// ───────────────────────────── assembly ─────────────────────────────
function buildSprocket(materials) {
  const { body, hub, spline: sp, holes, mesh: m } = PARAMS, T = body.thickness;
  const S = Object.fromEntries(['toothFaces', 'toothFlanks', 'bodyFaces', 'hubFace', 'hubWall', 'boreChamfers', 'bore', 'holeWalls'].map((k) => [k, new Surface()]));

  const seam = buildToothRing(S.toothFaces, S.toothFlanks);

  // lightening holes
  const holeCenters = Array.from({ length: holes.count }, (_, i) =>
    add(polar(holes.circleRadius, holes.phase * D - i * 2 * Math.PI / holes.count, holes.center), holes.scatter[i] ?? [0, 0]));
  const hr = holes.radius, { width: hw, depth: hd } = holes.chamfer;
  const hn = m.holeSegments, footR = hub.radius + hub.baseFillet + 0.02;
  // countersink rim; on the hub side it is trimmed where it would run into the hub fillet
  const topRim = (c) => (a) => {
    const v = [c[0] - hub.center[0], c[1] - hub.center[1]], b = v[0] * Math.cos(a) + v[1] * Math.sin(a), q = b * b - (v[0] ** 2 + v[1] ** 2 - footR ** 2);
    return Math.min(hr + hw, b < 0 && q > 0 ? -b - Math.sqrt(q) : Infinity);
  };
  for (const c of holeCenters) {
    revolve(S.holeWalls, c, [[hr, hd, -1, 0], [hr, T - hd, -1, 0]], hn);
    revolve(S.holeWalls, c, [[hr, T - hd, -hd, hw], [topRim(c), T, -hd, hw]], hn);
    revolve(S.holeWalls, c, [[hr, hd, -hd, -hw], [hr + hw, 0, -hd, -hw]], hn);
  }
  const rims = holeCenters.map((c) => circle(c, () => hr + hw, hn)), rimsTop = holeCenters.map((c) => circle(c, topRim(c), hn));

  // hub: flat top, rounded edge, cylindrical wall, fillet into the body
  const e = hub.edgeRadius, f = hub.baseFillet, H = hub.height, R = hub.radius, k = m.arcSegments;
  const quarter = (fn) => Array.from({ length: k + 1 }, (_, i) => fn(i / k * Math.PI / 2));
  revolve(S.hubWall, hub.center, [
    ...quarter((a) => [R - e + e * Math.sin(a), H - e + e * Math.cos(a), Math.sin(a), Math.cos(a)]),
    ...quarter((a) => [R + f - f * Math.cos(a), T + f - f * Math.sin(a), Math.cos(a), Math.sin(a)]),
  ], m.hubSegments);
  const hubTop = circle(hub.center, R - e, m.hubSegments), hubFoot = circle(hub.center, R + f, m.hubSegments);

  // splined bore with conical lead-ins
  const one = splineProfile(), contour = repeat(one, sp.count, sp.phase * D, sp.center), N = contour.length;
  const mouth = contour.map((p) => polar(sp.chamferRadius, angle(p, sp.center), sp.center));
  const rad = (p) => dist(p, sp.center);
  const zTop = (p) => H - sp.chamferSlopeTop * (sp.chamferRadius - rad(p));
  const zBot = (p) => sp.chamferSlopeBottom * (sp.chamferRadius - rad(p));
  const ring = Array.from({ length: N + 1 }, (_, j) => j % N);
  let s = 0; const len = ring.map((j, i) => i ? (s += dist(contour[ring[i - 1]], contour[j])) : 0);
  S.bore.grid([zBot, zTop].map((zf) => ring.map((j, i) => {
    const a = contour[(j + N - 1) % N], b = contour[(j + 1) % N], p = contour[j];
    return { p: [...p, zf(p)], n: [-(b[1] - a[1]), b[0] - a[0], 0], uv: cutUV(zf(p), len[i]) };   // broaching marks run axially
  })));
  for (const [zf, z0, slope, up] of [[zTop, H, sp.chamferSlopeTop, 1], [zBot, 0, sp.chamferSlopeBottom, -1]])
    S.boreChamfers.grid([mouth, contour].map((l) => ring.map((j) => {
      const p = l[j], a = angle(p, sp.center);
      return { p: [...p, l === mouth ? z0 : zf(p)], n: [-slope * Math.cos(a), -slope * Math.sin(a), up], uv: faceUV(...p) };
    })));

  // plane faces
  S.hubFace.flat(hubTop, [mouth], H, 1);
  S.bodyFaces.flat(seam, [hubFoot, ...rimsTop], T, 1);
  S.bodyFaces.flat(seam, [mouth, ...rims], 0, -1);

  const group = new THREE.Group(); group.name = 'Sprocket_13T_520';
  const cut = new Set(['toothFlanks', 'hubWall', 'bore', 'holeWalls']);
  for (const [name, surf] of Object.entries(S)) group.add(surf.mesh(name, cut.has(name) ? materials.cut : materials.face));
  return group;
}

// ───────────────────────────── procedural textures ─────────────────────────────
function rng(seed) { return () => { seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
function tileNoise(random, nx, ny) {          // periodic bilinear value noise on an nx × ny lattice
  const g = Float32Array.from({ length: nx * ny }, () => random() * 2 - 1);
  return (u, v) => {
    const x = (((u % 1) + 1) % 1) * nx, y = (((v % 1) + 1) % 1) * ny, i = Math.floor(x), j = Math.floor(y);
    const a = x - i, b = y - j, sx = a * a * (3 - 2 * a), sy = b * b * (3 - 2 * b), G = (p, q) => g[(q % ny) * nx + (p % nx)];
    return lerp(lerp(G(i, j), G(i + 1, j), sx), lerp(G(i, j + 1), G(i + 1, j + 1), sx), sy);
  };
}
function makeTextures(size, bump, roughness, height, rough) {
  const h = new Float32Array(size * size), nrm = new Uint8Array(size * size * 4), mr = new Uint8Array(size * size * 4);
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) h[y * size + x] = height((x + .5) / size, (y + .5) / size);
  const at = (x, y) => h[((y + size) % size) * size + ((x + size) % size)], b8 = (v) => Math.max(0, Math.min(255, Math.round(v)));
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
    const nx = -(at(x + 1, y) - at(x - 1, y)) * bump, ny = -(at(x, y + 1) - at(x, y - 1)) * bump, l = Math.hypot(nx, ny, 1), i = (y * size + x) * 4;
    nrm.set([b8(127.5 + 127.5 * nx / l), b8(127.5 + 127.5 * ny / l), b8(127.5 + 127.5 / l), 255], i);
    mr.set([255, b8(255 * Math.min(1, roughness * (1 + rough((x + .5) / size, (y + .5) / size, at(x, y))))), 255, 255], i); // G = roughness, B = metalness
  }
  const tex = (data, name) => {
    const t = new THREE.DataTexture(data, size, size, THREE.RGBAFormat); t.name = name;
    t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true;
    return t;
  };
  return { normalMap: tex(nrm, 'normal'), roughnessMap: tex(mr, 'metallicRoughness') };
}
function makeMaterials() {
  const p = PARAMS.material, R = rng(p.seed);
  // faces: faint concentric turning marks plus fine isotropic grain
  const rings = tileNoise(R, 520, 1), wide = tileNoise(R, 40, 1), grain = tileNoise(R, 900, 900), cloud = tileNoise(R, 9, 9);
  const face = makeTextures(p.faceTexture, p.faceBump, p.face.roughness,
    (u, v) => { const r = Math.hypot(u - .5, v - .5); return 0.55 * rings(r, 0) + 0.45 * grain(u, v); },
    (u, v) => { const r = Math.hypot(u - .5, v - .5); return 0.06 * wide(r, 0) + 0.07 * cloud(u, v) + 0.05 * grain(u, v); });
  // cut surfaces: tool streaks along u
  const s1 = tileNoise(R, 3, 128), s2 = tileNoise(R, 7, 230), c2 = tileNoise(R, 5, 5);
  const cut = makeTextures(p.cutTexture, p.cutBump, p.cut.roughness, (u, v) => 0.6 * s1(u, v) + 0.4 * s2(u, v), (u, v) => 0.10 * s1(u, v) + 0.08 * c2(u, v));
  const make = (name, def, maps) => {
    const m = new THREE.MeshStandardMaterial({ color: def.color, metalness: def.metalness, roughness: 1, ...maps });
    m.metalnessMap = m.roughnessMap; m.name = name; return m;
  };
  return { face: make('Steel_turned_face', p.face, face), cut: make('Steel_machined_cut', p.cut, cut) };
}

// ───────────────────────────── export (Node shims for GLTFExporter) ─────────────────────────────
function encodePNG(w, h, rgba) {
  const crcT = Array.from({ length: 256 }, (_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xEDB88320 ^ (n >>> 1) : n >>> 1; return n >>> 0; });
  const chunk = (type, data) => {
    const b = Buffer.alloc(12 + data.length); b.writeUInt32BE(data.length, 0); b.write(type, 4, 'latin1'); data.copy(b, 8);
    let c = 0xFFFFFFFF; for (let i = 4; i < 8 + data.length; i++) c = crcT[(c ^ b[i]) & 255] ^ (c >>> 8);
    b.writeUInt32BE((c ^ 0xFFFFFFFF) >>> 0, 8 + data.length); return b;
  };
  const raw = Buffer.alloc(h * (1 + w * 3));
  for (let y = 0, o = 0; y < h; y++) { raw[o++] = 1; for (let x = 0; x < w; x++) for (let c = 0; c < 3; c++) { const i = (y * w + x) * 4 + c; raw[o++] = rgba[i] - (x ? rgba[i - 4] : 0); } }
  const hd = Buffer.alloc(13); hd.writeUInt32BE(w, 0); hd.writeUInt32BE(h, 4); hd.set([8, 2, 0, 0, 0], 8);
  return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', hd), chunk('IDAT', deflateSync(raw, { level: 9 })), chunk('IEND', Buffer.alloc(0))]);
}
globalThis.ImageData ??= class { constructor(data, width, height) { Object.assign(this, { data, width, height }); } };
globalThis.OffscreenCanvas ??= class {
  constructor(w, h) { this.width = w; this.height = h; }
  getContext() { return { translate() {}, scale() {}, putImageData: (d) => { this.pixels = d; }, drawImage: (s) => { this.pixels = s.pixels ?? s; },
    getImageData: () => new ImageData(new Uint8ClampedArray(this.pixels.data), this.width, this.height) }; }
  async convertToBlob() { return new Blob([encodePNG(this.width, this.height, this.pixels.data)], { type: 'image/png' }); }
};
globalThis.FileReader ??= class {
  readAsArrayBuffer(b) { b.arrayBuffer().then((r) => { this.result = r; this.onloadend?.(); }); }
  readAsDataURL(b) { b.arrayBuffer().then((r) => { this.result = `data:${b.type};base64,${Buffer.from(r).toString('base64')}`; this.onloadend?.(); }); }
};

const sprocket = buildSprocket(makeMaterials());
const scene = new THREE.Scene(); scene.name = 'Scene'; scene.add(sprocket);
const out = process.argv[2] ?? new URL('./result.glb', import.meta.url).pathname;
const glb = await new GLTFExporter().parseAsync(scene, { binary: true });
fs.writeFileSync(out, Buffer.from(glb));
let tris = 0; sprocket.traverse((o) => { if (o.isMesh) tris += o.geometry.index.count / 3; });
const bb = new THREE.Box3().setFromObject(sprocket);
console.log(`${out}: ${tris} triangles, ${(glb.byteLength / 1e6).toFixed(2)} MB, bounds mm`, bb.min.multiplyScalar(1e3).toArray().map((v) => +v.toFixed(2)), bb.max.multiplyScalar(1e3).toArray().map((v) => +v.toFixed(2)));
