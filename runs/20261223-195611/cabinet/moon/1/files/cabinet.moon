moon: "1.0"
doc: |
    Drawer cabinet: four mitred panels with a rebate along the front edge, a central
    divider, a recessed backboard, and two columns of thin drawer fronts lying in the
    rebates, flush with the front edge. Meters, Y up, front faces +Z, base on Y = 0.
params:
    width:
        default: 0.8
        doc: Outer width of the frame.
        unit: m
        category: Frame
        min: 0.4
        max: 1.6
        step: 0.001
    height:
        default: 0.7
        doc: Outer height of the frame.
        unit: m
        category: Frame
        min: 0.3
        max: 1.6
        step: 0.001
    depth:
        default: 0.4
        doc: Outer depth of the frame.
        unit: m
        category: Frame
        min: 0.15
        max: 0.8
        step: 0.001
    board:
        default: 0.018
        doc: Thickness of all frame boards.
        unit: m
        category: Frame
        min: 0.012
        max: 0.03
        step: 0.001
    back_inset:
        default: 0.018
        doc: Distance from the rear edge of the frame to the backboard.
        unit: m
        category: Frame
        min: 0.001
        max: 0.05
        step: 0.001
    groove_width:
        default: 0.005
        doc: How far the front groove cuts into the board thickness.
        unit: m
        category: Groove
        min: 0.002
        max: 0.008
        step: 0.0005
    groove_depth:
        default: 0.0075
        doc: How far the front groove runs back from the front edge.
        unit: m
        category: Groove
        min: 0.002
        max: 0.02
        step: 0.0005
    front_width:
        default: 0.379
        doc: Width of one drawer front.
        unit: m
        category: Drawer fronts
        min: 0.1
        max: 0.8
        step: 0.001
    front_height:
        default: 0.166
        doc: Height of one drawer front.
        unit: m
        category: Drawer fronts
        min: 0.05
        max: 0.5
        step: 0.001
    front_thickness:
        default: 0.002
        doc: Thickness of one drawer front.
        unit: m
        category: Drawer fronts
        min: 0.001
        max: 0.0075
        step: 0.0005
    front_radius:
        default: 0.009
        doc: Corner radius of the drawer fronts.
        unit: m
        category: Drawer fronts
        min: 0.001
        max: 0.04
        step: 0.001
    rows:
        default: 4
        doc: Drawer fronts per column, spread evenly over the opening height.
        category: Drawer fronts
        min: 1
        max: 8
        step: 1
assets:
    # Measurements shared by several parts.
    dims:
        expression: |
            const tongue = params.board - 2 * params.groove_width
            const rim = params.board - params.groove_width
            return {
                tongue,                                           // divider front edge
                rim,                                              // frame front edge
                innerW: params.width - 2 * params.board,
                innerH: params.height - 2 * params.board,
                bayW: (params.width - tongue) / 2 - rim,          // opening for one column
                bayH: params.height - 2 * rim,
                dividerDepth: params.depth - params.back_inset - params.board,
            }

    # ── MATERIALS ──
    wood:
        op: Material
        with:
            color: [0.72, 0.53, 0.34, 1]
            roughness: 0.65
            density: 650
    front_finish:
        op: Material
        with:
            color: [0.9, 0.89, 0.86, 1]
            roughness: 0.45

    # ── MITRED PANEL ── outer face up at Y = 0, front edge at Z = 0.
    panel:
        doc: |
            Board with 45 degree mitred ends and a groove along the inner front edge.
            A tab of `tab` width stays uncut in the middle, where the divider meets it.
        params:
            length: 0.8
            depth: 0.4
            board: 0.018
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
                                const h = params.length / 2, t = params.board
                                return [[-h, 0], [-h + t, -t], [h - t, -t], [h, 0]]
                  - op: Extrude
                    with:
                        height:
                            param: depth
                  - op: Transform
                    with:
                        rotate: [-90, 0, 0]
            # Overshoots the front edge and inner face by its own size for a clean cut.
            groove:
                op: Box
                with:
                    size:
                        expression: |
                            [params.length, 2 * params.groove_width, 2 * params.groove_depth]
            tab_block:
                op: Box
                with:
                    size:
                        expression: |
                            [params.tab, 4 * params.groove_width, 4 * params.groove_depth]
            cutter:
                pipe:
                  - if:
                        expression: params.tab > 0
                    then:
                        op: Difference
                        input:
                            items:
                              - asset: groove
                              - asset: tab_block
                    else:
                        asset: groove
                  - op: Transform
                    with:
                        translate:
                            expression: |
                                [0, -params.board, 0]
        render:
            op: Difference
            input:
                items:
                  - asset: blank
                  - asset: cutter

    # ── FRAME ──
    long_panel:
        use:
            asset: panel
        with:
            length:
                param: width
            depth:
                param: depth
            board:
                param: board
            groove_width:
                param: groove_width
            groove_depth:
                param: groove_depth
            tab:
                expression: assets.dims.tongue
    side_panel:
        use:
            asset: panel
        with:
            length:
                param: height
            depth:
                param: depth
            board:
                param: board
            groove_width:
                param: groove_width
            groove_depth:
                param: groove_depth
    top_side:
        op: Transform
        with:
            translate:
                expression: |
                    [0, params.height, params.depth / 2]
        input:
            asset: long_panel
    bottom_side:
        op: Transform
        with:
            rotate: [0, 0, 180]
            translate:
                expression: |
                    [0, 0, params.depth / 2]
        input:
            asset: long_panel
    left_side:
        op: Transform
        with:
            rotate: [0, 0, 90]
            translate:
                expression: |
                    [-params.width / 2, params.height / 2, params.depth / 2]
        input:
            asset: side_panel
    right_side:
        op: Transform
        with:
            rotate: [0, 0, -90]
            translate:
                expression: |
                    [params.width / 2, params.height / 2, params.depth / 2]
        input:
            asset: side_panel

    # Plan profile (2D Y = depth) with the narrower tongue at the front, extruded up.
    divider:
        pipe:
          - op: Polygon
            with:
                points:
                    expression: |
                        const b = params.board / 2, n = assets.dims.tongue / 2
                        const f = params.depth / 2, s = f - params.groove_depth
                        const r = f - assets.dims.dividerDepth
                        return [[-b, r], [b, r], [b, s], [n, s], [n, f], [-n, f], [-n, s], [-b, s]]
          - op: Extrude
            with:
                height:
                    expression: assets.dims.innerH
          - op: Transform
            with:
                translate:
                    expression: |
                        [0, params.board, 0]
    backboard:
        pipe:
          - op: Box
            with:
                size:
                    expression: |
                        [assets.dims.innerW, assets.dims.innerH, params.board]
                anchor: [0.5, 0.5, 0]
          - op: Transform
            with:
                translate:
                    expression: |
                        [0, params.height / 2, params.back_inset - params.depth / 2]

    # ── DRAWER FRONTS ── one front, its face on Z = 0, placed in two columns.
    drawer_front:
        pipe:
          - op: Rect
            with:
                size:
                    expression: |
                        [params.front_width, params.front_height]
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
                rotate: [-90, 0, 0]
          - part: drawer_front
    drawer_fronts:
        op: Place
        with:
            positions:
                expression: |
                    const { tongue, rim, bayW, bayH } = assets.dims
                    const gap = (bayH - params.rows * params.front_height) / (params.rows + 1)
                    const x = (tongue + bayW) / 2
                    const out = []
                    for (let i = 0; i < params.rows; i++) {
                        const y = rim + gap + params.front_height / 2 + i * (params.front_height + gap)
                        out.push([-x, y, params.depth / 2], [x, y, params.depth / 2])
                    }
                    return out
        input:
            asset: drawer_front
render:
    group:
      - op: ApplyMaterial
        with:
            material:
                asset: wood
        input:
            group:
              - part: top_side
                input:
                    asset: top_side
              - part: bottom_side
                input:
                    asset: bottom_side
              - part: left_side
                input:
                    asset: left_side
              - part: right_side
                input:
                    asset: right_side
              - part: divider
                input:
                    asset: divider
              - part: backboard
                input:
                    asset: backboard
      - op: ApplyMaterial
        with:
            material:
                asset: front_finish
        input:
            asset: drawer_fronts
