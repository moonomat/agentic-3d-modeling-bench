moon: "1.0"
doc: |
    Points of a padded slab with soft edges, built from rings along one axis. The low
    face can bulge in the middle. Returns the skin grid.
params:
    rows:
        default: [[0, -0.05, 0.05, 0.2], [0.4, -0.05, 0.05, 0.2]]
        doc: Stations as position along the axis, low face, high face and half width.
    upright:
        default: true
        doc: On, the axis is Y and the faces look along Z. Off, the axis is Z and the faces look along Y.
    bulge:
        default: 0
        doc: How far the middle of the low face stands out.
        unit: m
    corner:
        default: 5
        doc: Squareness of the ring, 2 is an ellipse.
    start_radius:
        default: 0.02
        unit: m
    end_radius:
        default: 0.02
        unit: m
    start_corner:
        default: 0.02
        doc: Corner radius seen on the broad face at the first end.
        unit: m
    sag:
        default: 0
        doc: How far the middle of the first end hangs below its corners.
        unit: m
    segments: 112
    steps: 6
render:
    expression: |
        const T = params.rows.map(r => [...r]), K = T.length, L = T[K - 1][0] - T[0][0]
        const cr = (a, b, c, d, t) => 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t)
        const at = a => {
            let i = 0
            while (i < K - 2 && a > T[i + 1][0]) i++
            const t = (a - T[i][0]) / (T[i + 1][0] - T[i][0]), p = j => T[Math.max(0, Math.min(K - 1, j))]
            return [1, 2, 3].map(c => cr(p(i - 1)[c], p(i)[c], p(i + 1)[c], p(i + 2)[c], t))
        }
        const cut = (d, r) => r <= 0 || d >= r ? 0 : r - Math.sqrt(Math.max(0, r * r - (r - d) * (r - d)))
        const rs = Math.max(params.start_radius, params.start_corner), re = params.end_radius
        const st = []
        for (let i = 0; i < 14; i++) st.push(rs * (1 - Math.cos(i / 14 * Math.PI / 2)))
        const n = (K - 1) * params.steps
        for (let i = 0; i < n; i++) st.push(rs + (L - rs - re) * i / n)
        for (let i = 0; i <= 10; i++) st.push(L - re + re * Math.sin(i / 10 * Math.PI / 2))
        const S = params.segments, e = params.corner
        const grid = st.map(d => {
            const [lo, hi, W0] = at(T[0][0] + d)
            const c1 = cut(d, params.start_radius), c2 = cut(L - d, re)
            const W = W0 - cut(d, params.start_corner) - c2, h = (hi - lo) / 2 - c1 - c2, m = (hi + lo) / 2
            const row = []
            for (let j = 0; j < S; j++) {
                const f = Math.PI / 2 + 2 * Math.PI * j / S, c = Math.cos(f), s = Math.sin(f)
                const r = Math.pow(Math.pow(Math.abs(c), e) + Math.pow(Math.abs(s), e), -1 / e)
                const x = W * c * r, k = 1 - Math.pow(c * r, 2)
                const b = m + h * s * r - params.bulge * k * Math.max(0, -s * r)
                const a = T[0][0] + d - params.sag * k * Math.pow(1 - d / L, 4)
                row.push(params.upright ? [x, a, b] : [x, b, a])
            }
            return row
        })
        return { grid }
