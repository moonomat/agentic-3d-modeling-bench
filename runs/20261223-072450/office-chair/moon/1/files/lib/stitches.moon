moon: "1.0"
doc: |
    A row of thread stitches along a path that lies on a surface.
params:
    path:
        default: [[0, 0, 0], [0.1, 0, 0]]
        doc: Points of the seam line [x, y, z].
    normals:
        default: [[0, 1, 0], [0, 1, 0]]
        doc: Surface normal at each point.
    pitch:
        default: 0.0052
        unit: m
    length:
        default: 0.0038
        unit: m
    width:
        default: 0.0009
        unit: m
    height:
        default: 0.0007
        doc: How far the thread stands out of the surface.
        unit: m
render:
    expression: |
        const P = Array.from(params.path, p => Array.from(p)), Q = Array.from(params.normals, p => Array.from(p))
        const cum = [0]
        for (let i = 1; i < P.length; i++) cum.push(cum[i - 1] + Math.hypot(...P[i].map((v, k) => v - P[i - 1][k])))
        const total = cum[cum.length - 1], n = Math.floor(total / params.pitch)
        const V = [], F = []
        const lerp = (a, b, t) => a.map((v, k) => v + (b[k] - v) * t)
        const norm = a => { const l = Math.hypot(...a) || 1; return a.map(v => v / l) }
        const cross = (a, b) => [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
        let j = 0
        for (let i = 0; i < n; i++) {
            const s = (i + 0.5) * total / n
            while (j < P.length - 2 && cum[j + 1] < s) j++
            const t = (s - cum[j]) / (cum[j + 1] - cum[j])
            const c = lerp(P[j], P[j + 1], t), T = norm(P[j + 1].map((v, k) => v - P[j][k]))
            const N0 = norm(lerp(Q[j], Q[j + 1], t)), B = norm(cross(T, N0)), N = cross(B, T)
            const o = V.length, L = params.length / 2, w = params.width / 2, h = params.height
            // six-sided lozenge: low ends, raised middle
            const put = (a, b, d) => V.push(c.map((v, k) => v + T[k] * a + B[k] * b + N[k] * d))
            put(-L, 0, -h); put(-L * 0.6, -w, -h); put(-L * 0.6, w, -h); put(-L * 0.6, 0, h)
            put(L * 0.6, -w, -h); put(L * 0.6, w, -h); put(L * 0.6, 0, h); put(L, 0, -h)
            for (const f of [[0,1,3],[0,3,2],[0,2,1],[1,4,6],[1,6,3],[3,6,5],[3,5,2],[2,5,4],[2,4,1],[7,6,4],[7,5,6],[7,4,5]]) F.push(f.map(v => v + o))
        }
        return Mesh({ vertices: V, triangles: F })
    produces: MESHES
