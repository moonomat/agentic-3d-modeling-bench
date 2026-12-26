moon: "1.0"
doc: |
    Spoked motorcycle rear wheel: block-tread tyre, chromed steel rim, 36 laced spokes,
    cast aluminium drum hub, 38-tooth sprocket on four studs, valve and spoke balance weight.
    Everything is built around the axle in a wheel frame (Y = axle, sprocket side = +Y, wheel
    angle t turns X towards -Z) and is posed once at the end. Meters. Profile tables
    are in millimetres, as [radius, height along the axle].
params:
    center:
        default: [0.00472, -0.0005, 0]
        doc: Position of the axle reference point in the scene.
        kind: position
        category: Placement
    axle_rotation:
        default: [88.177, -0.882, 0.028]
        doc: Rotation that turns the axle (Y) to its direction in the scene.
        kind: rotation
        category: Placement
    mid_plane:
        default: -0.030
        doc: Height of the rim centre plane along the axle.
        unit: m
        category: Placement
    tread_pitches:
        default: 46
        doc: Number of tread blocks around the tyre.
        category: Tyre
        min: 20
        max: 70
        step: 1
    tread_phase:
        default: 3.09
        doc: Wheel angle of the first shoulder block on the drum side.
        unit: deg
        category: Tyre
    tyre_center_radius:
        default: 0.275
        doc: Radius of the centre of the tyre cross-section.
        unit: m
        category: Tyre
    tyre_section_scale:
        default: 1
        doc: Scale of the tyre cross-section about its centre.
        category: Tyre
        min: 0.95
        max: 1.1
        step: 0.01
    tyre_offset:
        default: 0.0007
        doc: Sideways offset of the tyre from the rim centre plane.
        unit: m
        category: Tyre
    zigzag_depth:
        default: 0.0029
        doc: Depth of the zigzag tread grooves on their long segments.
        unit: m
        category: Tyre
        min: 0
        max: 0.004
    centre_groove_depth:
        default: 0.0014
        doc: Depth of the groove along the crown.
        unit: m
        category: Tyre
        min: 0
        max: 0.003
    shoulder_groove_depth:
        default: 1
        doc: Depth of the shoulder grooves as a fraction of the measured depth.
        unit: fraction
        category: Tyre
        min: 0
        max: 1
    spoke_groups:
        default: 9
        doc: Number of groups of four spokes.
        category: Spokes
        min: 4
        max: 12
        step: 1
    spoke_radius:
        default: 0.0019
        doc: Radius of the spoke wire.
        unit: m
        category: Spokes
        min: 0.001
        max: 0.003
    hole_circle:
        default: 0.0955
        doc: Radius of the spoke hole circle in the hub flanges.
        unit: m
        category: Spokes
    nipple_circle:
        default: 0.212
        doc: Radius at which the spoke nipples are placed.
        unit: m
        category: Spokes
    teeth:
        default: 38
        doc: Number of sprocket teeth.
        category: Sprocket
        min: 24
        max: 60
        step: 1
    tooth_phase:
        default: -2.5
        doc: Wheel angle of the first tooth tip.
        unit: deg
        category: Sprocket
    root_radius:
        default: 0.0916
        doc: Radius at the bottom of the tooth gaps.
        unit: m
        category: Sprocket
    tip_radius:
        default: 0.1
        doc: Radius at the tooth tips.
        unit: m
        category: Sprocket
    lightening_radius:
        default: 0.0159
        doc: Radius of the eight lightening holes.
        unit: m
        category: Sprocket
        min: 0.005
        max: 0.017
    lightening_circle:
        default: 0.065
        doc: Radius of the circle on which the lightening holes lie.
        unit: m
        category: Sprocket
    lightening_offset:
        default: 27
        doc: Angle between each stud and the lightening holes on its two sides.
        unit: deg
        category: Sprocket
    studs:
        default: 4
        doc: Number of sprocket studs, and of the ribs and pads that carry them.
        category: Hub
        min: 3
        max: 6
        step: 1
    stud_phase:
        default: 56.7
        doc: Wheel angle of the first stud.
        unit: deg
        category: Hub
    stud_circle:
        default: 0.053
        doc: Radius of the stud circle.
        unit: m
        category: Hub
    rib_width:
        default: 0.0048
        doc: Thickness of the ribs inside the drum.
        unit: m
        category: Hub
    axle_bore:
        default: 0.0084
        doc: Radius of the axle bore.
        unit: m
        category: Hub
    valve_angle:
        default: 206.9
        doc: Wheel angle of the valve.
        unit: deg
        category: Details
    weight_group:
        default: 6
        doc: Spoke group that carries the balance weight.
        category: Details
        min: 0
        max: 8
        step: 1

assets:
    # ── MATERIALS ── procedural noise textures; mirrored so that they tile without a seam.
    surface:
        doc: |
            A worn surface: two colours (linear RGB) mixed by noise, with matching roughness.
        params:
            low: [0.1, 0.1, 0.1]
            high: [0.2, 0.2, 0.2]
            rough_low: 0.4
            rough_high: 0.6
            metal: 1
            seed: 1
            scale: 6
            size: 0.08
            bias: 0.5
        render:
            expression: |
                const n = 256
                const idx = Data(Array.from({ length: 2 * n }, (_, i) => i < n ? i : 2 * n - 1 - i))
                const mirror = f => Gather({ input: Gather({ input: f, indices: idx, axis: 0 }), indices: idx, axis: 1 })
                const big = Noise({ shape: [n, n], seed: params.seed, scale: params.scale, type: "fbm", octaves: 5 })
                const fine = Noise({ shape: [n, n], seed: params.seed + 50, scale: 60, type: "fbm", octaves: 2 })
                const t = mirror(Smoothstep({ input: big * 0.8 + fine * 0.2, edge0: params.bias - 0.3, edge1: params.bias + 0.3 }))
                const g = mirror(fine)
                const ch = k => (t * (params.high[k] - params.low[k]) + params.low[k]) * (g * 0.24 + 0.88)
                const rough = t * (params.rough_high - params.rough_low) + params.rough_low
                return Material({
                    color: Image({ input: StackAxis({ input: [ch(0), ch(1), ch(2)], axis: 2 }), transfer: "srgb" }),
                    roughness: Image(rough),
                    metallicFactor: params.metal,
                    metallic: Image(t * 0 + 1),
                    textureSizeInMeters: params.size,
                })
            produces: MATERIAL
    cast_aluminium:
        use:
            asset: surface
        with:
            low: [0.19, 0.165, 0.13]
            high: [0.31, 0.283, 0.242]
            rough_low: 0.58
            rough_high: 0.45
            metal: 0.8
            seed: 11
    chrome:
        use:
            asset: surface
        with:
            low: [0.30, 0.27, 0.22]
            high: [0.47, 0.465, 0.435]
            rough_low: 0.44
            rough_high: 0.3
            seed: 21
            bias: 0.4
    spoke_steel:
        use:
            asset: surface
        with:
            low: [0.105, 0.064, 0.037]
            high: [0.16, 0.139, 0.1]
            rough_low: 0.68
            rough_high: 0.5
            metal: 0.7
            seed: 31
            scale: 4
    oily_steel:
        use:
            asset: surface
        with:
            low: [0.088, 0.066, 0.044]
            high: [0.15, 0.122, 0.09]
            rough_low: 0.58
            rough_high: 0.44
            metal: 0.75
            seed: 41
    nipple_plating:
        op: Material
        with:
            color: [0.22, 0.195, 0.145]
            roughness: 0.42
            metallic: 0.9
    greasy_steel:
        op: Material
        with:
            color: [0.045, 0.037, 0.025]
            roughness: 0.36
            metallic: 0.5
    sleeve_steel:
        op: Material
        with:
            color: [0.13, 0.118, 0.092]
            roughness: 0.5
            metallic: 0.75
    seal_rubber:
        op: Material
        with:
            color: [0.028, 0.026, 0.023]
            roughness: 0.6
    lead:
        op: Material
        with:
            color: [0.17, 0.16, 0.142]
            roughness: 0.55
            metallic: 0.8
    brass:
        op: Material
        with:
            color: [0.25, 0.215, 0.155]
            roughness: 0.48
            metallic: 0.9

    # Dusty rubber. The texture covers one tread pitch by the whole section, so that
    # the dust can settle in the same grooves the tyre geometry cuts.
    rubber:
        expression: |
            const h = 1024, w = 256, s = assets.tread
            const half = Noise({ shape: [h, h], seed: 5, scale: 36, type: "fbm", octaves: 5 })
            const col = Data(Array.from({ length: w }, (_, i) => i < w / 2 ? i : w - 1 - i))
            const noise = Gather({ input: half, indices: col, axis: 1 })
            const psi = Reshape({ input: Range({ count: h, start: -s.end, step: 2 * s.end / (h - 1) }), newShape: [h, 1] })
            const u = Reshape({ input: Range({ count: w, start: -0.5, step: 1 / w }), newShape: [1, w] })
            const phi = Abs(psi)
            const front = Step({ input: psi, edge: 0 })
            const g = Abs(u) * (front * -1 + 1) + (Abs(u) * -1 + 0.5) * front
            const band = (d, a, b) => Smoothstep({ input: Abs(d), edge0: a, edge1: b }) * -1 + 1
            const z = Clamp({ input: (g - s.z0) / (s.z1 - s.z0), min: 0, max: 1 }) * (s.zLong - s.zShort) + s.zShort
            const e1 = g / 0.5 * (s.edge1[1] - s.edge1[0]) + s.edge1[0]
            const e2 = g / s.block * (s.edge2[1] - s.edge2[0]) + s.edge2[0]
            const chevron = Smoothstep({ input: phi - e1, edge0: -0.6, edge1: 0.8 }) * (Smoothstep({ input: phi - e2, edge0: -0.6, edge1: 0.6 }) * -1 + 1)
            const gap = Smoothstep({ input: g, edge0: s.block - 0.01, edge1: s.wall + 0.01 }) * Smoothstep({ input: phi, edge0: 60, edge1: 64 }) * (Smoothstep({ input: phi, edge0: 78, edge1: 90 }) * -1 + 1)
            const groove = Clamp({ input: band(phi - z, 2, 4.5) + band(phi, 2, 6) + chevron + gap, min: 0, max: 1 })
            const dust = Clamp({ input: groove * 0.75 + Smoothstep({ input: phi, edge0: 116, edge1: 139 }) * 0.45 + noise * 0.2, min: 0, max: 1 })
            const mix = (a, b) => (dust * (b - a) + a) * (noise * 0.3 + 0.85)
            return Material({
                color: Image({ input: StackAxis({ input: [mix(0.036, 0.090), mix(0.034, 0.071), mix(0.029, 0.048)], axis: 2 }), transfer: "srgb" }),
                roughness: Image(dust * 0.3 + 0.5),
                metallic: Image(dust * 0),
            })
        produces: MATERIAL

    # ── TYRE ──
    # Tread layout on one side of the crown. Angles are section angles in degrees from
    # the crown; positions along the tread are fractions of a pitch from the block centre.
    tread:
        value:
            end: 141          # section angle of the bead
            zShort: 24.5      # zigzag groove: angle of its short segment ...
            zLong: 35.5       # ... and of its long segment
            z0: 0.115         # half length of the short segment
            z1: 0.205         # where the long segment starts
            edge1: [49.5, 61]     # tread edge at the block centre and between blocks
            edge2: [57.5, 65.5]   # shoulder block edge at its tip and at its corner
            block: 0.365      # half length of a shoulder block
            wall: 0.385       # foot of the block's side wall
            # Section radius (mm) every 4 degrees, from the crown to the bead
            section: [40.0, 40.05, 40.2, 40.55, 41.05, 41.6, 42.3, 42.95, 43.7, 44.8, 45.95, 47.1,
                48.2, 48.9, 49.4, 49.95, 50.75, 51.7, 52.5, 52.0, 50.2, 49.0, 48.35, 47.7, 47.2, 46.6,
                46.1, 45.65, 45.3, 45.15, 45.15, 45.25, 45.3, 45.0, 43.2, 43.0]
            # Section radius (mm) of the shoulder groove floor every 4 degrees from 48
            floor: [43.3, 43.5, 43.9, 44.4, 45.1, 45.8, 46.5, 47.1, 47.6, 47.9, 48.35, 49, 50]
    tyre:
        pipe:
          - expression: |
                const s = assets.tread, k = params.tyre_section_scale / 1000
                const at = (table, x) => {
                    const c = Math.max(0, Math.min(table.length - 1.0001, x)), i = Math.floor(c)
                    return table[i] + (table[i + 1] - table[i]) * (c - i)
                }
                const section = [...s.section], floors = [...s.floor]
                const base = a => at(section, a / 4)
                const floor = a => {
                    const b = base(a)
                    return b - Math.max(0, b - at(floors, (a - 48) / 4)) * params.shoulder_groove_depth
                }
                // One side of the section at pitch position g: [section angle, radius in mm]
                const side = g => {
                    const t = Math.max(0, Math.min(1, (g - s.z0) / (s.z1 - s.z0)))
                    const z = s.zShort + (s.zLong - s.zShort) * t
                    const dz = params.zigzag_depth * 1000 * (0.62 + 0.38 * t), dc = params.centre_groove_depth * 1000
                    const e1 = s.edge1[0] + (s.edge1[1] - s.edge1[0]) * g / 0.5
                    const e2 = s.edge2[0] + (s.edge2[1] - s.edge2[0]) * g / s.block
                    const w = Math.max(0, Math.min(1, (g - s.block) / (s.wall - s.block)))
                    const block = (a, d) => [a, (base(a) - d) * (1 - w) + floor(a) * w]
                    const m = (z + 4 + e1 - 1.2) / 2
                    return [
                        [2.5, base(2.5) - dc * 0.8], [6, base(6)], [10, base(10)], [15, base(15)],
                        [z - 4.2, base(z - 4.2)], [z - 3.4, base(z - 3.4) - 0.25], [z - 1.7, base(z - 1.7) - dz],
                        [z + 1.7, base(z + 1.7) - dz], [z + 3.4, base(z + 3.4) - 0.25], [z + 4.2, base(z + 4.2)],
                        [m, base(m)], [e1 - 1.2, base(e1 - 1.2)], [e1, base(e1) - 0.35], [e1 + 1.2, floor(e1 + 1.2)],
                        [e2 - 1, floor(e2 - 1)], block(e2, 0.35), block(e2 + 1.2, 0), block((e2 + 74) / 2, 0),
                        ...[72, 74, 76, 78, 80, 82, 85, 88, 92, 96, 100, 106, 112, 118, 124, 128, 132, 136, s.end].map(a => block(a, 0)),
                    ]
                }
                // Closing side, hidden in the rim well: [height, radius] in mm from the rim plane
                const inner = [[27, 234], [23, 230.4], [17, 229.2], [11.5, 226.6], [6.5, 223.8], [0.5, 222.6]].map(([y, r]) => {
                    const d = r - params.tyre_center_radius * 1000
                    return [Math.atan2(y, d) * 180 / Math.PI, Math.hypot(y, d)]
                })
                const mirror = list => list.map(([a, r]) => [-a, r]).reverse()
                // Stations along half a pitch. Corners of the pattern are doubled, and so are
                // the crease rows of a side, so that the shading breaks sharply there.
                const corner = [0, 0.115, 0.135, 0.205, 0.295, 0.365, 0.385]
                const half = [0, 0.06, 0.115, 0.135, 0.17, 0.205, 0.25, 0.295, 0.33, 0.365, 0.385, 0.44, 0.5]
                const twice = (list, test) => list.flatMap(x => test(x) ? [x, x] : [x])
                const cols = twice([...half.slice(1).map(x => -x).reverse(), ...half], x => corner.includes(Math.abs(x)))
                const crease = [1, 5, 6, 7, 8, 12, 13, 14, 15]
                const sharp = list => list.flatMap((p, i) => crease.includes(i) ? [p, p] : [p])
                const R = [], H = [], V = [], nr = sharp(side(0)).length * 2 + 1 + inner.length * 2 + 1
                for (const c of cols) {
                    // The sprocket side is shifted by half a pitch against the drum side.
                    const g = Math.abs(c)
                    const outer = [...mirror(sharp(side(g))), [0, base(0) - params.centre_groove_depth * 1000], ...sharp(side(0.5 - g))]
                    const ring = [...outer, ...inner, ...mirror(inner), outer[0]]
                    for (const [a, r] of ring) {
                        const q = a * Math.PI / 180
                        R.push(params.tyre_center_radius + r * k * Math.cos(q))
                        H.push(params.mid_plane + params.tyre_offset + r * k * Math.sin(q))
                        V.push(0.5 + a / (2 * s.end))
                    }
                }
                // Each pitch is a strip of its own; it meets the next one at a doubled corner.
                const n = params.tread_pitches, nc = cols.length, step = 2 * Math.PI / n
                const total = n * nc
                const pick = [], ang = [], us = []
                for (let i = 0; i < total; i++) {
                    const p = Math.floor(i / nc), c = i - p * nc
                    pick.push(c)
                    ang.push(params.tread_phase * Math.PI / 180 + (p + cols[c]) * step)
                    us.push(p + cols[c] + 0.5)
                }
                const grid = list => Gather({ input: Reshape({ input: Data(list), newShape: [nc, nr] }), indices: Data(pick), axis: 0 })
                const r = grid(R), y = grid(H), v = grid(V)
                const a = Reshape({ input: Data(ang), newShape: [total, 1] })
                const u = v * 0 + Reshape({ input: Data(us), newShape: [total, 1] })
                const flat = (list, d) => Reshape({ input: StackAxis({ input: list, axis: 2 }), newShape: [total * nr, d] })
                // Two triangles per grid cell, leaving out the cells between doubled rows and columns
                const ringA = [...mirror(sharp(side(0.1))), [0, 0], ...sharp(side(0.4)), ...inner, ...mirror(inner), [-s.end, 0]]
                const colCells = [], rowCells = []
                for (let j = 0; j < nr - 1; j++) if (ringA[j][0] !== ringA[j + 1][0]) rowCells.push(j)
                for (let i = 0; i < total - 1; i++) if (i % nc < nc - 1 && cols[i % nc] !== cols[i % nc + 1]) colCells.push(i)
                const i0 = Reshape({ input: Data(colCells), newShape: [colCells.length, 1] }) * nr + Reshape({ input: Data(rowCells), newShape: [1, rowCells.length] })
                const cells = colCells.length * rowCells.length
                const tri = (p, q, t) => Reshape({ input: StackAxis({ input: [i0 + p, i0 + q, i0 + t], axis: 2 }), newShape: [cells, 3] })
                const quads = Reshape({ input: StackAxis({ input: [tri(0, 1, nr), tri(1, nr + 1, nr)], axis: 1 }), newShape: [cells * 2, 3] })
                const shape = { vertices: flat([r * Cos(a), y, r * Sin(a) * -1], 3), triangles: quads }
                // Doubled vertices share one normal again wherever the surface is smooth
                const colTwin = [], rowTwin = []
                for (let i = 0; i < total; i++) {
                    const c = i % nc
                    colTwin.push(c === 0 ? (i + total - 1) % total : c === nc - 1 ? (i + 1) % total
                        : cols[c] === cols[c + 1] ? i + 1 : cols[c] === cols[c - 1] ? i - 1 : i)
                }
                for (let j = 0; j < nr; j++) rowTwin.push(j < nr - 1 && ringA[j][0] === ringA[j + 1][0] ? j + 1
                    : j > 0 && ringA[j][0] === ringA[j - 1][0] ? j - 1 : j)
                const unit = t => t / Reshape({ input: Norm({ input: t, axis: 2 }) + 1e-12, newShape: [total, nr, 1] })
                const blend = (t, twin, axis) => {
                    const o = Gather({ input: t, indices: Data(twin), axis })
                    const same = Step({ input: Reshape({ input: Sum({ input: t * o, axis: 2 }), newShape: [total, nr, 1] }), edge: 0.85 })
                    return unit(t + o * same)
                }
                const raw = unit(Reshape({ input: Mesh(shape).meshes[0].normals, newShape: [total, nr, 3] }))
                const normals = Reshape({ input: blend(blend(raw, colTwin, 0), rowTwin, 1), newShape: [total * nr, 3] })
                return Mesh({ ...shape, normals, materialUVs: flat([u, v], 2) })
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: rubber
          - part: tyre

    # ── SHARED HELPERS ──
    lathe:
        doc: |
            A solid turned around the axle from a table of [radius, height] in millimetres.
        params:
            profile: [[0, 0], [1, 0], [1, 1]]
            lift: 0
            resolution: 128
        render:
            op: Transform
            with:
                translate:
                    expression: |
                        [0, params.lift, 0]
            input:
                op: Revolve
                with:
                    resolution:
                        param: resolution
                input:
                    op: Polygon
                    with:
                        points:
                            expression: |
                                params.profile * 0.001
    sector:
        doc: |
            A block between two radii, half_angle degrees to each side of X, from height y0 to y1.
        params:
            r0: 0.04
            r1: 0.06
            half_angle: 15
            y0: 0
            y1: 0.01
        render:
            expression: |
                const n = 10, pts = []
                const p = (r, a) => [r * Math.cos(a * Math.PI / 180), r * Math.sin(a * Math.PI / 180)]
                for (let i = 0; i <= n; i++) pts.push(p(params.r1, params.half_angle * (2 * i / n - 1)))
                for (let i = n; i >= 0; i--) pts.push(p(params.r0, params.half_angle * (2 * i / n - 1)))
                return Transform({ input: Extrude({ input: Polygon({ points: pts }), height: params.y1 - params.y0 }), translate: [0, params.y0, 0] })
            produces: MESHES

    box_mapped:
        doc: |
            Texture coordinates by box projection: every triangle takes the noise texture
            from the axis it faces most. `size` is the length of one texture repeat.
        params:
            source:
                default:
                    empty: MESHES
            size: 0.1
        render:
            expression: |
                const col = (t, k) => Gather({ input: t, indices: Data([k]), axis: 1 })
                return Group([...params.source.meshes].map(m => {
                    const n = m.triangleCount
                    const flat = Reshape({ input: m.triangles, newShape: [n * 3] })
                    const v = Gather({ input: m.vertices, indices: flat, axis: 0 })
                    const corner = k => Gather({ input: m.vertices, indices: Reshape({ input: col(m.triangles, k), newShape: [n] }), axis: 0 })
                    const a = corner(0), e = corner(1) - a, f = corner(2) - a
                    const cross = (i, j) => Abs(col(e, i) * col(f, j) - col(e, j) * col(f, i))
                    const nx = cross(1, 2), ny = cross(2, 0), nz = cross(0, 1)
                    const wide = t => Reshape({ input: t * Data([[1, 1, 1]]), newShape: [n * 3, 1] })
                    const isY = wide(Step({ input: ny - Maximum({ input: nx, other: nz }), edge: 0 }))
                    const isX = wide(Step({ input: nx - nz, edge: 0 })) * (isY * -1 + 1)
                    const isZ = (isY + isX) * -1 + 1
                    const x = col(v, 0), y = col(v, 1), z = col(v, 2)
                    const u = isY * x + isX * z + isZ * x, w = isY * z + isX * y + isZ * y
                    return Mesh({
                        vertices: v,
                        normals: Gather({ input: m.normals, indices: flat, axis: 0 }),
                        triangles: Reshape({ input: Range({ count: n * 3 }), newShape: [n, 3] }),
                        materialUVs: Reshape({ input: StackAxis({ input: [u, w], axis: 1 }), newShape: [n * 3, 2] }) / params.size,
                        material: m.material,
                    })
                }))
            produces: MESHES

    # ── RIM ── half profile [height from the rim plane, radius], mirrored; the well side is hidden by the tyre.
    rim_profile:
        value:
            visible: [[0, 219.3], [4, 219.6], [6, 220.4], [8, 221.2], [10, 222.3], [12, 223.5], [14, 224.6],
                [16, 225.5], [18, 226.1], [20, 226.5], [24, 227.1], [28, 227.6], [30, 228.0], [32, 228.8],
                [33.4, 229.7], [34.6, 231], [35.4, 232.6], [35.75, 234.5], [35.7, 236.6], [35.3, 238.8],
                [34.7, 240.3], [33.6, 241.8], [32.2, 243], [30.8, 243.7], [29.4, 243.4]]
            hidden: [[29.2, 243], [28.8, 238], [28, 232], [24, 229.4], [17, 228.2], [12, 225.6], [7, 222.8], [0, 221.6]]
    rim_ring:
        use:
            asset: lathe
        with:
            resolution: 240
            lift:
                param: mid_plane
            profile:
                expression: |
                    const v = [...assets.rim_profile.visible], h = [...assets.rim_profile.hidden]
                    return [
                        ...v.slice(1).reverse().map(([y, r]) => [r, -y]), ...v.map(([y, r]) => [r, y]),
                        ...h.map(([y, r]) => [r, y]), ...h.slice(0, -1).reverse().map(([y, r]) => [r, -y]),
                    ]

    # ── SPOKES ── four families per group. Each lies on a straight line that passes the axle
    # at distance `lever`; `dir` is the sense of lacing. h212 and h128 are its heights (mm)
    # at radius 212 and 128, `head` the height of the head on the far side of the flange.
    spoke_families:
        value:
          - angle: 1.25
            dir: 1
            lever: 84.8
            h212: -25.8
            h128: -15.5
            head: -0.9
          - angle: 12.71
            dir: -1
            lever: 84.6
            h212: -34.3
            h128: -45.6
            head: -60.9
          - angle: 22.78
            dir: -1
            lever: 85.4
            h212: -25.3
            h128: -7.5
            head: -10.2
          - angle: 31.3
            dir: 1
            lever: 85.4
            h212: -33.9
            h128: -53.2
            head: -51.6
    # For every spoke: hub hole, nipple point, unit direction, head height
    spoke_lines:
        expression: |
            const out = [], mm = 0.001
            for (let i = 0; i < params.spoke_groups; i++) for (const [family, f] of [...assets.spoke_families].entries()) {
                const L = f.lever * mm, t = r => Math.sqrt(r * r - L * L)
                const slope = (f.h212 - f.h128) * mm / (t(0.212) - t(0.128))
                const foot = (f.angle + i * 360 / params.spoke_groups) * Math.PI / 180 - f.dir * Math.acos(L / 0.212)
                const at = r => {
                    const a = foot + f.dir * Math.acos(L / r)
                    return [r * Math.cos(a), f.h212 * mm + (t(r) - t(0.212)) * slope, -r * Math.sin(a)]
                }
                const hole = at(params.hole_circle), rim = at(params.nipple_circle)
                const d = rim.map((x, k) => x - hole[k]), n = Math.hypot(...d)
                out.push({ hole, rim, dir: d.map(x => x / n), head: f.head * mm, group: i, family })
            }
            return out
    along_spoke:
        doc: |
            Places a part turned around Y so that its origin is the nipple point and +Y runs to the rim.
        params:
            shape:
                default:
                    empty: MESHES
            lines: []
        render:
            expression: |
                const deg = 180 / Math.PI
                return Group([...params.lines].map(l => Transform({
                    input: params.shape,
                    rotate: [Math.acos(l.dir[1]) * deg, Math.atan2(l.dir[0], l.dir[2]) * deg, 0],
                    translate: l.rim,
                })))
            produces: MESHES
    spokes_shape:
        pipe:
          - expression: |
                const wire = Circle({ radius: params.spoke_radius, resolution: 12 })
                return Group([...assets.spoke_lines].map(raw => {
                    const l = { hole: [...raw.hole], rim: [...raw.rim], dir: [...raw.dir], head: raw.head }
                    const up = Math.sign(l.head - l.hole[1])
                    const p0 = [l.hole[0], l.hole[1] + up * 0.0035, l.hole[2]]
                    const p2 = l.hole.map((x, k) => x + l.dir[k] * 0.005)
                    const bend = [0, 0.2, 0.4, 0.6, 0.8, 1].map(t => p0.map((x, k) =>
                        (1 - t) * (1 - t) * x + 2 * t * (1 - t) * l.hole[k] + t * t * p2[k]))
                    const wirePart = Sweep({ input: wire, path: [[l.hole[0], l.head, l.hole[2]], ...bend, l.rim] })
                    // Low domed head, seated in the countersink on the far side of the flange
                    const head = Transform({
                        input: Revolve({ input: Polygon({ points: [[0, -0.0012], [0.0035, -0.0012], [0.0036, 0], [0.0028, 0.0008], [0, 0.0012]] }), resolution: 20 }),
                        rotate: [up > 0 ? 0 : 180, 0, 0], translate: [l.hole[0], l.head, l.hole[2]],
                    })
                    return Group([wirePart, head])
                }))
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: spoke_steel
    spokes:
        pipe:
          - use:
                asset: box_mapped
            with:
                source:
                    asset: spokes_shape
                size: 0.25
          - part: spokes
    nipple:
        use:
            asset: lathe
        with:
            resolution: 20
            profile: [[0, -7], [2.05, -7], [2.7, -5.6], [3.1, -4.2], [3.25, -2], [3.45, 5], [3.45, 7], [0, 7]]
    nipples:
        pipe:
          - use:
                asset: along_spoke
            with:
                shape:
                    asset: nipple
                lines:
                    asset: spoke_lines
          - op: ApplyMaterial
            with:
                material:
                    asset: nipple_plating
          - part: nipples
    nipple_seat:
        use:
            asset: lathe
        with:
            resolution: 36
            profile: [[0, -2.7], [3.6, -2.7], [4.5, -2.45], [5.2, -1.9], [5.9, -1.1], [6.7, -0.3], [7.6, 0.5], [8.6, 1.4], [8.6, 2.4], [0, 2.4]]
    seat_lines:
        expression: |
            // The dome stands square on the rim, which slopes away from its centre line
            const slope = 0.27, seat = 0.2199
            return [...assets.spoke_lines].map(raw => {
                const p = [...raw.rim], d = [...raw.dir]
                const k = (seat - params.nipple_circle) / ((p[0] * d[0] + p[2] * d[2]) / params.nipple_circle)
                const q = p.map((x, i) => x + d[i] * k), n = Math.hypot(q[0], q[2])
                const e = [q[0] / n, -Math.sign(q[1] - params.mid_plane) * slope, q[2] / n], m = Math.hypot(...e)
                return { rim: q, dir: e.map(x => x / m) }
            })
    rim_shape:
        pipe:
          - group:
              - asset: rim_ring
              - use:
                    asset: along_spoke
                with:
                    shape:
                        asset: nipple_seat
                    lines:
                        asset: seat_lines
          - op: ApplyMaterial
            with:
                material:
                    asset: chrome
    rim:
        pipe:
          - use:
                asset: box_mapped
            with:
                source:
                    asset: rim_shape
                size: 0.1
          - part: rim
    balance_weight:
        pipe:
          - use:
                asset: along_spoke
            with:
                shape:
                    use:
                        asset: lathe
                    with:
                        resolution: 32
                        profile: [[0, -18.5], [2.6, -18.5], [3.8, -16.6], [5.5, -14.3], [6.2, -11], [6.6, -5], [6.7, -1], [6.2, 0.4], [4.6, 1.6], [4, 2.8], [0, 2.8]]
                lines:
                    expression: |
                        [...assets.spoke_lines].filter(l => l.group === params.weight_group && l.family === 2)
          - op: ApplyMaterial
            with:
                material:
                    asset: lead
          - part: balance_weight

    # ── HUB ── turned casting: flange, finned barrel, flange, drum lip, drum, web with ring rib, boss.
    hub_body:
        use:
            asset: lathe
        with:
            resolution: 128
            profile: [[8.6, 58.8], [40, 59], [40, 42.7], [65.5, 42.7], [68, 42], [69.3, 40], [69.6, 24], [70, 18],
                [70.6, 13], [71.8, 10], [73.2, 8], [75, 6], [76.5, 4.7], [78, 3.8], [80, 2.8], [82, 2.1], [85, 1.6],
                [88, 1.1], [91, 0.2], [95, -0.9], [100, -1.4], [104, -2.3], [106, -3.3], [107.3, -4.6], [107.7, -6.2],
                [107.2, -7.6], [106, -8.6], [104, -9.2], [96, -9.5], [88, -9.8], [86, -10.8], [84.7, -12.8], [84.7, -14.6],
                [85.5, -16], [87.6, -17.4], [90, -18.8], [92.3, -20], [92.8, -20.8], [92, -21.8], [89.8, -23], [88.6, -24.8],
                [88.5, -26.5], [89, -28], [91, -29.3], [92.7, -30.4], [92.7, -31.2], [91.5, -32.3], [89.4, -33.6], [88.5, -35.4],
                [88.5, -36.8], [89.5, -38.3], [91.8, -39.6], [93, -40.8], [92.2, -42.2], [89.6, -43.8], [88.5, -45.4],
                [88.5, -47.6], [89, -50], [90.3, -51.4], [92.6, -52.1], [104, -52.2], [106, -52.8], [107.3, -54], [107.7, -55.5],
                [107.2, -57.1], [105.5, -58.3], [102, -59.3], [97, -60.3], [93, -61.2], [90, -62.2], [88.7, -63.2], [88.3, -70],
                [87.8, -72.2], [86.8, -72.9], [85.6, -72.5], [85, -70.5], [84.3, -66], [83.8, -62.5], [80.4, -62.2], [80.1, -60],
                [80.1, -28], [79.2, -26.4], [78.2, -24], [77.7, -10], [76.9, -2], [75, 1.2], [72.2, 3.4], [70, 6], [68, 10],
                [66.8, 15], [66.4, 24], [66, 33], [65, 36.8], [62.5, 38.7], [59.5, 38.9], [57, 38], [55.8, 35], [54.6, 28.5],
                [53.4, 26.8], [52, 26.8], [50.9, 28.5], [49.8, 35], [48.6, 38], [46.5, 38.9], [41, 38.9], [38, 38.2], [36, 36.6],
                [35, 34], [34.3, 26], [33, -2], [32, -40], [31.9, -58], [31.4, -62], [30.5, -67], [30, -70.3], [29, -71],
                [26.2, -71], [26.2, -69], [8.6, -69]]
    # Per stud: stud pad with bolt recess, saddle-shaped rib, rib across the fins, sprocket seat
    stud_angles:
        expression: |
            Array.from({ length: params.studs }, (_, i) => params.stud_phase + i * 360 / params.studs)
    inner_pad:
        expression: |
            // Outline as [radius, half angle], rounded, narrower at the boss and at the drum
            const edge = [[0.031, 15], [0.041, 15.5], [0.0435, 20.5], [0.0585, 20.5], [0.0605, 16.5], [0.0685, 16.5]]
            const p = ([r, a]) => [r * Math.cos(a * Math.PI / 180), r * Math.sin(a * Math.PI / 180)]
            const arc = (r, a) => [0.75, 0.5, 0.25, 0, -0.25, -0.5, -0.75].map(k => p([r, a * k]))
            const outline = Polygon({ points: [...edge.map(([r, a]) => p([r, -a])), ...arc(0.0685, -16.5), ...edge.map(p).reverse(), ...arc(0.031, 15)] })
            const round = (s, d) => Offset({ input: Offset({ input: s, delta: d, joinType: "round" }), delta: -d, joinType: "round" })
            const pad = Transform({ input: Extrude({ input: round(round(outline, -0.0025), 0.002), height: 0.03 }), translate: [0, 0.0105, 0] })
            const recess = Transform({ input: Cylinder({ radiusLow: 0.0112, radiusHigh: 0.0104, height: 0.003, anchor: [0.5, 0, 0.5], resolution: 48 }), translate: [params.stud_circle, 0.0104, 0] })
            return Chamfer({ input: pad, distance: 0.0014 }) - recess
        produces: MESHES
    drum_rib:
        pipe:
          - op: Polygon
            with:
                points:
                    expression: |
                        // Lower edge as a smooth curve through measured points, then the top edge in the web
                        const e = [[31, -62], [33, -56], [34.6, -44], [36.4, -35], [39, -30], [42, -26.2], [45, -23.3], [48, -21.4], [51, -19.9],
                            [54, -18.9], [60, -18], [66, -18.6], [72, -20.3], [75, -22.2], [78.2, -26.4], [80.5, -30]]
                        const curve = e.slice(0, -1).flatMap((p, i) => [0, 0.25, 0.5, 0.75].map(t => [0, 1].map(k => {
                            const a = e[Math.max(0, i - 1)][k], b = p[k], c = e[i + 1][k], d = e[Math.min(e.length - 1, i + 2)][k]
                            return b + 0.5 * t * (c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a)))
                        })))
                        return Data([...curve, [80.5, -28], [80, -8], [75, 3.5], [69.8, 9], [69, 14], [64.5, 14], [64, 12],
                            [42, 12], [41.5, 14], [31, 14]]) * 0.001
          - op: Extrude
            with:
                height:
                    param: rib_width
          - op: Transform
            with:
                rotate: [-90, 0, 0]
                translate:
                    expression: |
                        [0, 0, params.rib_width / 2]
    hub_shape:
        pipe:
          - expression: |
                const box = (r0, r1, w, y0, y1) => Transform({
                    input: Box({ size: [r1 - r0, y1 - y0, w] }), translate: [(r0 + r1) / 2, (y0 + y1) / 2, 0],
                })
                const turn = (m, a) => Transform({ input: m, rotate: [0, a, 0] })
                const added = [...assets.stud_angles].flatMap(a => [assets.inner_pad, assets.drum_rib,
                    box(0.0835, 0.0926, 0.0034, -0.053, -0.009),
                    assets.sector({ r0: 0.039, r1: 0.0682, half_angle: 11, y0: 0.0415, y1: 0.0457 })].map(m => turn(m, a)))
                // Countersinks for the spoke holes on the outer face of both flanges
                const sinks = [...assets.spoke_lines].map(l => {
                    const front = l.family % 2 === 0
                    return Transform({
                        input: Cylinder({ radiusLow: 0.0038, radiusHigh: 0.0054, height: 0.003, anchor: [0.5, 0, 0.5], resolution: 24 }),
                        rotate: [front ? 0 : 180, 0, 0], translate: [l.hole[0], front ? -0.0024 : -0.0594, l.hole[2]],
                    })
                })
                return Difference([Union([assets.hub_body, ...added]), ...sinks])
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: cast_aluminium
          - op: Smooth
            with:
                subdivisions: 0
                minSharpAngle: 38
    hub:
        pipe:
          - use:
                asset: box_mapped
            with:
                source:
                    asset: hub_shape
                size: 0.1
          - part: hub

    # ── AXLE PARTS ──
    axle_sleeve:
        pipe:
          - use:
                asset: lathe
            with:
                resolution: 64
                profile:
                    expression: |
                        const b = params.axle_bore * 1000
                        return [[b, -70.2], [b + 0.5, -70.7], [13, -70.7], [13.5, -70.2], [13.5, -68.5], [b + 0.4, -68.5],
                            [b + 0.4, 58.5], [15.8, 58.5], [15.8, 78.2], [15.3, 78.7], [b + 0.5, 78.7], [b, 78.2]]
          - op: ApplyMaterial
            with:
                material:
                    asset: sleeve_steel
          - part: axle_sleeve
    seals:
        pipe:
          - group:
              - use:
                    asset: lathe
                with:
                    resolution: 96
                    profile: [[13.2, -68.5], [13.2, -70.2], [17, -70.5], [18, -70], [22, -70], [23, -70.6], [26.4, -70.6], [26.4, -68.5]]
              - use:
                    asset: lathe
                with:
                    resolution: 96
                    profile: [[15.5, 58.5], [27, 58.5], [27, 63], [22, 62.7], [18, 63.2], [15.5, 63.2]]
          - op: ApplyMaterial
            with:
                material:
                    asset: seal_rubber
          - part: seals
    retainer:
        pipe:
          - group:
              - use:
                    asset: lathe
                with:
                    resolution: 128
                    profile: [[26.4, 58.5], [26.4, 63.1], [27.4, 64.4], [28.6, 65.2], [34.2, 65.2], [35.3, 64.6], [35.7, 60.3],
                        [39.2, 60], [39.6, 57], [43.4, 57], [43.4, 42], [39, 42], [39, 58.5]]
              # Circlip that locks the sprocket, open towards X
              - op: Transform
                with:
                    rotate: [0, 8, 0]
                    translate: [0, 0.0568, 0]
                input:
                    op: Extrude
                    with:
                        height: 0.0017
                    input:
                        op: Polygon
                        with:
                            points:
                                expression: |
                                    const p = (r, a) => [r * Math.cos(a * Math.PI / 180), r * Math.sin(a * Math.PI / 180)]
                                    const n = 90, a = i => 8 + 344 * i / n, out = []
                                    for (let i = 0; i <= n; i++) out.push(p(i < 3 || i > n - 3 ? 0.0455 : 0.0432, a(i)))
                                    for (let i = n; i >= 0; i--) out.push(p(0.0394, a(i)))
                                    return out
          - op: ApplyMaterial
            with:
                material:
                    asset: greasy_steel
          - part: sprocket_retainer

    # ── SPROCKET ── toothed outline cut to a lens-shaped section, then drilled.
    tooth_shape:
        doc: Tooth flank as [fraction of the pitch from the tip, height as a fraction of the tooth].
        params: {}
        render:
            value: [[0, 1], [0.04, 0.97], [0.075, 0.9], [0.1, 0.8], [0.15, 0.53], [0.2, 0.325], [0.25, 0.2], [0.3, 0.125], [0.35, 0.07], [0.4, 0.035], [0.5, 0]]
    sprocket_shape:
        pipe:
          - expression: |
                const shape = [...assets.tooth_shape({})]
                const pts = [], pitch = 360 / params.teeth
                const flank = [...shape.slice(1).map(([p, f]) => [-p, f]).reverse(), ...shape.slice(0, -1)]
                for (let i = 0; i < params.teeth; i++) for (const [p, f] of flank) {
                    const a = (params.tooth_phase + (i + p) * pitch) * Math.PI / 180
                    const r = params.root_radius + (params.tip_radius - params.root_radius) * f
                    pts.push([r * Math.cos(a), -r * Math.sin(a)])
                }
                const blank = Transform({ input: Extrude({ input: Polygon({ points: pts }), height: 0.02 }), translate: [0, 0.04, 0] })
                const root = params.root_radius * 1000, tip = params.tip_radius * 1000
                const lens = assets.lathe({ resolution: 152, profile: [[43, 45.4], [root - 3, 45.2], [root + 3.4, 46.4], [tip + 0.5, 48.6],
                    [tip + 0.5, 53.8], [root + 3.4, 55.4], [root - 2.6, 56], [43, 56]] })
                const drill = Transform({ input: Cylinder({ radiusLow: params.lightening_radius, height: 0.03, resolution: 72 }), translate: [params.lightening_circle, 0.05, 0] })
                const holes = [...assets.stud_angles].flatMap(a => [-1, 1].map(s =>
                    Transform({ input: drill, rotate: [0, a + s * params.lightening_offset, 0] })))
                return Difference([Intersection([blank, lens]), ...holes])
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: oily_steel
          - op: Smooth
            with:
                subdivisions: 0
                minSharpAngle: 48
    sprocket:
        pipe:
          - use:
                asset: box_mapped
            with:
                source:
                    asset: sprocket_shape
                size: 0.1
          - part: sprocket
    fastener_shape:
        pipe:
          - expression: |
                const hex = Transform({ input: Extrude({ input: Circle({ radius: 0.0098, resolution: 6 }), height: 0.0064 }), translate: [0, 0.056, 0] })
                const nut = Intersection([hex, assets.lathe({ resolution: 48, profile: [[0, 56], [9.9, 56], [9.9, 61], [8.2, 62.4], [0, 62.4]] })])
                const stud = assets.lathe({ resolution: 32, profile: [[0, 55], [5, 55], [5, 64], [4.3, 64.7], [0, 64.7]] })
                // Bolt head seen inside the drum
                const head = assets.lathe({ resolution: 40, profile: [[0, 11.6], [7.6, 11.6], [8.4, 12.2], [8.4, 14], [0, 14]] })
                const one = Transform({ input: Group([nut, stud, head]), translate: [params.stud_circle, 0, 0] })
                const plate = assets.lathe({ resolution: 128, profile: [[43.2, 55.5], [53.4, 55.5], [53.4, 56.5], [43.2, 56.5]] })
                return Group([plate, ...[...assets.stud_angles].map(a => Transform({ input: one, rotate: [0, a, 0] }))])
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: oily_steel

    fasteners:
        pipe:
          - use:
                asset: box_mapped
            with:
                source:
                    asset: fastener_shape
          - part: fasteners

    # ── VALVE ── turned around Y, then laid along its radius, pointing to the axle.
    valve:
        pipe:
          - group:
              - use:
                    asset: lathe
                with:
                    resolution: 32
                    profile: [[0, 199.6], [2.9, 199.6], [3.6, 200.5], [3.6, 203.9], [3.75, 204.1], [3.75, 220], [0, 220]]
              - use:
                    asset: lathe
                with:
                    resolution: 32
                    profile: [[0, 214.9], [6, 214.9], [6.6, 215.6], [6.6, 221], [0, 221]]
          - op: Transform
            with:
                rotate: [0, 0, -90]
          - op: Transform
            with:
                rotate:
                    expression: |
                        [0, params.valve_angle, 0]
                translate:
                    expression: |
                        [0, params.mid_plane, 0]
          - op: ApplyMaterial
            with:
                material:
                    asset: brass
          - part: valve

render:
    pipe:
      - group:
          - asset: tyre
          - asset: rim
          - asset: spokes
          - asset: nipples
          - asset: balance_weight
          - asset: hub
          - asset: axle_sleeve
          - asset: seals
          - asset: retainer
          - asset: sprocket
          - asset: fasteners
          - asset: valve
      - op: RigidBody
        with:
            mass: 11
      - op: Transform
        with:
            rotate:
                param: axle_rotation
            translate:
                param: center
