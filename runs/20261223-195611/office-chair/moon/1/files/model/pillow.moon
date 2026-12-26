moon: "1.0"
doc: |
    Points of a stuffed pillow: a profile at the middle and one at the side edge are
    blended across the width. Two lengthwise seams split it into three puffed panels.
    Returns the skin grid and the stitch lines along its side edges.
params:
    rows:
        default: [[0, 0, 0, 0, 0.1, 0.05, 0.02, 0.01], [0, 0.1, 0, 0.1, 0.1, 0.05, 0.02, 0.01]]
        doc: Profile stations as y and z at the middle, y and z at the edge, half width, seam position, thickness at the middle and at the edge.
    outward:
        default: 1
        doc: 1 or -1, the side of the profile that faces outward.
    blend:
        default: 4
        doc: How late the profile turns from middle to edge, higher keeps the middle flatter.
    puff_middle:
        default: 0.004
        unit: m
    puff_side:
        default: 0.004
        unit: m
    seam_depth:
        default: 0.004
        unit: m
    edge_radius:
        default: 0.008
        unit: m
    end_radius:
        default: 0.012
        unit: m
    gather:
        default: 0.0006
        doc: Height of the small puckers next to the seams.
        unit: m
    stitch_offsets:
        default: [0.011]
        doc: Distances of the stitch lines from the side edge, in meters.
    steps:
        default: 7
        doc: Mesh rows between two profile stations.
render:
    expression: |
        const T = params.rows.map(r => [...r]), K = T.length, S = params.steps
        const cr = (a, b, c, d, t) => 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t)
        const at = s => {
            const i = Math.min(K - 2, Math.floor(s)), t = s - i
            const p = j => T[Math.max(0, Math.min(K - 1, j))]
            return T[0].map((_, c) => cr(p(i - 1)[c], p(i)[c], p(i + 1)[c], p(i + 2)[c], t))
        }
        const st = []
        for (let i = 0; i < K - 1; i++) for (let j = 0; j < S; j++) st.push(i + j / S)
        st.push(K - 1)
        const N = st.length, R = st.map(at)
        // arc length of the middle profile, for the rounded ends
        const len = [0]
        for (let i = 1; i < N; i++) len.push(len[i - 1] + Math.hypot(R[i][0] - R[i - 1][0], R[i][1] - R[i - 1][1]))
        const total = len[N - 1]
        const round = d => d >= 1 ? 1 : Math.sqrt(Math.max(0, 1 - (1 - d) * (1 - d)))
        const cols = []
        const panel = (n, p) => { for (let i = 0; i < n; i++) { const r = i / n; cols.push([p, r - 0.88 * Math.sin(2 * Math.PI * r) / (2 * Math.PI)]) } }
        panel(20, 0); panel(26, 1); panel(20, 2); cols.push([2, 1])
        const prof = (i, q) => {
            const r = R[Math.max(0, Math.min(N - 1, i))], w = Math.pow(Math.abs(q), params.blend)
            return [r[0] + (r[2] - r[0]) * w, r[1] + (r[3] - r[1]) * w]
        }
        const point = (i, q, side, lift) => {
            const r = R[i], W = r[4], xs = r[5] / W, a = Math.abs(q)
            const p0 = prof(i - 1, q), p1 = prof(i + 1, q), c = prof(i, q)
            let ny = p1[1] - p0[1], nz = p0[0] - p1[0]
            const l = Math.hypot(ny, nz) || 1
            ny *= params.outward / l; nz *= params.outward / l
            const e = Math.max(0.03, round(Math.min(len[i], total - len[i]) / params.end_radius)) * round((1 - a) * W / params.edge_radius)
            const th = r[7] + (r[6] - r[7]) * (1 - Math.pow(a, 5))
            let d = 0
            if (side > 0) {
                const u = a < xs ? 1 - Math.pow(a / xs, 2) : 4 * ((a - xs) / (1 - xs)) * (1 - (a - xs) / (1 - xs))
                const near = Math.abs(a - xs) * W, edge = (1 - a) * W
                d = (a < xs ? params.puff_middle : params.puff_side) * Math.pow(Math.max(0, u), 0.5)
                d -= params.seam_depth * Math.exp(-near / 0.0021)
                const f = len[i] * 420 + 2.1 * Math.sin(len[i] * 63 + (q > 0 ? 1.3 : 0)) + 1.2 * Math.sin(len[i] * 151)
                d += params.gather * Math.sin(f) * (Math.exp(-Math.pow((edge - 0.016) / 0.010, 2)) + 0.5 * Math.exp(-near / 0.012))
                for (const o of params.stitch_offsets) d -= 0.0012 * Math.exp(-Math.pow((edge - o) / 0.0022, 2))
            }
            const n = side * th / 2 * e - th / 2 + d * e + (lift || 0)
            return [q * W, c[0] + ny * n, c[1] + nz * n]
        }
        const toQ = (i, c) => {
            const x = R[i][5] / R[i][4]
            return c[0] === 0 ? -1 + (1 - x) * c[1] : c[0] === 1 ? -x + 2 * x * c[1] : x + (1 - x) * c[1]
        }
        const M = cols.length, grid = []
        for (let i = 0; i < N; i++) {
            const row = []
            // start in the middle of the hidden back so the texture seam is never seen
            for (let j = M >> 1; j > 0; j--) row.push(point(i, toQ(i, cols[j]), -1))
            for (let j = 0; j < M; j++) row.push(point(i, toQ(i, cols[j]), 1))
            for (let j = M - 2; j > M >> 1; j--) row.push(point(i, toQ(i, cols[j]), -1))
            grid.push(row)
        }
        const lines = []
        for (const o of params.stitch_offsets) for (const sg of [-1, 1])
            lines.push(R.map((r, i) => point(i, sg * (1 - o / r[4]), 1, 0.0003)))
        return { grid, lines }
