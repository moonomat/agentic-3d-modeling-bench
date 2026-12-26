moon: "1.0"
doc: |
    A mid-back office chair in black bonded leather: sewn seat, back and headrest
    cushions, two closed armrest loops, tilt mechanism with tension knob and height
    lever, gas lift with a telescopic cover, and a five-star base on twin casters.
    Meters, Y up, front towards +Z, standing on the floor.
params:
    width:
        default: 0.576
        doc: Overall width over the armrests.
        unit: m
        category: Size
        min: 0.54
        max: 0.68
        step: 0.001
    cushion_width:
        default: 0.456
        doc: Width of the seat and the back.
        unit: m
        category: Size
        min: 0.4
        max: 0.47
        step: 0.002
    seat_lift:
        default: 0
        doc: Travel of the gas lift. At 0 the chair is 99.8 cm high.
        unit: m
        category: Size
        min: -0.075
        max: 0.03
        step: 0.005
    base_radius:
        default: 0.272
        doc: Distance from the column to the caster stems.
        unit: m
        category: Base
        min: 0.24
        max: 0.32
        step: 0.002
    base_yaw:
        default: 0
        doc: Turn of the star base. At 0 one leg points to the front.
        unit: deg
        category: Base
        min: -36
        max: 36
        step: 1
    leg_count:
        default: 5
        category: Base
        min: 4
        max: 6
        step: 1
    caster_swivel:
        default: 0
        doc: Direction in which the casters trail. 0 is towards the back.
        unit: deg
        category: Base
        min: -180
        max: 180
        step: 5
    seam_depth:
        default: 0.004
        doc: Depth of the seams between the cushion panels.
        unit: m
        category: Upholstery
        min: 0
        max: 0.015
        step: 0.001
    leather_color:
        default: [0.0165, 0.0165, 0.0174, 1]
        doc: Colour of the leather.
        kind: color
        category: Finish
    plastic_color:
        default: [0.0135, 0.013, 0.0128, 1]
        doc: Colour of the armrests and the base.
        kind: color
        category: Finish
assets:
    # ── LIBRARY ──
    cushion:
        import: ./lib/cushion.moon
    bar:
        import: ./lib/bar.moon
    stitches:
        import: ./lib/stitches.moon
    grain:
        import: ./lib/grain.moon
    caster:
        import: ./lib/caster.moon

    # ── MATERIALS ── grain maps are computed, one tile is 8 cm (leather) or 5 cm (plastic)
    leather:
        op: Material
        with:
            color:
                use:
                    asset: grain
                with:
                    map: color
                    base:
                        expression: |
                            Array.from(params.leather_color).slice(0, 3)
                    variation: 0.3
            normal:
                use:
                    asset: grain
                with:
                    map: normal
                    relief: 0.55
            roughness:
                use:
                    asset: grain
                with:
                    map: roughness
                    base: [0.54]
                    variation: 0.3
            metallicFactor: 0
            textureSizeInMeters: 0.08
    plastic:
        op: Material
        with:
            color:
                use:
                    asset: grain
                with:
                    map: color
                    cells: 64
                    seed: 11
                    size: 384
                    base:
                        expression: |
                            Array.from(params.plastic_color).slice(0, 3)
                    variation: 0.2
            normal:
                use:
                    asset: grain
                with:
                    map: normal
                    cells: 64
                    seed: 11
                    size: 384
                    relief: 0.45
            roughness:
                use:
                    asset: grain
                with:
                    map: roughness
                    cells: 64
                    seed: 11
                    size: 384
                    base: [0.5]
                    variation: 0.25
            metallicFactor: 0
            textureSizeInMeters: 0.05
    satin_plastic:
        op: Material
        with:
            color:
                param: plastic_color
            roughness: 0.48
    thread:
        op: Material
        with:
            color: [0.006, 0.006, 0.007, 1]
            roughness: 0.6
    lining:
        op: Material
        with:
            color: [0.008, 0.008, 0.008, 1]
            roughness: 0.95
    painted_steel:
        op: Material
        with:
            color: [0.009, 0.009, 0.009, 1]
            roughness: 0.32
    chrome:
        op: Material
        with:
            color: [0.78, 0.78, 0.8, 1]
            roughness: 0.16
            metallic: 1
    zinc:
        op: Material
        with:
            color: [0.3, 0.29, 0.28, 1]
            roughness: 0.35
            metallic: 1

    # ── CUSHION PATHS ── [middle z, y, edge z, y, inner z, y, half width, seam x]
    paths:
        expression: |
            const h = params.cushion_width / 2
            return {
                headrest: [
                    [-0.322, 0.955, -0.312, 0.938, -0.300, 0.945, h - 0.012, 0.166],
                    [-0.3293, 0.969, -0.313, 0.950, -0.300, 0.948, h - 0.010, 0.166],
                    [-0.318, 0.984, -0.300, 0.962, -0.290, 0.950, h - 0.008, 0.166],
                    [-0.290, 0.9934, -0.277, 0.9665, -0.272, 0.948, h - 0.006, 0.165],
                    [-0.258, 0.983, -0.250, 0.958, -0.255, 0.940, h - 0.004, 0.164],
                    [-0.228, 0.942, -0.222, 0.925, -0.240, 0.910, h - 0.002, 0.160],
                    [-0.209, 0.890, -0.205, 0.885, -0.230, 0.875, h, 0.153],
                    [-0.202, 0.845, -0.199, 0.850, -0.222, 0.850, h, 0.145],
                    [-0.203, 0.808, -0.201, 0.826, -0.220, 0.825, h - 0.001, 0.138],
                    [-0.211, 0.781, -0.206, 0.809, -0.222, 0.812, h - 0.002, 0.133],
                    [-0.226, 0.772, -0.219, 0.802, -0.230, 0.806, h - 0.004, 0.131],
                ],
                back: [
                    [-0.220, 0.835, -0.219, 0.838, -0.236, 0.830, h - 0.006, 0.152],
                    [-0.209, 0.803, -0.206, 0.812, -0.222, 0.800, h - 0.003, 0.150],
                    [-0.187, 0.770, -0.182, 0.784, -0.202, 0.768, h - 0.001, 0.146],
                    [-0.154, 0.725, -0.149, 0.725, -0.182, 0.728, h, 0.138],
                    [-0.139, 0.675, -0.134, 0.675, -0.166, 0.680, h, 0.131],
                    [-0.133, 0.620, -0.128, 0.620, -0.158, 0.620, h, 0.127],
                    [-0.136, 0.570, -0.132, 0.570, -0.156, 0.570, h, 0.126],
                    [-0.145, 0.532, -0.142, 0.532, -0.158, 0.536, h - 0.001, 0.126],
                    [-0.158, 0.508, -0.156, 0.508, -0.163, 0.520, h - 0.004, 0.126],
                ],
                seat: [
                    [-0.158, 0.515, -0.158, 0.512, -0.150, 0.505, h - 0.006, 0.128],
                    [-0.150, 0.536, -0.150, 0.527, -0.142, 0.505, h - 0.003, 0.128],
                    [-0.118, 0.549, -0.118, 0.541, -0.115, 0.504, h - 0.001, 0.129],
                    [-0.060, 0.553, -0.060, 0.548, -0.060, 0.503, h, 0.131],
                    [0.000, 0.553, 0.000, 0.548, 0.000, 0.503, h, 0.133],
                    [0.055, 0.549, 0.055, 0.544, 0.055, 0.503, h, 0.136],
                    [0.092, 0.538, 0.092, 0.533, 0.095, 0.503, h - 0.001, 0.138],
                    [0.112, 0.524, 0.112, 0.521, 0.112, 0.504, h - 0.003, 0.140],
                    [0.124, 0.512, 0.124, 0.512, 0.116, 0.506, h - 0.006, 0.140],
                ],
                roll: [
                    [0.107, 0.523, 0.107, 0.518, 0.122, 0.512, h - 0.003, 0.140],
                    [0.116, 0.540, 0.116, 0.534, 0.130, 0.514, h, 0.141],
                    [0.142, 0.553, 0.142, 0.547, 0.150, 0.522, h + 0.002, 0.143],
                    [0.185, 0.558, 0.182, 0.552, 0.182, 0.528, h + 0.003, 0.147],
                    [0.228, 0.552, 0.222, 0.547, 0.212, 0.525, h + 0.003, 0.151],
                    [0.268, 0.533, 0.260, 0.529, 0.240, 0.515, h + 0.003, 0.154],
                    [0.296, 0.503, 0.287, 0.500, 0.260, 0.495, h + 0.002, 0.156],
                    [0.3065, 0.470, 0.293, 0.470, 0.266, 0.472, h + 0.001, 0.157],
                    [0.300, 0.440, 0.284, 0.445, 0.260, 0.455, h - 0.002, 0.157],
                    [0.279, 0.421, 0.264, 0.431, 0.250, 0.445, h - 0.006, 0.157],
                    [0.252, 0.416, 0.244, 0.428, 0.240, 0.438, h - 0.010, 0.157],
                ],
            }

    # one cushion with its welt and stitching
    dressed_cushion:
        doc: |
            Body, side welt and stitching of one cushion.
        params:
            path: [[0, 0, 0, 0, 0, 0, 0, 0]]
            puff: 0.007
            lift: 0
            wrinkle: 0.0006
            round: 0.014
            make:
                doc: The cushion composition.
                default:
                    import: ./lib/cushion.moon
            leather:
                doc: Leather.
                default:
                    op: Material
                    with:
                        color: [0, 0, 0, 1]
            thread:
                doc: Thread.
                default:
                    op: Material
                    with:
                        color: [0, 0, 0, 1]
        render:
            expression: |
                const a = { stations: params.path, puff: params.puff, middle_lift: params.lift, wrinkle: params.wrinkle, edge_round: params.round, tile: 0.08 }
                return Group([
                    ApplyMaterial({ input: params.make({ ...a, show: 'body' }), material: params.leather }),
                    TileMaterial(ApplyMaterial({ input: params.make({ ...a, show: 'welt' }), material: params.leather })),
                    ApplyMaterial({ input: params.make({ ...a, show: 'stitches' }), material: params.thread }),
                ])
            produces: MESHES
    headrest:
        part: headrest_cushion
        input:
            expression: |
                assets.dressed_cushion({ path: Data(assets.paths.headrest), puff: params.seam_depth, lift: 0.004, wrinkle: 0.0006, round: 0.012, leather: assets.leather, thread: assets.thread })
            produces: MESHES
    back_cushion:
        part: back_cushion
        input:
            expression: |
                assets.dressed_cushion({ path: Data(assets.paths.back), puff: params.seam_depth, lift: 0.001, wrinkle: 0.0008, round: 0.016, leather: assets.leather, thread: assets.thread })
            produces: MESHES
    seat_cushion:
        part: seat_cushion
        input:
            expression: |
                assets.dressed_cushion({ path: Data(assets.paths.seat), puff: params.seam_depth, lift: 0, wrinkle: 0.0011, round: 0.018, leather: assets.leather, thread: assets.thread })
            produces: MESHES
    front_roll:
        part: front_roll
        input:
            expression: |
                assets.dressed_cushion({ path: Data(assets.paths.roll), puff: params.seam_depth * 0.9, lift: 0.0005, wrinkle: 0.0011, round: 0.012, leather: assets.leather, thread: assets.thread })
            produces: MESHES

    # ── SHELLS ── the leather boxes behind the back and below the seat
    # rows from bottom to top: [rear z, y, front z, y, half width, bow of the rear]
    back_rows:
        expression: |
            const h = params.cushion_width / 2
            return [
                [-0.208, 0.4530, -0.170, 0.453, h - 0.030, 0.012],
                [-0.215, 0.4680, -0.158, 0.468, h - 0.016, 0.013],
                [-0.218, 0.4950, -0.154, 0.495, h - 0.005, 0.014],
                [-0.221, 0.5740, -0.154, 0.574, h - 0.001, 0.015],
                [-0.230, 0.6580, -0.163, 0.658, h + 0.001, 0.016],
                [-0.249, 0.7400, -0.186, 0.740, h + 0.001, 0.017],
                [-0.265, 0.8000, -0.204, 0.800, h, 0.018],
                [-0.284, 0.8700, -0.217, 0.870, h - 0.001, 0.019],
                [-0.302, 0.9300, -0.243, 0.930, h - 0.004, 0.019],
                [-0.310, 0.9505, -0.268, 0.9505, h - 0.008, 0.018],
            ]
    back_shell:
        part: back_shell
        input:
            expression: |
                const body = assets.bar({
                    stations: assets.back_rows.map(r => [r[0], r[1], r[2], r[3], -r[4], r[4], r[5]]),
                    power: 8, end_round: 0.007, steps: 8, around: 96, tile: 0.08 })
                return ApplyMaterial({ input: body, material: assets.leather })
            produces: MESHES
    seat_shell:
        part: seat_shell
        input:
            expression: |
                const h = params.cushion_width / 2 - 0.006
                // outer side is the underside, bowed like the plywood in it
                const rows = [
                    [-0.162, 0.443, -0.162, 0.509], [-0.120, 0.441, -0.120, 0.510], [0.000, 0.439, 0.000, 0.510],
                    [0.120, 0.438, 0.120, 0.516], [0.200, 0.438, 0.200, 0.522], [0.240, 0.441, 0.240, 0.514], [0.258, 0.449, 0.256, 0.500],
                ].map(r => [...r, -h, h, 0.018])
                return ApplyMaterial({ input: assets.bar({ stations: rows, power: 9, end_round: 0.009, steps: 6, around: 96, tile: 0.08 }), material: assets.leather })
            produces: MESHES
    # black lining stapled under the seat, with a slightly loose edge
    seat_lining:
        part: seat_lining
        input:
            pipe:
              - expression: |
                    const h = params.cushion_width / 2 - 0.016, n = 60, m = 36, P = []
                    for (const k of [0, 1]) for (let i = 0; i <= n; i++) for (let j = 0; j <= m; j++) {
                        const u = j / m * 2 - 1, t = i / n, x = u * h, z = -0.160 + 0.424 * t
                        const e = Math.min(1 - Math.abs(u), 2 * t, 2 * (1 - t)), w = Math.exp(-e * 18)
                        P.push([x, 0.4385 - 0.018 * (1 - u * u) + 0.0008 * w * Math.sin(z * 95 + x * 60 + 2 * Math.sin(z * 31 + x * 19)) - k * 0.0025 + 0.006 * Math.abs(t * 2 - 1) ** 8, z])
                    }
                    const W = m + 1, B = (n + 1) * W, F = []
                    for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) {
                        const a = i * W + j, b = a + 1, c = a + W, d = c + 1
                        F.push([a, c, b], [b, c, d], [B + a, B + b, B + c], [B + b, B + d, B + c])
                    }
                    const rim = []
                    for (let j = 0; j < m; j++) rim.push(j)
                    for (let i = 0; i < n; i++) rim.push(i * W + m)
                    for (let j = m; j > 0; j--) rim.push(n * W + j)
                    for (let i = n; i > 0; i--) rim.push(i * W)
                    rim.forEach((a, i) => { const b = rim[(i + 1) % rim.length]; F.push([a, b, B + a], [b, B + b, B + a]) })
                    return Smooth({ input: Mesh({ vertices: P, triangles: F }), subdivisions: 0, minSharpAngle: 40 })
                produces: MESHES
              - op: ApplyMaterial
                with:
                    material:
                        asset: lining

    # seams of the shells: thread lines and the zipper at the bottom of the back
    shell_seams:
        part: stitching
        input:
            pipe:
              - expression: |
                    const R = assets.back_rows, out = [], pw = v => Math.sign(v) * Math.pow(Math.abs(v), 0.25)
                    // point on the shell section: a is the angle on the superellipse
                    const on = (r, a, sd) => {
                        const u = pw(Math.cos(a)), v = pw(Math.sin(a)), t = Math.abs(r[0] - r[2]) / 2
                        return [sd * (u * r[4] + 0.0004), (r[1] + r[3]) / 2, (r[0] + r[2]) / 2 - v * t - Math.max(0, v) * r[5] * (1 - u * u) - Math.max(0, v) * 0.0007]
                    }
                    const fine = Array.from(assets.lines({ rows: R, steps: 6 }), r => Array.from(r))
                    for (const sd of [-1, 1]) {
                        const k = 0.5
                        const rear = fine.filter(r => r[1] > 0.575 && r[1] < 0.949), side = fine.filter(r => r[1] > 0.53 && r[1] < 0.945)
                        const ang = Math.PI / 4 * 1.12
                        out.push(assets.stitches({ path: Data(rear.map(r => on(r, ang, sd))), normals: Data(rear.map(() => [sd * k, 0, -0.86])) }))
                        out.push(assets.stitches({ path: Data(side.map(r => on(r, -0.0035, sd))), normals: Data(side.map(() => [sd, 0, 0])) }))
                    }
                    // seat shell: a line round each front corner
                    const h = params.cushion_width / 2 - 0.006
                    const c = Array.from(assets.lines({ rows: [[-0.148, 0.4985], [-0.05, 0.4990], [0.05, 0.4995], [0.13, 0.505], [0.2, 0.5105], [0.232, 0.505], [0.248, 0.49], [0.252, 0.47], [0.246, 0.452]], steps: 6 }), r => Array.from(r))
                    for (const sd of [-1, 1]) out.push(assets.stitches({ path: Data(c.map(p => [sd * (h - 0.0008), p[1], p[0]])), normals: Data(c.map(() => [sd, 0, 0])) }))
                    return Group(out)
                produces: MESHES
              - op: ApplyMaterial
                with:
                    material:
                        asset: thread
    seat_welt:
        part: welt
        input:
            pipe:
              - expression: |
                    const h = params.cushion_width / 2 - 0.0045
                    return Group([-1, 1].map(s => Sweep({ input: Circle({ radius: 0.0032, resolution: 10 }), path: [[s * h, 0.5085, -0.152], [s * h, 0.5090, -0.05], [s * h, 0.5095, 0.05], [s * h, 0.5130, 0.118]], resolution: 10 })))
                produces: MESHES
              - op: ApplyMaterial
                with:
                    material:
                        asset: leather
              - op: TileMaterial
    lines:
        import: ./lib/spline.moon
    zipper:
        part: zipper
        input:
            pipe:
              - expression: |
                    const h = params.cushion_width / 2
                    const half = [[0, 0.4515, -0.2235], [0.06, 0.4520, -0.2225], [0.12, 0.4535, -0.2190], [0.165, 0.4570, -0.2140], [0.188, 0.4630, -0.2125],
                        [h - 0.020, 0.4740, -0.2140], [h - 0.0095, 0.4900, -0.2145], [h - 0.0035, 0.5150, -0.2145], [h - 0.0010, 0.5450, -0.2150], [h + 0.0003, 0.5760, -0.2165]]
                    const path = Array.from(assets.lines({ rows: [...half.slice(1).reverse().map(p => [-p[0], p[1], p[2]]), ...half], steps: 8 }), r => Array.from(r))
                    const c = [0, 0.51, -0.15]
                    const nor = path.map(p => { const v = [p[0] * 0.55, (p[1] - c[1]) * (p[1] < 0.5 ? 0.6 : 0), -0.075]; const l = Math.hypot(...v); return v.map(a => a / l) })
                    const tape = Sweep({ input: Circle({ radius: 0.0030, resolution: 10 }), path })
                    const teeth = assets.stitches({ path: Data(path), normals: Data(nor), pitch: 0.0022, length: 0.0013, width: 0.0044, height: 0.0038 })
                    const pull = s => Transform({ input: RoundedBox({ size: [0.013, 0.006, 0.005], radius: 0.002, resolution: 4 }), rotate: [0, 0, s * 6], translate: [s * 0.0105, 0.4505, -0.2265] })
                    return Group([tape, teeth, pull(-1), pull(1)])
                produces: MESHES
              - op: ApplyMaterial
                with:
                    material:
                        asset: satin_plastic

    # ── ARMRESTS ── one side at +X, mirrored for the other
    arm_frame:
        expression: |
            const o = params.width / 2 - 0.0001, i = o - 0.0644
            // [outer z, y, inner z, y, x min, x max]: from the rear tip over the top and down the front post
            const loop = [
                [-0.225, 0.6585, -0.212, 0.6430, i + 0.002, o - 0.036], [-0.2185, 0.6645, -0.206, 0.6485, i + 0.001, o - 0.023], [-0.209, 0.6725, -0.197, 0.6565, i, o - 0.012],
                [-0.190, 0.6880, -0.180, 0.6710, i, o - 0.005], [-0.163, 0.7050, -0.157, 0.6880, i, o - 0.003],
                [-0.120, 0.7105, -0.119, 0.6930, i, o - 0.003], [0.000, 0.7125, 0.000, 0.6950, i, o - 0.002],
                [0.100, 0.7105, 0.098, 0.6925, i, o - 0.001], [0.155, 0.7050, 0.148, 0.6865, i, o - 0.0005],
                [0.190, 0.6890, 0.173, 0.6730, i, o], [0.2075, 0.6620, 0.184, 0.6540, i, o],
                [0.2065, 0.6280, 0.183, 0.6300, i, o - 0.001], [0.190, 0.5950, 0.167, 0.6000, i, o - 0.004],
                [0.158, 0.5450, 0.135, 0.5490, i, o - 0.012], [0.127, 0.4970, 0.103, 0.5030, i, o - 0.022],
                [0.110, 0.4735, 0.087, 0.4760, i, o - 0.029],
            ]
            const band = assets.bar({ stations: loop, power: 7, end_round: 0.003, steps: 7, around: 48, tile: 0.05 })
            // flat L-shaped plate that carries the bolts
            const plate = Path({ d: `M 0.098 0.470 L 0.060 0.4675 L -0.094 0.4600 L -0.150 0.4640 Q -0.183 0.4680 -0.189 0.4980
                L -0.2015 0.6440 L -0.203 0.6560 L -0.180 0.6800 L -0.160 0.6920 L -0.150 0.6920 Q -0.1625 0.6850 -0.1605 0.6700
                L -0.1480 0.5450 Q -0.1450 0.5120 -0.1150 0.5020 L -0.020 0.4985 L 0.060 0.5020 L 0.106 0.5080 Z`, resolution: 10 })
            const t = 0.019
            // Extrude maps 2D x to X and 2D y to Z; stand it up so that x runs along Z and y along Y
            const solid = Chamfer({ input: Extrude({ input: plate, height: t }), distance: 0.0022, minSharpAngle: 50 })
            const panel = Transform({ input: Smooth({ input: solid, subdivisions: 0, minSharpAngle: 35 }), rotate: [-90, -90, 0], translate: [i, 0, 0] })
            const bolts = [[-0.182, 0.643], [-0.1735, 0.560], [-0.097, 0.4805], [0.060, 0.4855]].map(([z, y]) => {
                const cap = Revolve({ input: Polygon({ points: [[0, -0.002], [0.0110, -0.002], [0.0110, 0.0018], [0.0103, 0.0025], [0.0092, 0.0025], [0.0088, 0.0021], [0.0050, 0.0029], [0, 0.0031]] }), resolution: 32 })
                return Transform({ input: cap, rotate: [0, 0, -90], translate: [i + t, y, z] })
            })
            return Group([
                ApplyMaterial({ input: band, material: assets.plastic }),
                TileMaterial(ApplyMaterial({ input: Group([panel, ...bolts]), material: assets.plastic })),
            ])
        produces: MESHES
    arm_pad:
        expression: |
            const o = params.width / 2 - 0.0001, i = o - 0.0644
            const rows = [
                [-0.170, 0.7120, -0.170, 0.7020, i + 0.004, o - 0.007], [-0.158, 0.7180, -0.158, 0.7035, i + 0.001, o - 0.004],
                [-0.130, 0.7255, -0.130, 0.7060, i - 0.001, o - 0.002], [-0.080, 0.7310, -0.080, 0.7080, i - 0.001, o - 0.001],
                [0.000, 0.7345, 0.000, 0.7090, i - 0.001, o], [0.080, 0.7320, 0.080, 0.7080, i - 0.001, o],
                [0.130, 0.7265, 0.126, 0.7035, i - 0.001, o], [0.172, 0.7140, 0.162, 0.6940, i - 0.001, o],
                [0.198, 0.6985, 0.186, 0.6815, i, o - 0.001], [0.2115, 0.6830, 0.200, 0.6700, i + 0.002, o - 0.003],
            ]
            return ApplyMaterial({ input: assets.bar({ stations: rows, power: 2.9, end_round: 0.006, steps: 7, around: 56, tile: 0.08 }), material: assets.leather })
        produces: MESHES
    arm:
        part: armrest
        input:
            group:
              - asset: arm_frame
              - asset: arm_pad
    arms:
        group:
          - asset: arm
          - op: Mirror
            with:
                normal: [1, 0, 0]
            input:
                asset: arm

    # ── TILT MECHANISM ──
    mechanism:
        part: tilt_mechanism
        input:
            pipe:
              - expression: |
                    // folded side plates, seen from the side: 2D x = z, 2D y = y
                    const side = Path({ d: `M 0.112 0.4270 L 0.106 0.4130 Q 0.103 0.4080 0.096 0.4090 L 0.086 0.4100 Q 0.070 0.4070 0.062 0.3920 L 0.056 0.3780
                        Q 0.053 0.3710 0.044 0.3705 L -0.034 0.3680 Q -0.042 0.3680 -0.044 0.3760 L -0.048 0.3880 Q -0.056 0.3990 -0.070 0.4020 L -0.082 0.4040 Q -0.090 0.4060 -0.092 0.4270 Z`, resolution: 8 })
                    const plate = x => Transform({ input: Extrude({ input: side, height: 0.0035 }), rotate: [-90, -90, 0], translate: [x, 0, 0] })
                    const pan = Transform({ input: RoundedBox({ size: [0.084, 0.048, 0.106], radius: 0.007, resolution: 6 }), translate: [0, 0.392, 0.004] })
                    const deck = Transform({ input: RoundedBox({ size: [0.150, 0.006, 0.190], radius: 0.002, resolution: 3 }), translate: [0, 0.4185, 0.010] })
                    const front = Transform({ input: RoundedBox({ size: [0.058, 0.030, 0.060], radius: 0.006, resolution: 5 }), rotate: [-8, 0, 0], translate: [0, 0.405, 0.076] })
                    const neck = Revolve({ input: Polygon({ points: [[0, 0.3425], [0.0165, 0.3425], [0.0170, 0.3432], [0.0170, 0.3505], [0.0162, 0.3512], [0.0165, 0.3545], [0.0210, 0.3600], [0.0265, 0.3645], [0.0290, 0.3700], [0.0290, 0.3760], [0, 0.3760]] }), resolution: 48 })
                    const feet = [[0.062, 0.118], [-0.062, 0.118], [0.062, -0.098], [-0.062, -0.098]].map(([x, z]) => Transform({ input: Revolve({ input: Polygon({ points: [[0, 0], [0.0060, 0], [0.0070, 0.0010], [0.0080, 0.0120], [0, 0.0120]] }), resolution: 40 }), translate: [x, 0.4110, z] }))
                    return Group([plate(0.0440), plate(-0.0475), pan, deck, front, neck, ...feet])
                produces: MESHES
              - op: Smooth
                with:
                    subdivisions: 0
                    minSharpAngle: 32
              - op: ApplyMaterial
                with:
                    material:
                        asset: painted_steel
    mechanism_pins:
        part: mechanism_pins
        input:
            pipe:
              - expression: |
                    const ring = Revolve({ input: Polygon({ points: [[0.0025, 0], [0.0052, 0], [0.0052, 0.0022], [0.0045, 0.0030], [0.0034, 0.0030], [0.0025, 0.0014]] }), resolution: 28 })
                    const core = Cylinder({ radiusLow: 0.0027, height: 0.0018, resolution: 20 })
                    const one = Group([ring, core])
                    return Group([[1, 0.0215], [1, -0.0215], [-1, 0.0215]].map(([s, z]) => Transform({ input: one, rotate: [0, 0, -90 * s], translate: [s * 0.0474, 0.3885, z] })))
                produces: MESHES
              - op: ApplyMaterial
                with:
                    material:
                        asset: zinc

    # ── TENSION KNOB ── ribbed cap on a round neck, tilted forward
    knob:
        part: tension_knob
        input:
            pipe:
              - expression: |
                    const neck = Cylinder({ radiusLow: 0.0268, radiusHigh: 0.0255, height: 0.075, resolution: 56, anchor: [0.5, 0, 0.5] })
                    const n = 44, pts = []
                    for (let i = 0; i < n; i++) for (const [f, r] of [[0, 0.0300], [0.22, 0.0313], [0.62, 0.0313], [0.84, 0.0300]]) {
                        const a = (i + f) / n * 2 * Math.PI
                        pts.push([Math.cos(a) * r, Math.sin(a) * r])
                    }
                    const ribs = Extrude({ input: Polygon({ points: pts }), height: 0.037 })
                    const lower = Revolve({ input: Polygon({ points: [[0, 0], [0.0265, 0], [0.0290, 0.0009], [0.0308, 0.0030], [0.0315, 0.0065], [0, 0.0065]] }), resolution: 64 })
                    const rim = Revolve({ input: Polygon({ points: [[0.0262, 0], [0.0315, 0], [0.0318, 0.0008], [0.0318, 0.0030], [0.0310, 0.0040], [0.0262, 0.0040]] }), resolution: 64 })
                    return Transform({ input: Group([
                        Transform({ input: neck, translate: [0, 0.030, 0] }), Transform({ input: ribs, translate: [0, 0.006, 0] }),
                        lower, Transform({ input: rim, translate: [0, 0.0425, 0] })]), rotate: [-8, 0, 0], translate: [0, 0.3010, 0.0905] })
                produces: MESHES
              - op: Smooth
                with:
                    subdivisions: 0
                    minSharpAngle: 30
              - op: ApplyMaterial
                with:
                    material:
                        asset: satin_plastic

    # ── HEIGHT LEVER ── bent rod and paddle on the chair's right (-X)
    lever_reach:
        expression: |
            -0.212
    lever_rod:
        part: lever_rod
        input:
            pipe:
              - expression: |
                    const x = assets.lever_reach, r = 0.013, y = 0.3895
                    // straight out of the mechanism, a round bend, then down to the handle
                    const bend = Array.from({ length: 9 }, (_, i) => { const a = i / 8 * 1.5; return [x + r - r * Math.sin(a), y - r + r * Math.cos(a), -0.0265] })
                    const line = [[-0.030, y, -0.0265], [-0.110, y, -0.0265], ...bend, [x - 0.004, 0.3380, -0.0270]]
                    return Sweep({ input: Circle({ radius: 0.0036, resolution: 16 }), path: line })
                produces: MESHES
              - op: ApplyMaterial
                with:
                    material:
                        asset: painted_steel
    lever_handle:
        part: lever_handle
        input:
            pipe:
              - expression: |
                    const x = assets.lever_reach - 0.004
                    // [front z, y, rear z, y, x min, x max] from the collar to the tip
                    const rows = [
                        [-0.0190, 0.3500, -0.0350, 0.3500, -0.0085, 0.0085], [-0.0190, 0.3440, -0.0350, 0.3440, -0.0088, 0.0088], [-0.0205, 0.3360, -0.0345, 0.3360, -0.0076, 0.0078],
                        [-0.0250, 0.3220, -0.0385, 0.3215, -0.0088, 0.0098], [-0.0315, 0.3080, -0.0450, 0.3065, -0.0118, 0.0135], [-0.0375, 0.2960, -0.0505, 0.2930, -0.0118, 0.0168],
                        [-0.0415, 0.2850, -0.0545, 0.2820, -0.0135, 0.0170], [-0.0425, 0.2750, -0.0560, 0.2740, -0.0160, 0.0140], [-0.0410, 0.2670, -0.0535, 0.2670, -0.0130, 0.0070],
                    ].map(r => [r[0], r[1], r[2], r[3], r[4] + x, r[5] + x])
                    return assets.bar({ stations: rows, power: 2.8, end_round: 0.0035, steps: 7, around: 40, tile: 0.05 })
                produces: MESHES
              - op: ApplyMaterial
                with:
                    material:
                        asset: satin_plastic

    # ── COLUMN ── fixed cover on the base, sliding cover and piston
    column_cover:
        part: column_cover
        input:
            pipe:
              - op: Polygon
                with:
                    points: [[0.0285, 0.1180], [0.0376, 0.1180], [0.0376, 0.1230], [0.0357, 0.2310], [0.0352, 0.2318], [0.0326, 0.2318], [0.0322, 0.2300], [0.0318, 0.2280], [0.0285, 0.2280]]
              - op: Revolve
                with:
                    resolution: 96
              - op: ApplyMaterial
                with:
                    material:
                        asset: plastic
              - op: TileMaterial
    sliding_cover:
        part: sliding_cover
        input:
            pipe:
              - expression: |
                    const s = params.seat_lift
                    return Revolve({ input: Polygon({ points: [[0.0134, 0.2150 + Math.min(0, s)], [0.0300, 0.2150 + Math.min(0, s)], [0.0300, 0.2325], [0.0285, 0.2330], [0.0270, 0.3270 + s], [0.0262, 0.3280 + s], [0.0134, 0.3280 + s]] }), resolution: 96 })
                produces: MESHES
              - op: ApplyMaterial
                with:
                    material:
                        asset: plastic
              - op: TileMaterial
    piston:
        part: piston
        input:
            pipe:
              - op: Cylinder
                with:
                    radiusLow: 0.0140
                    height: 0.035
                    resolution: 64
                    anchor: [0.5, 0, 0.5]
              - op: Transform
                with:
                    translate: [0, 0.3150, 0]
              - op: ApplyMaterial
                with:
                    material:
                        asset: chrome

    # ── BASE ── hub, legs and casters
    hub:
        part: base_hub
        input:
            pipe:
              - op: Polygon
                with:
                    points: [[0, 0.0440], [0.0130, 0.0440], [0.0140, 0.0450], [0.0140, 0.0520], [0.0360, 0.0520], [0.0395, 0.0550], [0.0420, 0.0800], [0.0430, 0.1030], [0.0425, 0.1100], [0.0408, 0.1155], [0.0385, 0.1190], [0.0370, 0.1200], [0, 0.1200]]
              - op: Revolve
                with:
                    resolution: 96
              - op: ApplyMaterial
                with:
                    material:
                        asset: plastic
              - op: TileMaterial
    leg:
        part: base_leg
        input:
            pipe:
              - expression: |
                    const R = params.base_radius, tip = R + 0.0095
                    // [top z, y, bottom z, y, x min, x max], drafted so that the top is slimmer
                    const rows = [[0.022, 0.1165, 0.022, 0.0525, 0.040], [0.040, 0.1160, 0.040, 0.0530, 0.0335], [0.060, 0.1135, 0.060, 0.0540, 0.0285], [0.100, 0.1095, 0.100, 0.0555, 0.0255],
                        [R * 0.62, 0.1035, R * 0.62, 0.0575, 0.0225], [R * 0.86, 0.0975, R * 0.86, 0.0592, 0.0205], [R - 0.003, 0.0940, R - 0.003, 0.0600, 0.0195], [tip, 0.0915, tip, 0.0602, 0.0188]]
                    const g = assets.bar({ stations: rows.map(r => [r[0], r[1], r[2], r[3], -r[4], r[4]]), power: 5, end_round: 0.0095, steps: 8, around: 56, tile: 0.05 })
                    // draft: pull the upper half together
                    const m = g.meshes[0], V = Array.from(m.vertices, v => Array.from(v))
                    const out = V.map(([x, y, z]) => [x * (1.04 - 0.30 * Math.max(0, Math.min(1, (y - 0.055) / (0.112 - 0.075 * z - 0.055)))  * Math.min(1, z / 0.08)), y, z])
                    return Mesh({ vertices: out, triangles: m.triangles, normals: m.normals, materialUVs: m.materialUVs })
                produces: MESHES
              - op: ApplyMaterial
                with:
                    material:
                        asset: plastic
    dressed_caster:
        part: caster
        input:
            use:
                asset: caster
            with:
                fork_material:
                    asset: plastic
                wheel_material:
                    asset: satin_plastic
    base:
        expression: |
            const n = params.leg_count, out = [assets.hub]
            for (let i = 0; i < n; i++) {
                const a = params.base_yaw + i * 360 / n, t = a * Math.PI / 180
                out.push(Transform({ input: assets.leg, rotate: [0, a, 0] }))
                out.push(Transform({ input: assets.dressed_caster, rotate: [0, params.caster_swivel, 0], translate: [Math.sin(t) * params.base_radius, 0, Math.cos(t) * params.base_radius] }))
            }
            return Group(out)
        produces: MESHES

render:
    group:
      - asset: base
      - asset: column_cover
      - asset: sliding_cover
      - op: Transform
        with:
            translate:
                expression: |
                    [0, params.seat_lift, 0]
        input:
            group:
              - asset: piston
              - asset: mechanism
              - asset: mechanism_pins
              - asset: knob
              - asset: lever_rod
              - asset: lever_handle
              - asset: seat_shell
              - asset: seat_lining
              - asset: seat_cushion
              - asset: front_roll
              - asset: back_shell
              - asset: back_cushion
              - asset: headrest
              - asset: shell_seams
              - asset: seat_welt
              - asset: zipper
              - asset: arms
