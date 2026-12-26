moon: "1.0"
doc: |
    A cabinet of eight drawers: a mitred frame with a recessed backboard and a
    central divider, and two columns of thin drawer fronts lying in the grooves
    along the front edge. Meters, Y up, front facing +Z, standing on Y = 0.
params:
    width:
        default: 0.8
        doc: Overall width of the cabinet.
        unit: m
        category: Size
        min: 0.4
        max: 1.6
        step: 0.0005
    height:
        default: 0.7
        doc: Overall height of the cabinet.
        unit: m
        category: Size
        min: 0.3
        max: 1.6
        step: 0.0005
    depth:
        default: 0.4
        doc: Overall depth of the cabinet.
        unit: m
        category: Size
        min: 0.2
        max: 0.8
        step: 0.0005
    board:
        default: 0.018
        doc: Thickness of the outer boards and the divider.
        unit: m
        category: Boards
        min: 0.014
        max: 0.04
        step: 0.0005
    back_board:
        default: 0.018
        doc: Thickness of the backboard.
        unit: m
        category: Boards
        min: 0.004
        max: 0.04
        step: 0.0005
    back_recess:
        default: 0.018
        doc: Distance of the backboard from the rear edge of the frame.
        unit: m
        category: Boards
        min: 0
        max: 0.06
        step: 0.0005
    groove_width:
        default: 0.005
        doc: How far the front groove cuts into the board thickness.
        unit: m
        category: Groove
        min: 0.002
        max: 0.0065
        step: 0.0005
    groove_depth:
        default: 0.0075
        doc: How deep the front groove runs back from the front edge.
        unit: m
        category: Groove
        min: 0.003
        max: 0.02
        step: 0.0005
    front_thickness:
        default: 0.002
        doc: Thickness of a drawer front.
        unit: m
        category: Drawer fronts
        min: 0.001
        max: 0.003
        step: 0.0005
    front_gap:
        default: 0.002
        doc: Gap around each drawer front. 2 mm gives fronts of 379 x 166 mm.
        unit: m
        category: Drawer fronts
        min: 0.0005
        max: 0.004
        step: 0.0005
    front_radius:
        default: 0.009
        doc: Corner radius of a drawer front.
        unit: m
        category: Drawer fronts
        min: 0.001
        max: 0.03
        step: 0.0005
    rows:
        default: 4
        doc: Number of drawer fronts in each of the two columns.
        category: Drawer fronts
        min: 1
        max: 8
        step: 1
    frame_color:
        default: [0.80, 0.66, 0.47]
        doc: Color of the frame boards.
        kind: color
        category: Finish
    front_color:
        default: [0.90, 0.89, 0.86]
        doc: Color of the drawer fronts.
        kind: color
        category: Finish
assets:
    # Measurements shared by several parts.
    dims:
        expression: |
            const tongue = params.board - 2 * params.groove_width       // front edge of the divider
            const wall = params.board - params.groove_width             // board left beside the groove
            const bayW = (params.width - tongue) / 2 - wall        // one column, groove to groove
            const bayH = params.height - 2 * wall
            const frontW = bayW - 2 * params.front_gap
            const frontH = (bayH - (params.rows + 1) * params.front_gap) / params.rows
            return { tongue, wall, bayW, bayH, frontW, frontH }

    # ── MATERIALS ──
    wood:
        op: Material
        with:
            color:
                param: frame_color
            roughness: 0.6
    front_finish:
        op: Material
        with:
            color:
                param: front_color
            roughness: 0.45

    # ── FRAME ──
    # One outer board, drawn as the top board: the outer face looks up at Y = 0, the
    # ends are mitred at 45 degrees, the groove runs along the inner front edge.
    board:
        doc: |
            A mitred board with a groove along its front edge. `tab` leaves the
            groove uncut over that width in the middle, where the divider meets it.
        params:
            length: 0.8
            depth: 0.4
            thickness: 0.018
            groove_width: 0.005
            groove_depth: 0.0075
            tab: 0
        assets:
            blank:
                pipe:
                  - op: Polygon
                    with:
                        points:
                            expression: |
                                const h = params.length / 2
                                const t = params.thickness
                                return [[-h, 0], [h, 0], [h - t, t], [-h + t, t]]
                  - op: Extrude
                    with:
                        height:
                            param: depth
            # Cutters overshoot the front and inner faces by one groove width.
            groove:
                produces: MESHES
                expression: |
                    const g = params.groove_width
                    const d = params.groove_depth
                    const tab = params.tab
                    const cut = (x0, x1) => Transform({
                        input: Box({ size: [x1 - x0, d + g, 2 * g], anchor: [0, 0, 0] }),
                        translate: [x0, params.depth - d, params.thickness - g],
                    })
                    const h = params.length / 2
                    return tab > 0 ? Union([cut(-h, -tab / 2), cut(tab / 2, h)]) : cut(-h, h)
        render:
            pipe:
              - op: Difference
                input:
                    items:
                      - asset: blank
                      - asset: groove
              - op: Transform
                with:
                    rotate: [90, 0, 0]
    top_side:
        pipe:
          - use:
                asset: board
            with:
                length:
                    param: width
                depth:
                    param: depth
                thickness:
                    param: board
                groove_width:
                    param: groove_width
                groove_depth:
                    param: groove_depth
                tab:
                    expression: |
                        assets.dims.tongue
          - op: Transform
            with:
                rotate: [0, 0, 0]
                translate:
                    expression: |
                        [0, params.height, -params.depth / 2]
          - part: top_side
    bottom_side:
        pipe:
          - use:
                asset: board
            with:
                length:
                    param: width
                depth:
                    param: depth
                thickness:
                    param: board
                groove_width:
                    param: groove_width
                groove_depth:
                    param: groove_depth
                tab:
                    expression: |
                        assets.dims.tongue
          - op: Transform
            with:
                rotate: [0, 0, 180]
                translate:
                    expression: |
                        [0, 0, -params.depth / 2]
          - part: bottom_side
    left_side:
        pipe:
          - use:
                asset: board
            with:
                length:
                    param: height
                depth:
                    param: depth
                thickness:
                    param: board
                groove_width:
                    param: groove_width
                groove_depth:
                    param: groove_depth
                tab:
                    expression: |
                        0
          - op: Transform
            with:
                rotate: [0, 0, 90]
                translate:
                    expression: |
                        [-params.width / 2, params.height / 2, -params.depth / 2]
          - part: left_side
    right_side:
        pipe:
          - use:
                asset: board
            with:
                length:
                    param: height
                depth:
                    param: depth
                thickness:
                    param: board
                groove_width:
                    param: groove_width
                groove_depth:
                    param: groove_depth
                tab:
                    expression: |
                        0
          - op: Transform
            with:
                rotate: [0, 0, -90]
                translate:
                    expression: |
                        [params.width / 2, params.height / 2, -params.depth / 2]
          - part: right_side
    backboard:
        pipe:
          - op: Box
            with:
                size:
                    expression: |
                        return [params.width - 2 * params.board, params.height - 2 * params.board, params.back_board]
                anchor: [0.5, 0, 0]
          - op: Transform
            with:
                translate:
                    expression: |
                        [0, params.board, -params.depth / 2 + params.back_recess]
          - part: backboard
    # Seen from above: a board from the backboard to the front edge, narrowed to a
    # tongue where the grooves of the two columns run.
    divider:
        pipe:
          - op: Polygon
            with:
                points:
                    expression: |
                        const back = -params.depth / 2 + params.back_recess + params.back_board
                        const front = params.depth / 2
                        const step = front - params.groove_depth
                        const b = params.board / 2
                        const t = assets.dims.tongue / 2
                        return [
                            [-b, back], [b, back], [b, step], [t, step],
                            [t, front], [-t, front], [-t, step], [-b, step],
                        ]
          - op: Extrude
            with:
                height:
                    expression: |
                        params.height - 2 * params.board
          - op: Transform
            with:
                translate:
                    expression: |
                        [0, params.board, 0]
          - part: divider

    # ── DRAWER FRONTS ── one front, its outer face flush with the front edge.
    drawer_front:
        pipe:
          - op: Rect
            with:
                size:
                    expression: |
                        [assets.dims.frontW, assets.dims.frontH]
                cornerRadius:
                    expression: |
                        [params.front_radius, params.front_radius]
                resolution: 96
          - op: Extrude
            with:
                height:
                    param: front_thickness
          - op: Transform
            with:
                rotate: [90, 0, 0]
                translate:
                    expression: |
                        [0, 0, params.depth / 2 - params.front_thickness]
          - part: drawer_front
    drawer_fronts:
        pipe:
          - op: Place
            with:
                positions:
                    expression: |
                        const { tongue, wall, bayW, frontH } = assets.dims
                        const x = (tongue + bayW) / 2
                        const pitch = frontH + params.front_gap
                        const y0 = wall + params.front_gap + frontH / 2
                        const out = []
                        for (let r = 0; r < params.rows; r++)
                            for (const side of [-1, 1]) out.push([side * x, y0 + r * pitch, 0])
                        return out
            input:
                asset: drawer_front
          - op: ApplyMaterial
            with:
                material:
                    asset: front_finish
render:
    group:
      - op: ApplyMaterial
        with:
            material:
                asset: wood
        input:
            group:
              - asset: top_side
              - asset: bottom_side
              - asset: left_side
              - asset: right_side
              - asset: backboard
              - asset: divider
      - asset: drawer_fronts
