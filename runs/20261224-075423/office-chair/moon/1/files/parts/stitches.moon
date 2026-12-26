moon: "1.0"
doc: |
    A row of sewn stitches along a 3D polyline: short spindles, one per pitch.
params:
    path:
        default: [[0, 0, 0], [0.1, 0, 0]]
        doc: Points of the seam line.
    pitch:
        default: 0.0052
        doc: Distance from stitch to stitch.
        unit: m
    fill:
        default: 0.66
        doc: Part of the pitch that is thread.
        unit: fraction
    radius:
        default: 0.00055
        doc: Thread radius.
        unit: m
render:
    expression: |
        const P = params.path.map(p => [...p])
        const cum = [0]
        for (let i = 1; i < P.length; i++)
            cum.push(cum[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1], P[i][2] - P[i - 1][2]))
        const total = cum[cum.length - 1]
        let seg = 0
        const at = s => {
            while (seg < P.length - 2 && cum[seg + 1] < s) seg++
            const t = (s - cum[seg]) / Math.max(cum[seg + 1] - cum[seg], 1e-9)
            return P[seg].map((v, k) => v + (P[seg + 1][k] - v) * t)
        }
        const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
        const unit = a => { const l = Math.hypot(...a) || 1; return a.map(v => v / l) }
        const verts = [], tris = [], r = params.radius
        const n = Math.floor(total / params.pitch)
        for (let i = 0; i < n; i++) {
            const a = at(i * params.pitch), b = at((i + params.fill) * params.pitch)
            const d = unit(b.map((v, k) => v - a[k]))
            const u = unit(cross(d, Math.abs(d[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0])), w = cross(d, u)
            const o = verts.length
            verts.push(a)
            for (const f of [0.25, 0.75]) for (let k = 0; k < 4; k++) {
                const c = Math.cos(k * Math.PI / 2) * r, s = Math.sin(k * Math.PI / 2) * r
                verts.push(a.map((v, j) => v + (b[j] - v) * f + u[j] * c + w[j] * s))
            }
            verts.push(b)
            for (let k = 0; k < 4; k++) {
                const k1 = (k + 1) % 4
                tris.push([o, o + 1 + k1, o + 1 + k], [o + 1 + k, o + 1 + k1, o + 5 + k1],
                    [o + 1 + k, o + 5 + k1, o + 5 + k], [o + 5 + k, o + 5 + k1, o + 9])
            }
        }
        return Mesh({ vertices: verts, triangles: tris })
    produces: MESHES
