moon: "1.0"
doc: |
    A closed smooth body from a grid of rings, with capped ends, shared normals and
    texture coordinates in real size.
params:
    grid:
        default: [[[0, 0, 0], [1, 0, 0], [0, 0, 1]], [[0, 1, 0], [1, 1, 0], [0, 1, 1]]]
        doc: Points as rows of closed rings.
    tile:
        default: 0.06
        doc: Real size of one texture tile.
        unit: m
render:
    expression: |
        const G = params.grid.map(r => [...r].map(p => [...p])), N = G.length, M = G[0].length
        const at = (i, j) => G[i][(j + M) % M], acc = G.map(r => r.map(() => [0, 0, 0]))
        const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]]
        const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
        let vol = 0
        for (let i = 0; i < N - 1; i++) for (let j = 0; j < M; j++) {
            const a = at(i, j), b = at(i, j + 1), c = at(i + 1, j + 1), d = at(i + 1, j)
            const n = cross(sub(c, a), sub(d, b))
            vol += n[0] * (a[0] + c[0]) + n[1] * (a[1] + c[1]) + n[2] * (a[2] + c[2])
            for (const [p, q] of [[i, j], [i, (j + 1) % M], [i + 1, (j + 1) % M], [i + 1, j]]) for (let k = 0; k < 3; k++) acc[p][q][k] += n[k]
        }
        const sg = vol < 0 ? -1 : 1, V = [], U = [], Q = [], I = []
        const tri = (a, b, c) => I.push(sg > 0 ? [a, b, c] : [a, c, b])
        const mid = N >> 1, us = [0], vs = [0]
        for (let j = 1; j <= M; j++) us.push(us[j - 1] + Math.hypot(...sub(at(mid, j), at(mid, j - 1))))
        const ref = Math.floor(M / 2)
        for (let i = 1; i < N; i++) vs.push(vs[i - 1] + Math.hypot(...sub(at(i, ref), at(i - 1, ref))))
        for (let i = 0; i < N; i++) for (let j = 0; j <= M; j++) {
            const n = acc[i][j % M], l = Math.hypot(...n) || 1
            V.push(at(i, j)); Q.push(n.map(v => sg * v / l)); U.push([us[j] / params.tile, vs[i] / params.tile])
        }
        for (let i = 0; i < N - 1; i++) for (let j = 0; j < M; j++) {
            const a = i * (M + 1) + j, d = a + M + 1
            tri(a, a + 1, d + 1); tri(a, d + 1, d)
        }
        for (const i of [0, N - 1]) {
            const c = [0, 1, 2].map(k => G[i].reduce((s, p) => s + p[k], 0) / M), o = [0, 0, 0]
            for (let j = 0; j < M; j++) cross(sub(at(i, j), c), sub(at(i, j + 1), c)).forEach((v, k) => { o[k] += (i ? sg : -sg) * v })
            const l = Math.hypot(...o) || 1, n = o.map(v => v / l), z = V.length
            V.push(c); Q.push(n); U.push([0, 0])
            for (let j = 0; j <= M; j++) { V.push(at(i, j)); Q.push(n); const v = Math.abs(n[1]) > Math.abs(n[2]) ? 2 : 1; U.push([(at(i, j)[0] - c[0]) / params.tile, (at(i, j)[v] - c[v]) / params.tile]) }
            for (let j = 0; j < M; j++) i ? tri(z, z + 1 + j, z + 2 + j) : tri(z, z + 2 + j, z + 1 + j)
        }
        return Mesh({ vertices: V, triangles: I, normals: Q, materialUVs: U })
    produces: MESHES
