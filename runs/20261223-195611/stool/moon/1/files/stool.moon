moon: "1.0"
doc: |
    A counter stool: a bent-plywood seat whose back edge curls up into a low lip, on a
    solid acacia frame with four splayed, tapered legs, four aprons and four
    stretchers (front/back pair lower than the side pair). Meters, Y up, front
    faces +Z, the raised lip is at -Z. All textures are computed below.
params:
    width:
        default: 0.5
        doc: Overall width, across the outer faces of the feet.
        unit: m
        category: Overall
        min: 0.4
        max: 0.6
        step: 0.005
    depth:
        default: 0.5
        doc: Overall depth, across the outer faces of the feet.
        unit: m
        category: Overall
        min: 0.42
        max: 0.6
        step: 0.005
    height:
        default: 0.65
        doc: Overall height, floor to the top of the lip.
        unit: m
        category: Overall
        min: 0.5
        max: 0.85
        step: 0.005
    seat_width:
        default: 0.382
        doc: Width of the plywood seat.
        unit: m
        category: Seat
        min: 0.34
        max: 0.5
        step: 0.002
    seat_depth:
        default: 0.419
        doc: Depth of the seat, front edge to the back of the lip.
        unit: m
        category: Seat
        min: 0.36
        max: 0.5
        step: 0.001
    seat_back_offset:
        default: 0.2247
        doc: Distance from the stool's center to the back of the lip.
        unit: m
        category: Seat
        min: 0.2
        max: 0.26
        step: 0.001
    seat_thickness:
        default: 0.016
        doc: Thickness of the plywood.
        unit: m
        category: Seat
        min: 0.01
        max: 0.024
        step: 0.001
    lip_height:
        default: 0.0704
        doc: Height of the lip above the underside of the seat.
        unit: m
        category: Seat
        min: 0.04
        max: 0.12
        step: 0.001
    bend_radius:
        default: 0.072
        doc: Outer radius of the bend between seat and lip.
        unit: m
        category: Seat
        min: 0.04
        max: 0.09
        step: 0.001
    front_corner_radius:
        default: 0.03
        doc: Radius of the two front corners of the seat.
        unit: m
        category: Seat
        min: 0.01
        max: 0.06
        step: 0.001
    lip_corner_radius:
        default: 0.025
        doc: Radius of the two upper corners of the lip.
        unit: m
        category: Seat
        min: 0.01
        max: 0.05
        step: 0.001
    leg_top_x:
        default: 0.1505
        doc: Outer face of a leg from the center in X, where it meets the seat.
        unit: m
        category: Legs
        min: 0.13
        max: 0.18
        step: 0.0005
    leg_top_z:
        default: 0.156
        doc: Outer face of a leg from the center in Z, where it meets the seat.
        unit: m
        category: Legs
        min: 0.13
        max: 0.18
        step: 0.0005
    leg_top_size:
        default: [0.0433, 0.039]
        doc: Leg section (X, Z) under the seat, in meters.
        category: Legs
    foot_size:
        default: [0.026, 0.0247]
        doc: Leg section (X, Z) at the floor, in meters.
        category: Legs
    knee_drop:
        default: 0.016
        doc: How far below the apron the inner leg faces start to taper.
        unit: m
        category: Legs
        min: 0.004
        max: 0.08
        step: 0.001
    knee_corner_drop:
        default: 0.02
        doc: How much lower the taper starts at the innermost leg corner.
        unit: m
        category: Legs
        min: 0
        max: 0.04
        step: 0.001
    apron_height:
        default: 0.0506
        doc: Visible height of the aprons under the seat.
        unit: m
        category: Rails
        min: 0.03
        max: 0.09
        step: 0.001
    apron_thickness:
        default: 0.02
        doc: Thickness of the aprons.
        unit: m
        category: Rails
        min: 0.012
        max: 0.025
        step: 0.001
    apron_recess:
        default: 0.0124
        doc: Setback of the aprons from the outer leg faces.
        unit: m
        category: Rails
        min: 0.004
        max: 0.018
        step: 0.0002
    stretcher_height:
        default: 0.029
        doc: Height of the stretcher section.
        unit: m
        category: Rails
        min: 0.015
        max: 0.045
        step: 0.001
    stretcher_thickness:
        default: 0.016
        doc: Thickness of the stretchers.
        unit: m
        category: Rails
        min: 0.01
        max: 0.022
        step: 0.001
    stretcher_recess:
        default: 0.0099
        doc: Setback of the stretchers from the outer leg faces.
        unit: m
        category: Rails
        min: 0.003
        max: 0.015
        step: 0.0001
    front_stretcher_level:
        default: 0.1943
        doc: Center height of the front and back stretchers.
        unit: m
        category: Rails
        min: 0.08
        max: 0.4
        step: 0.001
    side_stretcher_level:
        default: 0.2352
        doc: Center height of the two side stretchers.
        unit: m
        category: Rails
        min: 0.08
        max: 0.4
        step: 0.001
    roughness:
        default: 0.62
        doc: Surface roughness of the satin lacquer.
        category: Finish
        min: 0.1
        max: 0.9
        step: 0.02
    tint:
        default: [1, 1, 1, 1]
        doc: Tint multiplied onto the wood color.
        kind: color
        category: Finish
assets:
    # Leg outline as functions of height: outer face straight from floor to seat, inner
    # face vertical at the apron, then tapering to the foot with a softly rounded knee.
    dims:
        expression: |
            const seatY = params.height - params.lip_height
            const apronY = seatY - params.apron_height
            const kneeY = apronY - params.knee_drop
            const [topX, topZ] = [params.leg_top_x, params.leg_top_z]
            const [sizeX, sizeZ] = [params.leg_top_size[0], params.leg_top_size[1]]
            const [footX, footZ] = [params.foot_size[0], params.foot_size[1]]
            const line = (foot, top, y) => foot + (top - foot) * y / seatY
            return {
                seatY, apronY, kneeY, topX, topZ,
                x: { foot: params.width / 2, top: topX, inFoot: params.width / 2 - footX, inTop: topX - sizeX },
                z: { foot: params.depth / 2, top: topZ, inFoot: params.depth / 2 - footZ, inTop: topZ - sizeZ },
                frontY: params.front_stretcher_level,
                sideY: params.side_stretcher_level,
                frontZ: line(params.depth / 2, topZ, params.front_stretcher_level) - params.stretcher_recess,
                sideX: line(params.width / 2, topX, params.side_stretcher_level) - params.stretcher_recess,
            }

    # ── TEXTURES ── computed wood grain; nothing is imported.
    grain:
        import: ./parts/grain.moon
    # Seat veneer, front edge at row 0, lip at the last row. Columns run from -X to +X.
    # Strips of veneer are listed as [left edge 0..1, tone]; tone 0 is dark, 1 is pale.
    veneer:
        doc: |
            Acacia veneer: strips of different tone, long fibres, fine pores, and
            one pale sapwood streak that narrows to a point towards the front.
        params:
            seed: 10
            strips: [[0, 0.4]]
            streak: [0.445, 0.505, 0.525, 0.1]
            tone: 1
        assets:
            grain:
                import: ./parts/grain.moon
        render:
            expression: |
                const rows = 1024, cols = 1024
                const [x, y] = Coords({ shape: [rows, cols], normalize: true })
                const noise = (across, along, k) =>
                    assets.grain({ rows, cols, across, along, seed: params.seed + k })
                const wander = noise(5, 2, 0)
                const xw = x + wander * 0.012
                const strips = params.strips
                let tone = Fill({ value: strips[0][1], shape: [rows, cols] })
                for (let i = 1; i < strips.length; i++) {
                    const step = strips[i][1] - strips[i - 1][1]
                    tone = tone + Smoothstep({ input: xw, edge0: strips[i][0] - 0.004, edge1: strips[i][0] + 0.004 }) * step
                }
                const g = tone + noise(14, 2, 1) * 0.55 + noise(60, 4, 2) * 0.38
                    + noise(220, 14, 3) * 0.3 + noise(330, 90, 4) * 0.16
                // Sapwood streak: [left at lip, right at lip, tip x, tip y].
                const [l, r, tx, ty] = [params.streak[0], params.streak[1], params.streak[2], params.streak[3]]
                const t = Clamp({ input: (y - ty) / (1 - ty), min: 0, max: 1 })
                const curve = Sqrt(t) * 0.6 + t * 0.4
                const left = (curve * (l - tx) + tx), right = (curve * (r - tx) + tx)
                const inside = Smoothstep({ input: xw - left, edge0: -0.002, edge1: 0.006 })
                    * Smoothstep({ input: right - xw, edge0: -0.002, edge1: 0.003 })
                    * Smoothstep({ input: y - ty, edge0: 0, edge1: 0.03 })
                const v = Clamp({ input: g * (1 - inside) + inside * (g * 0.25 + 0.86), min: 0, max: 1.15 })
                const pores = 1 - Smoothstep({ input: noise(420, 36, 5), edge0: 0.2, edge1: 0.42 }) * 0.2
                const mix = (a, b) => (v * (b - a) + a) * pores * params.tone
                return Image(StackAxis({ input: [mix(0.48, 0.82), mix(0.28, 0.585), mix(0.125, 0.33)], axis: 2 }))
            produces: IMAGE
    veneer_top:
        use:
            asset: veneer
        with:
            seed: 10
            strips: [[0, 0.42], [0.165, 0.68], [0.215, 0.42], [0.505, 0.36], [0.62, 0.46], [0.82, 0.68], [0.91, 0.36]]
    veneer_bottom:
        use:
            asset: veneer
        with:
            seed: 40
            strips: [[0, 0.42], [0.17, 0.72], [0.225, 0.3], [0.4, 0.44], [0.62, 0.32], [0.81, 0.48]]
            streak: [0.17, 0.225, 0.2, 0]
            tone: 0.88
    # Plywood edge: plies stacked across the rows, slightly wavy around the perimeter.
    plies:
        expression: |
            const rows = 64, cols = 2048
            const [x, y] = Coords({ shape: [rows, cols], normalize: true })
            const noise = (across, along, k) => assets.grain({ rows, cols, across, along, seed: 70 + k })
            const yw = y + noise(24, 1, 0) * 0.03
            const layers = Sin(yw * Math.PI * 2 * 5.5 + 0.8)
            const dark = Smoothstep({ input: layers, edge0: 0.35, edge1: 0.95 })
            const v = Clamp({
                input: 0.8 - dark * 0.62 + noise(120, 5, 1) * 0.35 + noise(260, 12, 2) * 0.3 + noise(12, 1, 3) * 0.35,
                min: 0, max: 1.1,
            })
            const mix = (a, b) => v * (b - a) + a
            return Image(StackAxis({ input: [mix(0.47, 0.86), mix(0.3, 0.645), mix(0.15, 0.4)], axis: 2 }))
        produces: IMAGE
    # Solid acacia, 0.72 m square; the frame parts each sample their own window of it.
    solid_wood:
        expression: |
            const rows = 1024, cols = 2048, size = 0.72
            const [x, y] = Coords({ shape: [rows, cols], normalize: true })
            const noise = (across, along, k) => assets.grain({ rows, cols, across, along, seed: 90 + k })
            // A knot near the foot of the front-left leg; the fibres bend around it.
            const kx = (x * size - assets.knot[0]) / 0.0075, ky = (y * size - assets.knot[1]) / 0.017
            const d = Sqrt(kx * kx + ky * ky)
            const near = 1 - Smoothstep({ input: d, edge0: 0.75, edge1: 1.25 })
            const rings = Sin(d * 13 + noise(90, 40, 7) * 4) * 0.5 + 0.5
            const v0 = noise(22, 2, 0) * 0.75 + noise(75, 3, 1) * 0.8 + noise(260, 9, 2) * 0.42
                + noise(500, 60, 3) * 0.24 + 0.5
            const streaks = Smoothstep({ input: noise(110, 2, 4), edge0: 0.2, edge1: 0.4 }) * 0.3
            const v = Clamp({ input: (v0 - streaks) * (1 - near) + near * (rings * 0.45 + d * 0.35 - 0.75), min: -0.7, max: 1.1 })
            const pores = 1 - Smoothstep({ input: noise(700, 40, 5), edge0: 0.2, edge1: 0.42 }) * 0.24
            const mix = (a, b) => (v * (b - a) + a) * pores
            return Image(StackAxis({ input: [mix(0.375, 0.69), mix(0.25, 0.47), mix(0.125, 0.265)], axis: 2 }))
        produces: IMAGE
    # Where the knot sits in the texture: on the front face of the first leg.
    knot:
        value: [0.037, 0.062]
    satin:
        expression: |
            const f = assets.grain({ rows: 256, cols: 512, across: 60, along: 6, seed: 120 })
            return Image(Clamp({ input: f * 0.35 + 0.85, min: 0, max: 1 }))
        produces: IMAGE

    # ── MATERIALS ──
    acacia:
        op: Material
        with:
            color:
                asset: solid_wood
            roughness:
                asset: satin
            roughnessFactor:
                param: roughness
            colorFactor:
                param: tint
            density: 650
    seat_veneer:
        op: Material
        with:
            color:
                asset: veneer_top
            roughness:
                asset: satin
            roughnessFactor:
                param: roughness
            colorFactor:
                param: tint
            density: 650
    underside_veneer:
        op: Material
        with:
            color:
                asset: veneer_bottom
            roughness:
                asset: satin
            roughnessFactor:
                param: roughness
            colorFactor:
                param: tint
            density: 650
    ply_edge:
        op: Material
        with:
            color:
                asset: plies
            roughness:
                asset: satin
            roughnessFactor:
                param: roughness
            colorFactor:
                param: tint
            density: 650

    # ── FRAME PARTS ──
    # Every leg, apron and stretcher is a bar: a stack of four-cornered sections.
    # See parts/bar.moon.
    leg:
        doc: |
            One leg, foot on the floor, `sign` choosing the corner it stands in.
        params:
            dims:
                value: {}
            corner_drop: 0.02
            sign: [1, 1]
            grain_at: [0, 0]
        assets:
            bar:
                import: ./parts/bar.moon
        render:
            expression: |
                const d = params.dims
                const outer = (s, y) => s.foot + (s.top - s.foot) * y / d.seatY
                const round = 0.014
                const inner = (s, y, knee) => {
                    const slope = (s.inFoot - s.inTop) / knee, below = knee - y
                    if (below >= round) return s.inTop + slope * below
                    if (below <= -round) return s.inTop
                    return s.inTop + slope * (below + round) ** 2 / (4 * round)
                }
                // Sections are dense around the knee; the top is let 1 mm into the seat.
                const low = d.kneeY - params.corner_drop
                const knee = Array.from({ length: 25 }, (_, i) => low - round + (d.kneeY + round - (low - round)) * i / 24)
                const levels = [0, low * 0.33, low * 0.66, low - round * 1.6, ...knee, d.seatY + 0.001]
                const sections = levels.map(y => {
                    const [ox, oz] = [outer(d.x, y), outer(d.z, y)]
                    return [
                        [inner(d.x, y, d.kneeY), y, oz],
                        [ox, y, oz],
                        [ox, y, inner(d.z, y, d.kneeY)],
                        [inner(d.x, y, low), y, inner(d.z, y, low)],
                    ]
                })
                return assets.bar({ sections, sign: params.sign, grain_at: params.grain_at })
            produces: MESHES
    legs:
        part: leg
        input:
            expression: |
                const corners = [[-1, 1], [1, 1], [-1, -1], [1, -1]]
                return Group(corners.map((sign, i) => assets.leg({
                    dims: assets.dims, corner_drop: params.knee_corner_drop, sign,
                    grain_at: [0.05 + i * 0.17, 0],
                })))
            produces: MESHES

    # Straight rails run along X or Z and are housed 8 mm into the legs.
    rail:
        doc: |
            A straight rail along `axis`, `half` long each way, centered at height `y`
            and at `offset` across its run. `size` is its height and thickness.
        params:
            axis: x
            half: 0.1
            y: 0.2
            offset: 0.2
            size: [0.03, 0.016]
            grain_at: [0, 0]
        assets:
            bar:
                import: ./parts/bar.moon
        render:
            expression: |
                const [h, t] = [params.size[0] / 2, params.size[1] / 2]
                const y = params.y, o = params.offset, half = params.half
                const section = s => params.axis === "x"
                    ? [[s, y - h, o - t], [s, y + h, o - t], [s, y + h, o + t], [s, y - h, o + t]]
                    : [[o - t, y - h, s], [o + t, y - h, s], [o + t, y + h, s], [o - t, y + h, s]]
                return assets.bar({
                    sections: [section(-half), section(half)], ease: 0.0015,
                    grain_at: params.grain_at,
                })
            produces: MESHES
    aprons:
        part: apron
        input:
            expression: |
                const d = assets.dims, t = params.apron_thickness, into = 0.008
                const size = [params.apron_height + 0.001, t]
                const y = d.apronY + size[0] / 2
                const z = d.topZ - params.apron_recess - t / 2, x = d.topX - params.apron_recess - t / 2
                const rail = (axis, half, offset, u, v) =>
                    assets.rail({ axis, half: half + into, y, offset, size, grain_at: [u, v] })
                return Group([
                    rail("x", d.x.inTop, z, 0.12, 0.2), rail("x", d.x.inTop, -z, 0.3, 0.3),
                    rail("z", d.z.inTop, x, 0.47, 0.15), rail("z", d.z.inTop, -x, 0.57, 0.4),
                ])
            produces: MESHES
    stretchers:
        part: stretcher
        input:
            expression: |
                const d = assets.dims, t = params.stretcher_thickness, into = 0.008
                const size = [params.stretcher_height, t]
                const reach = (s, y) => s.inFoot + (s.inTop - s.inFoot) * y / d.kneeY + into
                const rail = (axis, half, y, offset, u, v) =>
                    assets.rail({ axis, half, y, offset, size, grain_at: [u, v] })
                const [z, x] = [d.frontZ - t / 2, d.sideX - t / 2]
                return Group([
                    rail("x", reach(d.x, d.frontY), d.frontY, z, 0.22, 0.22),
                    rail("x", reach(d.x, d.frontY), d.frontY, -z, 0.4, 0.1),
                    rail("z", reach(d.z, d.sideY), d.sideY, x, 0.52, 0.2),
                    rail("z", reach(d.z, d.sideY), d.sideY, -x, 0.62, 0.05),
                ])
            produces: MESHES
    frame:
        pipe:
          - group:
              - asset: legs
              - asset: aprons
              - asset: stretchers
          - op: ApplyMaterial
            with:
                material:
                    asset: acacia

    # ── SEAT ── a flat plywood blank (x across, s from front edge to lip) with rounded
    # corners, bent along s: flat, then an arc, then straight if the lip is taller.
    seat_blank:
        expression: |
            const t = params.seat_thickness, R = params.bend_radius, H = params.lip_height
            const mid = R - t / 2
            const over = H < R
            const angle = over ? Math.acos((R - H) / (R - t)) : Math.PI / 2
            const flat = params.seat_depth - R
            return { t, R, mid, angle, flat, length: flat + mid * angle + (over ? 0 : H - R) }
    seat_faces:
        doc: |
            The top, underside and edge band of the bent seat as three meshes.
        params:
            blank:
                value: {}
            half_width: 0.19
            front_radius: 0.03
            lip_radius: 0.025
            front_z: 0.194
            base_y: 0.58
            face: top
        render:
            expression: |
                const b = params.blank, W = params.half_width, L = b.length
                const [rf, rb] = [params.front_radius, params.lip_radius]
                const ease = 0.0015
                // Right half of the outline, front to lip: [x, s, normal x, normal s].
                const half = []
                const N = 10, deg = Math.PI / 2
                for (let i = 0; i <= N; i++) {
                    const [c, n] = [Math.cos(i / N * deg), Math.sin(i / N * deg)]
                    half.push([W - rf + rf * n, rf - rf * c, n, -c])
                }
                const rowsFlat = 6, rowsBend = 28
                for (let i = 1; i < rowsFlat; i++) half.push([W, rf + (b.flat - rf) * i / rowsFlat, 1, 0])
                for (let i = 0; i < rowsBend; i++) half.push([W, b.flat + (L - rb - b.flat) * i / rowsBend, 1, 0])
                for (let i = 0; i <= N; i++) {
                    const [c, n] = [Math.cos(i / N * deg), Math.sin(i / N * deg)]
                    half.push([W - rb + rb * c, L - rb + rb * n, c, n])
                }
                // Blank to space: returns the point at height h over the mid-plane and its frame.
                const zc = params.front_z - b.flat, yc = params.base_y + b.R
                const frame = s => {
                    const a = Math.min(Math.max((s - b.flat) / b.mid, 0), b.angle)
                    const rest = s - b.flat - (s > b.flat ? b.mid * a : 0)
                    const [c, n] = [Math.cos(a), Math.sin(a)]
                    return { o: [yc - b.mid * c + rest * n, zc - b.mid * n - rest * c], t: [n, -c], n: [c, n] }
                }
                const at = (x, s, h) => {
                    const f = frame(s)
                    return [x, f.o[0] + f.n[0] * h, f.o[1] + f.n[1] * h]
                }
                const dir = (s, nx, ns, nh) => {
                    const f = frame(s)
                    return [nx, f.t[0] * ns + f.n[0] * nh, f.t[1] * ns + f.n[1] * nh]
                }
                const vertices = [], normals = [], materialUVs = [], triangles = []
                const cols = 24, up = params.face === "top" ? 1 : -1
                if (params.face !== "edge") {
                    half.forEach(([x, s, nx, ns]) => {
                        const [xi, si] = [x - nx * ease, s - ns * ease]
                        for (let j = 0; j <= cols; j++) {
                            const px = xi * (2 * j / cols - 1)
                            vertices.push(at(px, si, up * b.t / 2))
                            normals.push(dir(si, 0, 0, up))
                            materialUVs.push([px / (2 * W) + 0.5, si / L])
                        }
                    })
                    for (let i = 0; i + 1 < half.length; i++) for (let j = 0; j < cols; j++) {
                        const a = i * (cols + 1) + j, c = a + cols + 1
                        if (up > 0) triangles.push([a, a + 1, c + 1], [a, c + 1, c])
                        else triangles.push([a, c + 1, a + 1], [a, c, c + 1])
                    }
                } else {
                    // Full outline: front edge, right side, lip edge, left side, closed.
                    const loop = []
                    const [f, e] = [half[0], half[half.length - 1]]
                    const span = (p, from, to) => {
                        for (let j = 1; j < cols; j++) loop.push([from + (to - from) * j / cols, p[1], 0, p[3]])
                    }
                    const xf = f[0], xe = e[0]
                    span(f, -xf, xf)
                    half.forEach(p => loop.push(p))
                    span(e, xe, -xe)
                    half.slice().reverse().forEach(p => loop.push([-p[0], p[1], -p[2], p[3]]))
                    loop.push(loop[0])
                    // Section across the edge: rounded arris, flat band, rounded arris.
                    const band = []
                    for (let j = 0; j <= 4; j++) {
                        const [c, n] = [Math.cos(j / 4 * deg), Math.sin(j / 4 * deg)]
                        band.push([ease * (1 - n), b.t / 2 - ease * (1 - c), n, c])
                    }
                    band.slice().reverse().forEach(p => band.push([p[0], -p[1], p[2], -p[3]]))
                    let run = 0
                    loop.forEach((p, i) => {
                        if (i) run += Math.hypot(p[0] - loop[i - 1][0], p[1] - loop[i - 1][1])
                        band.forEach(q => {
                            const [x, s] = [p[0] - p[2] * q[0], p[1] - p[3] * q[0]]
                            vertices.push(at(x, s, q[1]))
                            normals.push(dir(s, p[2] * q[2], p[3] * q[2], q[3]))
                            materialUVs.push([run / 1.62, 0.5 - q[1] / b.t])
                        })
                    })
                    const m = band.length
                    for (let i = 0; i + 1 < loop.length; i++) for (let k = 0; k + 1 < m; k++) {
                        const a = i * m + k, c = a + m
                        triangles.push([a, a + 1, c + 1], [a, c + 1, c])
                    }
                }
                return Mesh({ vertices, triangles, normals, materialUVs })
            produces: MESHES
    seat:
        part: seat
        input:
            expression: |
                const face = (name, material) => ApplyMaterial({
                    material,
                    input: assets.seat_faces({
                        blank: assets.seat_blank, half_width: params.seat_width / 2,
                        front_radius: params.front_corner_radius, lip_radius: params.lip_corner_radius,
                        front_z: params.seat_depth - params.seat_back_offset,
                        base_y: assets.dims.seatY, face: name,
                    }),
                })
                return Group([
                    face("top", assets.seat_veneer),
                    face("bottom", assets.underside_veneer),
                    face("edge", assets.ply_edge),
                ])
            produces: MESHES

render:
    pipe:
      - group:
          - asset: seat
          - asset: frame
      - op: RigidBody
