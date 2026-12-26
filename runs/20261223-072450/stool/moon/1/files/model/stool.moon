moon: "1.0"
doc: |
    A counter stool in oiled acacia: a bent plywood seat with a raised back edge on four
    splayed, tapered legs, joined by an apron and by stretchers at two heights.
    Meters, Y up, front facing +Z. Every size is a parameter; the wood is procedural.
params:
    width:
        default: 0.5
        doc: Overall width across the feet.
        unit: m
        category: Size
        min: 0.4
        max: 0.6
        step: 0.005
    depth:
        default: 0.5
        doc: Overall depth across the feet.
        unit: m
        category: Size
        min: 0.4
        max: 0.6
        step: 0.005
    height:
        default: 0.65
        doc: Overall height to the top of the raised back edge.
        unit: m
        category: Size
        min: 0.6
        max: 0.85
        step: 0.005
    seat_width:
        default: 0.383
        doc: Width of the seat shell.
        unit: m
        category: Seat
        min: 0.33
        max: 0.45
        step: 0.001
    seat_front:
        default: 0.187
        doc: Distance of the front edge from the centre.
        unit: m
        category: Seat
        min: 0.17
        max: 0.22
        step: 0.001
    seat_back:
        default: 0.226
        doc: Distance of the raised back edge from the centre.
        unit: m
        category: Seat
        min: 0.2
        max: 0.25
        step: 0.001
    seat_thickness:
        default: 0.015
        doc: Thickness of the bent plywood.
        unit: m
        category: Seat
        min: 0.009
        max: 0.024
        step: 0.001
    lip_rise:
        default: 0.0705
        doc: Height of the raised edge above the underside of the seat.
        unit: m
        category: Seat
        min: 0.05
        max: 0.11
        step: 0.0005
    bend_run:
        default: 0.086
        doc: Length over which the back of the seat curls up, front to back.
        unit: m
        category: Seat
        min: 0.07
        max: 0.12
        step: 0.001
    front_corner_radius:
        default: 0.036
        doc: Corner radius at the front of the seat.
        unit: m
        category: Seat
        min: 0.01
        max: 0.06
        step: 0.001
    back_corner_radius:
        default: 0.026
        doc: Corner radius of the raised edge.
        unit: m
        category: Seat
        min: 0.01
        max: 0.045
        step: 0.001
    leg_top_x:
        default: 0.1515
        doc: Outer face of the legs under the seat, from the centre, across.
        unit: m
        category: Legs
        min: 0.13
        max: 0.18
        step: 0.0005
    leg_top_z:
        default: 0.1535
        doc: Outer face of the legs under the seat, from the centre, front to back.
        unit: m
        category: Legs
        min: 0.13
        max: 0.18
        step: 0.0005
    leg_inner_x:
        default: 0.1035
        doc: Upright inner face of the leg head from the centre, across.
        unit: m
        category: Legs
        min: 0.08
        max: 0.12
        step: 0.0005
    leg_inner_z:
        default: 0.1145
        doc: Upright inner face of the leg head from the centre, front to back.
        unit: m
        category: Legs
        min: 0.08
        max: 0.125
        step: 0.0005
    foot_x:
        default: 0.028
        doc: Width of a foot at the floor.
        unit: m
        category: Legs
        min: 0.02
        max: 0.045
        step: 0.001
    foot_z:
        default: 0.026
        doc: Depth of a foot at the floor.
        unit: m
        category: Legs
        min: 0.02
        max: 0.045
        step: 0.001
    knee_below_seat:
        default: 0.0625
        doc: Distance from the seat down to the knee, where the taper starts.
        unit: m
        category: Legs
        min: 0.055
        max: 0.12
        step: 0.0005
    knee_softness:
        default: 0.018
        doc: Half length of the rounded transition at the knee.
        unit: m
        category: Legs
        min: 0.004
        max: 0.03
        step: 0.001
    edge_radius:
        default: 0.0022
        doc: Radius of the long edges of legs and rails.
        unit: m
        category: Legs
        min: 0.001
        max: 0.005
        step: 0.0001
    apron_height:
        default: 0.0525
        doc: Height of the apron under the seat.
        unit: m
        category: Rails
        min: 0.03
        max: 0.055
        step: 0.0005
    apron_x:
        default: 0.1364
        doc: Outer face of the side aprons from the centre.
        unit: m
        category: Rails
        min: 0.125
        max: 0.145
        step: 0.0002
    apron_z:
        default: 0.14
        doc: Outer face of the front and back aprons from the centre.
        unit: m
        category: Rails
        min: 0.135
        max: 0.148
        step: 0.0002
    rail_thickness:
        default: 0.02
        doc: Thickness of aprons and stretchers.
        unit: m
        category: Rails
        min: 0.012
        max: 0.024
        step: 0.001
    stretcher_height:
        default: 0.031
        doc: Height of the stretcher section.
        unit: m
        category: Rails
        min: 0.02
        max: 0.045
        step: 0.001
    low_stretcher_y:
        default: 0.179
        doc: Underside of the front and back stretchers above the floor.
        unit: m
        category: Rails
        min: 0.08
        max: 0.3
        step: 0.001
    high_stretcher_y:
        default: 0.2195
        doc: Underside of the side stretchers above the floor.
        unit: m
        category: Rails
        min: 0.08
        max: 0.35
        step: 0.0005
    low_stretcher_inset:
        default: 0.0115
        doc: Front and back stretchers set back behind the leg face.
        unit: m
        category: Rails
        min: 0.004
        max: 0.014
        step: 0.0005
    high_stretcher_inset:
        default: 0.0135
        doc: Side stretchers set back behind the leg face.
        unit: m
        category: Rails
        min: 0.004
        max: 0.016
        step: 0.0005
    wood_dark:
        default: [0.37, 0.25, 0.145]
        doc: sRGB colour of the dark grain.
        kind: color
        category: Finish
    leg_color:
        default: [0.60, 0.425, 0.265]
        doc: sRGB base colour of the solid wood frame.
        kind: color
        category: Finish
    seat_color:
        default: [0.65, 0.425, 0.24]
        doc: sRGB base colour of the seat veneer.
        kind: color
        category: Finish
    sapwood:
        default: [0.82, 0.60, 0.36]
        doc: sRGB colour of the pale streaks.
        kind: color
        category: Finish
    leg_roughness:
        default: 0.56
        doc: Surface roughness of the frame, a satin oil.
        category: Finish
        min: 0.1
        max: 1
        step: 0.01
    seat_roughness:
        default: 0.5
        doc: Surface roughness of the seat, a satin lacquer.
        category: Finish
        min: 0.1
        max: 1
        step: 0.01
assets:
    # ── SHARED MEASUREMENTS ──
    dims:
        expression: |
            const seat = params.height - params.lip_rise                // underside of the seat
            const knee = seat - params.knee_below_seat
            const line = (a, b, y0) => (y => a + (b - a) * y / y0)
            // Outer and inner leg faces at height y, below the knee.
            const at = y => ({
                xo: line(params.width / 2, params.leg_top_x, seat)(y),
                zo: line(params.depth / 2, params.leg_top_z, seat)(y),
                xi: line(params.width / 2 - params.foot_x, params.leg_inner_x, knee)(y),
                zi: line(params.depth / 2 - params.foot_z, params.leg_inner_z, knee)(y) })
            const low = at(params.low_stretcher_y + params.stretcher_height / 2)
            const high = at(params.high_stretcher_y + params.stretcher_height / 2)
            return { seat, knee, low, high, embed: 0.002 }

    # ── LEG ── one tapered post; side_x and side_z choose the corner it stands in.
    leg:
        doc: |
            A leg: straight outer faces, inner faces upright at the head and tapering
            below a softly rounded knee.
        params:
            side_x: 1
            side_z: 1
            seat: 0.58
            knee: 0.517
            soft: 0.018
            embed: 0.002
            foot: [0.25, 0.25]
            foot_size: [0.028, 0.026]
            head: [0.15, 0.15]
            inner: [0.1, 0.11]
            edge_radius: 0.002
        render:
            use:
                import: ./beam.moon
            with:
                edge_radius:
                    param: edge_radius
                sections:
                    expression: |
                        const top = params.seat + params.embed
                        const heights = [0, 0.15, 0.3, 0.42, params.knee - params.soft]
                        for (let i = 1; i <= 8; i++) heights.push(params.knee - params.soft + params.soft * 2 * i / 8)
                        heights.push(top)
                        const inner = (k, y) => {
                            const slope = (params.foot[k] - params.foot_size[k] - params.inner[k]) / params.knee
                            if (y <= params.knee - params.soft) return params.inner[k] + slope * (params.knee - y)
                            if (y >= params.knee + params.soft) return params.inner[k]
                            const d = params.knee + params.soft - y
                            return params.inner[k] + slope * d * d / (4 * params.soft)
                        }
                        const outer = (k, y) => params.foot[k] + (params.head[k] - params.foot[k]) * y / params.seat
                        const span = (side, a, b) => side > 0 ? [a, b] : [-b, -a]
                        return heights.map(y => [y,
                            ...span(params.side_x, inner(0, y), outer(0, y)),
                            ...span(params.side_z, inner(1, y), outer(1, y))])

    # ── WOOD ── one board per part, so no two parts repeat the same grain.
    frame_wood:
        doc: |
            Solid wood for one bar of the frame.
        params:
            seed: 1
            size: [1536, 512]
            laminated: false
            knots: [[0, 0, 0.01, 0.01, 0]]
            dark: [0.36, 0.235, 0.11]
            mid: [0.57, 0.39, 0.2]
            light: [0.8, 0.57, 0.31]
            roughness: 0.48
        render:
            op: Material
            with:
                color:
                    use:
                        import: ./wood_image.moon
                    with:
                        size:
                            param: size
                        seed:
                            param: seed
                        laminated:
                            param: laminated
                        knots:
                            param: knots
                        dark:
                            param: dark
                        mid:
                            param: mid
                        light:
                            param: light
                roughnessFactor:
                    param: roughness
                metallicFactor: 0
                specularFactor: 0.6
                density: 700
    front_left_leg_wood:
        use:
            asset: frame_wood
        with:
            seed: 3
            laminated: true
            knots: [[0.125, 0.066, 0.05, 0.02, 1]]
            dark:
                param: wood_dark
            mid:
                param: leg_color
            light:
                param: sapwood
            roughness:
                param: leg_roughness
    front_right_leg_wood:
        use:
            asset: frame_wood
        with:
            seed: 8
            laminated: true
            knots: [[0.075, 0.262, 0.014, 0.009, 0.7]]
            dark:
                param: wood_dark
            mid:
                param: leg_color
            light:
                param: sapwood
            roughness:
                param: leg_roughness
    back_left_leg_wood:
        use:
            asset: frame_wood
        with:
            seed: 12
            laminated: true
            knots: [[0, 0, 0.01, 0.01, 0]]
            dark:
                param: wood_dark
            mid:
                param: leg_color
            light:
                param: sapwood
            roughness:
                param: leg_roughness
    back_right_leg_wood:
        use:
            asset: frame_wood
        with:
            seed: 21
            laminated: true
            knots: [[0.62, 0.41, 0.02, 0.012, 0.55]]
            dark:
                param: wood_dark
            mid:
                param: leg_color
            light:
                param: sapwood
            roughness:
                param: leg_roughness
    long_rail_wood:
        use:
            asset: frame_wood
        with:
            seed: 33
            size: [1024, 512]
            dark:
                param: wood_dark
            mid:
                param: leg_color
            light:
                param: sapwood
            roughness:
                param: leg_roughness
    cross_rail_wood:
        use:
            asset: frame_wood
        with:
            seed: 41
            size: [1024, 512]
            dark:
                param: wood_dark
            mid:
                param: leg_color
            light:
                param: sapwood
            roughness:
                param: leg_roughness
    low_stretcher_wood:
        use:
            asset: frame_wood
        with:
            seed: 52
            size: [1024, 512]
            dark:
                param: wood_dark
            mid:
                param: leg_color
            light:
                param: sapwood
            roughness:
                param: leg_roughness
    high_stretcher_wood:
        use:
            asset: frame_wood
        with:
            seed: 67
            size: [1024, 512]
            dark:
                param: wood_dark
            mid:
                param: leg_color
            light:
                param: sapwood
            roughness:
                param: leg_roughness

    # ── LEGS ──
    front_left_leg:
        part: leg
        input:
            op: ApplyMaterial
            with:
                material:
                    asset: front_left_leg_wood
            input:
                use:
                    asset: leg
                with:
                    side_x: -1
                    side_z: 1
                    seat:
                        expression: |
                            assets.dims.seat
                    knee:
                        expression: |
                            assets.dims.knee
                    soft:
                        param: knee_softness
                    embed:
                        expression: |
                            assets.dims.embed
                    foot:
                        expression: |
                            [params.width / 2, params.depth / 2]
                    foot_size:
                        expression: |
                            [params.foot_x, params.foot_z]
                    head:
                        expression: |
                            [params.leg_top_x, params.leg_top_z]
                    inner:
                        expression: |
                            [params.leg_inner_x, params.leg_inner_z]
                    edge_radius:
                        param: edge_radius
    front_right_leg:
        part: leg
        input:
            op: ApplyMaterial
            with:
                material:
                    asset: front_right_leg_wood
            input:
                use:
                    asset: leg
                with:
                    side_x: 1
                    side_z: 1
                    seat:
                        expression: |
                            assets.dims.seat
                    knee:
                        expression: |
                            assets.dims.knee
                    soft:
                        param: knee_softness
                    embed:
                        expression: |
                            assets.dims.embed
                    foot:
                        expression: |
                            [params.width / 2, params.depth / 2]
                    foot_size:
                        expression: |
                            [params.foot_x, params.foot_z]
                    head:
                        expression: |
                            [params.leg_top_x, params.leg_top_z]
                    inner:
                        expression: |
                            [params.leg_inner_x, params.leg_inner_z]
                    edge_radius:
                        param: edge_radius
    back_left_leg:
        part: leg
        input:
            op: ApplyMaterial
            with:
                material:
                    asset: back_left_leg_wood
            input:
                use:
                    asset: leg
                with:
                    side_x: -1
                    side_z: -1
                    seat:
                        expression: |
                            assets.dims.seat
                    knee:
                        expression: |
                            assets.dims.knee
                    soft:
                        param: knee_softness
                    embed:
                        expression: |
                            assets.dims.embed
                    foot:
                        expression: |
                            [params.width / 2, params.depth / 2]
                    foot_size:
                        expression: |
                            [params.foot_x, params.foot_z]
                    head:
                        expression: |
                            [params.leg_top_x, params.leg_top_z]
                    inner:
                        expression: |
                            [params.leg_inner_x, params.leg_inner_z]
                    edge_radius:
                        param: edge_radius
    back_right_leg:
        part: leg
        input:
            op: ApplyMaterial
            with:
                material:
                    asset: back_right_leg_wood
            input:
                use:
                    asset: leg
                with:
                    side_x: 1
                    side_z: -1
                    seat:
                        expression: |
                            assets.dims.seat
                    knee:
                        expression: |
                            assets.dims.knee
                    soft:
                        param: knee_softness
                    embed:
                        expression: |
                            assets.dims.embed
                    foot:
                        expression: |
                            [params.width / 2, params.depth / 2]
                    foot_size:
                        expression: |
                            [params.foot_x, params.foot_z]
                    head:
                        expression: |
                            [params.leg_top_x, params.leg_top_z]
                    inner:
                        expression: |
                            [params.leg_inner_x, params.leg_inner_z]
                    edge_radius:
                        param: edge_radius

    # ── RAILS ── aprons and stretchers. Built along +Y, laid down, ends housed in the legs.
    rail_x:
        doc: |
            A rail along X: from y low to high, its outer face at z = face.
        params:
            half: 0.13
            low: 0.2
            high: 0.23
            face: 0.2
            thickness: 0.02
            edge_radius: 0.002
        render:
            op: Transform
            with:
                rotate: [0, 0, -90]
            input:
                use:
                    import: ./beam.moon
                with:
                    end_bevel: 0
                    edge_radius:
                        param: edge_radius
                    sections:
                        expression: |
                            return [-params.half, 0, params.half].map(l => [l, -params.high, -params.low, params.face - params.thickness, params.face])
    rail_z:
        doc: |
            A rail along Z: from y low to high, its outer face at x = face.
        params:
            half: 0.13
            low: 0.2
            high: 0.23
            face: 0.2
            thickness: 0.02
            edge_radius: 0.002
        render:
            op: Transform
            with:
                rotate: [90, 0, 0]
            input:
                use:
                    import: ./beam.moon
                with:
                    end_bevel: 0
                    edge_radius:
                        param: edge_radius
                    sections:
                        expression: |
                            return [-params.half, 0, params.half].map(l => [l, params.face - params.thickness, params.face, -params.high, -params.low])
    apron_front:
        part: apron
        input:
            op: ApplyMaterial
            with:
                material:
                    asset: long_rail_wood
            input:
                use:
                    asset: rail_x
                with:
                    half:
                        expression: |
                            params.leg_inner_x + 0.015
                    low:
                        expression: |
                            assets.dims.seat - params.apron_height
                    high:
                        expression: |
                            assets.dims.seat + assets.dims.embed
                    face:
                        param: apron_z
                    thickness:
                        param: rail_thickness
                    edge_radius:
                        param: edge_radius
    apron_side:
        part: apron
        input:
            op: ApplyMaterial
            with:
                material:
                    asset: cross_rail_wood
            input:
                use:
                    asset: rail_z
                with:
                    half:
                        expression: |
                            params.leg_inner_z + 0.015
                    low:
                        expression: |
                            assets.dims.seat - params.apron_height
                    high:
                        expression: |
                            assets.dims.seat + assets.dims.embed
                    face:
                        param: apron_x
                    thickness:
                        param: rail_thickness
                    edge_radius:
                        param: edge_radius
    stretcher_front:
        part: stretcher
        input:
            op: ApplyMaterial
            with:
                material:
                    asset: low_stretcher_wood
            input:
                use:
                    asset: rail_x
                with:
                    half:
                        expression: |
                            (assets.dims.low.xi + assets.dims.low.xo) / 2
                    low:
                        param: low_stretcher_y
                    high:
                        expression: |
                            params.low_stretcher_y + params.stretcher_height
                    face:
                        expression: |
                            assets.dims.low.zo - params.low_stretcher_inset
                    thickness:
                        param: rail_thickness
                    edge_radius:
                        param: edge_radius
    stretcher_side:
        part: stretcher
        input:
            op: ApplyMaterial
            with:
                material:
                    asset: high_stretcher_wood
            input:
                use:
                    asset: rail_z
                with:
                    half:
                        expression: |
                            (assets.dims.high.zi + assets.dims.high.zo) / 2
                    low:
                        param: high_stretcher_y
                    high:
                        expression: |
                            params.high_stretcher_y + params.stretcher_height
                    face:
                        expression: |
                            assets.dims.high.xo - params.high_stretcher_inset
                    thickness:
                        param: rail_thickness
                    edge_radius:
                        param: edge_radius

    # ── SEAT ── three skins of one shell: veneered top and underside, plywood edge.
    seat_shape:
        doc: |
            One skin of the seat, with the design's seat dimensions.
        params:
            face: top
            size: [0.383, 0.015, 0.187, 0.226, 0.086]
            heights: [0.5795, 0.65]
            radii: [0.032, 0.026]
        render:
            use:
                import: ./seat_shell.moon
            with:
                face:
                    param: face
                half_width:
                    expression: |
                        params.size[0] / 2
                thickness:
                    expression: |
                        params.size[1]
                front:
                    expression: |
                        params.size[2]
                back:
                    expression: |
                        -params.size[3]
                bend_start:
                    expression: |
                        params.size[4] - params.size[3]
                underside:
                    expression: |
                        params.heights[0]
                top:
                    expression: |
                        params.heights[1]
                front_radius:
                    expression: |
                        params.radii[0]
                back_radius:
                    expression: |
                        params.radii[1]
    seat_top_wood:
        op: Material
        with:
            color:
                use:
                    import: ./wood_image.moon
                with:
                    size: [1024, 1024]
                    seed: 5
                    grain_cells: 110
                    rings: 6
                    contrast: 0.7
                    streaks: [[0.478, 0.525, 0.06, 0.1, 0.46], [0.20, 0.21, 0.045, 0.3, 0.13], [0.84, 0.80, 0.05, 0.15, 0.13]]
                    dark:
                        param: wood_dark
                    mid:
                        param: seat_color
                    light:
                        param: sapwood
            roughnessFactor:
                param: seat_roughness
            metallicFactor: 0
            specularFactor: 0.6
            density: 700
    seat_bottom_wood:
        op: Material
        with:
            color:
                use:
                    import: ./wood_image.moon
                with:
                    size: [1024, 1024]
                    seed: 14
                    grain_cells: 110
                    rings: 6
                    contrast: 0.7
                    streaks: [[0.205, 0.215, 0.055, 0.1, 0.36], [0.83, 0.82, 0.03, 0.2, 0.12]]
                    dark:
                        param: wood_dark
                    mid:
                        param: seat_color
                    light:
                        param: sapwood
            roughnessFactor:
                param: seat_roughness
            metallicFactor: 0
            specularFactor: 0.6
            density: 700
    # Plies seen on the cut edge: alternating pale and dark layers with thin glue lines.
    ply_image:
        expression: |
            const h = 96, w = 2048, plies = 7
            const [u, v] = Coords({ shape: [h, w], normalize: true })
            const wave = Noise({ shape: [h, w], seed: 9, scale: 14 }) - 0.5
            const long = Noise({ shape: [h, w], seed: 23, scale: 90, type: "fbm" }) - 0.5
            const pore = Noise({ shape: [h, w], seed: 31, scale: 520 }) - 0.5
            const at = v * plies + wave * 0.22
            const layer = Floor(at)
            const f = at - layer
            const odd = Abs(layer % 2)
            const glue = Exp((f / 0.13) ** 2 * -1) + Exp(((1 - f) / 0.13) ** 2 * -1)
            const t = Clamp({ input: 0.78 - odd * 0.24 - glue * 0.26 + long * 0.55 + pore * (0.2 + odd * 0.35), min: 0, max: 1 })
            const dark = Data([params.wood_dark[0], params.wood_dark[1], params.wood_dark[2]]) + 0.06
            const pale = Data([params.sapwood[0], params.sapwood[1], params.sapwood[2]])
            return Image(Mix({ input: dark, target: pale, t: Reshape({ input: t, newShape: [h, w, 1] }) }))
        produces: IMAGE
    seat_edge_wood:
        op: Material
        with:
            color:
                asset: ply_image
            roughnessFactor: 0.5
            metallicFactor: 0
            density: 700
    seat:
        part: seat
        input:
            group:
              - op: ApplyMaterial
                with:
                    material:
                        asset: seat_top_wood
                input:
                    use:
                        asset: seat_shape
                    with:
                        face: top
                        size:
                            expression: |
                                [params.seat_width, params.seat_thickness, params.seat_front, params.seat_back, params.bend_run]
                        heights:
                            expression: |
                                [params.height - params.lip_rise, params.height]
                        radii:
                            expression: |
                                [params.front_corner_radius, params.back_corner_radius]
              - op: ApplyMaterial
                with:
                    material:
                        asset: seat_bottom_wood
                input:
                    use:
                        asset: seat_shape
                    with:
                        face: bottom
                        size:
                            expression: |
                                [params.seat_width, params.seat_thickness, params.seat_front, params.seat_back, params.bend_run]
                        heights:
                            expression: |
                                [params.height - params.lip_rise, params.height]
                        radii:
                            expression: |
                                [params.front_corner_radius, params.back_corner_radius]
              - op: ApplyMaterial
                with:
                    material:
                        asset: seat_edge_wood
                input:
                    use:
                        asset: seat_shape
                    with:
                        face: edge
                        size:
                            expression: |
                                [params.seat_width, params.seat_thickness, params.seat_front, params.seat_back, params.bend_run]
                        heights:
                            expression: |
                                [params.height - params.lip_rise, params.height]
                        radii:
                            expression: |
                                [params.front_corner_radius, params.back_corner_radius]

render:
    op: RigidBody
    input:
        group:
          - asset: seat
          - asset: front_left_leg
          - asset: front_right_leg
          - asset: back_left_leg
          - asset: back_right_leg
          - asset: apron_front
          - op: Transform          # the opposite rail, turned half round
            with:
                rotate: [0, 180, 0]
            input:
                asset: apron_front
          - asset: apron_side
          - op: Transform          # the opposite rail, turned half round
            with:
                rotate: [0, 180, 0]
            input:
                asset: apron_side
          - asset: stretcher_front
          - op: Transform          # the opposite rail, turned half round
            with:
                rotate: [0, 180, 0]
            input:
                asset: stretcher_front
          - asset: stretcher_side
          - op: Transform          # the opposite rail, turned half round
            with:
                rotate: [0, 180, 0]
            input:
                asset: stretcher_side
