moon: "1.0"
doc: |
    An upholstered cushion that is sewn from a middle panel and two side panels. It
    follows a path in the Y-Z plane. `show` picks what is built: the padded body,
    the welt along both side edges, or the stitching next to it.
params:
    stations:
        default: [[0, 0, 0, 0, 0, -0.03, 0.2, 0.13], [0.1, 0, 0.1, 0, 0.1, -0.03, 0.2, 0.13]]
        doc: Rows of [middle z, middle y, edge z, edge y, inner z, inner y, half width, seam x].
    show:
        default: body
        choices: [body, welt, stitches]
    puff:
        default: 0.007
        doc: Depth of the two seams between the panels.
        unit: m
    seam_softness:
        default: 0.0065
        doc: Distance over which the padding rises from a seam.
        unit: m
    middle_lift:
        default: 0
        doc: Extra padding of the middle panel.
        unit: m
    edge_round:
        default: 0.014
        doc: Rounding radius along the side edges.
        unit: m
    wrinkle:
        default: 0.0006
        doc: Height of the soft creases in the leather.
        unit: m
    welt_radius:
        default: 0.0028
        unit: m
    stitch_inset:
        default: 0.006
        doc: Distance of the stitching from the side edge.
        unit: m
    steps:
        default: 10
    tile:
        default: 0.1
        unit: m
assets:
    spline:
        import: ./spline.moon
    skin:
        import: ./skin.moon
    stitches:
        import: ./stitches.moon
    table:
        expression: |
            assets.spline({ rows: params.stations, steps: params.steps })
render:
    expression: |
        const T = Array.from(assets.table, r => Array.from(r)), S = T.length
        // outward direction of the padding at every station
        const dirs = T.map((q, i) => {
            const a = T[Math.max(0, i - 1)], b = T[Math.min(S - 1, i + 1)]
            let nz = b[1] - a[1], ny = -(b[0] - a[0])
            const l = Math.hypot(nz, ny) || 1
            const s = (nz * (q[0] - q[4]) + ny * (q[1] - q[5])) < 0 ? -1 : 1
            return [s * nz / l, s * ny / l]
        })
        let arc = 0
        const run = T.map((q, i) => arc += i ? Math.hypot(q[0] - T[i-1][0], q[1] - T[i-1][1]) : 0)
        // surface point at station i and lateral position x; drop = depth below the padding
        const surf = (i, x, flat) => {
            const [cz, cy, ez, ey, , , w, sx] = T[i], [nz, ny] = dirs[i]
            const a = Math.abs(x) / w, m = Math.pow(a, 2.1)
            const d = Math.abs(Math.abs(x) - sx)
            let h = -params.puff * Math.exp(-d / params.seam_softness)
            if (Math.abs(x) < sx) h += params.middle_lift * (1 - Math.exp(-d / params.seam_softness))
            const r = params.edge_round, over = Math.min(r, Math.abs(x) - (w - r))
            if (over > 0) h -= r * (1 - Math.sqrt(Math.max(0, 1 - (over / r) ** 2)))
            const s = run[i]
            const nearEdge = Math.exp(-(w - Math.abs(x)) / 0.03), nearSeam = Math.exp(-d / 0.02)
            // creases: faint gathers that run in from the seams, and broad unevenness
            const gather = Math.sin(s * 170 + 9 * Math.sin(s * 13 + x * 5) + x * 60) * Math.sin(s * 31 + x * 17 + 0.8)
            h += params.wrinkle * (gather * (nearEdge + 0.7 * nearSeam) * 0.55 + 0.9 * Math.sin(s * 41 + x * 27 + 1.7) * Math.sin(x * 49 - s * 23))
            const z = cz + (ez - cz) * m, y = cy + (ey - cy) * m
            return [x, y + ny * h, z + nz * h]
        }
        if (params.show === 'body') {
            const rings = T.map((q, i) => {
                const [, , , , iz, iy, w, sx] = q, pts = []
                const nC = 26, nW = 16
                for (let k = 0; k < nW; k++) { const t = 0.5 - 0.5 * Math.cos(Math.PI * k / nW); pts.push(surf(i, -w + (w - sx) * t)) }
                for (let k = 0; k < nC; k++) { const t = 0.5 - 0.5 * Math.cos(Math.PI * k / nC); pts.push(surf(i, -sx + 2 * sx * t)) }
                for (let k = 0; k <= nW; k++) { const t = 0.5 - 0.5 * Math.cos(Math.PI * k / nW); pts.push(surf(i, sx + (w - sx) * t)) }
                const e = pts[pts.length - 1], g = 5, wi = w - 0.002
                for (let k = 1; k < g; k++) { const t = k / g; pts.push([w + (wi - w) * t, e[1] + (iy - e[1]) * t, e[2] + (iz - e[2]) * t]) }
                for (let k = 0; k <= 8; k++) pts.push([wi - 2 * wi * k / 8, iy, iz])
                for (let k = g - 1; k > 0; k--) { const t = k / g; pts.push([-(w + (wi - w) * t), e[1] + (iy - e[1]) * t, e[2] + (iz - e[2]) * t]) }
                return pts
            })
            return assets.skin({ rings: Data(rings), tile: params.tile })
        }
        const sides = [-1, 1]
        if (params.show === 'welt') {
            return Group(sides.map(sd => Sweep({ input: Circle({ radius: params.welt_radius, resolution: 10 }),
                path: T.map((q, i) => surf(i, sd * (q[6] - 0.0002))) })))
        }
        return Group(sides.map(sd => {
            const at = i => surf(i, sd * (T[i][6] - params.stitch_inset))
            const normals = T.map((q, i) => {
                const [nz, ny] = dirs[i], c = Math.min(0.95, Math.max(0, 1 - params.stitch_inset / params.edge_round)), k = Math.sqrt(1 - c * c)
                return [sd * c, ny * k, nz * k]
            })
            return assets.stitches({ path: Data(T.map((q, i) => at(i))), normals: Data(normals) })
        }))
    produces: MESHES
