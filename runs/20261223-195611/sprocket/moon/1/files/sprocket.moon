moon: "1.0"
doc: |
    Motorcycle front (countershaft) sprocket, 13 teeth for 520 chain: a lathe-turned
    blank with a raised hub and crowned tooth sides, a milled tooth outline, ball-milled
    scallops in the tooth gaps, eight lightening holes and a 15-groove splined bore.
    Meters, Y up, bottom face on y = 0. Dimensions were measured on the scan.
params:
    # ── Placement ──
    axis_x:
        default: -0.000004
        doc: X position of the sprocket axis (as in the scan).
        unit: m
        category: Placement
    axis_z:
        default: -0.000497
        doc: Z position of the sprocket axis (as in the scan).
        unit: m
        category: Placement
    # ── Blank ──
    plate_thickness:
        default: 0.00583
        doc: Thickness of the toothed plate.
        unit: m
        category: Blank
        min: 0.004
        max: 0.008
    hub_radius:
        default: 0.017
        doc: Outer radius of the raised hub.
        unit: m
        category: Blank
        min: 0.0155
        max: 0.0175
    total_height:
        default: 0.00881
        doc: Height from the bottom face to the hub face.
        unit: m
        category: Blank
        min: 0.0075
        max: 0.02
    hub_fillet:
        default: 0.001
        doc: Fillet radius between hub and plate.
        unit: m
        category: Blank
        min: 0.0002
        max: 0.0012
    hub_edge_round:
        default: 0.00035
        doc: Rounding of the hub's top outer edge.
        unit: m
        category: Blank
        min: 0.0001
        max: 0.0008
    # ── Teeth ──
    teeth:
        default: 13
        doc: Number of teeth. The seat centers stay on the pitch circle; tip and crown follow its radius.
        category: Teeth
        min: 12
        max: 17
        step: 1
    chain_pitch:
        default: 0.015875
        doc: Chain pitch (520 chain, 5/8 inch).
        unit: m
        category: Teeth
    tooth_phase:
        default: -7.638
        doc: Angle of the first tooth center, from +X toward +Z.
        unit: deg
        category: Teeth
    tip_height:
        default: 0.00264
        doc: Tooth tip radius minus pitch circle radius.
        unit: m
        category: Teeth
        min: 0.001
        max: 0.0035
    seat_radius:
        default: 0.005475
        doc: Radius of the roller seat between two teeth.
        unit: m
        category: Teeth
        min: 0.0051
        max: 0.0058
    seat_shift:
        default: 0.00045
        doc: Distance of the seat arc's center outside the pitch circle.
        unit: m
        category: Teeth
        min: 0
        max: 0.001
    seat_angle:
        default: 57.8
        doc: Half angle of the roller seat arc.
        unit: deg
        category: Teeth
    flank_radius:
        default: 0.0271
        doc: Radius of the shallow concave flank above the seat.
        unit: m
        category: Teeth
    flank_angle:
        default: 63.1
        doc: Steepest flank angle, where the flank turns into the convex tip curve.
        unit: deg
        category: Teeth
    tip_curve_radius:
        default: 0.00765
        doc: Radius of the convex curve toward the tooth tip.
        unit: m
        category: Teeth
    crown_radius:
        default: 0.015
        doc: Radius of the arc that narrows the teeth on both sides.
        unit: m
        category: Teeth
        min: 0.0125
        max: 0.04
    crown_width:
        default: 0.00671
        doc: Radial distance from the tip over which the teeth narrow.
        unit: m
        category: Teeth
        min: 0.002
        max: 0.008
    tip_edge_round:
        default: 0.0003
        doc: Rounding of the edges between the tooth sides and the tip.
        unit: m
        category: Teeth
        min: 0.00005
        max: 0.0005
    # ── Scallops ──
    scallop_radius:
        default: 0.00505
        doc: Radius of the ball cutter that relieves each tooth gap on both faces.
        unit: m
        category: Scallops
        min: 0.004
        max: 0.007
    scallop_depth:
        default: 0.00116
        doc: Depth of the scallops below the plate faces.
        unit: m
        category: Scallops
        min: 0.0003
        max: 0.002
    scallop_inset:
        default: 0.00425
        doc: Distance of the scallop centers inside the pitch circle.
        unit: m
        category: Scallops
    # ── Holes ──
    hole_count:
        default: 8
        doc: Number of lightening holes.
        category: Holes
        min: 3
        max: 10
        step: 1
    hole_diameter:
        default: 0.005
        doc: Diameter of the lightening holes.
        unit: m
        category: Holes
        min: 0.002
        max: 0.006
    hole_ring_radius:
        default: 0.02104
        doc: Radius of the circle through the hole centers.
        unit: m
        category: Holes
    hole_phase:
        default: 12.48
        doc: Angle of the first hole, from +X toward +Z.
        unit: deg
        category: Holes
    hole_ring_offset:
        default: 0.00023
        doc: Eccentricity of the hole circle along X, as measured (0 = concentric).
        unit: m
        category: Holes
    hole_chamfer_width:
        default: 0.00054
        doc: Radial width of the chamfer on both hole rims.
        unit: m
        category: Holes
        min: 0.0001
        max: 0.001
    hole_chamfer_depth:
        default: 0.00021
        doc: Depth of the chamfer on both hole rims.
        unit: m
        category: Holes
        min: 0.0001
        max: 0.001
    # ── Splined bore ──
    spline_count:
        default: 15
        doc: Number of spline grooves.
        category: Splined bore
        min: 10
        max: 18
        step: 1
    spline_phase:
        default: -1.987
        doc: Angle of the first groove center, from +X toward +Z.
        unit: deg
        category: Splined bore
    spline_major_radius:
        default: 0.012524
        doc: Radius at the bottom of the grooves.
        unit: m
        category: Splined bore
    spline_minor_radius:
        default: 0.011023
        doc: Radius at the crests between the grooves.
        unit: m
        category: Splined bore
    spline_half_width:
        default: 0.00101
        doc: Half width of a groove, measured 12 mm from the axis.
        unit: m
        category: Splined bore
    spline_flank_angle:
        default: 29.8
        doc: Angle of the groove flanks to the groove's center line.
        unit: deg
        category: Splined bore
    spline_crest_round:
        default: 0.00078
        doc: Rounding of the crest corners.
        unit: m
        category: Splined bore
        min: 0.0001
        max: 0.0009
    bore_chamfer_radius:
        default: 0.01312
        doc: Outer radius of the lead-in chamfer on both ends of the bore.
        unit: m
        category: Splined bore
        min: 0.0126
        max: 0.0145
    bore_chamfer_angle:
        default: 21
        doc: Slope of the lead-in chamfer against the face.
        unit: deg
        category: Splined bore
        min: 5
        max: 45
    # ── Finish ──
    steel_color:
        default: [0.40, 0.40, 0.41]
        doc: Base color of the bare hardened steel (linear).
        kind: color
        category: Finish
    steel_roughness:
        default: 0.42
        doc: Mean roughness of the satin steel surface.
        category: Finish
        min: 0.1
        max: 0.9
assets:
    # Radii that several cuts share.
    dims:
        expression: |
            const pitchR = params.chain_pitch / 2 / Math.sin(Math.PI / params.teeth)
            return { pitchR, tipR: pitchR + params.tip_height, gap: 360 / params.teeth }

    # ── BLANK ── half section (2D X = radius, 2D Y = height) turned around the axis.
    # Each corner is [radius, height, rounding].
    blank_section:
        op: Polygon
        with:
            points:
                expression: |
                    const tipR = assets.dims.tipR
                    const T = params.plate_thickness, H = params.total_height
                    const ri = params.spline_minor_radius
                    const drop = (params.bore_chamfer_radius - ri) * Math.tan(params.bore_chamfer_angle * Math.PI / 180)
                    const crownStart = tipR - params.crown_width
                    // Every curve starts and ends with a short step, so that the blended shading
                    // of the curve does not spread over the flat face beside it.
                    const lead = 0.035
                    const n = 12
                    const crown = []
                    for (let i = 0; i <= n; i++) {
                        const x = i === 0 ? 0 : i === 1 ? params.crown_radius * lead / 4 : params.crown_width * (i - 1) / (n - 1)
                        crown.push([crownStart + x, params.crown_radius - Math.sqrt(params.crown_radius ** 2 - x * x)])
                    }
                    const edge = i => i === n ? params.tip_edge_round : 0
                    const corners = [
                        [ri, drop, 0.0004],
                        [params.bore_chamfer_radius, 0, 0.0002],
                        ...crown.map(([r, d], i) => [r, d, edge(i)]),
                        ...crown.map(([r, d], i) => [r, T - d, edge(i)]).reverse(),
                        [params.hub_radius, T, params.hub_fillet],
                        [params.hub_radius, H, params.hub_edge_round],
                        [params.bore_chamfer_radius, H, 0.0002],
                        [ri, H - drop, 0.0004],
                    ]
                    const out = []
                    corners.forEach(([x, y, r], i) => {
                        const a = corners[(i + corners.length - 1) % corners.length]
                        const b = corners[(i + 1) % corners.length]
                        const la = Math.hypot(a[0] - x, a[1] - y), lb = Math.hypot(b[0] - x, b[1] - y)
                        const u = [(a[0] - x) / la, (a[1] - y) / la], v = [(b[0] - x) / lb, (b[1] - y) / lb]
                        const half = Math.acos(Math.max(-1, Math.min(1, u[0] * v[0] + u[1] * v[1]))) / 2
                        if (r === 0 || half > 1.55) { out.push([x, y]); return }
                        const t = Math.min(r / Math.tan(half), la * 0.9, lb * 0.9), rr = t * Math.tan(half)
                        const m = Math.hypot(u[0] + v[0], u[1] + v[1]), k = rr / Math.sin(half) / m
                        const c = [x + (u[0] + v[0]) * k, y + (u[1] + v[1]) * k]
                        const s = Math.atan2(y + u[1] * t - c[1], x + u[0] * t - c[0])
                        const e = Math.atan2(y + v[1] * t - c[1], x + v[0] * t - c[0])
                        const sweep = Math.atan2(Math.sin(e - s), Math.cos(e - s))
                        const steps = Math.max(3, Math.ceil(Math.abs(sweep) / 0.16))
                        const first = Math.min(lead / Math.abs(sweep), 0.5 / steps)
                        const stops = [0, first]
                        for (let j = 1; j < steps; j++) stops.push(j / steps)
                        for (const f of [...stops, 1 - first, 1]) {
                            const g = s + sweep * f
                            out.push([c[0] + rr * Math.cos(g), c[1] + rr * Math.sin(g)])
                        }
                    })
                    return out
    blank:
        op: Revolve
        with:
            resolution: 180
        input:
            asset: blank_section

    # ── TOOTH OUTLINE ── one tooth gap from three tangent arcs (seat, concave flank,
    # convex tip curve), mirrored and repeated. It runs past the tip circle, where the
    # turned blank ends the teeth.
    tooth_outline:
        op: Polygon
        with:
            points:
                expression: |
                    const rad = Math.PI / 180
                    const a1 = params.seat_angle * rad, a2 = params.flank_angle * rad
                    const vc = assets.dims.pitchR + params.seat_shift
                    const half = []
                    for (let i = 0; i <= 18; i++) {
                        const a = a1 * i / 18
                        half.push([params.seat_radius * Math.sin(a), vc - params.seat_radius * Math.cos(a)])
                    }
                    let e = half[half.length - 1]
                    let c = [e[0] - params.flank_radius * Math.sin(a1), e[1] + params.flank_radius * Math.cos(a1)]
                    for (let i = 1; i <= 6; i++) {
                        const a = a1 + (a2 - a1) * i / 6
                        half.push([c[0] + params.flank_radius * Math.sin(a), c[1] - params.flank_radius * Math.cos(a)])
                    }
                    e = half[half.length - 1]
                    c = [e[0] + params.tip_curve_radius * Math.sin(a2), e[1] - params.tip_curve_radius * Math.cos(a2)]
                    // Follow the tip curve past the tip circle, then leave radially.
                    const over = assets.dims.tipR + 0.0004
                    const limit = Math.PI / params.teeth * 0.97
                    for (let i = 1; i <= 60; i++) {
                        const a = a2 - i * 1.2 * rad
                        const q = [c[0] - params.tip_curve_radius * Math.sin(a), c[1] + params.tip_curve_radius * Math.cos(a)]
                        if (Math.atan2(q[0], q[1]) > limit || a < 0) break
                        half.push(q)
                        if (Math.hypot(q[0], q[1]) > over) break
                    }
                    e = half[half.length - 1]
                    const g = Math.atan2(e[0], e[1]), far = assets.dims.tipR + 0.003
                    half.push([far * Math.sin(g), far * Math.cos(g)])
                    const gap = [...half.slice(1).reverse().map(([u, v]) => [-u, v]), ...half]
                    const out = []
                    for (let k = 0; k < params.teeth; k++) {
                        const t = (params.tooth_phase + (k + 0.5) * assets.dims.gap) * rad
                        for (const [u, v] of gap)
                            out.push([v * Math.cos(t) - u * Math.sin(t), v * Math.sin(t) + u * Math.cos(t)])
                    }
                    return out
    tooth_prism:
        pipe:
          - op: Extrude
            with:
                height:
                    expression: |
                        params.total_height + 0.002
            input:
                asset: tooth_outline
          - op: Transform
            with:
                translate: [0, -0.001, 0]

    # ── SCALLOPS ── a ball cutter sunk into both faces at every tooth gap.
    scallop_cuts:
        expression: |
            const r = assets.dims.pitchR - params.scallop_inset
            const lift = params.scallop_radius - params.scallop_depth
            const at = []
            for (let k = 0; k < params.teeth; k++) {
                const t = (params.tooth_phase + (k + 0.5) * assets.dims.gap) * Math.PI / 180
                for (const y of [-lift, params.plate_thickness + lift])
                    at.push([r * Math.cos(t), y, r * Math.sin(t)])
            }
            return Place({ input: Sphere({ radius: params.scallop_radius, resolution: 96 }), positions: at })
        produces: MESHES

    # ── LIGHTENING HOLES ── one turned cutter: a drill with a countersink at each face.
    hole_cutter:
        op: Revolve
        with:
            resolution: 48
        input:
            op: Polygon
            with:
                points:
                    expression: |
                        const r = params.hole_diameter / 2, T = params.plate_thickness
                        const w = params.hole_chamfer_width, d = params.hole_chamfer_depth
                        return [
                            [0, -d], [r + 2 * w, -d], [r, d],
                            [r, T - d], [r + 2 * w, T + d], [0, T + d],
                        ]
    hole_cuts:
        expression: |
            const at = []
            for (let k = 0; k < params.hole_count; k++) {
                const t = (params.hole_phase + k * 360 / params.hole_count) * Math.PI / 180
                at.push([params.hole_ring_offset + params.hole_ring_radius * Math.cos(t), 0, params.hole_ring_radius * Math.sin(t)])
            }
            return Place({ input: assets.hole_cutter, positions: at })
        produces: MESHES

    # ── SPLINE ── one groove (bottom arc, straight flanks, rounded crest corners), repeated.
    # Between the grooves the cutter stays inside the bore, so the turned crest remains.
    spline_outline:
        op: Polygon
        with:
            points:
                expression: |
                    const rad = Math.PI / 180
                    const ro = params.spline_major_radius, ri = params.spline_minor_radius, rf = params.spline_crest_round
                    const s = Math.sin(params.spline_flank_angle * rad), c = Math.cos(params.spline_flank_angle * rad)
                    // Where the ray q + k * (s, -c) enters or leaves a circle of radius R.
                    const hit = (q, R) => {
                        const b = q[0] * s - q[1] * c
                        const k = -b - Math.sqrt(b * b - (q[0] ** 2 + q[1] ** 2 - R * R))
                        return [q[0] + k * s, q[1] - k * c]
                    }
                    const half = []
                    const e = hit([params.spline_half_width, 0.012], ro), ge = Math.atan2(e[0], e[1])
                    for (let i = 0; i <= 5; i++) half.push([ro * Math.sin(ge * i / 5), ro * Math.cos(ge * i / 5)])
                    const f = hit([params.spline_half_width + rf * c, 0.012 + rf * s], ri + rf)
                    const a0 = Math.atan2(-s, -c), a1 = Math.atan2(-f[1], -f[0])
                    const sweep = Math.atan2(Math.sin(a1 - a0), Math.cos(a1 - a0))
                    for (let i = 0; i <= 10; i++) {
                        const a = a0 + sweep * i / 10
                        half.push([f[0] + rf * Math.cos(a), f[1] + rf * Math.sin(a)])
                    }
                    const g = Math.atan2(f[0], f[1]), low = ri - 0.0005
                    half.push([low * Math.sin(g), low * Math.cos(g)])
                    const groove = [...half.slice(1).reverse().map(([u, v]) => [-u, v]), ...half]
                    const out = []
                    for (let k = 0; k < params.spline_count; k++) {
                        const t = (params.spline_phase + k * 360 / params.spline_count) * rad
                        for (const [u, v] of groove)
                            out.push([v * Math.cos(t) - u * Math.sin(t), v * Math.sin(t) + u * Math.cos(t)])
                    }
                    return out
    spline_cut:
        pipe:
          - op: Extrude
            with:
                height:
                    expression: |
                        params.total_height + 0.002
            input:
                asset: spline_outline
          - op: Transform
            with:
                translate: [0, -0.001, 0]

    # ── MATERIAL ── bare case-hardened steel with a fine satin grain, all from noise.
    grain:
        expression: |
            const fine = Noise({ shape: [512, 512], seed: 11, scale: 128, type: "fbm", octaves: 3 })
            const broad = Noise({ shape: [512, 512], seed: 5, scale: 6, type: "fbm", octaves: 4 })
            return { fine, broad }
    steel_color_map:
        expression: |
            const { fine, broad } = assets.grain
            const shade = (fine - 0.5) * 0.06 + (broad - 0.5) * 0.08 + 1
            const c = params.steel_color
            return Image({ input: StackAxis({ input: [shade * c[0], shade * c[1], shade * c[2]], axis: 2 }), transfer: "srgb" })
        produces: IMAGE
    steel_roughness_map:
        expression: |
            const { fine, broad } = assets.grain
            return Image((fine - 0.5) * 0.09 + (broad - 0.5) * 0.08 + params.steel_roughness)
        produces: IMAGE
    steel_metallic_map:
        expression: |
            Image(Fill({ value: 1, shape: [512, 512] }))
        produces: IMAGE
    steel:
        op: Material
        with:
            color:
                asset: steel_color_map
            roughness:
                asset: steel_roughness_map
            metallic:
                asset: steel_metallic_map
            textureSizeInMeters: 0.03
            density: 7850

    # ── SPROCKET ──
    sprocket:
        pipe:
          - op: Intersection
            input:
                items:
                  - asset: blank
                  - asset: tooth_prism
          - expression: |
                Difference([input, assets.scallop_cuts, assets.hole_cuts, assets.spline_cut])
            produces: MESHES
          - op: Transform
            with:
                translate:
                    expression: |
                        [params.axis_x, 0, params.axis_z]
          - op: ApplyMaterial
            with:
                material:
                    asset: steel
          - op: TileMaterial
render:
    part: sprocket
    name: Front sprocket 13T 520
    input:
        op: RigidBody
        input:
            asset: sprocket
