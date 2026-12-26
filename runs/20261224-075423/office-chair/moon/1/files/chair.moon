moon: "1.0"
doc: |
    A mid-back office chair in black faux leather: a sewn three-panel headrest, back and seat
    with a waterfall front, loop armrests with leather pads, a tilt mechanism with tension knob
    and height lever, a gas lift and a five-star base on twin-wheel casters.
    Meters, Y up, the front faces +Z, the floor is y = 0, the column axis is x = z = 0.
params:
    overall_width:
        default: 0.576
        doc: Width over the armrests. Back, seat and arms scale with it.
        unit: m
        category: Size
        min: 0.5
        max: 0.7
        step: 0.001
    overall_depth:
        default: 0.641
        doc: Depth from the seat front to the rear of the headrest.
        unit: m
        category: Size
        min: 0.55
        max: 0.75
        step: 0.001
    overall_height:
        default: 0.998
        doc: Height to the top of the headrest. The gas lift takes up the difference.
        unit: m
        category: Size
        min: 0.95
        max: 1.06
        step: 0.001
    base_radius:
        default: 0.286
        doc: Distance from the column axis to the end of a base leg.
        unit: m
        category: Base
        min: 0.22
        max: 0.36
        step: 0.001
    base_heading:
        default: 7
        doc: Swivel of the base under the seat.
        unit: deg
        category: Base
        min: 0
        max: 72
        step: 1
    caster_heading:
        default: 215
        doc: Direction in which the caster wheels trail.
        unit: deg
        category: Base
        min: 0
        max: 360
        step: 1
    leather_color:
        default: [0.0212, 0.0210, 0.0214, 1]
        doc: Color of the faux leather.
        kind: color
        category: Finish
    plastic_color:
        default: [0.024, 0.023, 0.022, 1]
        doc: Color of the molded plastic.
        kind: color
        category: Finish
assets:
    # ── MEASURES ── the knot tables below are drawn at this natural size.
    natural:
        value:
            width: 0.6505
            front: 0.3000
            rear: -0.32955
            height: 0.9984
    fit:
        expression: |
            const n = assets.natural
            return {
                scale: [params.overall_width / n.width, 1, params.overall_depth / (n.front - n.rear)],
                lift: params.overall_height - n.height,
            }

    # ── MATERIALS ──
    grained:
        import: ./parts/grained.moon
    leather:
        use:
            asset: grained
        with:
            color:
                expression: |
                    params.leather_color.slice(0, 3)
            roughness: 0.52
            size: 0.06
            cells: 48
            depth: 0.34
    molded:
        use:
            asset: grained
        with:
            color:
                expression: |
                    params.plastic_color.slice(0, 3)
            roughness: 0.50
            size: 0.03
            px: 256
            cells: 34
            seed: 5
            crease: 0.5
            depth: 0.5
    smooth_plastic:
        op: Material
        with:
            color: [0.028, 0.028, 0.029, 1]
            roughness: 0.55
    thread:
        op: Material
        with:
            color: [0.009, 0.009, 0.010, 1]
            roughness: 0.6
    nylon:
        op: Material
        with:
            color: [0.009, 0.009, 0.010, 1]
            roughness: 0.38
    fabric:
        op: Material
        with:
            color: [0.008, 0.008, 0.008, 1]
            roughness: 0.95
    painted_steel:
        op: Material
        with:
            color: [0.010, 0.010, 0.011, 1]
            roughness: 0.32
    dark_steel:
        op: Material
        with:
            color: [0.10, 0.10, 0.10, 1]
            roughness: 0.35
            metallic: 1
    chrome:
        op: Material
        with:
            color: [0.62, 0.62, 0.64, 1]
            roughness: 0.18
            metallic: 1

    # ── UPHOLSTERY ── pads: crown z, y | edge z, y | half width | seam | squareness
    pad:
        import: ./parts/pad.moon
    under_ply:
        doc: |
            The knots of a second, slightly smaller pad set back behind the first.
        params:
            knots: [[0, 0, 0, 0, 0, 0, 0]]
            back: [0, 0]
            inset: 0
            narrower: 0.004
        render:
            expression: |
                const K = params.knots.map(k => [...k])
                return Data(K.map((k, i) => {
                    const [cz, cy, ez, ey, w, s, q] = k, [bz, by] = [...params.back]
                    const a = K[Math.max(0, i - 1)], b = K[Math.min(K.length - 1, i + 1)]
                    const tz = b[2] - a[2], ty = b[3] - a[3], l = Math.hypot(tz, ty) || 1
                    const dz = bz - ty / l * params.inset, dy = by + tz / l * params.inset
                    return [ez + dz + (cz - ez) * 0.2, ey + dy + (cy - ey) * 0.2, ez + dz, ey + dy, w - params.narrower, s, q]
                }))
    headrest_knots:
        value: [[-0.236, 0.8, -0.25, 0.824, 0.246, 0.5, 2.1], [-0.218, 0.7805, -0.232, 0.808, 0.25, 0.51, 2.1], [-0.202, 0.7785, -0.214, 0.805, 0.253, 0.52, 2.1], [-0.19, 0.794, -0.203, 0.818, 0.254, 0.53, 2.4], [-0.184, 0.832, -0.199, 0.845, 0.254, 0.57, 3.2], [-0.182, 0.875, -0.203, 0.88, 0.254, 0.62, 4], [-0.187, 0.915, -0.215, 0.915, 0.253, 0.67, 3.8], [-0.2, 0.949, -0.234, 0.94, 0.252, 0.7, 3.3], [-0.222, 0.977, -0.258, 0.957, 0.251, 0.72, 2.8], [-0.2503, 0.9925, -0.283, 0.966, 0.25, 0.735, 2.4], [-0.2807, 0.9955, -0.304, 0.964, 0.249, 0.745, 2.3], [-0.306, 0.988, -0.315, 0.957, 0.248, 0.75, 2.3], [-0.323, 0.972, -0.322, 0.948, 0.247, 0.75, 2.4], [-0.3265, 0.958, -0.3215, 0.941, 0.246, 0.75, 2.6], [-0.32, 0.945, -0.316, 0.932, 0.245, 0.75, 3]]
    back_knots:
        value: [[-0.18, 0.488, -0.19, 0.492, 0.222, 0.51, 4], [-0.145, 0.503, -0.168, 0.508, 0.248, 0.515, 4], [-0.124, 0.53, -0.15, 0.53, 0.256, 0.52, 4], [-0.115, 0.565, -0.14, 0.565, 0.257, 0.53, 4], [-0.114, 0.605, -0.137, 0.606, 0.258, 0.54, 4], [-0.12, 0.65, -0.142, 0.657, 0.258, 0.555, 4], [-0.133, 0.695, -0.158, 0.705, 0.258, 0.575, 4], [-0.153, 0.738, -0.177, 0.748, 0.257, 0.595, 4], [-0.178, 0.772, -0.198, 0.785, 0.256, 0.615, 4], [-0.206, 0.802, -0.222, 0.808, 0.254, 0.63, 4], [-0.232, 0.822, -0.243, 0.824, 0.25, 0.64, 4]]
    seat_knots:
        value: [[0.119, 0.498, 0.115, 0.497, 0.249, 0.655, 4], [0.113, 0.52, 0.111, 0.514, 0.252, 0.655, 4], [0.097, 0.533, 0.098, 0.5235, 0.254, 0.66, 4], [0.06, 0.5415, 0.06, 0.5315, 0.254, 0.67, 4], [0.02, 0.5445, 0.02, 0.535, 0.254, 0.685, 4], [-0.03, 0.544, -0.03, 0.535, 0.254, 0.7, 4], [-0.08, 0.539, -0.08, 0.531, 0.254, 0.715, 4], [-0.12, 0.531, -0.12, 0.523, 0.253, 0.725, 4], [-0.155, 0.518, -0.15, 0.511, 0.251, 0.73, 4], [-0.18, 0.498, -0.172, 0.495, 0.247, 0.73, 4]]
    front_knots:
        value: [[0.165, 0.446, 0.165, 0.446, 0.225, 0.66, 3], [0.195, 0.4295, 0.195, 0.4375, 0.246, 0.66, 3], [0.225, 0.4215, 0.222, 0.4365, 0.262, 0.66, 3], [0.25, 0.4195, 0.238, 0.438, 0.266, 0.665, 3], [0.2745, 0.4305, 0.253, 0.4445, 0.268, 0.67, 3], [0.2915, 0.447, 0.266, 0.46, 0.269, 0.68, 4], [0.2985, 0.4658, 0.274, 0.475, 0.27, 0.69, 4], [0.297, 0.487, 0.273, 0.495, 0.271, 0.695, 4], [0.2855, 0.505, 0.264, 0.515, 0.272, 0.695, 4], [0.2645, 0.525, 0.249, 0.527, 0.272, 0.69, 4], [0.238, 0.538, 0.232, 0.537, 0.272, 0.68, 4], [0.205, 0.5445, 0.205, 0.5415, 0.27, 0.67, 4], [0.168, 0.5445, 0.168, 0.5395, 0.264, 0.66, 4], [0.138, 0.535, 0.137, 0.53, 0.256, 0.655, 4], [0.115, 0.518, 0.114, 0.518, 0.253, 0.655, 4], [0.108, 0.5, 0.108, 0.498, 0.25, 0.655, 4]]
    headrest:
        use:
            asset: pad
        with:
            knots:
                asset: headrest_knots
            per: 5
            thickness: 0.013
            groove: 0.0065
            wing_puff: 0.002
            center_puff: 0.0025
            stitch_inset: [0.0085]
            leather:
                asset: leather
            yarn:
                asset: thread
    lumbar:
        use:
            asset: pad
        with:
            knots:
                asset: back_knots
            per: 7
            thickness: 0.012
            groove: 0.005
            wing_puff: 0.003
            stitch_inset: [0.006]
            leather:
                asset: leather
            yarn:
                asset: thread
    lumbar_ply:
        use:
            asset: pad
        with:
            knots:
                use:
                    asset: under_ply
                with:
                    knots:
                        asset: back_knots
                    back: [-0.018, -0.004]
            per: 6
            thickness: 0.018
            groove: 0
            wing_puff: 0
            piping: 0.0045
            stitch_inset: [0.004]
            leather:
                asset: leather
            yarn:
                asset: thread
    seat_top:
        use:
            asset: pad
        with:
            knots:
                asset: seat_knots
            per: 7
            thickness: 0.010
            groove: 0.0045
            wing_puff: 0.005
            center_puff: 0.001
            gather: 0.0011
            stitch_inset: [0.006]
            leather:
                asset: leather
            yarn:
                asset: thread
    seat_ply:
        use:
            asset: pad
        with:
            knots:
                use:
                    asset: under_ply
                with:
                    knots:
                        asset: seat_knots
                    back: [0, -0.013]
                    narrower: 0.001
            per: 6
            thickness: 0.012
            groove: 0
            wing_puff: 0
            piping: 0.005
            stitch_inset: [0.0045]
            leather:
                asset: leather
            yarn:
                asset: thread
    seat_front:
        use:
            asset: pad
        with:
            knots:
                asset: front_knots
            per: 5
            thickness: 0.013
            groove: 0.005
            wing_puff: 0.002
            center_puff: 0.0015
            pucker: 0.0022
            stitch_inset: [0.0085]
            leather:
                asset: leather
            yarn:
                asset: thread
    seat_front_ply:
        use:
            asset: pad
        with:
            knots:
                use:
                    asset: under_ply
                with:
                    knots:
                        asset: front_knots
                    inset: 0.0105
                    narrower: 0.006
            per: 4
            thickness: 0.010
            groove: 0
            wing_puff: 0
            piping: 0.0048
            stitch_inset: [0.004]
            leather:
                asset: leather
            yarn:
                asset: thread
    back_shell:
        use:
            import: ./parts/shell.moon
        with:
            leather:
                asset: leather
            yarn:
                asset: thread
            nylon:
                asset: nylon
    seat_box:
        use:
            import: ./parts/seat_base.moon
        with:
            leather:
                asset: leather
            yarn:
                asset: thread
            fabric:
                asset: fabric
    arm:
        use:
            import: ./parts/arm.moon
        with:
            leather:
                asset: leather
            plastic:
                asset: molded
    arm_left:
        part: armrest
        input:
            asset: arm
    arm_right:
        part: armrest
        input:
            op: Mirror
            with:
                normal: [1, 0, 0]
            input:
                asset: arm
    backrest:
        part: backrest
        input:
            group:
              - asset: back_shell
              - asset: lumbar_ply
              - asset: lumbar
              - asset: headrest
    seat:
        part: seat
        input:
            group:
              - asset: seat_box
              - asset: seat_ply
              - asset: seat_top
              - asset: seat_front_ply
              - asset: seat_front

    # ── UNDERCARRIAGE ── round parts keep their true shape at any overall width.
    mechanism:
        part: tilt_mechanism
        input:
            use:
                import: ./parts/mechanism.moon
            with:
                steel:
                    asset: painted_steel
                plastic:
                    asset: molded
                bolt_steel:
                    asset: dark_steel
    column:
        part: gas_lift
        input:
            use:
                import: ./parts/column.moon
            with:
                lift:
                    expression: |
                        assets.fit.lift
                plastic:
                    asset: molded
                chrome:
                    asset: chrome
    base:
        part: base
        input:
            use:
                import: ./parts/base.moon
            with:
                tip_radius:
                    param: base_radius
                heading:
                    param: base_heading
                caster_heading:
                    param: caster_heading
                plastic:
                    asset: molded
                wheel_plastic:
                    asset: smooth_plastic
render:
    group:
      - op: Transform
        with:
            translate:
                expression: |
                    [0, assets.fit.lift, 0]
        input:
            group:
              - op: Transform
                with:
                    scale:
                        expression: |
                            assets.fit.scale
                input:
                    group:
                      - asset: seat
                      - asset: backrest
                      - asset: arm_left
                      - asset: arm_right
              - asset: mechanism
      - asset: column
      - asset: base
