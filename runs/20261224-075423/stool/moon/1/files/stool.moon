moon: "1.0"
doc: |
    A low-back wooden counter stool: a moulded plywood seat whose back edge curls up
    into a lip, on four splayed, tapered legs joined by four aprons under the seat and
    four stretchers at two heights. Meters, Y-up, front faces +Z, feet on Y = 0.
params:
    # ── Overall ──
    width:
        default: 0.5
        doc: Overall width, measured over the feet.
        unit: m
        category: Overall
        min: 0.4
        max: 0.6
    depth:
        default: 0.5
        doc: Overall depth, measured over the feet.
        unit: m
        category: Overall
        min: 0.42
        max: 0.6
    height:
        default: 0.65
        doc: Overall height, floor to the top of the raised back edge.
        unit: m
        category: Overall
        min: 0.5
        max: 0.8
    # ── Seat ──
    seat_width:
        default: 0.384
        doc: Width of the plywood seat.
        unit: m
        category: Seat
        min: 0.33
        max: 0.48
    seat_front:
        default: 0.187
        doc: Distance of the seat's front edge from the center.
        unit: m
        category: Seat
        min: 0.17
        max: 0.24
    seat_back:
        default: 0.2256
        doc: Distance of the lip's outer face from the center.
        unit: m
        category: Seat
        min: 0.2
        max: 0.25
    seat_thickness:
        default: 0.0152
        doc: Thickness of the moulded plywood.
        unit: m
        category: Seat
        min: 0.01
        max: 0.022
    lip_rise:
        default: 0.054
        doc: Height of the raised back edge above the seat surface.
        unit: m
        category: Seat
        min: 0.03
        max: 0.12
    bend_radius:
        default: 0.056
        doc: Inner radius of the bend between seat and lip.
        unit: m
        category: Seat
        min: 0.03
        max: 0.08
    front_corner_radius:
        default: 0.031
        doc: Radius of the two front corners of the seat.
        unit: m
        category: Seat
        min: 0.005
        max: 0.06
    lip_corner_radius:
        default: 0.022
        doc: Radius of the two top corners of the lip.
        unit: m
        category: Seat
        min: 0.005
        max: 0.045
    # ── Legs ──
    leg_top_x:
        default: 0.15
        doc: Distance of the legs' outer faces from the center line, right under the seat.
        unit: m
        category: Legs
        min: 0.12
        max: 0.19
    leg_top_front:
        default: 0.1536
        doc: Distance of the front legs' front faces from the center, right under the seat.
        unit: m
        category: Legs
        min: 0.12
        max: 0.185
    leg_top_back:
        default: 0.159
        doc: Distance of the back legs' back faces from the center, right under the seat.
        unit: m
        category: Legs
        min: 0.12
        max: 0.18
    leg_top_size:
        default: 0.044
        doc: Side of the square leg section at the top.
        unit: m
        category: Legs
        min: 0.03
        max: 0.06
    leg_foot_size:
        default: 0.0265
        doc: Side of the square leg section at the floor.
        unit: m
        category: Legs
        min: 0.018
        max: 0.044
    leg_block:
        default: 0.064
        doc: Length of the upright inner face at the top of a leg, before the taper starts.
        unit: m
        category: Legs
        min: 0.05
        max: 0.12
    leg_blend:
        default: 0.05
        doc: Length over which the upright inner face eases into the taper.
        unit: m
        category: Legs
        min: 0.01
        max: 0.08
    edge_radius:
        default: 0.0018
        doc: Rounding of the edges of legs, aprons and stretchers.
        unit: m
        category: Legs
        min: 0.0005
        max: 0.004
    # ── Rails ──
    apron_height:
        default: 0.0505
        doc: Height of the four aprons under the seat.
        unit: m
        category: Rails
        min: 0.03
        max: 0.06
    apron_thickness:
        default: 0.018
        doc: Thickness of the aprons.
        unit: m
        category: Rails
        min: 0.012
        max: 0.025
    apron_recess:
        default: 0.009
        doc: How far the aprons sit behind the outer faces of the legs under the seat.
        unit: m
        category: Rails
        min: 0.002
        max: 0.015
    stretcher_height:
        default: 0.0288
        doc: Height of a stretcher's section.
        unit: m
        category: Rails
        min: 0.02
        max: 0.045
    stretcher_thickness:
        default: 0.02
        doc: Thickness of a stretcher's section.
        unit: m
        category: Rails
        min: 0.012
        max: 0.026
    stretcher_recess:
        default: 0.003
        doc: How far a stretcher's top edge sits behind the outer faces of the legs.
        unit: m
        category: Rails
        min: 0.001
        max: 0.01
    front_stretcher_y:
        default: 0.1805
        doc: Underside of the front and back stretchers above the floor.
        unit: m
        category: Rails
        min: 0.08
        max: 0.35
    side_stretcher_y:
        default: 0.222
        doc: Underside of the two side stretchers above the floor.
        unit: m
        category: Rails
        min: 0.08
        max: 0.4
    # ── Finish ──
    frame_tint:
        default: [1, 1, 1, 1]
        doc: Tint multiplied onto the solid wood of the frame.
        kind: color
        category: Finish
    seat_tint:
        default: [1, 1, 1, 1]
        doc: Tint multiplied onto the seat veneer.
        kind: color
        category: Finish
    varnish_roughness:
        default: 0.55
        doc: Roughness of the satin varnish.
        category: Finish
        min: 0.1
        max: 1

assets:
    # Measurements shared by several parts.
    dims:
        expression: |
            const seatTop = params.height - params.lip_rise
            const underside = seatTop - params.seat_thickness
            const sharp = Math.min(1, Math.max(0, 1 - params.lip_rise / params.bend_radius))
            return {
                seatTop, underside,
                bendZ: -params.seat_back + params.bend_radius + params.seat_thickness,
                bendY: seatTop + params.bend_radius,
                bendAngle: Math.acos(sharp),
                lipStraight: Math.max(0, params.lip_rise - params.bend_radius),
                over: 0.01,
                embed: 0.0005,
            }

    # ══ TEXTURES ══ computed from noise, never imported.

    # Straight grain running along the image rows' normal (V): soft colour bands, fibres
    # and short dark pores, as one field around 0.5.
    grain:
        doc: |
            A [rows, cols] wood grain field: 0 dark, 1 light, grain running along V.
        params:
            rows: 1024
            cols: 2048
            seed: 1
            bands: 28
        render:
            expression: |
                const rows = params.rows, cols = params.cols, seed = params.seed, bands = params.bands
                const size = [rows, cols]
                // Noise on few rows, stretched to full height, becomes long fibres.
                const field = (r, scale, s) => Reshape({
                    input: Sum({ input: Resize({
                        input: Image(Noise({ shape: [r, cols], seed: seed + s, scale })), size }).values, axis: 2 }),
                    newShape: size })
                const broad = field(48, bands, 1)
                const mid = field(32, bands * 5, 2)
                const fine = field(64, cols / 5, 3)
                const pore = field(256, cols / 2.2, 4)
                const cloud = field(24, 9, 5)
                const figure = 0.5 + (broad - 0.5) * 0.75 + (cloud - 0.5) * 0.45 + (mid - 0.5) * 0.42 + (fine - 0.5) * 0.36
                return Clamp({ input: figure - Smoothstep({ input: pore, edge0: 0.6, edge1: 0.9 }) * 0.22,
                    min: 0, max: 1 })

    ramp:
        doc: |
            Maps a 0..1 field to a dark, middle and light colour (display values, 0 to 255).
        params:
            field: [[0, 1]]
            dark: [90, 55, 20]
            middle: [140, 92, 40]
            light: [180, 125, 65]
        render:
            expression: |
                const lo = Clamp({ input: params.field * 2, min: 0, max: 1 })
                const hi = Clamp({ input: params.field * 2 - 1, min: 0, max: 1 })
                const ch = i => (params.dark[i] * (1 - lo) + params.middle[i] * (lo - hi) + params.light[i] * hi) / 255
                return StackAxis({ input: [ch(0), ch(1), ch(2)], axis: 2 })

    # Solid wood: 0.8 m across the grain (four 0.2 m boards, one per leg), 0.64 m along it.
    solid_grain:
        expression: |
            const g = assets.grain({ rows: 1024, cols: 2048, seed: 11, bands: 44 })
            // One dark knot near the foot of the front left leg, on its front face.
            const [x, y] = Coords({ shape: [1024, 2048], normalize: true })
            const kx = (x * 0.8 - 0.113) / 0.0075, ky = (y * 0.64 - 0.078) / 0.017
            const r = Sqrt(kx * kx + ky * ky) + (g - 0.5) * 0.5
            const core = 1 - Smoothstep({ input: r, edge0: 0.15, edge1: 1.5 })
            const rim = Smoothstep({ input: r, edge0: 0.7, edge1: 0.95 }) * (1 - Smoothstep({ input: r, edge0: 0.95, edge1: 1.25 }))
            return Clamp({ input: g - core * 0.55 - rim * 0.45, min: 0, max: 1 })
    solid_wood:
        op: Material
        with:
            color:
                expression: |
                    Image(assets.ramp({ field: assets.solid_grain,
                        dark: [92, 57, 27], middle: [146, 97, 51], light: [182, 130, 76] }))
                produces: IMAGE
            roughness:
                expression: |
                    Image(1 - assets.solid_grain * 0.25)
                produces: IMAGE
            colorFactor:
                param: frame_tint
            roughnessFactor:
                param: varnish_roughness
            specularFactor: 0.6
            density: 700

    # Seat veneer: left half of the image is the sitting side, right half the underside
    # and back. Each half is 0.4 m across the grain and 0.48 m along it.
    veneer_grain:
        expression: |
            const g = assets.grain({ rows: 1024, cols: 2048, seed: 47, bands: 24 })
            const [cx, cy] = Coords({ shape: [1024, 2048], normalize: true })
            const x = cx * 0.8 - 0.2, s = cy * 0.48 - 0.12
            const wob = (g - 0.5) * 0.0012
            // Pale sapwood strip on the sitting side: straight glue joint on the right,
            // left edge running into it in a point towards the front.
            const reach = Clamp({ input: (0.275 - s) / 0.33, min: 0, max: 1 })
            const right = 0.004 + (0.12 + s) * 0.012
            const left = right - 0.028 * reach ** 0.75
            const strip = Smoothstep({ input: x - left + wob, edge0: -0.0008, edge1: 0.0012 })
                * (1 - Smoothstep({ input: x - right, edge0: -0.0004, edge1: 0.0004 }))
                * Smoothstep({ input: reach, edge0: 0, edge1: 0.03 })
            // A second pale strip on the back.
            const bx = x - 0.4 + 0.118
            const back = Smoothstep({ input: bx, edge0: -0.0115, edge1: -0.0105 })
                * (1 - Smoothstep({ input: bx, edge0: 0.0105, edge1: 0.0115 }))
            // Softer pale bands left and right of the middle.
            const soft = Exp(-(((x + 0.112) / 0.012) ** 2)) + Exp(-(((x - 0.125) / 0.018) ** 2))
            const pale = Clamp({ input: strip + back * 0.9, min: 0, max: 1 })
            return { base: g * 0.92 + soft * 0.16, pale, grain: g }
    veneer:
        op: Material
        with:
            color:
                expression: |
                    const { base, pale, grain } = assets.veneer_grain
                    const heart = assets.ramp({ field: Clamp({ input: base, min: 0, max: 1 }),
                        dark: [112, 66, 30], middle: [165, 107, 56], light: [198, 141, 80] })
                    const sap = assets.ramp({ field: grain, dark: [180, 122, 62], middle: [208, 151, 84], light: [226, 174, 108] })
                    const k = Reshape({ input: pale, newShape: [1024, 2048, 1] })
                    return Image(heart * (1 - k) + sap * k)
                produces: IMAGE
            roughness:
                expression: |
                    Image(1 - assets.veneer_grain.grain * 0.2)
                produces: IMAGE
            colorFactor:
                param: seat_tint
            roughnessFactor:
                param: varnish_roughness
            specularFactor: 0.6
            density: 700

    # Cut edge of the plywood: pale plies separated by thin dark cross-plies.
    ply_edge:
        op: Material
        with:
            color:
                expression: |
                    const size = [96, 2048]
                    const [x, y] = Coords({ shape: size, normalize: true })
                    const n = Noise({ shape: size, seed: 5, scale: 24 }) - 0.5
                    const speck = Noise({ shape: size, seed: 6, scale: 420 }) - 0.5
                    const plies = 5
                    const phase = (y + n * 0.02) * plies
                    const d = Abs(phase - Round(phase))
                    const line = 1 - Smoothstep({ input: d, edge0: 0.06, edge1: 0.2 })
                    const inner = Smoothstep({ input: y, edge0: 0.05, edge1: 0.1 }) * (1 - Smoothstep({ input: y, edge0: 0.9, edge1: 0.95 }))
                    const tone = 0.72 + n * 0.5 + speck * 0.4 - line * inner * 0.5 - (1 - inner) * 0.2
                    return Image(assets.ramp({ field: Clamp({ input: tone, min: 0, max: 1 }),
                        dark: [128, 80, 40], middle: [188, 132, 76], light: [228, 176, 116] }))
                produces: IMAGE
            roughness:
                expression: |
                    Image(Fill({ value: 1, shape: [4, 4] }))
                produces: IMAGE
            roughnessFactor:
                expression: |
                    Math.min(1, params.varnish_roughness * 1.15)
            specularFactor: 0.6
            density: 700

    # ══ GRAIN MAPPING ══ wraps the solid-wood texture around a stick, grain along it.
    along_grain:
        doc: |
            Rebuilds a stick-shaped solid with texture coordinates whose grain follows the
            stick and runs on around its edges. `outer` is where the stick's outer faces lie
            on the two cross axes at along = 0, `slope` how they shift per meter.
        params:
            solid:
                empty: MESHES
            axis: 1
            outer: [0, 0]
            slope: [0, 0]
            board: 0
            shift: 0.03
        render:
            expression: |
                const L = params.axis, A = L === 0 ? 1 : 0, B = L === 2 ? 1 : 2
                const [oa, ob] = [...params.outer], [sa, sb] = [...params.slope]
                const V = [], N = [], UV = [], T = []
                for (let k = 0; k < params.solid.length; k++) {
                    const m = params.solid.meshes[k]
                    const vs = [...m.vertices].map(v => [...v]), ns = [...m.normals].map(v => [...v])
                    for (const t of m.triangles) {
                        const c = [...t], [p, q, r] = c.map(i => vs[i])
                        const e = [0, 1, 2].map(i => q[i] - p[i]), f = [0, 1, 2].map(i => r[i] - p[i])
                        const n = [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]]
                        const side = Math.max(n[A], n[B], -n[A], -n[B])
                        const cap = Math.abs(n[L]) > 2 * side
                        for (const i of c) {
                            const v = vs[i], a = oa + sa * v[L] - v[A], b = ob + sb * v[L] - v[B]
                            const u = side === n[A] || side === n[B] ? a - b : side === -n[A] ? a + b : -a - b
                            T.push(V.length)
                            V.push(v); N.push(ns[i])
                            UV.push([((cap ? a : u) + 0.1 + params.board * 0.2) / 0.8,
                                (v[L] + params.shift + (cap ? b : 0)) / 0.64])
                        }
                    }
                }
                return Mesh({ vertices: V, normals: N, materialUVs: UV,
                    triangles: Reshape({ input: T, newShape: [T.length / 3, 3] }) })
            produces: MESHES

    # ══ LEGS ══
    # Outline of a leg seen from one side: straight sloping outer edge, inner edge
    # upright under the seat, then easing into the taper.
    leg_outline:
        doc: |
            Leg silhouette (2D X = distance from the center, 2D Y = height).
        params:
            foot: 0.25
            top: 0.15
            underside: 0.58
            top_size: 0.044
            foot_size: 0.0265
            block: 0.064
            blend: 0.05
            over: 0.01
        render:
            op: Polygon
            with:
                points:
                    expression: |
                        const outer = y => params.foot + (params.top - params.foot) * y / params.underside
                        const kink = params.underside - params.block
                        const xi = params.top - params.top_size, fi = params.foot - params.foot_size
                        const taper = y => fi + (xi - fi) * y / kink
                        const a = [xi, kink + params.blend / 2], c = [taper(kink - params.blend / 2), kink - params.blend / 2]
                        const bend = [...Array(9).keys()].map(i => {
                            const t = i / 8, u = 1 - t
                            return [u * u * a[0] + 2 * u * t * xi + t * t * c[0], u * u * a[1] + 2 * u * t * kink + t * t * c[1]]
                        })
                        const lo = -params.over, hi = params.underside + params.over
                        return [[outer(lo), lo], [outer(hi), hi], [xi, hi], ...bend, [taper(lo), lo]]

    # A leg is cut twice, like the real one: the front silhouette crossed with the side
    # silhouette. Built longer than needed, rounded, then cut level at floor and seat.
    leg_solid:
        doc: |
            One leg in the +X +Z quarter.
        params:
            front:
                empty: POLYGONS
            side:
                empty: POLYGONS
            top: 0.58
            edge_radius: 0.002
        render:
            pipe:
              - op: Intersection
                input:
                    items:
                      - op: Transform
                        with:
                            rotate: [-90, 0, 0]
                            translate: [0, 0, 0.4]
                        input:
                            op: Extrude
                            with:
                                height: 0.4
                            input:
                                param: front
                      - op: Transform
                        with:
                            rotate: [-90, -90, 0]
                        input:
                            op: Extrude
                            with:
                                height: 0.4
                            input:
                                param: side
              - op: Fillet
                with:
                    radius:
                        param: edge_radius
                    resolution: 12
              - op: TrimByPlane
                with:
                    normal: [0, 1, 0]
                    originOffset: 0
              - op: TrimByPlane
                with:
                    normal: [0, -1, 0]
                    originOffset:
                        expression: |
                            -params.top
    outline_x:
        expression: |
            assets.leg_outline({ foot: params.width / 2, top: params.leg_top_x, underside: assets.dims.underside,
                top_size: params.leg_top_size, foot_size: params.leg_foot_size,
                block: params.leg_block, blend: params.leg_blend, over: assets.dims.over })
        produces: POLYGONS
    outline_front:
        expression: |
            assets.leg_outline({ foot: params.depth / 2, top: params.leg_top_front, underside: assets.dims.underside,
                top_size: params.leg_top_size, foot_size: params.leg_foot_size,
                block: params.leg_block, blend: params.leg_blend, over: assets.dims.over })
        produces: POLYGONS
    outline_back:
        expression: |
            assets.leg_outline({ foot: params.depth / 2, top: params.leg_top_back, underside: assets.dims.underside,
                top_size: params.leg_top_size, foot_size: params.leg_foot_size,
                block: params.leg_block, blend: params.leg_blend, over: assets.dims.over })
        produces: POLYGONS
    front_leg_solid:
        use:
            asset: leg_solid
        with:
            front:
                asset: outline_x
            side:
                asset: outline_front
            top:
                expression: |
                    assets.dims.underside + assets.dims.embed
            edge_radius:
                param: edge_radius
    back_leg_solid:
        use:
            asset: leg_solid
        with:
            front:
                asset: outline_x
            side:
                asset: outline_back
            top:
                expression: |
                    assets.dims.underside + assets.dims.embed
            edge_radius:
                param: edge_radius
    legs:
        expression: |
            const under = assets.dims.underside
            const leg = (solid, topZ, sx, sz, board) => Transform({
                scale: [sx, 1, sz],
                input: assets.along_grain({ solid, axis: 1, board,
                    outer: [params.width / 2, params.depth / 2],
                    slope: [(params.leg_top_x - params.width / 2) / under, (topZ - params.depth / 2) / under] }),
            })
            return Group([
                leg(assets.front_leg_solid, params.leg_top_front, -1, 1, 0),
                leg(assets.front_leg_solid, params.leg_top_front, 1, 1, 1),
                leg(assets.back_leg_solid, params.leg_top_back, 1, -1, 2),
                leg(assets.back_leg_solid, params.leg_top_back, -1, -1, 3),
            ])
        produces: MESHES

    # ══ RAILS ══ aprons and stretchers are the same thing: a stick between two legs,
    # built along X with its outer face on Z = 0 and its underside on Y = 0.
    rail_solid:
        doc: |
            A stick with softened edges.
        params:
            length: 0.3
            height: 0.03
            thickness: 0.02
            edge_radius: 0.002
        render:
            op: Fillet
            with:
                radius:
                    param: edge_radius
                resolution: 12
            input:
                op: Box
                with:
                    size:
                        expression: |
                            [params.length, params.height, params.thickness]
                    anchor: [0.5, 0, 1]
    # Where the rails meet the legs. `tenon` is how far a rail runs into a leg.
    joints:
        expression: |
            const under = assets.dims.underside, tenon = 0.012
            const outer = (foot, top, y) => foot + (top - foot) * y / under
            const inner = (foot, top, y) => {
                const f = foot - params.leg_foot_size, t = top - params.leg_top_size
                return f + (t - f) * Math.min(1, y / (under - params.leg_block))
            }
            const w = params.width / 2, d = params.depth / 2
            const yf = params.front_stretcher_y, ys = params.side_stretcher_y, h = params.stretcher_height
            const mid = (params.leg_top_front - params.leg_top_back) / 2
            return {
                apronY: under - params.apron_height,
                apronX: 2 * (params.leg_top_x - params.leg_top_size + tenon),
                apronZ: params.leg_top_front + params.leg_top_back - 2 * params.leg_top_size + 2 * tenon,
                apronMid: mid,
                frontX: 2 * (inner(w, params.leg_top_x, yf) + tenon),
                frontZ: outer(d, params.leg_top_front, yf + h) - params.stretcher_recess,
                backZ: outer(d, params.leg_top_back, yf + h) - params.stretcher_recess,
                sideZ: inner(d, params.leg_top_front, ys) + inner(d, params.leg_top_back, ys) + 2 * tenon,
                sideMid: (inner(d, params.leg_top_front, ys) - inner(d, params.leg_top_back, ys)) / 2,
                sideX: outer(w, params.leg_top_x, ys + h) - params.stretcher_recess,
            }
    aprons:
        expression: |
            const j = assets.joints, height = params.apron_height + assets.dims.embed, y = j.apronY
            const rail = (length, board, shift) => assets.along_grain({ axis: 0, outer: [height, 0], board, shift,
                solid: assets.rail_solid({ length, height, thickness: params.apron_thickness, edge_radius: params.edge_radius }) })
            const put = (input, turn, translate) => Transform({ input, rotate: [0, turn, 0], translate })
            const r = params.apron_recess
            return Group([
                put(rail(j.apronX, 1, 0.28), 0, [0, y, params.leg_top_front - r]),
                put(rail(j.apronX, 2, 0.4), 180, [0, y, -params.leg_top_back + r]),
                put(rail(j.apronZ, 3, 0.25), 90, [params.leg_top_x - r, y, j.apronMid]),
                put(rail(j.apronZ, 0, 0.42), -90, [-params.leg_top_x + r, y, j.apronMid]),
            ])
        produces: MESHES
    stretchers:
        expression: |
            const j = assets.joints, height = params.stretcher_height
            const rail = (length, board, shift) => assets.along_grain({ axis: 0, outer: [height, 0], board, shift,
                solid: assets.rail_solid({ length, height, thickness: params.stretcher_thickness, edge_radius: params.edge_radius }) })
            const put = (input, turn, translate) => Transform({ input, rotate: [0, turn, 0], translate })
            const yf = params.front_stretcher_y, ys = params.side_stretcher_y
            return Group([
                put(rail(j.frontX, 2, 0.34), 0, [0, yf, j.frontZ]),
                put(rail(j.frontX, 3, 0.3), 180, [0, yf, -j.backZ]),
                put(rail(j.sideZ, 1, 0.38), 90, [j.sideX, ys, j.sideMid]),
                put(rail(j.sideZ, 2, 0.26), -90, [-j.sideX, ys, j.sideMid]),
            ])
        produces: MESHES

    # ══ SEAT ══ side profile of the bent board, extruded across, with the front corners
    # rounded as seen from above and the lip corners rounded as seen from the front.
    seat_profile:
        op: Polygon
        with:
            points:
                expression: |
                    const { seatTop, underside, bendZ, bendY, bendAngle, lipStraight } = assets.dims
                    const steps = 28, R = params.bend_radius, t = params.seat_thickness
                    const arc = r => [...Array(steps + 1).keys()].map(i => {
                        const a = bendAngle * i / steps
                        return [bendZ - r * Math.sin(a), bendY - r * Math.cos(a)]
                    })
                    const up = ([z, y]) => [z, y + lipStraight]
                    const inside = arc(R), outside = arc(R + t).reverse()
                    const lip = lipStraight > 0 ? [up(inside[steps]), up(outside[0])] : []
                    return [[params.seat_front, underside], [params.seat_front, seatTop], ...inside, ...lip, ...outside]
    seat_plan:
        op: Rect
        with:
            size:
                expression: |
                    [params.seat_width, params.seat_front + 0.6]
            anchor: [0.5, 1]
            cornerRadius:
                expression: |
                    [params.front_corner_radius, params.front_corner_radius]
            resolution: 72
    lip_elevation:
        op: Rect
        with:
            size:
                expression: |
                    [params.seat_width, 0.5]
            anchor: [0.5, 1]
            cornerRadius:
                expression: |
                    [params.lip_corner_radius, params.lip_corner_radius]
            resolution: 72
    seat_solid:
        pipe:
          - op: Intersection
            input:
                items:
                  - op: Transform
                    with:
                        rotate: [-90, -90, 0]
                        translate: [-0.4, 0, 0]
                    input:
                        op: Extrude
                        with:
                            height: 0.8
                        input:
                            asset: seat_profile
                  - op: Transform
                    with:
                        translate:
                            expression: |
                                [0, 0, params.seat_front]
                    input:
                        op: Extrude
                        with:
                            height: 1
                        input:
                            asset: seat_plan
                  - op: Transform
                    with:
                        rotate: [-90, 0, 0]
                        translate:
                            expression: |
                                [0, params.height, 0.5]
                    input:
                        op: Extrude
                        with:
                            height: 1
                        input:
                            asset: lip_elevation
          - op: Chamfer
            with:
                distance: 0.001
                minSharpAngle: 40

    # Veneer grain follows the bend; the cut edge shows the plies all the way round.
    seat:
        expression: |
            const { seatTop, bendZ, bendY, bendAngle, lipStraight } = assets.dims
            const R = params.bend_radius, thick = params.seat_thickness, W = params.seat_width / 2
            // Position in the flat board: s along the grain, d below the sitting side,
            // and the sitting side's normal [y, z].
            const flat = (y, z) => {
                if (z >= bendZ) return { s: z - bendZ, d: seatTop - y, ny: 1, nz: 0 }
                if (y > bendY && lipStraight > 0)
                    return { s: -R * bendAngle - (y - bendY), d: bendZ - R - z, ny: 0, nz: 1 }
                const r = Math.hypot(bendZ - z, bendY - y)
                return { s: -R * Math.atan2(bendZ - z, bendY - y), d: r - R, ny: (bendY - y) / r, nz: (bendZ - z) / r }
            }
            const face = { V: [], N: [], UV: [], T: [] }, edge = { V: [], N: [], UV: [], T: [] }
            for (let k = 0; k < assets.seat_solid.length; k++) {
                const m = assets.seat_solid.meshes[k]
                const vs = [...m.vertices].map(v => [...v]), ns = [...m.normals].map(v => [...v])
                for (const t of m.triangles) {
                    const c = [...t], [p, q, r] = c.map(i => vs[i])
                    const e = [0, 1, 2].map(i => q[i] - p[i]), f = [0, 1, 2].map(i => r[i] - p[i])
                    const n = [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]]
                    const mid = flat((p[1] + q[1] + r[1]) / 3, (p[2] + q[2] + r[2]) / 3)
                    const up = (n[1] * mid.ny + n[2] * mid.nz) / (Math.hypot(...n) || 1)
                    const to = Math.abs(up) > 0.9 ? face : edge
                    const sign = (p[0] + q[0] + r[0]) < 0 ? -1 : 1
                    for (const i of c) {
                        const v = vs[i], { s, d, ny, nz } = flat(v[1], v[2]), g = Math.sign(up)
                        to.T.push(to.V.length)
                        to.V.push(v)
                        // The faces shade smoothly across the bend, the edge keeps its normals.
                        to.N.push(to === face ? [0, ny * g, nz * g] : ns[i])
                        if (to === face) {
                            to.UV.push([(v[0] + 0.2 + (up > 0 ? 0 : 0.4)) / 0.8, (s + 0.12) / 0.48])
                        } else {
                            const run = mid.s > 0 ? s + W - Math.abs(v[0]) : s - W + Math.abs(v[0])
                            to.UV.push([0.5 + sign * (run + 0.32) / 2, Math.min(1, Math.max(0, d / thick))])
                        }
                    }
                }
            }
            const build = ({ V, N, UV, T }, material) => Mesh({ vertices: V, normals: N, materialUVs: UV, material,
                triangles: Reshape({ input: T, newShape: [T.length / 3, 3] }) })
            return Group([build(face, assets.veneer), build(edge, assets.ply_edge)])
        produces: MESHES

render:
    pipe:
      - group:
          - part: seat
            input:
                asset: seat
          - op: ApplyMaterial
            with:
                material:
                    asset: solid_wood
            input:
                group:
                  - part: legs
                    input:
                        asset: legs
                  - part: aprons
                    input:
                        asset: aprons
                  - part: stretchers
                    input:
                        asset: stretchers
      - op: RigidBody
      - part: stool
