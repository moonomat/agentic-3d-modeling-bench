moon: "1.0"
doc: |
    The loop armrest of the +X side: a wide molded strap from the rear tail over the top and
    down the front leg, an L-shaped mounting plate with four capped bolts and a leather pad.
params:
    strap:
        default: [[-0.2345, 0.6565, -0.2185, 0.6445, 0.292, 0.264], [-0.225, 0.666, -0.208, 0.654, 0.309, 0.264], [-0.205, 0.683, -0.191, 0.6685, 0.321, 0.264], [-0.175, 0.7035, -0.165, 0.689, 0.325, 0.264], [-0.142, 0.708, -0.134, 0.6935, 0.325, 0.264], [-0.0432, 0.709, -0.0432, 0.696, 0.325, 0.263], [0.0487, 0.7065, 0.0467, 0.6945, 0.325, 0.262], [0.1075, 0.7, 0.1025, 0.6895, 0.325, 0.261], [0.1523, 0.691, 0.1413, 0.6815, 0.325, 0.26], [0.1842, 0.6795, 0.1662, 0.6695, 0.325, 0.26], [0.203, 0.665, 0.178, 0.659, 0.325, 0.26], [0.209, 0.645, 0.182, 0.644, 0.324, 0.26], [0.205, 0.627, 0.178, 0.631, 0.323, 0.259], [0.183, 0.592, 0.159, 0.602, 0.32, 0.258], [0.145, 0.535, 0.121, 0.545, 0.316, 0.258], [0.115, 0.492, 0.091, 0.502, 0.309, 0.258], [0.105, 0.479, 0.082, 0.485, 0.3, 0.258], [0.0995, 0.4705, 0.079, 0.471, 0.283, 0.258]]
        doc: "Strap from tail to foot: outer z, y; inner z, y; outer x; inner x. Meters."
    strap_round:
        default: 0.0042
        doc: Edge radius of the strap.
        unit: m
    pad:
        default: [[-0.1725, 0.7025, 0.0026, 0.018], [-0.1694, 0.7035, 0.0083, 0.025], [-0.1588, 0.7055, 0.0118, 0.0285], [-0.0981, 0.708, 0.018, 0.031], [0.0025, 0.7075, 0.023, 0.032], [0.1031, 0.7, 0.024, 0.032], [0.1537, 0.69, 0.023, 0.0315], [0.1844, 0.679, 0.019, 0.03], [0.2, 0.667, 0.014, 0.028], [0.2065, 0.659, 0.0083, 0.023], [0.2085, 0.6545, 0.0026, 0.014]]
        doc: "Pad from rear to front: z, y of its base, height, half width. Meters."
    pad_x:
        default: 0.2925
        doc: Center line of the pad.
        unit: m
    plate:
        default: [[-0.158, 0.692], [-0.171, 0.672], [-0.1715, 0.62], [-0.168, 0.571], [-0.161, 0.536], [-0.151, 0.515], [-0.136, 0.502], [-0.114, 0.4955], [-0.045, 0.494], [0.02, 0.499], [0.089, 0.508], [0.112, 0.516], [0.098, 0.482], [0.072, 0.468], [0.034, 0.463], [-0.045, 0.4565], [-0.10, 0.4565], [-0.144, 0.459], [-0.162, 0.4615], [-0.178, 0.469], [-0.190, 0.484], [-0.200, 0.512], [-0.211, 0.571], [-0.2165, 0.635], [-0.212, 0.662], [-0.19, 0.688]]
        doc: Outline of the mounting plate, [z, y] in meters.
    plate_x:
        default: [0.2575, 0.2755]
        doc: Inner and outer face of the mounting plate, in meters.
    bolts:
        default: [[-0.193, 0.641], [-0.184, 0.559], [-0.107, 0.477], [0.049, 0.485]]
        doc: Bolt caps, [z, y] in meters.
    bolt_radius:
        default: 0.0112
        unit: m
    tile:
        default: 0.06
        unit: m
    leather:
        default:
            op: Material
            with:
                color: [0.03, 0.03, 0.03, 1]
    plastic:
        default:
            op: Material
            with:
                color: [0.02, 0.02, 0.02, 1]
assets:
    curve:
        import: ./curve.moon
    skin:
        import: ./skin.moon
    strap_body:
        expression: |
            const T = assets.curve({ knots: params.strap, per: 6, chord: 2 })
            const r = params.strap_round
            const rings = T.map(q => {
                const [uz, uy, lz, ly, xo, xi] = [...q]
                const h = Math.hypot(uz - lz, uy - ly), dz = (uz - lz) / h, dy = (uy - ly) / h
                const e = Math.min(r, h * 0.45, (xo - xi) * 0.45), ring = []
                // center lines of the four rounded corners
                for (const [x, v, a0] of [[xo - e, h - e, 0], [xi + e, h - e, 90], [xi + e, e, 180], [xo - e, e, 270]])
                    for (const a of [0, 30, 60, 90]) {
                        const t = (a0 + a) * Math.PI / 180, vv = v + e * Math.sin(t)
                        ring.push([x + e * Math.cos(t), ly + dy * vv, lz + dz * vv])
                    }
                return ring
            })
            return Smooth({ input: assets.skin({ rings, flip: true }), subdivisions: 0, minSharpAngle: 50 })
        produces: MESHES
    plate_body:
        pipe:
          - op: Polygon
            with:
                points:
                    expression: |
                        assets.curve({ knots: params.plate, per: 4, closed: true })
          - op: Extrude
            with:
                height:
                    expression: |
                        params.plate_x[1] - params.plate_x[0]
          - op: Chamfer
            with:
                distance: 0.002
          - op: Transform
            with:
                rotate: [-90, -90, 0]
                translate:
                    expression: |
                        [params.plate_x[0], 0, 0]
    bolt_caps:
        expression: |
            const r = params.bolt_radius
            const cap = Revolve({ input: Polygon({ points: [[0, -0.002], [r, -0.002], [r, 0.0012], [r * 0.93, 0.0022], [r * 0.84, 0.0023], [r * 0.8, 0.0016], [r * 0.74, 0.0026], [r * 0.66, 0.0031], [r * 0.4, 0.0034], [0, 0.0035]] }), resolution: 36 })
            const lying = Transform({ input: cap, rotate: [0, 0, -90] })
            return Group(params.bolts.map(b => Transform({ input: lying, translate: [params.plate_x[1], b[1], b[0]] })))
        produces: MESHES
    pad_body:
        expression: |
            const T = assets.curve({ knots: params.pad, per: 6, chord: 2 }).map(q => [...q])
            const N = 40, rings = [], uvs = []
            let arc = 0
            for (let i = 0; i < T.length; i++) {
                const p = T[Math.max(0, i - 1)], q = T[Math.min(T.length - 1, i + 1)]
                const l = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1
                const nz = -(q[1] - p[1]) / l, ny = (q[0] - p[0]) / l
                if (i) arc += Math.hypot(T[i][0] - T[i - 1][0], T[i][1] - T[i - 1][1])
                const [z, y, h, w] = T[i], ring = [], uv = []
                for (let k = 0; k < N; k++) {
                    const a = 2 * Math.PI * k / N, c = Math.cos(a), s = Math.sin(a)
                    const x = Math.sign(c) * Math.abs(c) ** 0.72 * w
                    const up = s >= 0 ? 0.003 + (h - 0.003) * s ** 0.85 : 0.003 - Math.min(0.006, h) * Math.abs(s) ** 0.5
                    ring.push([params.pad_x + x, y + ny * up, z + nz * up])
                    uv.push([s >= 0 ? k / N * 0.09 * 2 : (N - k) / N * 0.09 * 2, arc])
                }
                rings.push(ring); uvs.push(uv)
            }
            return assets.skin({ rings, uvs, tile: params.tile })
        produces: MESHES
render:
    group:
      - pipe:
          - group:
              - asset: strap_body
              - asset: plate_body
              - asset: bolt_caps
          - op: ApplyMaterial
            with:
                material:
                    param: plastic
          - op: TileMaterial
      - op: ApplyMaterial
        with:
            material:
                param: leather
        input:
            asset: pad_body
