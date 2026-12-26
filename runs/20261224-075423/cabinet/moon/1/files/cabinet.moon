moon: "1.0"
doc: |
    A drawer cabinet: four mitred boards, a recessed backboard, a centre divider and
    eight thin drawer fronts set into the rabbet around the front of the frame.
    Meters, Y-up, standing on y = 0, front facing +Z.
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
        min: 0.2
        max: 0.8
        step: 0.001
    board:
        default: 0.018
        doc: Thickness of every board (sides, top, bottom, divider, backboard).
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
        doc: How far the front groove cuts into the thickness of a board.
        unit: m
        category: Groove
        min: 0.001
        max: 0.008
        step: 0.0005
    groove_depth:
        default: 0.0075
        doc: How far the front groove runs back from the front edge.
        unit: m
        category: Groove
        min: 0.003
        max: 0.02
        step: 0.0005
    rows:
        default: 4
        doc: Drawer fronts per column.
        category: Drawer fronts
        min: 1
        max: 8
        step: 1
    front_gap:
        default: 0.002
        doc: Gap around and between the drawer fronts (2 mm gives fronts of 379 x 166 mm).
        unit: m
        category: Drawer fronts
        min: 0.0005
        max: 0.004
        step: 0.0005
    front_thickness:
        default: 0.002
        doc: Thickness of a drawer front.
        unit: m
        category: Drawer fronts
        min: 0.001
        max: 0.007
        step: 0.0005
    front_radius:
        default: 0.009
        doc: Corner radius of a drawer front.
        unit: m
        category: Drawer fronts
        min: 0.001
        max: 0.03
        step: 0.001
assets:
    # Measurements shared by several parts.
    dims:
        expression: |
            const land = params.board - 2 * params.groove_width              // divider tongue, 8 mm
            const bayWidth = params.width / 2 - land / 2 - (params.board - params.groove_width)
            const bayHeight = params.height - 2 * (params.board - params.groove_width)
            return {
                land,
                innerWidth: params.width - 2 * params.board,
                innerHeight: params.height - 2 * params.board,
                bayX: land / 2 + bayWidth / 2,
                frontWidth: bayWidth - 2 * params.front_gap,
                frontHeight: (bayHeight - (params.rows + 1) * params.front_gap) / params.rows,
                front: params.depth / 2,
            }

    # ── MATERIALS ──
    wood:
        op: Material
        with:
            color: [0.78, 0.62, 0.43, 1]
            roughness: 0.65
    front_finish:
        op: Material
        with:
            color: [0.9, 0.88, 0.83, 1]
            roughness: 0.5

    # ── FRAME BOARD ── lies flat, outer face on y = 0, inner face up, front at +Z.
    mitred_board:
        doc: |
            A board with 45 degree mitred ends and a groove along its inner front edge.
            The groove stops at an uncut land in the middle when land is above 0.
        params:
            length: 0.8
            thickness: 0.018
            depth: 0.4
            groove_width: 0.005
            groove_depth: 0.0075
            land: 0
        assets:
            blank:
                pipe:
                  - op: Polygon
                    with:
                        points:
                            expression: |
                                const h = params.length / 2
                                const t = params.thickness
                                return [[-h, 0], [h, 0], [h - t, -t], [-h + t, -t]]
                  - op: Extrude
                    with:
                        height:
                            param: depth
                  - op: Transform
                    with:
                        rotate: [90, 0, 0]
                        translate:
                            expression: |
                                [0, 0, -params.depth / 2]
            # Half of the groove, oversized by its own section above and in front.
            groove_half:
                op: Box
                with:
                    size:
                        expression: |
                            [params.length / 2, 2 * params.groove_width, 2 * params.groove_depth]
                    anchor: [0, 0.5, 0.5]
            groove_right:
                op: Transform
                with:
                    translate:
                        expression: |
                            [params.land / 2, params.thickness, params.depth / 2]
                input:
                    asset: groove_half
            groove_left:
                op: Mirror
                with:
                    normal: [1, 0, 0]
                input:
                    asset: groove_right
        render:
            op: Difference
            input:
                items:
                  - asset: blank
                  - asset: groove_right
                  - asset: groove_left
    long_board:
        part: top_bottom_board
        input:
            use:
                asset: mitred_board
            with:
                length:
                    param: width
                thickness:
                    param: board
                depth:
                    param: depth
                groove_width:
                    param: groove_width
                groove_depth:
                    param: groove_depth
                land:
                    expression: |
                        assets.dims.land
    side_board:
        part: side_board
        input:
            use:
                asset: mitred_board
            with:
                length:
                    param: height
                thickness:
                    param: board
                depth:
                    param: depth
                groove_width:
                    param: groove_width
                groove_depth:
                    param: groove_depth
    bottom:
        asset: long_board
    top:
        op: Transform
        with:
            rotate: [0, 0, 180]
            translate:
                expression: |
                    [0, params.height, 0]
        input:
            asset: long_board
    left:
        op: Transform
        with:
            rotate: [0, 0, -90]
            translate:
                expression: |
                    [-params.width / 2, params.height / 2, 0]
        input:
            asset: side_board
    right:
        op: Transform
        with:
            rotate: [0, 0, 90]
            translate:
                expression: |
                    [params.width / 2, params.height / 2, 0]
        input:
            asset: side_board

    # ── BACKBOARD ── between the four boards, set in from the rear edge.
    backboard:
        pipe:
          - op: Box
            with:
                size:
                    expression: |
                        [assets.dims.innerWidth, assets.dims.innerHeight, params.board]
                anchor: [0.5, 0, 0]
          - part: backboard
          - op: Transform
            with:
                translate:
                    expression: |
                        [0, params.board, -params.depth / 2 + params.back_inset]

    # ── DIVIDER ── a T-shaped plan: full thickness, narrowed to a tongue at the front.
    divider:
        pipe:
          - op: Polygon
            with:
                points:
                    expression: |
                        const back = -params.depth / 2 + params.back_inset + params.board
                        const front = params.depth / 2
                        const shoulder = front - params.groove_depth
                        const b = params.board / 2
                        const t = assets.dims.land / 2
                        return [
                            [-b, back], [b, back], [b, shoulder], [t, shoulder],
                            [t, front], [-t, front], [-t, shoulder], [-b, shoulder],
                        ]
          - op: Extrude
            with:
                height:
                    expression: |
                        assets.dims.innerHeight
          - part: divider
          - op: Transform
            with:
                translate:
                    expression: |
                        [0, params.board, 0]

    # ── DRAWER FRONTS ── one rounded panel, front face flush with the frame, placed per bay.
    drawer_front:
        pipe:
          - op: Rect
            with:
                size:
                    expression: |
                        [assets.dims.frontWidth, assets.dims.frontHeight]
                anchor: [0.5, 0.5]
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
          - part: drawer_front
    drawer_fronts:
        op: Place
        with:
            positions:
                expression: |
                    const d = assets.dims
                    const pitch = d.frontHeight + params.front_gap
                    const z = d.front - params.front_thickness
                    return [-1, 1].flatMap(side =>
                        Array.from({ length: params.rows }, (_, i) =>
                            [side * d.bayX, params.height / 2 + (i - (params.rows - 1) / 2) * pitch, z]))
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
              - asset: bottom
              - asset: top
              - asset: left
              - asset: right
              - asset: backboard
              - asset: divider
      - op: ApplyMaterial
        with:
            material:
                asset: front_finish
        input:
            asset: drawer_fronts
