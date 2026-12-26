moon: "1.0"
doc: |
    An upholstered pad with three sewn panels (wing, center, wing), bound edges and
    stitching. A knot table describes it from the front bottom, up and over to the back:
    crown z, crown y, edge z, edge y, half width, seam position (0..1), squareness.
    Meters; X is across the pad.
params:
    knots:
        default: [[0.1, 0, 0.09, 0, 0.2, 0.6, 4], [0.1, 0.1, 0.09, 0.1, 0.2, 0.6, 4], [0.05, 0.2, 0.05, 0.19, 0.2, 0.6, 4]]
        doc: Knot table of the pad.
    per:
        default: 5
        doc: Rows per knot span.
    thickness:
        default: 0.014
        doc: Thickness of the pad rim behind its edge.
        unit: m
    groove:
        default: 0.006
        doc: Depth of the two panel seams.
        unit: m
    wing_puff:
        default: 0.004
        doc: Extra fullness of the wing panels.
        unit: m
    center_puff:
        default: 0.002
        doc: Extra fullness of the center panel.
        unit: m
    gather:
        default: 0.0007
        doc: Depth of the small folds along the sewn edges.
        unit: m
    pucker:
        default: 0
        doc: Depth of the folds across the first rows, where the cover is stapled.
        unit: m
    piping:
        default: 0.0032
        doc: Radius of the bound edge.
        unit: m
    stitch_inset:
        default: [0.008]
        doc: Distance of each stitch row from the edge, in meters.
    stitch_rows:
        default: [0.04, 0.96]
        doc: Start and end of the stitching along the pad, 0..1.
    thread:
        default: 0.00055
        doc: Thread radius.
        unit: m
    tile:
        default: 0.06
        doc: Texture size.
        unit: m
    leather:
        default:
            op: Material
            with:
                color: [0.03, 0.03, 0.03, 1]
        doc: Cover material.
    yarn:
        default:
            op: Material
            with:
                color: [0.01, 0.01, 0.01, 1]
        doc: Thread material.
assets:
    curve:
        import: ./curve.moon
    skin:
        import: ./skin.moon
    stitches:
        import: ./stitches.moon
    table:
        expression: |
            assets.curve({ knots: params.knots, per: params.per, chord: 2 })
    # The surface sampled as closed rings, plus the lines the trim follows.
    shape:
        expression: |
            const T = assets.table.map(r => [...r]), rows = T.length
            // columns: panel fraction list, denser at edges and seams
            const span = (n, k) => Array.from({ length: n }, (_, i) => (1 - Math.cos(Math.PI * i / n)) / 2 * k + i / n * (1 - k))
            const wing = span(16, 0.85), mid = span(44, 0.6)
            const cols = [...wing.map(t => [-1, t]), ...mid.map(t => [0, t]), ...wing.map(t => [1, t]), [1, 1]]
            const rings = [], uvs = []
            const trim = params.stitch_inset.map(() => [[], []])
            const edge = [[], []]
            let arc = 0
            const at = (i, s, seam, extra) => {
                const [cz, cy, ez, ey, w, , sq] = T[i]
                const a = Math.min(1, Math.abs(s))
                const f = Math.sqrt(Math.max(0, 1 - a ** sq))
                const p = T[Math.max(0, i - 1)], q = T[Math.min(rows - 1, i + 1)]
                let tz = q[0] - p[0], ty = q[1] - p[1]
                const l = Math.hypot(tz, ty) || 1
                const nz = ty / l, ny = -tz / l
                const x = s * w
                const v = i / (rows - 1), fade = Math.min(1, 6 * v, 6 * (1 - v))
                let d = -params.groove * Math.exp(-Math.abs(a - seam) * w / 0.0042) * f
                if (a > seam) d += params.wing_puff * Math.sin(Math.PI * (a - seam) / (1 - seam))
                else d += params.center_puff * (1 - (a / seam) ** 2)
                const near = Math.exp(-1 * ((((1 - a) * w - 0.013) / 0.011) ** 2))
                d += params.gather * fade * near * (Math.sin(arc * 290 + s * 2) * 0.6 + Math.sin(arc * 171 + s * 5) * 0.6)
                d += params.pucker * Math.max(0, 1 - v * 3.2) * (Math.sin(x * 150 + 0.7) + 0.6 * Math.sin(x * 231)) * 0.6 * f
                d += extra
                return [x, ey + (cy - ey) * f + ny * d, ez + (cz - ez) * f + nz * d]
            }
            for (let i = 0; i < rows; i++) {
                const [, , ez, ey, w, seam] = T[i]
                if (i) arc += Math.hypot(T[i][0] - T[i - 1][0], T[i][1] - T[i - 1][1])
                const p = T[Math.max(0, i - 1)], q = T[Math.min(rows - 1, i + 1)]
                let tz = q[2] - p[2], ty = q[3] - p[3]
                const l = Math.hypot(tz, ty) || 1
                const ring = [], uv = []
                for (const [k, t] of cols) {
                    const s = k < 0 ? -1 + (1 - seam) * t : k > 0 ? seam + (1 - seam) * t : -seam + 2 * seam * t
                    ring.push(at(i, s, seam, 0))
                    uv.push([s * w, arc])
                }
                const bz = ez - ty / l * params.thickness, by = ey + tz / l * params.thickness
                for (const s of [0.985, 0, -0.985]) { ring.push([s * w, by, bz]); uv.push([s * w, arc + 0.03]) }
                rings.push(ring); uvs.push(uv)
                edge[0].push([-w, ey, ez]); edge[1].push([w, ey, ez])
                params.stitch_inset.forEach((e, n) => {
                    trim[n][0].push(at(i, -1 + e / w, seam, params.thread * 0.6))
                    trim[n][1].push(at(i, 1 - e / w, seam, params.thread * 0.6))
                })
            }
            return { rings, uvs, edge, trim }
    cover:
        expression: |
            assets.skin({ rings: assets.shape.rings, uvs: assets.shape.uvs, tile: params.tile })
        produces: MESHES
    binding:
        expression: |
            const N = 8, T = params.tile
            return Group(assets.shape.edge.map(e => {
                const P = e.map(p => [...p]), rings = [], uvs = []
                let arc = 0
                for (let i = 0; i < P.length; i++) {
                    const p = P[Math.max(0, i - 1)], q = P[Math.min(P.length - 1, i + 1)]
                    const tz = q[2] - p[2], ty = q[1] - p[1], l = Math.hypot(tz, ty) || 1
                    if (i) arc += Math.hypot(P[i][2] - P[i - 1][2], P[i][1] - P[i - 1][1])
                    const ring = [], uv = []
                    for (let k = 0; k < N; k++) {
                        const a = 2 * Math.PI * k / N, c = Math.cos(a) * params.piping, s = Math.sin(a) * params.piping
                        ring.push([P[i][0] + c, P[i][1] - tz / l * s, P[i][2] + ty / l * s])
                        uv.push([k / N * 0.02, arc])
                    }
                    rings.push(ring); uvs.push(uv)
                }
                return assets.skin({ rings, uvs, tile: T })
            }))
        produces: MESHES
    seams:
        expression: |
            const out = []
            const [a, b] = params.stitch_rows
            for (const pair of assets.shape.trim) for (const line of pair) {
                const n = line.length
                out.push(assets.stitches({ path: line.slice(Math.floor(a * n), Math.ceil(b * n)), radius: params.thread }))
            }
            return Group(out)
        produces: MESHES
render:
    group:
      - op: ApplyMaterial
        with:
            material:
                param: leather
        input:
            group:
              - asset: cover
              - asset: binding
      - op: ApplyMaterial
        with:
            material:
                param: yarn
        input:
            asset: seams
