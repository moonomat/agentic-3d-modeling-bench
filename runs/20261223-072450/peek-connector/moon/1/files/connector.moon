moon: "1.0"
doc: |
    PEEK fluid connector: raised core with two angled wings, four slanted 1/4-28 ports,
    an M5 port at the rear, a round groove on top and a pocket underneath.
    Meters, Y up, front faces +Z, underside at Y = 0. Threads are plain core-diameter bores.
params:
    overall_width:
        default: 0.03823
        doc: Overall width across the two side points.
        unit: m
        category: Body
    wing_depth:
        default: 0.021
        doc: Front-to-back depth of the wings.
        unit: m
        category: Body
    wing_front:
        default: 0.01
        doc: Distance from the centre axis to the front face of the wings.
        unit: m
        category: Body
    point_back:
        default: 0.0015
        doc: Distance of the side points behind the centre axis (measured on the drawing).
        unit: m
        category: Body
    front_half_width:
        default: 0.014735
        doc: Half width at the front corners, upper edge (measured on the drawing).
        unit: m
        category: Body
    back_half_width:
        default: 0.011746
        doc: Half width at the rear corners, upper edge (measured on the drawing).
        unit: m
        category: Body
    core_width:
        default: 0.015
        doc: Width of the raised core between the wings.
        unit: m
        category: Body
    core_depth:
        default: 0.014
        doc: Front-to-back depth of the core.
        unit: m
        category: Body
    height:
        default: 0.011
        doc: Overall height.
        unit: m
        category: Body
    core_raise:
        default: 0.0005
        doc: Height of the core above the wings.
        unit: m
        category: Body
    side_angle:
        default: 72.5
        doc: Angle of the slanted side points to the top face.
        unit: deg
        category: Body
    mount_spacing:
        default: 0.02
        doc: Spacing of the two mounting holes.
        unit: m
        category: Holes
    mount_d:
        default: 0.0024
        doc: Diameter of the mounting holes.
        unit: m
        category: Holes
    pin_d:
        default: 0.001
        doc: Diameter of the single front through hole.
        unit: m
        category: Holes
    pin_front:
        default: 0.005
        doc: Distance of the single through hole in front of the centre.
        unit: m
        category: Holes
    ring_od:
        default: 0.01036
        doc: Outer diameter of the round groove in the top.
        unit: m
        category: Top
    ring_id:
        default: 0.00816
        doc: Inner diameter of the round groove in the top.
        unit: m
        category: Top
    ring_h:
        default: 0.0006
        doc: Depth of the round groove.
        unit: m
        category: Top
    ring_back:
        default: 0.0009
        doc: Distance of the groove centre behind the centre axis (measured on the drawing).
        unit: m
        category: Top
    window:
        default: 0.002
        doc: Side of the square window.
        unit: m
        category: Top
    window_r:
        default: 0.0005
        doc: Corner radius of the square window.
        unit: m
        category: Top
    port_x:
        default: 0.00192
        doc: Sideways offset of the rear holes and the fine front holes.
        unit: m
        category: Top
    port_pitch:
        default: 0.00268
        doc: Front-to-back distance from the rear holes to the fine holes.
        unit: m
        category: Top
    rear_hole_d:
        default: 0.001
        doc: Diameter of the two rear holes.
        unit: m
        category: Top
    fine_hole_d:
        default: 0.0005
        doc: Diameter of the two fine holes.
        unit: m
        category: Top
    fine_hole_h:
        default: 0.003
        doc: Depth of the fine holes below the top.
        unit: m
        category: Top
    spot_d:
        default: 0.0019
        doc: Diameter of the two shallow spots around the fine holes.
        unit: m
        category: Top
    spot_h:
        default: 0.00025
        doc: Depth of the shallow spots.
        unit: m
        category: Top
    spot_x:
        default: 0.0021
        doc: Sideways offset of the shallow spots.
        unit: m
        category: Top
    spot_front:
        default: 0.00105
        doc: Distance of the shallow spots in front of the centre.
        unit: m
        category: Top
    pocket_w:
        default: 0.0065
        doc: Width of the pocket in the underside.
        unit: m
        category: Underside
    pocket_l:
        default: 0.0055
        doc: Front-to-back size of the pocket.
        unit: m
        category: Underside
    pocket_r:
        default: 0.001
        doc: Corner radius of the pocket.
        unit: m
        category: Underside
    pocket_h:
        default: 0.0045
        doc: Depth of the pocket (measured on the drawing).
        unit: m
        category: Underside
    seal_ow:
        default: 0.0085
        doc: Outer width of the rectangular groove.
        unit: m
        category: Underside
    seal_ol:
        default: 0.0075
        doc: Outer front-to-back size of the rectangular groove.
        unit: m
        category: Underside
    seal_iw:
        default: 0.0075
        doc: Inner width of the rectangular groove.
        unit: m
        category: Underside
    seal_il:
        default: 0.0065
        doc: Inner front-to-back size of the rectangular groove.
        unit: m
        category: Underside
    seal_r:
        default: 0.00025
        doc: Outer corner radius of the rectangular groove.
        unit: m
        category: Underside
    seal_h:
        default: 0.00025
        doc: Depth of the rectangular groove.
        unit: m
        category: Underside
    chamfer:
        default: 0.0008
        doc: 45 degree chamfer at the mouths of the threaded holes.
        unit: m
        category: Ports
    m5_d:
        default: 0.0042
        doc: Core diameter of the M5 thread in the rear face.
        unit: m
        category: Ports
    m5_z:
        default: 0.0035
        doc: Height of the M5 axis above the underside (measured on the drawing).
        unit: m
        category: Ports
    unf_d:
        default: 0.00541
        doc: Core diameter of the four 1/4-28 UNF threads.
        unit: m
        category: Ports
    unf_h:
        default: 0.006
        doc: Depth of the four 1/4-28 UNF threads.
        unit: m
        category: Ports
    channel_d:
        default: 0.002
        doc: Diameter of the four fluid channels.
        unit: m
        category: Ports
    front_drill:
        default: 0.0135
        doc: Drilling depth of the front channels from the side face (measured).
        unit: m
        category: Ports
    back_drill:
        default: 0.014
        doc: Drilling depth of the rear channels from the side face (measured).
        unit: m
        category: Ports
    drill_tip:
        default: 118
        doc: Point angle of the channel drill.
        unit: deg
        category: Ports
    channel_y:
        default: 0.002
        doc: Depth below the top where the channel axes meet (measured).
        unit: m
        category: Ports
assets:
    # Shared measurements; plan coordinates are [X, Z], front is +Z.
    dims:
        expression: |
            const wingTop = params.height - params.core_raise
            const back = params.wing_depth - params.wing_front
            const draft = Math.tan((90 - params.side_angle) * Math.PI / 180)
            const tip = [params.overall_width / 2, -params.point_back]
            // Slanted face through an upper edge: outward unit normal and offset from the origin.
            const face = (a, b) => {
                let h = [b[1] - a[1], a[0] - b[0]]
                if (h[0] < 0) h = [-h[0], -h[1]]
                const n = [h[0], -h[0] * draft, h[1]]
                const l = Math.hypot(n[0], n[1], n[2])
                const u = n.map(v => v / l)
                return { normal: u, offset: u[0] * a[0] + u[1] * wingTop + u[2] * a[1] }
            }
            const front = face([params.front_half_width, params.wing_front], tip)
            const rear = face([params.back_half_width, -back], tip)
            return { wingTop, back, tip, front, rear, over: 0.0005 }
    drill:
        doc: |
            Vertical round cutter between two heights.
        params:
            r: 0.001
            from: 0
            to: 0.01
            x: 0
            z: 0
        render:
            expression: |
                const r = params.r, from = params.from, to = params.to, x = params.x, z = params.z
                return Transform({
                    input: Cylinder({ radiusLow: r, height: to - from, anchor: [0.5, 0, 0.5], resolution: 96 }),
                    translate: [x, from, z],
                })
            produces: MESHES
    # Full-height plate with the front and rear notches, its four side faces leaning inwards towards the underside.
    plate:
        expression: |
            const { back, tip, front, rear } = assets.dims
            const f = params.wing_front
            const c = params.core_width / 2
            const d = params.core_depth / 2
            const half = [
                [c, d], [c, f], [params.front_half_width, f], tip, [params.back_half_width, -back], [c, -back], [c, -d],
            ]
            const outline = [...half, ...half.map(q => [-q[0], q[1]]).reverse()]
            let solid = Extrude({ input: Polygon({ points: outline }), height: params.height })
            for (const { normal: n, offset } of [front, rear])
                for (const s of [1, -1])
                    solid = TrimByPlane({ input: solid, normal: [-s * n[0], -n[1], -n[2]], originOffset: -offset })
            return solid
        produces: MESHES
    # Lowers the wings so the core stands proud.
    wing_steps:
        expression: |
            const w = params.overall_width
            const cut = Box({ size: [w, params.core_raise + assets.dims.over, 2 * params.wing_depth], anchor: [0, 0, 0.5] })
            return Group([
                Transform({ input: cut, translate: [params.core_width / 2, assets.dims.wingTop, 0] }),
                Transform({ input: cut, translate: [-params.core_width / 2 - w, assets.dims.wingTop, 0] }),
            ])
        produces: MESHES
    top_groove:
        expression: |
            const cut = r => Circle({ radius: r, resolution: 192 })
            return Transform({
                input: Extrude({ input: Difference([cut(params.ring_od / 2), cut(params.ring_id / 2)]), height: params.ring_h + assets.dims.over }),
                translate: [0, params.height - params.ring_h, -params.ring_back],
            })
        produces: MESHES
    # All holes seen from the top.
    vertical_holes:
        expression: |
            const { over } = assets.dims
            const top = params.height + over
            const pocket = params.pocket_h - over
            const rearZ = -params.port_pitch / 2
            const both = (r, from, x, z, to) => [-x, x].map(v => assets.drill({ r, from, to, x: v, z }))
            return Union([
                ...both(params.mount_d / 2, -over, params.mount_spacing / 2, 0, top),
                ...both(params.rear_hole_d / 2, pocket, params.port_x, rearZ, top),
                ...both(params.fine_hole_d / 2, params.height - params.fine_hole_h, params.port_x, -rearZ, top),
                ...both(params.spot_d / 2, params.height - params.spot_h, params.spot_x, params.spot_front, top),
                assets.drill({ r: params.pin_d / 2, from: -over, to: top, x: 0, z: params.pin_front }),
                Transform({
                    input: Extrude({
                        input: Rect({ size: [params.window, params.window], cornerRadius: [params.window_r, params.window_r] }),
                        height: top - pocket,
                    }),
                    translate: [0, pocket, 0],
                }),
            ])
        produces: MESHES
    # Pocket and rectangular groove in the underside.
    underside:
        expression: |
            const { over } = assets.dims
            const sink = (shape, h) => Transform({ input: Extrude({ input: shape, height: h + over }), translate: [0, -over, 0] })
            return Group([
                sink(Rect({ size: [params.pocket_w, params.pocket_l], cornerRadius: [params.pocket_r, params.pocket_r] }), params.pocket_h),
                sink(Difference([
                    Rect({ size: [params.seal_ow, params.seal_ol], cornerRadius: [params.seal_r, params.seal_r] }),
                    Rect({ size: [params.seal_iw, params.seal_il] }),
                ]), params.seal_h),
            ])
        produces: MESHES
    # Threaded port in the rear face; it opens into the pocket.
    m5_port:
        expression: |
            const { over } = assets.dims
            const r = params.m5_d / 2
            const c = params.chamfer
            const depth = (params.core_depth - params.pocket_l) / 2 + 0.00002
            const profile = Polygon({ points: [[0, -depth], [r, -depth], [r, -c], [r + c + over, over], [0, over]] })
            return Transform({
                input: Revolve({ input: profile, resolution: 96 }),
                rotate: [-90, 0, 0], translate: [0, params.m5_z, -params.core_depth / 2],
            })
        produces: MESHES
    # Four slanted ports, square to their side faces, meeting under the fine holes.
    side_ports:
        expression: |
            const { front, rear, over } = assets.dims
            const meet = [params.port_x, params.height - params.channel_y, params.port_pitch / 2]
            const r = params.unf_d / 2
            const c = params.chamfer
            const w = params.channel_d / 2
            const point = w / Math.tan(params.drill_tip / 2 * Math.PI / 180)
            const port = ({ normal: n, offset }, drill) => {
                // Distance from the meeting point to the side face, along the port axis.
                const f = offset - (n[0] * meet[0] + n[1] * meet[1] + n[2] * meet[2])
                const profile = Polygon({ points: [
                    [0, f - drill - point], [w, f - drill], [w, f - params.unf_h], [r, f - params.unf_h],
                    [r, f - c], [r + c + over, f + over], [0, f + over],
                ] })
                const deg = 180 / Math.PI
                return Transform({
                    input: Revolve({ input: profile, resolution: 96 }),
                    rotate: [Math.acos(n[1]) * deg, Math.atan2(n[0], n[2]) * deg, 0], translate: meet,
                })
            }
            const right = Union([port(front, params.front_drill), port(rear, params.back_drill)])
            return Union([right, Mirror({ input: right, normal: [1, 0, 0] })])
        produces: MESHES
    peek:
        op: Material
        with:
            color: [0.78, 0.68, 0.52, 1]
            roughness: 0.55
            density: 1300
render:
    pipe:
      - op: Difference
        input:
            items:
              - asset: plate
              - asset: wing_steps
              - asset: top_groove
              - asset: vertical_holes
              - asset: underside
              - asset: m5_port
              - asset: side_ports
      - op: ApplyMaterial
        with:
            material:
                asset: peek
      - part: connector
