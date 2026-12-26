moon: "1.0"
doc: |
    A cast prism: a rounded outline (or a circle) swept from y0 to y1, with optional draft and a
    quarter-round at each end. A positive round flares outward (a root fillet of a solid, a rounded
    lip of a cutter), a negative round pulls inward (a rounded edge). Lengths share one unit.
params:
    outline:
        default: [[0, 0, 0], [1, 0, 0], [0, 1, 0]]
        doc: Corners as [x, z, corner radius], used when circle has radius 0.
    circle:
        default: [0, 0, 0]
        doc: Circle as [x, z, radius]. A radius above 0 replaces the outline.
    y0:
        default: 0
        doc: Height where the lower round starts.
    y1:
        default: 1
        doc: Height where the upper round ends.
    below:
        default: 0
        doc: Straight extension under y0.
    above:
        default: 0
        doc: Straight extension over y1.
    bottom_round:
        default: 0
        doc: Radius of the lower round, positive flares out, negative rounds in.
    top_round:
        default: 0
        doc: Radius of the upper round, positive flares out, negative rounds in.
    draft:
        default: 0
        doc: Outline growth per unit of height below y1.
    steps:
        default: 5
        doc: Segments per quarter-round.
    segments:
        default: 72
        doc: Segments per full circle.
render:
    expression: |
        const seg = 2 * Math.PI / params.segments
        // 1. Outline with rounded corners, as a counter-clockwise ring in (x, z).
        let ring = []
        if (params.circle[2] > 0) {
            const [cx, cz, r] = [params.circle[0], params.circle[1], params.circle[2]]
            for (let i = 0; i < params.segments; i++) {
                ring.push([cx + r * Math.cos(i * seg), cz + r * Math.sin(i * seg)])
            }
        } else {
            const pts = params.outline.map(p => [p[0], p[1], p[2]])
            const n = pts.length
            for (let i = 0; i < n; i++) {
                const a = pts[(i + n - 1) % n], b = pts[i], c = pts[(i + 1) % n]
                const la = Math.hypot(a[0] - b[0], a[1] - b[1]), lc = Math.hypot(c[0] - b[0], c[1] - b[1])
                const u = [(a[0] - b[0]) / la, (a[1] - b[1]) / la], v = [(c[0] - b[0]) / lc, (c[1] - b[1]) / lc]
                const half = Math.acos(Math.max(-1, Math.min(1, u[0] * v[0] + u[1] * v[1]))) / 2
                const turn = Math.PI - 2 * half
                if (b[2] <= 0 || turn < 0.01) { ring.push([b[0], b[1]]); continue }
                const t = Math.min(b[2] / Math.tan(half), la * 0.499, lc * 0.499)
                const r = t * Math.tan(half)
                const m = [u[0] + v[0], u[1] + v[1]], lm = Math.hypot(m[0], m[1])
                const o = [b[0] + m[0] / lm * r / Math.sin(half), b[1] + m[1] / lm * r / Math.sin(half)]
                const s0 = Math.atan2(b[1] + u[1] * t - o[1], b[0] + u[0] * t - o[0])
                let ds = Math.atan2(b[1] + v[1] * t - o[1], b[0] + v[0] * t - o[0]) - s0
                if (ds > Math.PI) ds -= 2 * Math.PI
                if (ds < -Math.PI) ds += 2 * Math.PI
                const k = Math.max(2, Math.ceil(Math.abs(ds) / seg))
                for (let j = 0; j <= k; j++) {
                    ring.push([o[0] + r * Math.cos(s0 + ds * j / k), o[1] + r * Math.sin(s0 + ds * j / k)])
                }
            }
        }
        ring = ring.filter((p, i) => {
            const q = ring[(i + 1) % ring.length]
            return Math.hypot(p[0] - q[0], p[1] - q[1]) > 1e-4
        })
        const cross = (a, b, c) => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        const area = ring.reduce((s, p, i) => {
            const q = ring[(i + 1) % ring.length]
            return s + p[0] * q[1] - q[0] * p[1]
        }, 0)
        if (area < 0) ring.reverse()
        const N = ring.length
        // 2. Miter direction per corner: moving a corner by d along it offsets both edges by d.
        const dir = ring.map((b, i) => {
            const a = ring[(i + N - 1) % N], c = ring[(i + 1) % N]
            const l1 = Math.hypot(b[0] - a[0], b[1] - a[1]), l2 = Math.hypot(c[0] - b[0], c[1] - b[1])
            const n1 = [(b[1] - a[1]) / l1, (a[0] - b[0]) / l1], n2 = [(c[1] - b[1]) / l2, (b[0] - c[0]) / l2]
            const k = 1 + n1[0] * n2[0] + n1[1] * n2[1]
            return [(n1[0] + n2[0]) / k, (n1[1] + n2[1]) / k]
        })
        // 3. Side profile as [offset, height], from the bottom to the top.
        const prof = []
        const add = (d, y) => {
            const l = prof[prof.length - 1]
            if (!l || y - l[1] > 1e-6) prof.push([d + params.draft * (params.y1 - y), y])
        }
        const quarter = Math.PI / 2, B = params.bottom_round, T = params.top_round
        if (params.below > 0) add(B, params.y0 - params.below)
        for (let i = 0; i <= (B ? params.steps : 0); i++) {
            const a = B ? quarter * i / params.steps : 0
            add(B ? B * (1 - Math.sin(a)) : 0, params.y0 + Math.abs(B) * (1 - Math.cos(a)))
        }
        for (let i = T ? params.steps : 0; i >= 0; i--) {
            const a = T ? quarter * i / params.steps : 0
            add(T ? T * (1 - Math.sin(a)) : 0, params.y1 - Math.abs(T) * (1 - Math.cos(a)))
        }
        if (params.above > 0) add(T, params.y1 + params.above)
        // 4. Rings, side walls, and caps cut by ear clipping.
        const vertices = [], triangles = []
        for (const [d, y] of prof) ring.forEach((p, i) => vertices.push([p[0] + dir[i][0] * d, y, p[1] + dir[i][1] * d]))
        for (let k = 0; k + 1 < prof.length; k++) {
            for (let i = 0; i < N; i++) {
                const j = (i + 1) % N, b = k * N, t = b + N
                triangles.push([b + i, t + j, b + j], [b + i, t + i, t + j])
            }
        }
        const cap = (base, up) => {
            const q = ring.map((_, i) => [vertices[base + i][0], vertices[base + i][2]])
            const tri = (a, b, c) => triangles.push(up ? [base + a, base + c, base + b] : [base + a, base + b, base + c])
            // Only reflex corners can lie inside an ear.
            const reflex = q.map((p, i) => i).filter(i => cross(q[(i + N - 1) % N], q[i], q[(i + 1) % N]) < 0)
            const idx = q.map((_, i) => i)
            let i = 0, misses = 0
            while (idx.length > 3) {
                const L = idx.length
                const ia = idx[(i + L - 1) % L], ib = idx[i % L], ic = idx[(i + 1) % L]
                const a = q[ia], b = q[ib], c = q[ic]
                const ear = cross(a, b, c) > 1e-9 && !reflex.some(m => m !== ia && m !== ib && m !== ic &&
                    cross(a, b, q[m]) >= 0 && cross(b, c, q[m]) >= 0 && cross(c, a, q[m]) >= 0)
                if (ear || misses > L) {
                    tri(ia, ib, ic)
                    idx.splice(i % L, 1)
                    misses = 0
                } else misses++
                i = (i + 1) % idx.length
            }
            tri(idx[0], idx[1], idx[2])
        }
        cap(0, false)
        cap((prof.length - 1) * N, true)
        return Mesh({ vertices, triangles })
    produces: MESHES
