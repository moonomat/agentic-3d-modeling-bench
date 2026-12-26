moon: "1.0"
doc: |
    A row of separate small bars along 3D lines: sewing stitches or zipper teeth.
params:
    lines:
        default: [[[0, 0, 0], [0.1, 0, 0]]]
        doc: Lines as lists of points.
    pitch:
        default: 0.0062
        unit: m
    length:
        default: 0.0044
        unit: m
    width:
        default: 0.0005
        doc: Half thickness of a bar across the line.
        unit: m
render:
    expression: |
        const V = [], I = []
        const add = (a, b) => {
            const d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], l = Math.hypot(...d)
            if (l < 1e-6) return
            const t = d.map(v => v / l), h = Math.abs(t[0]) < 0.8 ? [1, 0, 0] : [0, 1, 0]
            const cr = (p, q) => [p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0]]
            let u = cr(h, t); const m = Math.hypot(...u); u = u.map(v => v / m)
            const w = cr(t, u), r = params.width
            const at = (p, j) => { const [x, y] = [[1, 0], [0, 1], [-1, 0], [0, -1]][j % 4]; return [0, 1, 2].map(k => p[k] + r * (x * u[k] + y * w[k])) }
            // every face has its own corners, so the edges stay crisp
            const quad = (...q) => { const s = V.length; V.push(...q); I.push([s, s + 1, s + 2], [s, s + 2, s + 3]) }
            for (let j = 0; j < 4; j++) quad(at(a, j), at(a, j + 1), at(b, j + 1), at(b, j))
            quad(at(a, 3), at(a, 2), at(a, 1), at(a, 0)); quad(at(b, 0), at(b, 1), at(b, 2), at(b, 3))
        }
        for (const line of params.lines) {
            const P = [...line].map(p => [...p]), len = [0]
            for (let i = 1; i < P.length; i++) len.push(len[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1], P[i][2] - P[i - 1][2]))
            let k = 0
            const at = d => { while (k > 0 && len[k] > d) k--; while (k < P.length - 2 && len[k + 1] < d) k++; const t = (d - len[k]) / (len[k + 1] - len[k] || 1); return P[k].map((v, c) => v + (P[k + 1][c] - v) * t) }
            const L = len[P.length - 1], n = Math.floor(L / params.pitch)
            for (let i = 0; i < n; i++) { const m = (i + 0.5) * L / n; add(at(m - params.length / 2), at(m + params.length / 2)) }
        }
        return Mesh({ vertices: V, triangles: I })
    produces: MESHES
