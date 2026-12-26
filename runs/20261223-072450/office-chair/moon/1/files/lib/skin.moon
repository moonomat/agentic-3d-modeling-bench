moon: "1.0"
doc: |
    A closed solid skinned over a grid of rings [ring][point][x, y, z], with flat end
    caps, outward faces and texture coordinates in real size.
params:
    rings:
        default: [[[0, 0, 0], [1, 0, 0], [0, 0, 1]], [[0, 1, 0], [1, 1, 0], [0, 1, 1]]]
        doc: Rings of equal point count.
    tile:
        default: 0.1
        doc: Size of one texture repeat.
        unit: m
render:
    expression: |
        const G = Data(params.rings), [S, R] = G.shape, W = R + 1, T = params.tile
        // the first point is repeated at the end of every ring, for the texture seam
        const col = Array.from({ length: W }, (_, r) => r % R)
        const P = Gather({ input: G, indices: col, axis: 1 })
        const shift = (axis, idx) => Gather({ input: P, indices: idx, axis })
        const clampS = d => Array.from({ length: S }, (_, s) => Math.max(0, Math.min(S - 1, s + d)))
        const along = shift(0, clampS(1)) - shift(0, clampS(-1))
        const around = shift(1, col.map(r => (r + 1) % R)) - shift(1, col.map(r => (r + R - 1) % R))
        const [ax, ay, az] = Split({ input: along, axis: 2 }), [bx, by, bz] = Split({ input: around, axis: 2 })
        const nx = ay * bz - az * by, ny = az * bx - ax * bz, nz = ax * by - ay * bx
        // outward or inward: compare with the volume that the grid encloses
        const flat = Reshape({ input: P, newShape: [S * W, 3] })
        const mid = Mean({ input: flat, axis: 0 }), [qx, qy, qz] = Split({ input: P - mid, axis: 2 })
        const sg = Number(Sum(qx * nx + qy * ny + qz * nz)) < 0 ? -1 : 1
        const len = Sqrt(nx * nx + ny * ny + nz * nz) + 1e-15
        const N = Reshape({ input: StackAxis({ input: [nx / len, ny / len, nz / len], axis: 2 }), newShape: [S * W, 3] }) * sg
        // texture coordinates: real distance around the ring and along the body
        const step = Array.from(Norm({ input: P - shift(1, col.map((r, i) => i ? i - 1 : 0)), axis: 2 }), r => Array.from(r))
        const go = Array.from(Mean({ input: Norm({ input: P - shift(0, clampS(-1)), axis: 2 }), axis: 1 }))
        const UV = []
        let v = 0
        for (let s = 0; s < S; s++) {
            v += go[s]
            const row = step[s], half = row.reduce((a, b) => a + b, 0) / 2
            let u = 0
            for (let r = 0; r < W; r++) { u += row[r]; UV.push([(u - half) / T, v / T]) }
        }
        const grid = GridIndices({ rows: S, cols: W })
        const wall = (t, up) => up ? t : Gather({ input: t, indices: [0, 2, 1], axis: 1 })
        // GridIndices winds rows x columns; test its first full quad against the normals
        const g0 = Array.from(grid, t => t)[0], [i0, i1, i2] = Array.from(g0)
        const at = i => i % W, down = i => Math.floor(i / W)
        const d1 = [down(i1) - down(i0), at(i1) - at(i0)], d2 = [down(i2) - down(i0), at(i2) - at(i0)]
        const sameAsNormal = (d1[0] * d2[1] - d1[1] * d2[0]) * sg > 0
        const parts = [{ vertices: flat, triangles: wall(grid, sameAsNormal), normals: N, materialUVs: UV }]
        // caps have their own vertices, so that their rim stays crisp
        for (const s of [0, S - 1]) {
            const ring = Array.from(Gather({ input: G, indices: [s], axis: 0 })).flatMap(a => Array.from(a, p => Array.from(p)))
            const m = [0, 1, 2].map(k => ring.reduce((t, p) => t + p[k], 0) / R)
            const tri = Array.from({ length: R }, (_, r) => (s ? 1 : -1) * sg > 0 ? [0, 1 + (r + 1) % R, 1 + r] : [0, 1 + r, 1 + (r + 1) % R])
            const V = [m, ...ring]
            parts.push({ vertices: V, triangles: tri, materialUVs: V.map(p => [(p[0] - m[0]) / T, (p[1] - m[1] + p[2] - m[2]) / T]) })
        }
        // one mesh again: join the three vertex lists
        const V = Array.from(flat, p => Array.from(p)), F = Array.from(parts[0].triangles, t => Array.from(t)), M = Array.from(N, n => Array.from(n)), C = UV
        for (const c of parts.slice(1)) {
            const o = V.length, [a, b, d] = c.triangles[0].map(i => c.vertices[i])
            let n = [0, 0, 0]
            for (const t of c.triangles) {
                const [p, q, r] = t.map(i => c.vertices[i]), e = q.map((x, k) => x - p[k]), f = r.map((x, k) => x - p[k])
                n = [n[0] + e[1] * f[2] - e[2] * f[1], n[1] + e[2] * f[0] - e[0] * f[2], n[2] + e[0] * f[1] - e[1] * f[0]]
            }
            const l = Math.hypot(...n) || 1
            for (const p of c.vertices) { V.push(p); M.push(n.map(x => x / l)) }
            for (const w of c.materialUVs) C.push(w)
            for (const t of c.triangles) F.push(t.map(i => i + o))
        }
        return Mesh({ vertices: V, triangles: F, normals: M, materialUVs: C })
    produces: MESHES
