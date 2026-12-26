moon: "1.0"
doc: |
    Points of a limb: a soft rectangular section that follows a smooth path in the Y-Z
    plane, with rounded ends. Returns the skin grid.
params:
    rows:
        default: [[0, 0, 0, 0.02, 0.01], [0, 0.2, 0, 0.02, 0.01]]
        doc: Stations as y, z, middle x, half width, half thickness and, if given, the squareness of the lower face.
    corner:
        default: 5
        doc: Squareness of the section, 2 is an ellipse.
    taper:
        default: 0
        doc: Share by which the upper face is narrower than the lower one.
    start_radius:
        default: 0.004
        unit: m
    end_radius:
        default: 0.004
        unit: m
    start_sweep:
        default: 0
        doc: Radius that rounds off the +X corner of the first end, seen from above.
        unit: m
    flat_base:
        default: false
        doc: Rounds the ends from above only and keeps the lower face straight.
    segments: 44
    steps: 6
render:
    expression: |
        const T = params.rows.map(r => [...r]), K = T.length
        const cr = (a, b, c, d, t) => 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t)
        const at = s => {
            const i = Math.min(K - 2, Math.floor(s)), t = s - i, p = j => T[Math.max(0, Math.min(K - 1, j))]
            return T[0].map((_, c) => cr(p(i - 1)[c], p(i)[c], p(i + 1)[c], p(i + 2)[c], t))
        }
        // dense arc-length table, then stations that crowd at the rounded ends
        const F = 40 * (K - 1), D = [], len = [0]
        for (let i = 0; i <= F; i++) { D.push(at(i / 40)); if (i) len.push(len[i - 1] + Math.hypot(D[i][0] - D[i - 1][0], D[i][1] - D[i - 1][1])) }
        const L = len[F], a = params.start_radius, b = params.end_radius, n = (K - 1) * params.steps, st = []
        for (let i = 0; i < 8; i++) st.push(a * (1 - Math.cos(i / 8 * Math.PI / 2)))
        const m = params.start_sweep > a ? params.start_sweep : a
        if (m > a) for (let i = 0; i < 10; i++) st.push(a + (m - a) * i / 10)
        for (let i = 0; i < n; i++) st.push(m + (L - m - b) * i / n)
        for (let i = 0; i <= 8; i++) st.push(L - b + b * Math.sin(i / 8 * Math.PI / 2))
        const round = (d, r) => d >= r ? 0 : r - Math.sqrt(Math.max(0, r * r - (r - d) * (r - d)))
        let k = 0
        const S = params.segments
        const grid = st.map(d => {
            while (k < F - 1 && len[k + 1] < d) k++
            const t = Math.min(1, (d - len[k]) / (len[k + 1] - len[k] || 1)), r = D[k].map((v, c) => v + (D[k + 1][c] - v) * t)
            const p = D[Math.max(0, k - 2)], q = D[Math.min(F, k + 3)], l = Math.hypot(q[0] - p[0], q[1] - p[1])
            const ny = (q[1] - p[1]) / l, nz = -(q[0] - p[0]) / l
            // rounding left over at this station, as a share of each end radius
            const trim = s => (a ? round(d, a) / a * Math.min(a, s) : 0) + (b ? round(L - d, b) / b * Math.min(b, s) : 0)
            const c = trim(params.flat_base ? 9 : r[4])
            const cut = params.start_sweep ? round(d, params.start_sweep) / 2 : 0
            const w = Math.max(0.0004, r[3] - cut - trim(r[3] - cut)), h = Math.max(0.0004, params.flat_base ? r[4] - c / 2 : r[4] - c)
            const row = []
            for (let j = 0; j < S; j++) {
                const f = -Math.PI / 2 + 2 * Math.PI * j / S, cc = Math.cos(f), ss = Math.sin(f)
                const e = ss < 0 && r.length > 5 ? r[5] : params.corner
                const g = Math.pow(Math.pow(Math.abs(cc), e) + Math.pow(Math.abs(ss), e), -1 / e)
                const o = h * ss * g - (params.flat_base ? c / 2 : 0)
                row.push([r[2] - cut + w * cc * g * (1 - params.taper * (ss * g + 1) / 2), r[0] + ny * o, r[1] + nz * o])
            }
            return row
        })
        return { grid }
