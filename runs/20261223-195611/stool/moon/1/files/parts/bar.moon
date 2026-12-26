moon: "1.0"
doc: |
    A closed bar through `sections`, each four [x, y, z] corners running
    counter-clockwise seen from the far end. Long edges are rounded by `ease`.
    Texture coordinates are in meters / `tile`, grain along the bar, measured
    from the second corner. `sign` mirrors the bar in X and Z.
params:
    sections: []
    ease: 0.002
    sign: [1, 1]
    grain_at: [0, 0]
    tile: 0.72
render:
    expression: |
        const S = params.sections.map(ring => ring.map(p => [p[0], p[1], p[2]]))
        const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]]
        const add = (a, b, k) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k]
        const len = a => Math.hypot(a[0], a[1], a[2])
        const unit = a => { const l = len(a); return [a[0] / l, a[1] / l, a[2] / l] }
        const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
        const mid = ring => [0, 1, 2].map(k => (ring[0][k] + ring[1][k] + ring[2][k] + ring[3][k]) / 4)
        const steps = 4, r = params.ease, n = S.length
        const [sx, sz] = [params.sign[0], params.sign[1]]
        const [u0, v0] = [params.grain_at[0], params.grain_at[1]]
        const vertices = [], normals = [], uvs = [], triangles = []
        const push = (p, q, u, v) => {
            vertices.push([p[0] * sx, p[1], p[2] * sz])
            normals.push([q[0] * sx, q[1], q[2] * sz])
            uvs.push([u / params.tile, v / params.tile])
            return vertices.length - 1
        }
        const flip = sx * sz < 0
        const tri = (a, b, c) => triangles.push(flip ? [a, c, b] : [a, b, c])
        const start = mid(S[0])
        const rows = S.map((ring, i) => {
            const lo = S[Math.max(i - 1, 0)], hi = S[Math.min(i + 1, n - 1)]
            const side = [0, 1, 2, 3].map(k => {
                const m = (k + 1) % 4
                const along = sub(add(hi[k], hi[m], 1), add(lo[k], lo[m], 1))
                return unit(cross(sub(ring[m], ring[k]), along))
            })
            const w = [0, 1, 2, 3].map(k => len(sub(ring[(k + 1) % 4], ring[k])))
            const at = [-w[0], 0, w[1], w[1] + w[2], w[1] + w[2] + w[3]]
            const v = v0 + len(sub(mid(ring), start))
            const row = []
            for (let c = 0; c <= 4; c++) {
                const k = c % 4
                const next = unit(sub(ring[(k + 1) % 4], ring[k])), prev = unit(sub(ring[(k + 3) % 4], ring[k]))
                const center = add(add(ring[k], next, r), prev, r)
                for (let j = c === 0 ? steps : 0; j <= steps; j++) {
                    const a = j / steps * Math.PI / 2
                    const p = add(add(center, next, -r * Math.cos(a)), prev, -r * Math.sin(a))
                    const q = unit(add(side[k].map(t => t * Math.sin(a)), side[(k + 3) % 4], Math.cos(a)))
                    row.push([p, q, u0 + at[c] + (2 * j / steps - 1) * r, v])
                }
            }
            return row
        })
        const ids = rows.map(row => row.map(e => push(e[0], e[1], e[2], e[3])))
        const m = ids[0].length
        for (let i = 0; i + 1 < n; i++) for (let k = 0; k + 1 < m; k++) {
            tri(ids[i][k], ids[i][k + 1], ids[i + 1][k + 1])
            tri(ids[i][k], ids[i + 1][k + 1], ids[i + 1][k])
        }
        for (const [row, end] of [[rows[0], -1], [rows[n - 1], 1]]) {
            const pts = row.slice(1).map(e => e[0])
            const q = unit(cross(sub(pts[steps + 1], pts[0]), sub(pts[2 * steps + 3], pts[0]))).map(t => t * end)
            const cap = pts.map(p => push(p, q, u0 + (p[0] + p[1]) * 0.3, v0 + (p[2] + p[1]) * 0.3))
            for (let k = 1; k + 1 < cap.length; k++)
                end > 0 ? tri(cap[0], cap[k], cap[k + 1]) : tri(cap[0], cap[k + 1], cap[k])
        }
        return Mesh({ vertices, triangles, normals, materialUVs: uvs })
    produces: MESHES
