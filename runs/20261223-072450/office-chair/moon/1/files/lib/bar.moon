moon: "1.0"
doc: |
    A moulded bar in the Y-Z plane whose section changes along its length. Each
    station gives its outer point, its inner point and its extent in X; the
    section is a superellipse between them.
params:
    stations:
        default: [[0, 0.1, 0, 0, -0.1, 0.1, 0], [1, 0.1, 1, 0, -0.1, 0.1, 0]]
        doc: Rows of [outer z, outer y, inner z, inner y, x min, x max, bow of the outer side].
    power:
        default: 6
        doc: Squareness of the section. 2 is an ellipse, 8 almost a rectangle.
    end_round:
        default: 0.005
        doc: Rounding radius of both ends.
        unit: m
    steps:
        default: 6
        doc: Samples per span.
    around:
        default: 48
        doc: Points around the section.
    tile:
        default: 0.1
        unit: m
assets:
    spline:
        import: ./spline.moon
    skin:
        import: ./skin.moon
render:
    expression: |
        const T = Array.from(assets.spline({ rows: params.stations, steps: params.steps }), r => Array.from(r))
        const n = params.around, e = 2 / params.power
        const pw = v => Math.sign(v) * Math.pow(Math.abs(v), e)
        const ring = (q, shrink, push, dir) => {
            const [oz, oy, iz, iy, x0, x1, bow = 0] = q
            const th = Math.hypot(oz - iz, oy - iy), dz = (oz - iz) / th, dy = (oy - iy) / th
            const hx = Math.max((x1 - x0) / 2 - shrink, 0.0003), ht = Math.max(th / 2 - shrink, 0.0003)
            const mz = (oz + iz) / 2 + dir[0] * push, my = (oy + iy) / 2 + dir[1] * push
            const out = []
            for (let i = 0; i < n; i++) {
                const a = (i + 0.5) / n * 2 * Math.PI
                const u = pw(Math.cos(a)), v = pw(Math.sin(a))
                const t = v * ht + Math.max(0, v) * bow * (1 - u * u)
                out.push([(x0 + x1) / 2 + u * hx, my + dy * t, mz + dz * t])
            }
            return out
        }
        const mid = q => [(q[0] + q[2]) / 2, (q[1] + q[3]) / 2]
        const unit = (a, b) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]); return [(b[0] - a[0]) / l, (b[1] - a[1]) / l] }
        const L = T.length, r = params.end_round, k = 5, rings = []
        const d0 = unit(mid(T[1]), mid(T[0])), d1 = unit(mid(T[L - 2]), mid(T[L - 1]))
        if (r > 0) for (let i = 0; i < k; i++) { const a = (1 - i / k) * Math.PI / 2; rings.push(ring(T[0], r * (1 - Math.cos(a)), r * Math.sin(a), d0)) }
        for (const q of T) rings.push(ring(q, 0, 0, [0, 0]))
        if (r > 0) for (let i = 1; i <= k; i++) { const a = i / k * Math.PI / 2; rings.push(ring(T[L - 1], r * (1 - Math.cos(a)), r * Math.sin(a), d1)) }
        return assets.skin({ rings: Data(rings), tile: params.tile })
    produces: MESHES
