moon: "1.0"
doc: |
    Fluid connector in PEEK: a raised middle block between two wings with sloped end
    faces, four angled threaded ports, bolt holes, seal grooves and a bottom pocket.
    Meters, Y up, front +Z, bottom at y = 0, origin on the bolt hole line.
params:
    length:
        default: 0.03823
        doc: Overall length across the side corners at the wing top.
        unit: m
        category: Body
    wing_depth_front:
        default: 0.01
        doc: Front edge of the wings, from the bolt hole line.
        unit: m
        category: Body
    wing_depth_back:
        default: 0.011
        doc: Back edge of the wings, from the bolt hole line.
        unit: m
        category: Body
    corner_z:
        default: -0.0015
        doc: Position of the side corners, from the bolt hole line (front is positive).
        unit: m
        category: Body
    front_edge_half:
        default: 0.014733
        doc: Half length of the front wing edges at the wing top.
        unit: m
        category: Body
    back_edge_half:
        default: 0.011755
        doc: Half length of the back wing edges at the wing top.
        unit: m
        category: Body
    height:
        default: 0.011
        doc: Height of the raised middle block.
        unit: m
        category: Body
    wing_step:
        default: 0.0005
        doc: How far the wing tops sit below the middle block.
        unit: m
        category: Body
    block_length:
        default: 0.015
        doc: Length of the middle block between the wings.
        unit: m
        category: Body
    block_depth:
        default: 0.014
        doc: Depth of the middle block.
        unit: m
        category: Body
    bolt_diameter:
        default: 0.0024
        doc: Diameter of the two bolt holes.
        unit: m
        category: Holes
    bolt_spacing:
        default: 0.02
        doc: Distance between the bolt holes.
        unit: m
        category: Holes
    pin_diameter:
        default: 0.001
        doc: Diameter of the pin hole and the two fluid holes.
        unit: m
        category: Holes
    pin_z:
        default: 0.005
        doc: Pin hole position in front of the bolt hole line.
        unit: m
        category: Holes
    fluid_x:
        default: 0.00192
        doc: Half spacing of the fluid holes and the small inlet holes.
        unit: m
        category: Holes
    fluid_spacing_z:
        default: 0.00268
        doc: Front to back spacing of the fluid holes and the inlet holes.
        unit: m
        category: Holes
    inlet_diameter:
        default: 0.0005
        doc: Diameter of the two inlet holes.
        unit: m
        category: Holes
    inlet_depth:
        default: 0.003
        doc: Depth of the inlet holes from the top.
        unit: m
        category: Holes
    spot_diameter:
        default: 0.0019
        doc: Diameter of the shallow recesses over the inlets.
        unit: m
        category: Holes
    spot_depth:
        default: 0.00025
        doc: Depth of the shallow recesses over the inlets.
        unit: m
        category: Holes
    spot_x:
        default: 0.0021
        doc: Half spacing of the shallow recesses.
        unit: m
        category: Holes
    spot_z:
        default: 0.00105
        doc: Shallow recess position in front of the bolt hole line.
        unit: m
        category: Holes
    window_size:
        default: 0.002
        doc: Side of the square window.
        unit: m
        category: Holes
    window_radius:
        default: 0.0005
        doc: Corner radius of the square window.
        unit: m
        category: Holes
    ring_outer:
        default: 0.01036
        doc: Outer diameter of the round groove in the top.
        unit: m
        category: Seals
    ring_inner:
        default: 0.00816
        doc: Inner diameter of the round groove in the top.
        unit: m
        category: Seals
    ring_depth:
        default: 0.0006
        doc: Depth of the round groove.
        unit: m
        category: Seals
    ring_z:
        default: -0.0009
        doc: Round groove center, from the bolt hole line.
        unit: m
        category: Seals
    pocket_length:
        default: 0.0065
        doc: Length of the pocket in the bottom.
        unit: m
        category: Seals
    pocket_depth:
        default: 0.0055
        doc: Front to back size of the pocket in the bottom.
        unit: m
        category: Seals
    pocket_height:
        default: 0.0045
        doc: Height of the pocket in the bottom.
        unit: m
        category: Seals
    pocket_radius:
        default: 0.001
        doc: Corner radius of the pocket.
        unit: m
        category: Seals
    seal_length:
        default: 0.0085
        doc: Outer length of the rectangular groove in the bottom.
        unit: m
        category: Seals
    seal_width:
        default: 0.0075
        doc: Outer front to back size of the rectangular groove.
        unit: m
        category: Seals
    seal_groove:
        default: 0.0005
        doc: Width of the rectangular groove.
        unit: m
        category: Seals
    seal_depth:
        default: 0.00025
        doc: Depth of the rectangular groove.
        unit: m
        category: Seals
    seal_radius:
        default: 0.00025
        doc: Outer corner radius of the rectangular groove.
        unit: m
        category: Seals
    chamfer:
        default: 0.0008
        doc: Size of the 45 degree chamfer on all threaded holes.
        unit: m
        category: Threads
    m5_drill:
        default: 0.0042
        doc: Core diameter of the M5 hole in the back.
        unit: m
        category: Threads
    m5_y:
        default: 0.0035
        doc: Height of the M5 hole center.
        unit: m
        category: Threads
    port_drill:
        default: 0.00541
        doc: Core diameter of the four 1/4-28 UNF ports.
        unit: m
        category: Threads
    port_depth:
        default: 0.006
        doc: Depth of the threaded ports.
        unit: m
        category: Threads
    bore_diameter:
        default: 0.002
        doc: Diameter of the bores from the ports to the inlets.
        unit: m
        category: Threads
    bore_tip:
        default: 0.0005
        doc: Where the full bore diameter stops before the meeting point.
        unit: m
        category: Threads
    meet_x:
        default: 0.002
        doc: Half spacing of the points where the bores meet.
        unit: m
        category: Threads
    meet_depth:
        default: 0.00215
        doc: Depth of the meeting points below the top.
        unit: m
        category: Threads
    meet_z:
        default: 0.00132
        doc: Meeting point position in front of the bolt hole line.
        unit: m
        category: Threads
    face_angle:
        default: 72.5
        doc: Slope of the wing end faces, measured along the length.
        unit: deg
        category: Body
    drill_point:
        default: 118
        doc: Point angle of the bore tips.
        unit: deg
        category: Threads
    segments:
        default: 96
        doc: Segments per full circle.
        category: Quality
        min: 24
        max: 192
        step: 8
    color:
        default: [0.78, 0.69, 0.53, 1]
        doc: Color of the PEEK.
        kind: color
        category: Finish
assets:
    # Shared: wing top, over-cut, and the planes of the left end faces (point + inward normal).
    dims:
        expression: |
            const eps = 0.001
            const wingTop = params.height - params.wing_step
            const shift = wingTop / Math.tan(params.face_angle * Math.PI / 180)
            const corner = [-params.length / 2, wingTop, params.corner_z]
            const face = (x, z) => {
                // edge along the top, and the slope line down to the bottom
                const u = [x - corner[0], 0, z - corner[2]]
                const v = [shift, -wingTop, 0]
                const c = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
                const l = Math.hypot(c[0], c[1], c[2]) * (c[0] < 0 ? -1 : 1)
                const n = [c[0] / l, c[1] / l, c[2] / l]
                return { n, offset: n[0] * corner[0] + n[1] * corner[1] + n[2] * corner[2] }
            }
            return {
                eps,
                wingTop,
                front: face(-params.front_edge_half, params.wing_depth_front),
                back: face(-params.back_edge_half, -params.wing_depth_back),
            }
    # Wing plate, trimmed by the four sloped end faces.
    plate:
        expression: |
            const { wingTop, front, back } = assets.dims
            const depth = params.wing_depth_front + params.wing_depth_back
            let plate = Transform({
                input: Box({ size: [params.length * 1.1, wingTop, depth], anchor: [0.5, 0, 0.5] }),
                translate: [0, 0, (params.wing_depth_front - params.wing_depth_back) / 2],
            })
            for (const side of [1, -1])
                for (const f of [front, back])
                    plate = TrimByPlane({ input: plate, normal: [side * f.n[0], f.n[1], f.n[2]], originOffset: f.offset })
            return plate
        produces: MESHES
    # Gaps between the wings, in front of and behind the middle block.
    notches:
        expression: |
            const h = params.height * 2
            const gap = (z) => Transform({
                input: Box({ size: [params.block_length, h, params.block_depth], anchor: [0.5, 0.5, z > 0 ? 0 : 1] }),
                translate: [0, 0, z],
            })
            return Group([gap(params.block_depth / 2), gap(-params.block_depth / 2)])
        produces: MESHES
    # Raised middle block.
    block:
        expression: |
            Box({ size: [params.block_length, params.height, params.block_depth], anchor: [0.5, 0, 0.5] })
        produces: MESHES
    # A round hole along Y from y0 to y1.
    hole:
        doc: |
            Vertical round cutter of a diameter at x, z, from y0 up to y1.
        params:
            diameter: 0.001
            x: 0
            z: 0
            y0: 0
            y1: 0.01
            segments: 96
        render:
            op: Transform
            with:
                translate:
                    expression: |
                        [params.x, params.y0, params.z]
            input:
                op: Cylinder
                with:
                    radiusLow:
                        expression: |
                            params.diameter / 2
                    height:
                        expression: |
                            params.y1 - params.y0
                    resolution:
                        param: segments
                    anchor: [0.5, 0, 0.5]
    # Bolt, pin, fluid and inlet holes with their shallow recesses.
    top_holes:
        expression: |
            const { eps } = assets.dims
            const segments = params.segments
            const top = params.height
            const over = top + eps
            const cut = (diameter, x, z, y0) => assets.hole({ diameter, x, z, y0, y1: over, segments })
            const zf = params.fluid_spacing_z / 2
            return Group([
                cut(params.pin_diameter, 0, params.pin_z, -eps),
                ...[-1, 1].flatMap(s => [
                    cut(params.bolt_diameter, s * params.bolt_spacing / 2, 0, -eps),
                    cut(params.pin_diameter, s * params.fluid_x, -zf, params.pocket_height - eps),
                    Union([
                        cut(params.inlet_diameter, s * params.fluid_x, zf, top - params.inlet_depth),
                        cut(params.spot_diameter, s * params.spot_x, params.spot_z, top - params.spot_depth),
                    ]),
                ]),
            ])
        produces: MESHES
    # Square window from the top into the pocket.
    window:
        expression: |
            const { eps } = assets.dims
            const r = params.window_radius
            const y0 = params.pocket_height - eps
            return Transform({
                input: Extrude({
                    input: Rect({ size: [params.window_size, params.window_size], cornerRadius: [r, r, r, r], resolution: params.segments }),
                    height: params.height + eps - y0,
                }),
                translate: [0, y0, 0],
            })
        produces: MESHES
    # Round seal groove in the top.
    ring_groove:
        expression: |
            const { eps } = assets.dims
            const y0 = params.height - params.ring_depth
            const cyl = (diameter, lo, hi) => assets.hole({ diameter, z: params.ring_z, y0: lo, y1: hi, segments: params.segments })
            return cyl(params.ring_outer, y0, params.height + eps) - cyl(params.ring_inner, y0 - eps, params.height + 2 * eps)
        produces: MESHES
    # Pocket in the bottom.
    bottom_pocket:
        expression: |
            const { eps } = assets.dims
            const r = params.pocket_radius
            return Transform({
                input: Extrude({
                    input: Rect({ size: [params.pocket_length, params.pocket_depth], cornerRadius: [r, r, r, r], resolution: params.segments }),
                    height: params.pocket_height + eps,
                }),
                translate: [0, -eps, 0],
            })
        produces: MESHES
    # Rectangular seal groove in the bottom: rounded outside, sharp inside.
    seal_groove_cut:
        expression: |
            const { eps } = assets.dims
            const r = params.seal_radius
            const g = 2 * params.seal_groove
            const outer = Extrude({
                input: Rect({ size: [params.seal_length, params.seal_width], cornerRadius: [r, r, r, r], resolution: params.segments }),
                height: params.seal_depth + eps,
            })
            const inner = Box({ size: [params.seal_length - g, 4 * eps, params.seal_width - g] })
            return Transform({ input: outer - inner, translate: [0, -eps, 0] })
        produces: MESHES
    # Chamfered M5 core hole from the back into the pocket.
    m5_hole:
        expression: |
            const { eps } = assets.dims
            const r = params.m5_drill / 2
            const c = params.chamfer
            const depth = (params.block_depth - params.pocket_depth) / 2
            const profile = Polygon({ points: [[0, -depth], [r, -depth], [r, -c], [r + c + eps, eps], [0, eps]] })
            return Transform({
                input: Revolve({ input: profile, resolution: params.segments }),
                rotate: [-90, 0, 0],
                translate: [0, params.m5_y, -params.block_depth / 2],
            })
        produces: MESHES
    # Angled ports: chamfer, threaded core and bore with a drill tip, square to each end face.
    ports:
        expression: |
            const { eps, front, back } = assets.dims
            const meet = [-params.meet_x, params.height - params.meet_depth, params.meet_z]
            const port = ({ n, offset }) => {
                // distance from the meeting point to the end face, along the outward normal
                const d = n[0] * meet[0] + n[1] * meet[1] + n[2] * meet[2] - offset
                const r = params.port_drill / 2
                const b = params.bore_diameter / 2
                const c = params.chamfer
                const tip = b / Math.tan(params.drill_point * Math.PI / 360)
                const profile = Polygon({ points: [
                    [0, params.bore_tip - tip], [b, params.bore_tip], [b, d - params.port_depth], [r, d - params.port_depth],
                    [r, d - c], [r + c + eps, d + eps], [0, d + eps],
                ] })
                const deg = 180 / Math.PI
                return Transform({
                    input: Revolve({ input: profile, resolution: params.segments }),
                    rotate: [Math.acos(-n[1]) * deg, Math.atan2(-n[0], -n[2]) * deg, 0],
                    translate: meet,
                })
            }
            const left = Union([port(front), port(back)])
            return Group([left, Mirror({ input: left, normal: [1, 0, 0] })])
        produces: MESHES
    peek:
        op: Material
        with:
            color:
                param: color
            roughness: 0.55
    blank:
        op: Union
        input:
            items:
              - op: Difference
                input:
                    items:
                      - asset: plate
                      - asset: notches
              - asset: block
render:
    part: connector
    input:
        pipe:
          - op: Difference
            input:
                items:
                  - asset: blank
                  - asset: top_holes
                  - asset: window
                  - asset: ring_groove
                  - asset: bottom_pocket
                  - asset: seal_groove_cut
                  - asset: m5_hole
                  - asset: ports
          - op: ApplyMaterial
            with:
                material:
                    asset: peek
