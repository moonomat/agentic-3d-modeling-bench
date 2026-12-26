moon: "1.0"
doc: |
    A 13-tooth motorcycle countershaft (front) sprocket for a 520-size chain: a flat
    toothed plate with crowned teeth, a raised hub ring on one side, a 15-groove
    splined bore, eight lightening holes and ball-milled mud reliefs at every tooth
    root on both faces. One solid steel part, cut the way the real one is machined:
    a turned blank, minus the tooth gaps, bore, holes and reliefs.
    Meters, Y up; the flat back face lies at y = 0 and the hub points up.
params:
    # ── Placement ──
    axis_position:
        default: [0.000005, 0, -0.000497]
        doc: Where the sprocket's axis meets the back face, matching the scan.
        unit: m
        kind: position
        category: Placement
    # ── Plate and hub ──
    plate_thickness:
        default: 0.00584
        doc: Thickness of the toothed plate.
        unit: m
        category: Plate and hub
        min: 0.004
        max: 0.008
    hub_diameter:
        default: 0.034
        doc: Outer diameter of the raised hub ring.
        unit: m
        category: Plate and hub
        min: 0.03
        max: 0.036
    hub_height:
        default: 0.00881
        doc: Overall height from the back face to the top of the hub.
        unit: m
        category: Plate and hub
        min: 0.0075
        max: 0.014
    hub_fillet:
        default: 0.00095
        doc: Radius of the inside corner between hub and plate.
        unit: m
        category: Plate and hub
        min: 0.0003
        max: 0.0015
    hub_edge_radius:
        default: 0.00018
        doc: Rounding of the hub's outer top edge.
        unit: m
        category: Plate and hub
        min: 0.00005
        max: 0.0005
    # ── Teeth ──
    teeth:
        default: 13
        doc: Number of teeth. The tooth radii follow from it and the chain pitch.
        category: Teeth
        min: 12
        max: 17
        step: 1
    chain_pitch:
        default: 0.015875
        doc: Distance between chain rollers (5/8 inch for a 520 chain).
        unit: m
        category: Teeth
        min: 0.0127
        max: 0.01905
    seat_offset:
        default: 0.00047
        doc: How far the roller-seat arc's center lies outside the pitch circle.
        unit: m
        category: Teeth
        min: 0
        max: 0.001
    seat_radius:
        default: 0.005486
        doc: Radius of the roller seat between two teeth.
        unit: m
        category: Teeth
        min: 0.004
        max: 0.0062
    seat_half_angle:
        default: 58.3
        doc: Half the opening angle of the roller-seat arc.
        unit: deg
        category: Teeth
        min: 45
        max: 62
    flank_radius:
        default: 0.0313
        doc: Radius of the shallow arc between roller seat and tooth head.
        unit: m
        category: Teeth
        min: 0.01
        max: 0.06
    flank_angle:
        default: 62.8
        doc: Angle at which the flank arc turns over into the rounded tooth head.
        unit: deg
        category: Teeth
        min: 62
        max: 68
    head_radius:
        default: 0.00845
        doc: Radius of the convex flank at the tooth head.
        unit: m
        category: Teeth
        min: 0.006
        max: 0.012
    tip_height:
        default: 0.00264
        doc: How far the tooth tips stand outside the pitch circle.
        unit: m
        category: Teeth
        min: 0.001
        max: 0.0032
    crown_start:
        default: 0.00410
        doc: Distance inside the pitch circle at which the tooth faces start to thin.
        unit: m
        category: Teeth
        min: 0.002
        max: 0.005
    crown_radius:
        default: 0.0152
        doc: Radius of the arc that thins the teeth toward their tips.
        unit: m
        category: Teeth
        min: 0.012
        max: 0.03
    tooth_angle:
        default: 6.204
        doc: Angle of the first tooth gap, from +X toward +Z.
        unit: deg
        category: Teeth
        min: -180
        max: 180
    # ── Mud reliefs ──
    relief_depth:
        default: 0.00118
        doc: Depth of the ball-milled relief at each tooth root, on both faces.
        unit: m
        category: Reliefs
        min: 0.0003
        max: 0.002
    relief_radius:
        default: 0.00546
        doc: Radius of the ball cutter.
        unit: m
        category: Reliefs
        min: 0.003
        max: 0.009
    relief_offset:
        default: 0.00413
        doc: Distance of the cutter axis inside the pitch circle.
        unit: m
        category: Reliefs
        min: 0.002
        max: 0.006
    # ── Splined bore ──
    spline_count:
        default: 15
        doc: Number of spline grooves in the bore.
        category: Bore
        min: 8
        max: 24
        step: 1
    spline_major_diameter:
        default: 0.02506
        doc: Bore diameter at the bottom of the grooves.
        unit: m
        category: Bore
        min: 0.02
        max: 0.027
    spline_minor_diameter:
        default: 0.02206
        doc: Bore diameter at the crests between the grooves.
        unit: m
        category: Bore
        min: 0.018
        max: 0.0245
    spline_groove_share:
        default: 0.267
        doc: Width of a groove's floor as a share of the spline pitch.
        unit: fraction
        category: Bore
        min: 0.1
        max: 0.45
    spline_crest_share:
        default: 0.30
        doc: Width of a crest as a share of the spline pitch.
        unit: fraction
        category: Bore
        min: 0.1
        max: 0.45
    spline_corner_radius:
        default: 0.0008
        doc: Rounding of the crest corners.
        unit: m
        category: Bore
        min: 0.00005
        max: 0.0012
    spline_angle:
        default: 22.03
        doc: Angle of the first groove, from +X toward +Z.
        unit: deg
        category: Bore
        min: -180
        max: 180
    bore_chamfer_diameter:
        default: 0.0263
        doc: Outer diameter of the chamfer around the bore, on both faces.
        unit: m
        category: Bore
        min: 0.0255
        max: 0.029
    bore_chamfer_angle:
        default: 20.5
        doc: Slope of the bore chamfer against the face.
        unit: deg
        category: Bore
        min: 5
        max: 60
    # ── Lightening holes ──
    hole_count:
        default: 8
        doc: Number of round through holes.
        category: Holes
        min: 3
        max: 10
        step: 1
    hole_diameter:
        default: 0.005006
        doc: Diameter of each hole.
        unit: m
        category: Holes
        min: 0.002
        max: 0.007
    hole_circle_diameter:
        default: 0.04208
        doc: Diameter of the circle through the hole centers.
        unit: m
        category: Holes
        min: 0.041
        max: 0.044
    hole_circle_offset:
        default: [0.000283, 0, 0.000029]
        doc: Offset of the hole circle from the axis; the scanned part has it 0.28 mm off center.
        unit: m
        kind: position
        category: Holes
    hole_angle:
        default: 12.48
        doc: Angle of the first hole, from +X toward +Z.
        unit: deg
        category: Holes
        min: -180
        max: 180
    hole_chamfer:
        default: 0.00045
        doc: Width of the broken edge around each hole.
        unit: m
        category: Holes
        min: 0.0001
        max: 0.001
    # ── Finish ──
    steel_color:
        default: [0.50, 0.505, 0.51, 1]
        doc: Color of the bare steel (linear).
        kind: color
        category: Finish
    face_roughness:
        default: 0.36
        doc: Roughness of the turned and ground faces.
        category: Finish
        min: 0.1
        max: 0.9
    cut_roughness:
        default: 0.46
        doc: Roughness of the milled tooth flanks, reliefs, holes and bore.
        category: Finish
        min: 0.1
        max: 0.9
assets:
    # Radii that several cuts share, all derived from chain pitch and tooth count.
    dims:
        expression: |
            const pitchRadius = params.chain_pitch / (2 * Math.sin(Math.PI / params.teeth))
            return {
                pitchRadius,
                tipRadius: pitchRadius + params.tip_height,
                over: 0.002,          // how far cutters run past the part
            }

    # ── MATERIALS ── tileable grain computed as a sum of whole-period waves, so it
    # repeats without a seam. `slope` holds height and its two analytic derivatives.
    grain:
        doc: A steel finish with fine procedural grain in color, roughness and normal.
        params:
            color: [0.5, 0.5, 0.5, 1]
            roughness: 0.4
            bump: 0.05
            seed: 1
            size: 512
            waves: 56
        assets:
            field:
                expression: |
                    const n = params.size
                    const [x, y] = Coords({ shape: [n, n] })
                    const hash = (k) => {
                        const s = Math.sin((k + params.seed * 101) * 127.1) * 43758.5453
                        return s - Math.floor(s)
                    }
                    let h = Zeros({ shape: [n, n] }), dx = h, dy = h
                    for (let k = 0; k < params.waves; k++) {
                        const f = 6 + 60 * hash(3 * k), a = 2 * Math.PI * hash(3 * k + 1)
                        const u = Math.round(f * Math.cos(a)), v = Math.round(f * Math.sin(a))
                        const phase = (x * u + y * v) * (2 * Math.PI / n) + 2 * Math.PI * hash(3 * k + 2)
                        const c = Cos(phase)
                        h = h + Sin(phase)
                        dx = dx + c * (u / 36)
                        dy = dy + c * (v / 36)
                    }
                    const s = 1 / Math.sqrt(params.waves / 2)
                    return { h: h * s, dx: dx * s, dy: dy * s }
        render:
            op: Material
            with:
                name: steel
                color:
                    expression: |
                        const n = params.size
                        const tone = Reshape({ input: 1 + assets.field.h * 0.025, newShape: [n, n, 1] })
                        const c = params.color
                        return Image({ input: tone * Data([c[0], c[1], c[2]]), transfer: "srgb" })
                    produces: IMAGE
                roughness:
                    expression: |
                        return Image(params.roughness + assets.field.h * 0.035)
                    produces: IMAGE
                metallic:
                    expression: |
                        return Image(Fill({ value: 1, shape: [params.size, params.size] }))
                    produces: IMAGE
                normal:
                    expression: |
                        const n = params.size
                        const nx = assets.field.dx * -params.bump, ny = assets.field.dy * params.bump
                        const inv = 1 / Sqrt(nx * nx + ny * ny + 1)
                        return Image(StackAxis({ input: [nx * inv, ny * inv, inv], axis: 2 }) * 0.5 + 0.5)
                    produces: IMAGE
                textureSizeInMeters: 0.008
                density: 7850
    face_steel:
        use:
            asset: grain
        with:
            color:
                param: steel_color
            roughness:
                param: face_roughness
            bump: 0.012
            seed: 1
    cut_steel:
        use:
            asset: grain
        with:
            color:
                expression: |
                    const c = params.steel_color
                    return [c[0] * 0.94, c[1] * 0.94, c[2] * 0.94, 1]
            roughness:
                param: cut_roughness
            bump: 0.04
            seed: 2

    # ── BLANK ── the turned disc: plate with crowned rim, hub, fillet and bore chamfers.
    blank_profile:
        expression: |
            const { pitchRadius, tipRadius } = assets.dims
            const t = params.plate_thickness, top = params.hub_height
            const hubR = params.hub_diameter / 2, f = params.hub_fillet, e = params.hub_edge_radius
            const inner = params.spline_minor_diameter / 2 - 0.001
            const chamferR = params.bore_chamfer_diameter / 2
            const chamferH = (chamferR - inner) * Math.tan(params.bore_chamfer_angle * Math.PI / 180)
            const start = pitchRadius - params.crown_start, R = params.crown_radius
            const arc = (n, fn) => Array.from({ length: n + 1 }, (_, i) => fn(i / n))
            const crown = arc(20, (s) => {
                const d = s * (tipRadius - start)
                return [start + d, R - Math.sqrt(R * R - d * d)]
            })
            return Polygon({ points: [
                [inner, chamferH],
                [chamferR, 0],
                ...crown,
                ...crown.map(([r, h]) => [r, t - h]).reverse(),
                ...arc(10, (s) => {
                    const a = s * Math.PI / 2
                    return [hubR + f - f * Math.sin(a), t + f - f * Math.cos(a)]
                }),
                ...arc(6, (s) => {
                    const a = s * Math.PI / 2
                    return [hubR - e + e * Math.cos(a), top - e + e * Math.sin(a)]
                }),
                [chamferR, top],
                [inner, top - chamferH],
            ] })
        produces: POLYGONS
    blank:
        pipe:
          - op: Revolve
            with:
                resolution: 256
            input:
                asset: blank_profile
          - op: ApplyMaterial
            with:
                material:
                    asset: face_steel

    # ── TEETH ── one gap is a chain of tangent arcs (seat, flank, head), mirrored and
    # repeated around the axis; the outline runs past the tips, which the blank trims.
    tooth_outline:
        expression: |
            const rad = Math.PI / 180, n = params.teeth
            const { pitchRadius, tipRadius } = assets.dims
            const r1 = params.seat_radius, r2 = params.flank_radius, r3 = params.head_radius
            const a1 = params.seat_half_angle * rad, a2 = params.flank_angle * rad
            const c1 = [pitchRadius + params.seat_offset, 0]
            const c2 = [c1[0] + (r2 - r1) * Math.cos(a1), -(r2 - r1) * Math.sin(a1)]
            const c3 = [c2[0] - (r2 + r3) * Math.cos(a2), c2[1] + (r2 + r3) * Math.sin(a2)]
            const half = []
            for (let i = 0; i <= 24; i++) {
                const a = a1 * i / 24
                half.push([c1[0] - r1 * Math.cos(a), r1 * Math.sin(a)])
            }
            for (let i = 1; i <= 4; i++) {
                const a = a1 + (a2 - a1) * i / 4
                half.push([c2[0] - r2 * Math.cos(a), c2[1] + r2 * Math.sin(a)])
            }
            for (let i = 1; i <= 60; i++) {
                const a = a2 - i * rad
                const p = [c3[0] + r3 * Math.cos(a), c3[1] - r3 * Math.sin(a)]
                const r = Math.hypot(p[0], p[1])
                if (Math.atan2(p[1], p[0]) > Math.PI / n - 0.002) break
                half.push(p)
                if (r > tipRadius + 0.0002) break
            }
            const gap = [...half.slice(1).reverse().map(([x, y]) => [x, -y]), ...half]
            const points = []
            for (let k = 0; k < n; k++) {
                const a = (params.tooth_angle + k * 360 / n) * rad
                const c = Math.cos(a), s = Math.sin(a)
                for (const [x, y] of gap) points.push([x * c - y * s, x * s + y * c])
            }
            return Polygon({ points })
        produces: POLYGONS
    tooth_cutter:
        pipe:
          - op: Extrude
            with:
                height:
                    expression: |
                        params.hub_height + 2 * assets.dims.over
            input:
                asset: tooth_outline
          - op: Transform
            with:
                translate:
                    expression: |
                        [0, -assets.dims.over, 0]
          - op: ApplyMaterial
            with:
                material:
                    asset: cut_steel

    # ── BORE ── trapezoidal grooves; opening the outline rounds the crest corners.
    bore_cutter:
        pipe:
          - expression: |
                const n = params.spline_count, pitch = 2 * Math.PI / n
                const R = params.spline_major_diameter / 2, r = params.spline_minor_diameter / 2
                const g = params.spline_groove_share * pitch / 2
                const c = params.spline_crest_share * pitch / 2
                const points = []
                for (let k = 0; k < n; k++) {
                    const a = params.spline_angle * Math.PI / 180 + k * pitch
                    for (const s of [-1, -0.33, 0.33, 1]) points.push([R * Math.cos(a + s * g), R * Math.sin(a + s * g)])
                    for (const s of [-1, -0.33, 0.33, 1]) {
                        const b = a + pitch / 2 + s * c
                        points.push([r * Math.cos(b), r * Math.sin(b)])
                    }
                }
                return Polygon({ points })
            produces: POLYGONS
          - op: Offset
            with:
                delta:
                    param: spline_corner_radius
                segmentsPerCorner: 12
          - op: Offset
            with:
                delta:
                    expression: |
                        -params.spline_corner_radius
                segmentsPerCorner: 12
          - op: Extrude
            with:
                height:
                    expression: |
                        params.hub_height + 2 * assets.dims.over
          - op: Transform
            with:
                translate:
                    expression: |
                        [0, -assets.dims.over, 0]
          - op: ApplyMaterial
            with:
                material:
                    asset: cut_steel

    # ── HOLES ── drill with a flare at both faces that breaks the edges.
    hole_cutters:
        pipe:
          - expression: |
                const r = params.hole_diameter / 2, w = params.hole_chamfer, d = w * 0.4
                const t = params.plate_thickness, o = assets.dims.over
                // The flare ends just above the face so that it cannot reach the hub.
                const e = 0.00002, flare = r + w + e * w / d
                return Polygon({ points: [
                    [0, -o], [r, -o], [r, -e], [flare, -e], [r, d],
                    [r, t - d], [flare, t + e], [r, t + e], [r, t + o], [0, t + o],
                ] })
            produces: POLYGONS
          - op: Revolve
            with:
                resolution: 64
          - op: Place
            with:
                positions:
                    expression: |
                        const R = params.hole_circle_diameter / 2, o = params.hole_circle_offset
                        return Array.from({ length: params.hole_count }, (_, k) => {
                            const a = (params.hole_angle + k * 360 / params.hole_count) * Math.PI / 180
                            return [o[0] + R * Math.cos(a), 0, o[2] + R * Math.sin(a)]
                        })
          - op: ApplyMaterial
            with:
                material:
                    asset: cut_steel

    # ── MUD RELIEFS ── a ball cutter dips into both faces at every tooth root.
    relief_cutters:
        pipe:
          - op: Sphere
            with:
                radius:
                    param: relief_radius
                resolution: 96
          - op: Place
            with:
                positions:
                    expression: |
                        const R = assets.dims.pitchRadius - params.relief_offset
                        const lift = params.relief_radius - params.relief_depth
                        const out = []
                        for (let k = 0; k < params.teeth; k++) {
                            const a = (params.tooth_angle + k * 360 / params.teeth) * Math.PI / 180
                            const x = R * Math.cos(a), z = R * Math.sin(a)
                            out.push([x, params.plate_thickness + lift, z], [x, -lift, z])
                        }
                        return out
          - op: ApplyMaterial
            with:
                material:
                    asset: cut_steel
render:
    part: sprocket
    input:
        pipe:
          - op: Intersection
            input:
                items:
                  - asset: blank
                  - asset: tooth_cutter
          - expression: |
                Difference([input, assets.bore_cutter, assets.hole_cutters, assets.relief_cutters])
            produces: MESHES
          - op: Transform
            with:
                translate:
                    param: axis_position
          - op: TileMaterial
