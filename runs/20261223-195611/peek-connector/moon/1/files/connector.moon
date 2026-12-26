moon: "1.0"
doc: |
    PEEK fluidic connector: a raised bridge between two pointed wings with sloped ends,
    four inclined 1/4-28 ports, an M5 port at the back, a round seal recess on top and
    a pocket with a rectangular seal groove underneath. Meters, Y up, front +Z,
    underside at Y = 0, bolt axis at Z = 0. Threads are modelled at core diameter.
params:
    overall_width:
        default: 0.03823
        doc: Overall width across the two wing points.
        unit: m
        category: Body
    overall_depth:
        default: 0.021
        doc: Front-to-back depth of the wings.
        unit: m
        category: Body
    overall_height:
        default: 0.011
        doc: Total height, raised bridge included.
        unit: m
        category: Body
    bridge_width:
        default: 0.015
        doc: Width of the bridge between the wings.
        unit: m
        category: Body
    bridge_depth:
        default: 0.014
        doc: Front-to-back depth of the bridge.
        unit: m
        category: Body
    bridge_step:
        default: 0.0005
        doc: Rise of the bridge above the wing tops.
        unit: m
        category: Body
    front_overhang:
        default: 0.01
        doc: Distance from bolt axis to the front edge.
        unit: m
        category: Body
    point_offset:
        default: 0.0015
        doc: Wing point position behind the bolt axis.
        unit: m
        category: Body
    front_corner_x:
        default: 0.014735
        doc: Half width at the front wing corners (top edge).
        unit: m
        category: Body
    back_corner_x:
        default: 0.011735
        doc: Half width at the back wing corners (top edge).
        unit: m
        category: Body
    side_angle:
        default: 72.5
        doc: Slope of the wing ends, measured in the X direction.
        unit: deg
        category: Body
    bolt_spacing:
        default: 0.02
        doc: Spacing of the bolt holes.
        unit: m
        category: Holes
    bolt_diameter:
        default: 0.0024
        doc: Bolt hole diameter.
        unit: m
        category: Holes
    pin_diameter:
        default: 0.001
        doc: Diameter of the front through hole.
        unit: m
        category: Holes
    pin_offset:
        default: 0.005
        doc: Front through hole, distance from the bolt axis.
        unit: m
        category: Holes
    ring_inner:
        default: 0.00816
        doc: Inner diameter of the round recess.
        unit: m
        category: Top
    ring_outer:
        default: 0.01036
        doc: Outer diameter of the round recess.
        unit: m
        category: Top
    ring_depth:
        default: 0.0006
        doc: Depth of the round recess.
        unit: m
        category: Top
    ring_offset:
        default: 0.0009
        doc: Recess centre, distance behind the bolt axis.
        unit: m
        category: Top
    window_size:
        default: 0.002
        doc: Side of the square window.
        unit: m
        category: Top
    window_radius:
        default: 0.0005
        doc: Corner radius of the square window.
        unit: m
        category: Top
    small_hole_x:
        default: 0.00192
        doc: Half spacing of the small vertical holes.
        unit: m
        category: Top
    small_hole_pitch:
        default: 0.00268
        doc: Front-to-back distance of the small vertical holes.
        unit: m
        category: Top
    vent_diameter:
        default: 0.001
        doc: Diameter of the back holes into the pocket.
        unit: m
        category: Top
    feed_diameter:
        default: 0.0005
        doc: Diameter of the front holes into the channels.
        unit: m
        category: Top
    feed_depth:
        default: 0.003
        doc: Depth of the front holes.
        unit: m
        category: Top
    spot_diameter:
        default: 0.0019
        doc: Diameter of the shallow counterbores.
        unit: m
        category: Top
    spot_depth:
        default: 0.00025
        doc: Depth of the shallow counterbores.
        unit: m
        category: Top
    spot_x:
        default: 0.0021
        doc: Half spacing of the counterbores.
        unit: m
        category: Top
    spot_z:
        default: 0.00105
        doc: Counterbores, distance in front of the bolt axis.
        unit: m
        category: Top
    pocket_width:
        default: 0.0065
        doc: Pocket width.
        unit: m
        category: Underside
    pocket_depth_z:
        default: 0.0055
        doc: Pocket front-to-back size.
        unit: m
        category: Underside
    pocket_radius:
        default: 0.001
        doc: Pocket corner radius.
        unit: m
        category: Underside
    pocket_height:
        default: 0.0045
        doc: Pocket depth from the underside.
        unit: m
        category: Underside
    seal_inner_width:
        default: 0.0075
        doc: Inner width of the rectangular groove.
        unit: m
        category: Underside
    seal_inner_depth:
        default: 0.0065
        doc: Inner front-to-back size of the groove.
        unit: m
        category: Underside
    seal_width:
        default: 0.0005
        doc: Width of the rectangular groove.
        unit: m
        category: Underside
    seal_radius:
        default: 0.00025
        doc: Outer corner radius of the groove.
        unit: m
        category: Underside
    seal_height:
        default: 0.00025
        doc: Depth of the rectangular groove.
        unit: m
        category: Underside
    m5_core:
        default: 0.0042
        doc: Core diameter of the M5 back port.
        unit: m
        category: Ports
    m5_height:
        default: 0.0035
        doc: M5 port axis above the underside.
        unit: m
        category: Ports
    unf_core:
        default: 0.00541
        doc: Core diameter of the 1/4-28 UNF ports.
        unit: m
        category: Ports
    unf_depth:
        default: 0.006
        doc: Depth of the 1/4-28 UNF ports.
        unit: m
        category: Ports
    port_chamfer:
        default: 0.0008
        doc: Chamfer at the port mouths, 45 degrees.
        unit: m
        category: Ports
    channel_diameter:
        default: 0.002
        doc: Diameter of the inclined channels.
        unit: m
        category: Ports
    channel_front:
        default: 0.00787
        doc: Length of the front channels past the port.
        unit: m
        category: Ports
    channel_back:
        default: 0.00839
        doc: Length of the back channels past the port.
        unit: m
        category: Ports
    channel_level:
        default: 0.002
        doc: Depth below the bridge top where the port axes meet.
        unit: m
        category: Ports
    resolution:
        default: 120
        doc: Segments per full circle.
        min: 24
        max: 256
        step: 8
    color:
        default: [0.76, 0.66, 0.49, 1]
        doc: Colour of the PEEK.
        kind: color
assets:
    # Derived measurements. Each wing face has a yaw (its direction seen from above) and
    # a tilt (how far it leans under), plus the distance from the axis meeting point.
    dims:
        expression: |
            const zFront = params.front_overhang
            const zBack = params.front_overhang - params.overall_depth
            const plate = params.overall_height - params.bridge_step
            const lean = Math.tan((90 - params.side_angle) * Math.PI / 180)
            const meet = [params.small_hole_x, params.overall_height - params.channel_level, params.small_hole_pitch / 2]
            const tip = [params.overall_width / 2, plate, -params.point_offset]
            const face = (cornerX, cornerZ) => {
                const yaw = Math.atan2(tip[0] - cornerX, Math.abs(cornerZ - tip[2])) * Math.sign(cornerZ - tip[2])
                const tilt = Math.atan(lean * Math.cos(yaw))
                const n = [Math.cos(yaw) * Math.cos(tilt), -Math.sin(tilt), Math.sin(yaw) * Math.cos(tilt)]
                const reach = n[0] * (tip[0] - meet[0]) + n[1] * (tip[1] - meet[1]) + n[2] * (tip[2] - meet[2])
                return {
                    yaw: yaw * 180 / Math.PI, tilt: tilt * 180 / Math.PI,
                    mouth: [meet[0] + n[0] * reach, meet[1] + n[1] * reach, meet[2] + n[2] * reach],
                }
            }
            return {
                zFront, zBack, plate, eps: 0.0005,
                front: face(params.front_corner_x, zFront),
                back: face(params.back_corner_x, zBack),
            }

    # ── BODY ── an H-shaped plate and the bridge, before the wing ends are cut.
    plate:
        pipe:
          - op: Polygon
            with:
                points:
                    expression: |
                        const { zFront, zBack } = assets.dims
                        const w = params.overall_width / 2 + 0.002
                        const b = params.bridge_width / 2, d = params.bridge_depth / 2
                        return [
                            [-w, zBack], [-b, zBack], [-b, -d], [b, -d], [b, zBack], [w, zBack],
                            [w, zFront], [b, zFront], [b, d], [-b, d], [-b, zFront], [-w, zFront],
                        ]
          - op: Extrude
            with:
                height:
                    expression: |
                        assets.dims.plate
    bridge:
        op: Box
        with:
            size:
                expression: |
                    [params.bridge_width, params.overall_height, params.bridge_depth]
            anchor: [0.5, 0, 0.5]
    blank:
        op: Union
        input:
            items:
              - asset: plate
              - asset: bridge

    # ── REUSABLE CUTTERS ──
    drill:
        doc: |
            A vertical drill from height `low` to `high` at x, z.
        params:
            diameter: 0.001
            low: 0
            high: 0.01
            x: 0
            z: 0
            resolution: 128
        render:
            op: Transform
            with:
                translate:
                    expression: |
                        [params.x, params.low, params.z]
            input:
                op: Cylinder
                with:
                    radiusLow:
                        expression: |
                            params.diameter / 2
                    height:
                        expression: |
                            params.high - params.low
                    anchor: [0.5, 0, 0.5]
                    resolution:
                        param: resolution
    port:
        doc: |
            A chamfered port, mouth at the origin, drilled along -Y, with an optional channel.
        params:
            core: 0.005
            depth: 0.006
            chamfer: 0.0008
            channel: 0
            channel_length: 0
            resolution: 128
        render:
            pipe:
              - op: Polygon
                with:
                    points:
                        expression: |
                            const r = params.core / 2, c = params.chamfer, e = 0.0005
                            const mouth = [[r, -params.depth], [r, -c], [r + c + e, e], [0, e]]
                            const end = -params.depth - params.channel_length, q = params.channel / 2
                            return q > 0
                                ? [[0, end], [q, end], [q, -params.depth], ...mouth]
                                : [[0, -params.depth], ...mouth]
              - op: Revolve
                with:
                    resolution:
                        param: resolution

    # ── WING ENDS ── on each of the four sloped faces: a block that trims the face, and
    # the port with its channel, both square to the face.
    wing_cuts:
        expression: |
            const { front, back } = assets.dims
            const block = Box({ size: [0.03, 0.02, 0.04], anchor: [0.5, 0, 0.5] })
            const port = (length) => assets.port({
                core: params.unf_core, depth: params.unf_depth, chamfer: params.port_chamfer,
                channel: params.channel_diameter, channel_length: length, resolution: params.resolution,
            })
            const seat = (tool, f, side) => Transform({
                input: Transform({ input: tool, rotate: [0, 0, -90 - f.tilt] }),
                rotate: [0, side > 0 ? -f.yaw : 180 + f.yaw, 0],
                translate: [side * f.mouth[0], f.mouth[1], f.mouth[2]],
            })
            const ends = [[front, port(params.channel_front)], [back, port(params.channel_back)]]
            return Union([1, -1].flatMap(side => ends.flatMap(([f, tool]) =>
                [seat(block, f, side), seat(tool, f, side)])))
        produces: MESHES

    # ── VERTICAL HOLES ──
    holes:
        expression: |
            const e = assets.dims.eps
            const top = params.overall_height, z = params.small_hole_pitch / 2
            const drill = (diameter, x, zPos, low) => assets.drill({
                diameter, x, z: zPos, low, high: top + e, resolution: params.resolution,
            })
            return Union([
                drill(params.pin_diameter, 0, params.pin_offset, -e),
                ...[1, -1].flatMap(s => [
                    drill(params.bolt_diameter, s * params.bolt_spacing / 2, 0, -e),
                    drill(params.vent_diameter, s * params.small_hole_x, -z, params.pocket_height - e),
                    drill(params.feed_diameter, s * params.small_hole_x, z, top - params.feed_depth),
                    drill(params.spot_diameter, s * params.spot_x, params.spot_z, top - params.spot_depth),
                ]),
            ])
        produces: MESHES
    window:
        expression: |
            const e = assets.dims.eps
            const outline = Rect({
                size: [params.window_size, params.window_size],
                cornerRadius: [params.window_radius, params.window_radius], resolution: params.resolution,
            })
            return Transform({
                input: Extrude({ input: outline, height: params.overall_height - params.pocket_height + 2 * e }),
                translate: [0, params.pocket_height - e, 0],
            })
        produces: MESHES

    # ── SEALS AND POCKET ──
    ring:
        expression: |
            const e = assets.dims.eps
            const low = params.overall_height - params.ring_depth
            const drill = (diameter, from) => assets.drill({
                diameter, x: 0, z: -params.ring_offset, low: from, high: params.overall_height + 2 * e,
                resolution: params.resolution,
            })
            return drill(params.ring_outer, low) - drill(params.ring_inner, low - e)
        produces: MESHES
    seal:
        expression: |
            const e = assets.dims.eps
            const w = params.seal_inner_width, d = params.seal_inner_depth, g = 2 * params.seal_width
            const outer = Rect({
                size: [w + g, d + g], cornerRadius: [params.seal_radius, params.seal_radius],
                resolution: params.resolution,
            })
            const profile = Difference([outer, Rect({ size: [w, d] })])
            return Transform({
                input: Extrude({ input: profile, height: params.seal_height + e }), translate: [0, -e, 0],
            })
        produces: MESHES
    pocket:
        expression: |
            const e = assets.dims.eps
            const outline = Rect({
                size: [params.pocket_width, params.pocket_depth_z],
                cornerRadius: [params.pocket_radius, params.pocket_radius], resolution: params.resolution,
            })
            return Transform({
                input: Extrude({ input: outline, height: params.pocket_height + e }), translate: [0, -e, 0],
            })
        produces: MESHES

    # ── BACK PORT ── the M5 core hole runs from the back of the bridge to the pocket wall.
    back_port:
        op: Transform
        with:
            rotate: [-90, 0, 0]
            translate:
                expression: |
                    [0, params.m5_height, -params.bridge_depth / 2]
        input:
            use:
                asset: port
            with:
                core:
                    param: m5_core
                depth:
                    expression: |
                        (params.bridge_depth - params.pocket_depth_z) / 2
                chamfer:
                    param: port_chamfer
                resolution:
                    param: resolution

    peek:
        op: Material
        with:
            color:
                param: color
            roughness: 0.55
            metallic: 0
render:
    part: connector
    input:
        pipe:
          - op: Difference
            input:
                items:
                  - asset: blank
                  - asset: wing_cuts
                  - asset: holes
                  - asset: window
                  - asset: ring
                  - asset: seal
                  - asset: pocket
                  - asset: back_port
          - op: ApplyMaterial
            with:
                material:
                    asset: peek
