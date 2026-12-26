moon: "1.0"
doc: |
    A bar along +Y lofted through rectangular sections, with rounded long edges. It
    carries UVs: the four long sides lie side by side across u (+Z, -X, -Z, +X), v runs
    along the bar, so the grain follows the length.
params:
    sections:
        default: [[0, -0.02, 0.02, -0.02, 0.02], [0.3, -0.02, 0.02, -0.02, 0.02]]
        doc: Rows of [y, x min, x max, z min, z max] in meters, from bottom to top.
    edge_radius:
        default: 0.002
        doc: Radius of the long edges.
        unit: m
    end_bevel:
        default: 0.001
        doc: Size of the small bevel around the first end.
        unit: m
    corner_steps:
        default: 3
        doc: Segments in one half of a rounded corner.
render:
    expression: |
        const R = params.edge_radius
        const e = params.end_bevel
        const rows = params.sections.map(r => [r[0], r[1], r[2], r[3], r[4]])
        const y0 = rows[0][0]
        const length = rows[rows.length - 1][0] - y0
        const first = rows[0]
        // The sides start above the bevel; the bevel itself is a separate strip below them.
        const foot = [y0, first[1] + e, first[2] - e, first[3] + e, first[4] - e]
        const rings = [[y0 + e, ...first.slice(1)], ...rows.slice(1)]
        // Sides in atlas order; each has an outward normal n and a direction a across it.
        const sides = [
            { n: [0, 1], a: [1, 0] }, { n: [-1, 0], a: [0, 1] },
            { n: [0, -1], a: [-1, 0] }, { n: [1, 0], a: [0, -1] }]
        const vertices = [], normals = [], uvs = [], triangles = []
        const m = params.corner_steps
        const across = []
        for (let i = 0; i <= m; i++) across.push([-1, Math.PI / 4 * (1 - i / m)])
        for (let i = 0; i <= m; i++) across.push([1, Math.PI / 4 * (i / m)])
        const point = (r, side, [end, angle]) => {
            const cx = (r[1] + r[2]) / 2, cz = (r[3] + r[4]) / 2
            const hx = (r[2] - r[1]) / 2 - R, hz = (r[4] - r[3]) / 2 - R
            const c = Math.cos(angle), s = Math.sin(angle) * end
            const nx = side.n[0] * c + side.a[0] * s, nz = side.n[1] * c + side.a[1] * s
            const px = side.n[0] + side.a[0] * end, pz = side.n[1] + side.a[1] * end
            return { p: [cx + px * hx + nx * R, r[0], cz + pz * hz + nz * R], n: [nx, nz] }
        }
        sides.forEach((side, k) => {
            const base = vertices.length
            const n = across.length
            if (e > 0) {
                across.forEach((q, j) => {
                    for (const r of [foot, rings[0]]) {
                        const { p, n: d } = point(r, side, q)
                        vertices.push(p)
                        normals.push([d[0] * Math.SQRT1_2, -Math.SQRT1_2, d[1] * Math.SQRT1_2])
                        uvs.push([(k + 0.5 + q[0] * 0.45) / 4, (p[1] - y0) / length])
                    }
                    if (j > 0) {
                        const v = base + j * 2
                        triangles.push([v, v + 1, v - 1], [v, v - 1, v - 2])
                    }
                })
            }
            const start = vertices.length
            const half = (side.n[0] === 0 ? first[2] - first[1] : first[4] - first[3]) / 2
            rings.forEach((r, i) => {
                const lo = rings[Math.max(i - 1, 0)], hi = rings[Math.min(i + 1, rings.length - 1)]
                across.forEach((q, j) => {
                    const { p, n: d } = point(r, side, q)
                    const a = point(lo, side, q).p, b = point(hi, side, q).p
                    const slope = (d[0] * (b[0] - a[0]) + d[1] * (b[2] - a[2])) / ((b[1] - a[1]) || 1)
                    const len = Math.hypot(1, slope)
                    vertices.push(p)
                    normals.push([d[0] / len, -slope / len, d[1] / len])
                    const f = 0.5 + q[0] * 0.5 * (1 - (R / half) * (1 - Math.sin(q[1]) / Math.SQRT1_2) * 0.9)
                    uvs.push([(k + 0.01 + 0.98 * f) / 4, (p[1] - y0) / length])
                    if (i > 0 && j > 0) {
                        const v = start + i * n + j
                        triangles.push([v, v - 1, v - n - 1], [v, v - n - 1, v - n])
                    }
                })
            })
        })
        // The two ends: a fan each.
        for (const [r, up] of [[foot, -1], [rings[rings.length - 1], 1]]) {
            const loop = [0, 3, 2, 1].map(k => sides[k]).flatMap(side => across.slice(1).map(q => point(r, side, q).p))
            const mid = vertices.length
            const cx = (r[1] + r[2]) / 2, cz = (r[3] + r[4]) / 2
            for (const p of [[cx, r[0], cz], ...loop]) {
                vertices.push(p)
                normals.push([0, up, 0])
                uvs.push([0.125 + (p[0] - cx), up > 0 ? 0.98 : 0.02])
            }
            loop.forEach((p, i) => {
                const a = mid + 1 + i, b = mid + 1 + (i + 1) % loop.length
                triangles.push([mid, a, b])
            })
        }
        // Counter-clockwise seen from outside.
        const wound = triangles.map(([a, b, c]) => {
            const [p, q, r] = [vertices[a], vertices[b], vertices[c]]
            const s = [0, 1, 2].map(i => q[i] - p[i]), t = [0, 1, 2].map(i => r[i] - p[i])
            const g = [s[1] * t[2] - s[2] * t[1], s[2] * t[0] - s[0] * t[2], s[0] * t[1] - s[1] * t[0]]
            const n = normals[a]
            return g[0] * n[0] + g[1] * n[1] + g[2] * n[2] < 0 ? [a, c, b] : [a, b, c]
        })
        return Mesh({ vertices: Data(vertices), normals: Data(normals), materialUVs: Data(uvs), triangles: Data(wound) })
    produces: MESHES
