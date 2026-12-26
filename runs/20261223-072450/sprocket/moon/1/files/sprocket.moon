moon: "1.0"
doc: |
    A 13-tooth motorcycle countershaft (front) sprocket in steel: a turned blank with a
    raised hub collar and crowned tooth sides, a splined bore with lead-in chamfers,
    a ring of lightening holes and a ball-milled mud relief on both sides of every
    tooth gap. Meters, Y up, axis along Y, hub collar facing up, lower face at y = 0.

    Angles are measured counter-clockwise seen from above, from +X towards -Z.
params:
    axis_position:
        default: [0, 0, -0.0005]
        doc: Where the sprocket axis meets the plane of the lower face.
        kind: position
        unit: m
        category: Placement

    tooth_count:
        default: 13
        doc: Number of teeth. Changing it keeps the gap circle, so scale the radii too.
        category: Teeth
        min: 11
        max: 15
        step: 1
    tooth_angle:
        default: 7.68
        doc: Angle of the first tooth.
        unit: deg
        category: Teeth
        min: -30
        max: 30
        step: 0.01
    tip_radius:
        default: 0.03581
        doc: Radius of the circle through the tooth tips.
        unit: m
        category: Teeth
        min: 0.034
        max: 0.038
        step: 0.00001
    gap_circle_radius:
        default: 0.03366
        doc: Radius of the circle through the centers of the roller seats.
        unit: m
        category: Teeth
        min: 0.032
        max: 0.036
        step: 0.00001
    seat_radius:
        default: 0.00551
        doc: Radius of the round roller seat between two teeth.
        unit: m
        category: Teeth
        min: 0.0045
        max: 0.0062
        step: 0.00001
    seat_end_angle:
        default: 14.4
        doc: Where the seat arc hands over to the tooth flank, below the horizontal.
        unit: deg
        category: Teeth
        min: 5
        max: 30
        step: 0.1
    flank_radius:
        default: 0.0474
        doc: Radius of the slightly convex tooth flank.
        unit: m
        category: Teeth
        min: 0.02
        max: 0.2
        step: 0.0001
    tip_corner_radius:
        default: 0.0002
        doc: Rounding of the tooth tip corners, seen from above.
        unit: m
        category: Teeth
        min: 0.00005
        max: 0.0005
        step: 0.00001

    plate_thickness:
        default: 0.005835
        doc: Thickness of the toothed plate.
        unit: m
        category: Plate and hub
        min: 0.004
        max: 0.0075
        step: 0.00001
    crown_start_radius:
        default: 0.0298
        doc: Radius where the flat faces turn into the crowned tooth sides.
        unit: m
        category: Plate and hub
        min: 0.029
        max: 0.034
        step: 0.0001
    crown_center_radius:
        default: 0.02875
        doc: Distance from the axis to the center of the crown arc.
        unit: m
        category: Plate and hub
        min: 0.027
        max: 0.029
        step: 0.00001
    crown_radius:
        default: 0.0164
        doc: Radius of the crown arc that thins the teeth towards the tip.
        unit: m
        category: Plate and hub
        min: 0.012
        max: 0.03
        step: 0.0001
    hub_radius:
        default: 0.017
        doc: Outer radius of the raised hub collar.
        unit: m
        category: Plate and hub
        min: 0.0145
        max: 0.018
        step: 0.0001
    hub_top:
        default: 0.0088
        doc: Overall height, from the lower face to the top of the collar.
        unit: m
        category: Plate and hub
        min: 0.0075
        max: 0.014
        step: 0.0001
    hub_fillet:
        default: 0.001
        doc: Fillet between the collar and the plate.
        unit: m
        category: Plate and hub
        min: 0.0002
        max: 0.0014
        step: 0.0001
    edge_radius:
        default: 0.0002
        doc: Broken edge on the collar rim and on the tooth tips.
        unit: m
        category: Plate and hub
        min: 0.00005
        max: 0.0004
        step: 0.00001

    spline_count:
        default: 15
        doc: Number of spline grooves in the bore.
        category: Splined bore
        min: 10
        max: 17
        step: 1
    spline_angle:
        default: 1.96
        doc: Angle of the first groove.
        unit: deg
        category: Splined bore
        min: -15
        max: 15
        step: 0.01
    spline_minor_radius:
        default: 0.01103
        doc: Bore radius at the crests between the grooves.
        unit: m
        category: Splined bore
        min: 0.009
        max: 0.0118
        step: 0.00001
    spline_major_radius:
        default: 0.01253
        doc: Bore radius at the bottom of the grooves.
        unit: m
        category: Splined bore
        min: 0.0121
        max: 0.0135
        step: 0.00001
    spline_groove_width:
        default: 0.00213
        doc: Groove width halfway between the crest and the groove bottom.
        unit: m
        category: Splined bore
        min: 0.0015
        max: 0.003
        step: 0.00001
    spline_flank_angle:
        default: 30.5
        doc: Angle of the groove flanks to the groove center line.
        unit: deg
        category: Splined bore
        min: 5
        max: 45
        step: 0.5
    spline_crest_rounding:
        default: 0.0004
        doc: Rounding of the crests between the grooves.
        unit: m
        category: Splined bore
        min: 0.00005
        max: 0.0005
        step: 0.00001
    spline_root_rounding:
        default: 0.0002
        doc: Rounding in the corners of the grooves.
        unit: m
        category: Splined bore
        min: 0.00005
        max: 0.0004
        step: 0.00001
    bore_mouth_radius:
        default: 0.01303
        doc: Radius of the lead-in chamfer where it meets the end faces.
        unit: m
        category: Splined bore
        min: 0.0126
        max: 0.0145
        step: 0.00001
    bore_chamfer_angle:
        default: 20.8
        doc: Angle of the lead-in chamfer to the end faces.
        unit: deg
        category: Splined bore
        min: 10
        max: 45
        step: 0.1

    hole_count:
        default: 8
        doc: Number of lightening holes.
        category: Holes
        min: 4
        max: 12
        step: 1
    hole_radius:
        default: 0.0025
        doc: Radius of each lightening hole.
        unit: m
        category: Holes
        min: 0.001
        max: 0.003
        step: 0.0001
    hole_circle_radius:
        default: 0.02104
        doc: Radius of the circle through the hole centers.
        unit: m
        category: Holes
        min: 0.0205
        max: 0.0235
        step: 0.00001
    hole_angle:
        default: -12.48
        doc: Angle of the first hole.
        unit: deg
        category: Holes
        min: -45
        max: 45
        step: 0.01
    hole_circle_offset:
        default: [0.00028, 0, 0.00003]
        doc: Offset of the hole circle from the sprocket axis, as drilled on the real part.
        kind: position
        unit: m
        category: Holes

    relief_ball_radius:
        default: 0.00535
        doc: Radius of the ball cutter that mills the mud reliefs.
        unit: m
        category: Mud reliefs
        min: 0.003
        max: 0.008
        step: 0.00001
    relief_depth:
        default: 0.00114
        doc: Depth of the ball cutter below each face.
        unit: m
        category: Mud reliefs
        min: 0.0002
        max: 0.002
        step: 0.00001
    relief_circle_radius:
        default: 0.02897
        doc: Radius of the circle through the relief centers.
        unit: m
        category: Mud reliefs
        min: 0.0275
        max: 0.031
        step: 0.00001
    relief_circle_offset:
        default: [-0.00011, 0, -0.00005]
        doc: Offset of the relief circle from the sprocket axis, as milled on the real part.
        kind: position
        unit: m
        category: Mud reliefs

    steel_color:
        default: [0.5, 0.495, 0.48, 1]
        doc: Color of the bare steel (linear).
        kind: color
        category: Finish
    turned_roughness:
        default: 0.48
        doc: Mean roughness of the turned faces.
        category: Finish
        min: 0.1
        max: 0.9
        step: 0.01
    machined_roughness:
        default: 0.4
        doc: Roughness of the cut surfaces (tooth flanks, bore, holes, reliefs).
        category: Finish
        min: 0.1
        max: 0.9
        step: 0.01
    turning_mark_strength:
        default: 0.04
        doc: Largest slope of the concentric turning marks; 0 is perfectly smooth.
        category: Finish
        min: 0
        max: 0.3
        step: 0.01

assets:
    # ── MEASUREMENTS ── shared by several parts.
    crown_drop:
        doc: |
            How far the crowned tooth side lies below the flat face at `radius`.
        params:
            radius: 0.035
            start: 0.03
            center: 0.029
            arc: 0.016
        render:
            expression: |
                const depth = r => Math.sqrt(params.arc ** 2 - (r - params.center) ** 2)
                return depth(params.start) - depth(params.radius)

    ring:
        doc: |
            `count` points on a circle around the Y axis, counter-clockwise from above.
        params:
            count: 8
            radius: 0.02
            angle: 0
            y: 0
            offset: [0, 0, 0]
        render:
            expression: |
                const a = (Range({ count: params.count }) * 360 / params.count + params.angle) * Math.PI / 180
                const y = Fill({ value: params.y, shape: [params.count] })
                return StackAxis({ input: [Cos(a) * params.radius, y, -Sin(a) * params.radius], axis: 1 }) + params.offset

    # ── MATERIALS ── cut faces take the material of the tool that made them; the blank
    # stays bare until the end, when its remaining faces get the turned steel.
    machined_steel:
        op: Material
        with:
            color:
                param: steel_color
            roughness:
                param: machined_roughness
            metallic: 1
            density: 7850

    # Concentric turning marks on a square that covers the whole sprocket: a slope along
    # the radius, from bands of noise that depend on the radius alone.
    turning_marks:
        expression: |
            const n = 2048
            const [row, col] = Coords({ shape: [n, n] })
            const x = (col + 0.5) / n * 2 - 1, z = (row + 0.5) / n * 2 - 1
            const r = Sqrt(x * x + z * z) + 1e-6
            const wave = (f, p) => Sin(r * f + p)
            const slope = (wave(610, 0) + wave(433, 1.3) * 0.8 + wave(271, 4.1) * 0.6 + wave(97, 2.2) * 0.4) / 2.8
            return { x, z, r, slope }
    turned_normal:
        expression: |
            const { x, z, r, slope } = assets.turning_marks
            const s = slope * params.turning_mark_strength
            const nx = x / r * s, ny = z / r * s * -1
            const len = Sqrt(nx * nx + ny * ny + 1)
            // Fine grain of about one byte step (0.008): satin micro-texture that also hides banding.
            const grain = seed => RandomNormal({ shape: [2048, 2048], seed }) * 0.01
            const input = [nx / len + grain(3), ny / len + grain(5), 1 / len]
            return Image(StackAxis({ input, axis: 2 }) * 0.5 + 0.5)
        produces: IMAGE
    turned_roughness_map:
        expression: |
            const { slope } = assets.turning_marks
            const cloud = Noise({ shape: [2048, 2048], seed: 13, scale: 14, type: "fbm" })
            return Image(slope * 0.03 + (cloud - 0.5) * 0.16 + params.turned_roughness)
        produces: IMAGE
    turned_color:
        expression: |
            const cloud = Noise({ shape: [512, 512], seed: 29, scale: 9, type: "fbm" })
            const tone = (cloud - 0.5) * 0.12 + 1
            const c = params.steel_color
            const input = StackAxis({ input: [tone * c[0], tone * c[1], tone * c[2]], axis: 2 })
            return Image({ input, transfer: "srgb" })
        produces: IMAGE
    turned_steel:
        op: Material
        with:
            color:
                asset: turned_color
            normal:
                asset: turned_normal
            roughness:
                asset: turned_roughness_map
            metallicFactor: 1
            metallic:
                expression: |
                    Image(Fill({ value: 1, shape: [2048, 2048] }))
                produces: IMAGE
            density: 7850

    # ── BLANK ── the turned part: plate, crown, collar and lead-in chamfers in one
    # profile (2D X = radius, 2D Y = height).
    blank_profile:
        expression: |
            const t = params.plate_thickness, e = params.edge_radius
            const drop = radius => assets.crown_drop({
                radius, start: params.crown_start_radius, center: params.crown_center_radius, arc: params.crown_radius,
            })
            const arc = (cx, cy, r, from, to, n) => Array.from({ length: n + 1 }, (_, i) => {
                const a = (from + (to - from) * i / n) * Math.PI / 180
                return [cx + r * Math.cos(a), cy + r * Math.sin(a)]
            })
            const n = 20, rim = params.tip_radius + e / 4   // the tooth form cuts the rim to the tip circle
            const crown = Array.from({ length: n + 1 }, (_, i) => {
                const r = params.crown_start_radius + (rim - e - params.crown_start_radius) * i / n
                return [r, drop(r)]
            })
            const edge = crown[n][1]
            const inner = params.spline_minor_radius - 0.001
            const chamfer = (params.bore_mouth_radius - inner) * Math.tan(params.bore_chamfer_angle * Math.PI / 180)
            return [
                [inner, chamfer], [params.bore_mouth_radius, 0],
                ...crown,
                ...arc(rim - e, edge + e * 1.3, e, -60, 0, 4),
                ...arc(rim - e, t - edge - e * 1.3, e, 0, 60, 4),
                ...crown.map(([r, d]) => [r, t - d]).reverse(),
                ...arc(params.hub_radius + params.hub_fillet, t + params.hub_fillet, params.hub_fillet, 270, 180, 12),
                ...arc(params.hub_radius - e, params.hub_top - e, e, 0, 90, 6),
                [params.bore_mouth_radius, params.hub_top], [inner, params.hub_top - chamfer],
            ]
    blank:
        pipe:
          - op: Polygon
            with:
                points:
                    asset: blank_profile
          - op: Revolve
            with:
                resolution: 360

    # ── TEETH ── outline of the tooth form: roller seat arc, then a tangent convex flank,
    # mirrored about each tooth and cut at the tip circle.
    tooth_outline:
        pipe:
          - op: Polygon
            with:
                points:
                    expression: |
                        const rad = Math.PI / 180, N = params.tooth_count
                        const h = Math.PI / N, phi = params.seat_end_angle * rad
                        const cx = params.gap_circle_radius * Math.sin(h), cy = params.gap_circle_radius * Math.cos(h)
                        const reach = params.seat_radius + params.flank_radius
                        const fx = cx - reach * Math.cos(phi), fy = cy - reach * Math.sin(phi)
                        const steps = (n, from, to) => Array.from({ length: n + 1 }, (_, i) => from + (to - from) * i / n)
                        const seat = steps(28, Math.PI / 2 - h, phi)
                            .map(a => [cx - params.seat_radius * Math.cos(a), cy - params.seat_radius * Math.sin(a)])
                        const top = Math.asin((params.tip_radius * 1.01 - fy) / params.flank_radius)
                        const flank = steps(12, phi, top).slice(1)
                            .map(a => [fx + params.flank_radius * Math.cos(a), fy + params.flank_radius * Math.sin(a)])
                        const right = [...seat, ...flank]              // x across the tooth, y outwards
                        const left = right.slice(1).reverse().map(([x, y]) => [-x, y])
                        const tooth = [...right, ...left]
                        return Array.from({ length: N }, (_, k) => {
                            const a = params.tooth_angle * rad + k * 2 * h, c = Math.cos(a), s = Math.sin(a)
                            return tooth.map(([x, y]) => [y * c + x * s, -(y * s - x * c)])
                        }).flat()
          - expression: |
                Intersection([input, Circle({ radius: params.tip_radius, resolution: 720 })])
            produces: POLYGONS
          - op: Offset
            with:
                delta:
                    expression: |
                        -params.tip_corner_radius
                joinType: miter
          - op: Offset
            with:
                delta:
                    param: tip_corner_radius
                joinType: round
          - op: Simplify
            with:
                epsilon: 0.000001
    tooth_form:
        pipe:
          - op: Extrude
            with:
                height:
                    expression: |
                        params.hub_top + 0.002
            input:
                asset: tooth_outline
          - op: Transform
            with:
                translate: [0, -0.001, 0]
          - op: ApplyMaterial
            with:
                material:
                    asset: machined_steel

    # ── SPLINED BORE ── minor bore plus trapezoid grooves up to the major radius; the
    # paired offsets round the crests, then the groove corners.
    bore_outline:
        pipe:
          - expression: |
                const rad = Math.PI / 180
                const mid = (params.spline_minor_radius + params.spline_major_radius) / 2
                const slope = Math.tan(params.spline_flank_angle * rad)
                const half = r => params.spline_groove_width / 2 - (r - mid) * slope
                const r0 = params.spline_minor_radius * 0.9, r1 = params.spline_major_radius * 1.02
                const grooves = Array.from({ length: params.spline_count }, (_, k) => {
                    const a = (params.spline_angle + k * 360 / params.spline_count) * rad, c = Math.cos(a), s = Math.sin(a)
                    const corners = [[half(r0), r0], [half(r1), r1], [-half(r1), r1], [-half(r0), r0]]
                    return Polygon({ points: corners.map(([x, y]) => [y * c + x * s, -(y * s - x * c)]) })
                })
                return Intersection([
                    Union([Circle({ radius: params.spline_minor_radius, resolution: 360 }), ...grooves]),
                    Circle({ radius: params.spline_major_radius, resolution: 360 }),
                ])
            produces: POLYGONS
          - op: Offset
            with:
                delta:
                    param: spline_crest_rounding
                joinType: miter
          - op: Offset
            with:
                delta:
                    expression: |
                        -params.spline_crest_rounding - params.spline_root_rounding
                joinType: round
          - op: Offset
            with:
                delta:
                    param: spline_root_rounding
                joinType: round
          - op: Simplify
            with:
                epsilon: 0.000001
    bore:
        pipe:
          - op: Extrude
            with:
                height:
                    expression: |
                        params.hub_top + 0.002
            input:
                asset: bore_outline
          - op: Transform
            with:
                translate: [0, -0.001, 0]
          - op: ApplyMaterial
            with:
                material:
                    asset: machined_steel

    # ── LIGHTENING HOLES ──
    holes:
        pipe:
          - op: Cylinder
            with:
                radiusLow:
                    param: hole_radius
                height:
                    expression: |
                        params.plate_thickness + 0.002
                anchor: [0.5, 0, 0.5]
                resolution: 96
          - op: Place
            with:
                positions:
                    use:
                        asset: ring
                    with:
                        count:
                            param: hole_count
                        radius:
                            param: hole_circle_radius
                        angle:
                            param: hole_angle
                        y: -0.001
                        offset:
                            param: hole_circle_offset
          - op: ApplyMaterial
            with:
                material:
                    asset: machined_steel

    # ── MUD RELIEFS ── a ball cutter dipped into both faces at every tooth gap.
    reliefs:
        pipe:
          - expression: |
                const lift = params.relief_ball_radius - params.relief_depth
                const ball = Sphere({ radius: params.relief_ball_radius, resolution: 160 })
                const side = y => Place({ input: ball, positions: assets.ring({
                    count: params.tooth_count, radius: params.relief_circle_radius,
                    angle: params.tooth_angle + 180 / params.tooth_count, y,
                    offset: params.relief_circle_offset,
                }) })
                return Group([side(-lift), side(params.plate_thickness + lift)])
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: machined_steel

    # ── BODY ── the blank cut to the tooth form, then bored, drilled and relieved.
    body:
        op: Difference
        input:
            items:
              - op: Intersection
                input:
                    items:
                      - asset: blank
                      - asset: tooth_form
              - asset: bore
              - asset: holes
              - asset: reliefs

    # The turned faces get the turning marks, projected along the axis so that the rings
    # stay concentric. The cut faces keep their plain machined steel.
    finished:
        pipe:
          - expression: |
                return Group(assets.body.meshes.map(m => {
                    const u = Sum({ input: m.vertices * Data([1, 0, 0]), axis: 1 })
                    const v = Sum({ input: m.vertices * Data([0, 0, 1]), axis: 1 })
                    const materialUVs = StackAxis({ input: [u, v], axis: 1 }) / (params.tip_radius * 2) + 0.5
                    return Mesh({ ...m, materialUVs })
                }))
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: turned_steel

render:
    pipe:
      - op: RigidBody
        input:
            asset: finished
      - op: Transform
        with:
            translate:
                param: axis_position
