// Small solid-modelling kernel: signed-distance shapes with exact circular fillets.
// 2D shapes are g(x, z, y); solids are f(x, y, z). Negative = inside material.
const { max, min, hypot, sqrt, abs, PI } = Math;
export const tan = a => Math.tan(a * PI / 180);

// --- booleans; r = fillet (concave edge) or round (convex edge) radius
export const uni = (a, b, r = 0) => (r <= 0 || a >= r || b >= r) ? min(a, b) : max(r, min(a, b)) - hypot(r - a, r - b);
export const cut = (a, b, r = 0) => -uni(-a, b, r);       // a minus b
export const isect = (a, b, r = 0) => -uni(-a, -b, r);

// --- 2D sketches
export const circle = ([cx, cz], r) => (x, z) => hypot(x - cx, z - cz) - r;
export const slot = ([ax, az], [bx, bz], r) => { const dx = bx - ax, dz = bz - az, l = dx * dx + dz * dz;
  return (x, z) => { const t = max(0, min(1, ((x - ax) * dx + (z - az) * dz) / l)); return hypot(x - ax - dx * t, z - az - dz * t) - r; }; };
export const rect = ([x0, x1], [z0, z1], r) => { const cx = (x0 + x1) / 2, cz = (z0 + z1) / 2, hx = (x1 - x0) / 2 - r, hz = (z1 - z0) / 2 - r;
  return (x, z) => { const u = abs(x - cx) - hx, v = abs(z - cz) - hz; return hypot(max(u, 0), max(v, 0)) + min(max(u, v), 0) - r; }; };
// sharp corners [x,z,r] -> polyline with tangent arcs
export function filletPolygon(pts, step = 5) {
  const out = [], n = pts.length;
  for (let i = 0; i < n; i++) {
    const [x, z, r = 0] = pts[i], p = pts[(i + n - 1) % n], q = pts[(i + 1) % n];
    if (!r) { out.push([x, z]); continue; }
    let ux = p[0] - x, uz = p[1] - z, vx = q[0] - x, vz = q[1] - z; const lu = hypot(ux, uz), lv = hypot(vx, vz); ux /= lu; uz /= lu; vx /= lv; vz /= lv;
    const half = Math.acos(ux * vx + uz * vz) / 2, t = r / Math.tan(half), bx = ux + vx, bz = uz + vz, bl = hypot(bx, bz), h = r / Math.sin(half);
    const cx = x + bx / bl * h, cz = z + bz / bl * h, a0 = Math.atan2(z + uz * t - cz, x + ux * t - cx); let da = Math.atan2(z + vz * t - cz, x + vx * t - cx) - a0;
    if (da > PI) da -= 2 * PI; if (da < -PI) da += 2 * PI;
    const k = max(2, Math.ceil(abs(da) * 180 / PI / step)); for (let j = 0; j <= k; j++) out.push([cx + r * Math.cos(a0 + da * j / k), cz + r * Math.sin(a0 + da * j / k)]);
  }
  return out;
}
export function polygon(pts, far = 6) {
  const q = filletPolygon(pts), n = q.length, X = Float64Array.from(q, p => p[0]), Z = Float64Array.from(q, p => p[1]);
  const x0 = min(...X), x1 = max(...X), z0 = min(...Z), z1 = max(...Z);
  return (x, z) => {
    const bx = max(x0 - x, x - x1, 0), bz = max(z0 - z, z - z1, 0); if (bx + bz > far) return hypot(bx, bz);
    let d = 1e18, s = 1;
    for (let i = 0, j = n - 1; i < n; j = i++) {
      const ex = X[j] - X[i], ez = Z[j] - Z[i], wx = x - X[i], wz = z - Z[i], t = max(0, min(1, (wx * ex + wz * ez) / (ex * ex + ez * ez))), qx = wx - ex * t, qz = wz - ez * t, dd = qx * qx + qz * qz;
      if (dd < d) d = dd; const a = z >= Z[i], b = z < Z[j], c = ex * wz > ez * wx; if ((a && b && c) || (!a && !b && !c)) s = -s;
    }
    return s * sqrt(d);
  };
}
export const union2 = (r, ...g) => (x, z, y) => { let d = g[0](x, z, y); for (let i = 1; i < g.length; i++) d = uni(d, g[i](x, z, y), r); return d; };

// --- solids
export const plane = (y, tiltDeg = 0, z0 = 20) => { const t = tan(tiltDeg); return z => y + t * (z - z0); };
// extrude sketch g between two heights; draft narrows the shape upwards from yRef
export function extrude(g, y0, y1, { top = 0, bottom = 0, draft = 0, yRef = 0 } = {}) {
  const a = typeof y0 === 'function' ? y0 : () => y0, b = typeof y1 === 'function' ? y1 : () => y1;
  return (x, y, z) => { const h0 = a(z) - y, h1 = y - b(z); if (h0 > 8 || h1 > 8) return max(h0, h1); return isect(isect(g(x, z, y) + draft * (y - yRef), h1, top), h0, bottom); };
}
export const cylinder = (c, r, y0, y1, o) => extrude(circle(c, r), y0, y1, o);
// truncated cone, radius r0 at y0 and r1 at y1
export const cone = ([cx, cz], r0, y0, r1, y1) => { const k = (r1 - r0) / (y1 - y0), n = 1 / hypot(1, k); return (x, y, z) => max((hypot(x - cx, z - cz) - r0 - k * (y - y0)) * n, min(y0, y1) - y, y - max(y0, y1)); };
