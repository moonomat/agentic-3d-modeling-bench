moon: "1.0"
doc: |
    A three-storey hillside house with a glazed stair bay, roof enclosure, terraces with bar
    railings, and a sunken patio reached by a driveway ramp. Built at real size in meters, Y up,
    the south front facing +Z. Street level is Y = 0.

    Heights, thicknesses and profile sizes are parameters. The plan positions taken from the
    drawing sheets are kept in feet, as drawn, in the `plan`, `openings` and `railings` tables:
    X runs east from the ground floor's west face, Z runs south from its south face.
params:
    basement_level:
        default: -2.6924
        doc: Basement floor level (-8'10").
        unit: m
        category: Levels
    ground_level:
        default: 0.9144
        doc: Ground floor level (+3'0").
        unit: m
        category: Levels
    upper_ground_level:
        default: 1.524
        doc: Upper ground floor and terrace level (+5'0").
        unit: m
        category: Levels
    first_level:
        default: 4.8768
        doc: First floor level (+16'0").
        unit: m
        category: Levels
    roof_level:
        default: 8.2296
        doc: Roof level, the underside of the roof slab (+27'0").
        unit: m
        category: Levels
    top_level:
        default: 10.4394
        doc: Top of the glazed roof enclosure (+34'3").
        unit: m
        category: Levels
    plinth_level:
        default: 0.6096
        doc: Top of the plinth that carries the stair glazing (+2'0").
        unit: m
        category: Levels
    wall:
        default: 0.4064
        doc: Thickness of the outer walls (1'4").
        unit: m
        category: Structure
    floor_slab:
        default: 0.2794
        doc: Thickness of the first floor slab (11").
        unit: m
        category: Structure
    roof_slab:
        default: 0.3048
        doc: Thickness of the roof slab (1'0").
        unit: m
        category: Structure
    paving:
        default: 0.1905
        doc: Thickness of the patio and ramp paving (7 1/2").
        unit: m
        category: Site
    patio_drop:
        default: 0.0127
        doc: Step from the basement floor down to the patio (1/2").
        unit: m
        category: Site
    retaining_top:
        default: 0.1016
        doc: Top of the retaining walls along the ramp and patio (+4").
        unit: m
        category: Site
    retaining_top_north:
        default: 0.4064
        doc: Top of the short patio wall that meets the house (+1'4").
        unit: m
        category: Site
    frame_width:
        default: 0.032
        doc: Face width of window frames, and of each sash inside them.
        unit: m
        category: Windows
    frame_depth:
        default: 0.1
        doc: Depth of window frames.
        unit: m
        category: Windows
    frame_recess:
        default: 0.038
        doc: Set-back of window frames from the wall face.
        unit: m
        category: Windows
    louvre_pitch:
        default: 0.0697
        doc: Spacing of the louvre slats in the ground floor windows (2 3/4").
        unit: m
        category: Louvres
    screen_pitch:
        default: 0.0601
        doc: Spacing of the slats in the three stair screens (2 3/8").
        unit: m
        category: Louvres
    mullion:
        default: 0.052
        doc: Width of the square mullions of the stair glazing (2").
        unit: m
        category: Stair glazing
    rail_height:
        default: 0.9144
        doc: Height of the handrail's center above its floor level (3'0").
        unit: m
        category: Railings
    rail_diameter:
        default: 0.0508
        doc: Handrail diameter (2").
        unit: m
        category: Railings
    bar_diameter:
        default: 0.0254
        doc: Diameter of the horizontal railing bars (1").
        unit: m
        category: Railings
    bar_pitch:
        default: 0.0508
        doc: Vertical spacing of the railing bars (2").
        unit: m
        category: Railings
    bar_count:
        default: 12
        doc: Number of horizontal railing bars.
        category: Railings
        min: 1
        max: 20
        step: 1
    corner_block:
        default: true
        doc: The small slab end drawn at the corner of the stair glazing in the south and east elevations.
        category: Structure
    wall_color:
        default: [0.93, 0.93, 0.91, 1]
        doc: Color of the rendered walls.
        kind: color
        category: Finish
assets:
    ft: 0.3048

    # ── DRAWING DATA ── plan positions in feet, [x, z].
    plan:
        value:
            # Basement below the ground floor block, including the plinth of the stair bay.
            basement: [[0, 0], [51.4, 0], [51.4, -5.34], [75.38, -5.34], [75.38, -29.48], [36.66, -29.48], [36.66, -25.43], [16, -25.43], [16, -20.43], [0, -20.43]]
            # The part of the basement whose top carries the upper ground floor and terrace.
            podium: [[36.67, -5.34], [75.38, -5.34], [75.38, -29.48], [36.67, -29.48]]
            ground: [[0, 0], [36.67, 0], [36.67, -5.34], [52.16, -5.34], [52.16, -4.34], [69.9, -4.34], [69.9, -24.07], [51.38, -24.07], [51.38, -25.43], [16, -25.43], [16, -20.43], [0, -20.43]]
            ground_low: [[0, 0], [36.67, 0], [36.67, -25.43], [16, -25.43], [16, -20.43], [0, -20.43]]
            first_slab: [[-5, 2.31], [51.04, 2.31], [51.04, -4.34], [69.9, -4.34], [69.9, -29.93], [16, -29.93], [16, -20.69], [-5, -20.69]]
            upper: [[7.3, 2.31], [36.67, 2.31], [36.67, -5.34], [52.16, -5.34], [52.16, -4.34], [69.9, -4.34], [69.9, -29.93], [50.05, -29.93], [50.05, -25.43], [34.63, -25.43], [34.63, -20.43], [7.3, -20.43]]
            roof: [[2.56, 2.31], [52.16, 2.31], [52.16, -4.34], [69.9, -4.34], [69.9, -29.93], [49.2, -29.93], [49.2, -26.1], [34.35, -26.1], [34.35, -21.1], [2.56, -21.1]]
            patio: [[51.4, -5.34], [79.75, -5.34], [79.75, 15.48], [50.71, 15.48], [50.71, 5.46], [51.4, 5.46]]
    # Plan data of the ramp: lot line, top of the slope, foot of the slope, and its two sides.
    ramp_plan:
        value:
            lot: -14.9
            crest: -12.85
            foot: 50.71
            north: 5.46
            south: 15.48
            wall: 0.65
            east: 79.75
    # Openings: the wall face they sit in, their run along the wall, and sill and head in feet
    # above a level. `rows` counts panes from the sill up, split at `transom`; `louvre` names
    # the row with slats. The wall is cut from `cut_from` to `cut_to` where that differs.
    openings:
        value:
          - {name: hall window, side: S, face: 0, from: 9.78, to: 33.86, level: upper_ground, sill: 0, head: 6, columns: 4, transom: 3.5, louvre: bottom, kind: window}
          - {name: living south, side: S, face: -4.34, from: 56.23, to: 64.3, level: upper_ground, sill: 3, head: 10.08, columns: 2, transom: 0, louvre: none, kind: window}
          - {name: bathroom, side: S, face: -4.34, from: 56.23, to: 64.3, level: first, sill: 2, head: 8, columns: 2, transom: 0, louvre: none, kind: window}
          - {name: garage door, side: S, face: -5.34, from: 52.13, to: 70.08, level: basement, sill: 0, head: 8, columns: 1, transom: 0, louvre: none, kind: door}
          - {name: office west, side: W, face: 0, from: -19.09, to: -6.08, level: ground, sill: 0, head: 12.08, columns: 4, transom: 8.05, louvre: top, kind: window}
          - {name: entrance, side: W, face: 0, from: -5.4, to: -1.3, level: ground, sill: 0, head: 12.08, columns: 1, transom: 8.05, louvre: top, kind: window}
          - {name: master west, side: W, face: 7.3, from: -19.98, to: -9.96, level: first, sill: 0, head: 10, columns: 2, transom: 0, louvre: none, kind: window}
          - {name: terrace door west, side: W, face: 34.63, from: -23.8, to: -20.7, level: first, sill: 0, head: 7, columns: 1, transom: 0, louvre: none, kind: door}
          - {name: terrace door east, side: W, face: 50.05, from: -28.5, to: -25.5, level: first, sill: 0, head: 7, columns: 1, transom: 0, louvre: none, kind: door}
          - {name: basement stair door, side: E, face: 51.4, from: -4.42, to: -1.6, level: basement, sill: 0, head: 7, columns: 1, transom: 0, louvre: none, kind: door}
          - {name: master north, side: N, face: -20.43, from: 7.42, to: 15.63, level: first, sill: 0, head: 10, columns: 2, transom: 0, louvre: none, kind: window}
          - {name: bathroom north, side: N, face: -20.43, from: 24.06, to: 32.12, level: first, sill: 0, head: 10, columns: 2, transom: 0, louvre: none, kind: window}
          - {name: bedroom north, side: N, face: -25.43, from: 39.22, to: 47.28, level: first, sill: 0, head: 10, columns: 2, transom: 0, louvre: none, kind: window}
          - {name: bedroom east, side: N, face: -29.93, from: 56.21, to: 64.27, level: first, sill: 2, head: 8, columns: 2, transom: 0, louvre: none, kind: window}
          - {name: office north, side: N, face: -20.43, from: 7.97, to: 13.97, level: upper_ground, sill: 0, head: 6, columns: 2, transom: 0, louvre: none, kind: window}
          - {name: kitchen, side: N, face: -25.43, from: 26.72, to: 48.6, level: upper_ground, sill: 0, head: 10.08, columns: 4, transom: 0, louvre: none, kind: window}
          - {name: living north, side: N, face: -24.07, from: 56.21, to: 64.27, level: upper_ground, sill: 0, head: 10.08, columns: 2, transom: 0, louvre: none, kind: window}
          - {name: garage north, side: N, face: -29.48, from: 58.14, to: 62.2, level: basement, sill: 3.72, head: 9.68, columns: 1, transom: 0, louvre: none, kind: window}
    # Railing runs in feet, [x, z], ending in the walls. `skip` drops the lowest bars, which
    # disappear in the roof slab.
    railings:
        value:
            terrace: [[36.99, -25.5], [36.99, -29.06], [75.04, -29.06], [75.04, -5.65], [69.8, -5.65]]
            first_north: [[45.1, -29.62], [15.99, -29.62], [15.99, -25.4]]
            first_west: [[16, -20.6], [-5.03, -20.6], [-5.03, 2.31], [7.4, 2.31]]
            roof: [[36.68, -1.08], [22.28, -1.08], [22.28, -19.55], [50.1, -19.55], [50.1, -7.5]]
    # The three louvre screens in front of the stair, x range in feet.
    screens:
        value:
            ground: [38.4, 44.44]
            first: [39.64, 45.7]
            roof: [41.9, 47.8]
            depth: 0.33
    stair:
        value:
            west: 36.67
            east: 50.12
            south: -1.24
            wall: -5.34
            back: -7.48

    levels:
        expression: |
            return {
                basement: params.basement_level,
                ground: params.ground_level,
                upper_ground: params.upper_ground_level,
                first: params.first_level,
                first_soffit: params.first_level - params.floor_slab,
                roof: params.roof_level,
                roof_top: params.roof_level + params.roof_slab,
                patio: params.basement_level - params.patio_drop,
                base: params.basement_level - params.patio_drop - params.paving,
            }

    # ── MATERIALS ──
    render_white:
        op: Material
        with:
            color:
                param: wall_color
            roughness: 0.85
            name: White render
    slab_white:
        op: Material
        with:
            color: [0.86, 0.86, 0.85, 1]
            roughness: 0.8
            name: Slab edge
    concrete:
        op: Material
        with:
            color: [0.66, 0.66, 0.64, 1]
            roughness: 0.9
            name: Concrete
    pavers:
        op: Material
        with:
            color: [0.55, 0.56, 0.52, 1]
            roughness: 0.95
            name: Permeable pavers
    frame_metal:
        op: Material
        with:
            color: [0.16, 0.17, 0.18, 1]
            roughness: 0.45
            metallic: 0.6
            name: Dark aluminium
    louvre_metal:
        op: Material
        with:
            color: [0.42, 0.43, 0.44, 1]
            roughness: 0.5
            metallic: 0.5
            name: Louvre aluminium
    steel:
        op: Material
        with:
            color: [0.62, 0.63, 0.65, 1]
            roughness: 0.3
            metallic: 0.9
            name: Stainless steel
    glass:
        op: Material
        with:
            color: [0.2, 0.28, 0.33, 1]
            roughness: 0.08
            name: Tinted glass
    door_panel:
        op: Material
        with:
            color: [0.5, 0.51, 0.52, 1]
            roughness: 0.6
            name: Door panel

    # ── BUILDING BLOCKS ──
    block:
        doc: |
            A box between two corners, in meters.
        params:
            min: [0, 0, 0]
            max: [1, 1, 1]
        render:
            op: Transform
            with:
                translate:
                    param: min
            input:
                op: Box
                with:
                    size:
                        expression: |
                            params.max - params.min
                    anchor: [0, 0, 0]
    prism:
        doc: |
            A plan outline in feet, inset by `inset` meters and raised from `low` to `high`.
        params:
            outline: [[0, 0], [1, 0], [1, 1]]
            inset: 0
            low: 0
            high: 1
        render:
            pipe:
              - op: Polygon
                with:
                    points:
                        expression: |
                            params.outline * 0.3048
              - op: Offset
                with:
                    delta:
                        expression: |
                            -params.inset
                    joinType: miter
              - op: Extrude
                with:
                    height:
                        expression: |
                            params.high - params.low
              - op: Transform
                with:
                    translate:
                        expression: |
                            [0, params.low, 0]
    ring:
        import: ./ring.moon
    slats:
        import: ./slats.moon
    window:
        doc: |
            A framed opening filled with sashes, standing on Y = 0 and centered on X, its front at
            Z = 0. The sashes of a row slide past each other, so neighbours sit in two planes.
        params:
            width: 2
            height: 2
            columns: 2
            transom: 0
            louvre: none
            solid: false
            bar: 0.03
            depth: 0.1
            pitch: 0.07
            metal:
                op: Material
                with:
                    color: [0.2, 0.2, 0.2]
            pane:
                op: Material
                with:
                    color: [0.2, 0.3, 0.35]
            slat:
                op: Material
                with:
                    color: [0.4, 0.4, 0.4]
        assets:
            ring:
                import: ./ring.moon
            slats:
                import: ./slats.moon
        render:
            expression: |
                const w = params.width
                const h = params.height
                const n = params.columns
                const transom = params.transom
                const bar = params.bar
                const depth = params.depth
                const pitch = params.pitch
                const dress = (input, material) => ApplyMaterial({ input, material })
                const rows = transom > 0 ? [[0, transom], [transom, h]] : [[0, h]]
                const cell = (w - 2 * bar) / n
                const sashDepth = depth * 0.42
                const parts = rows.flatMap(([low, high], r) => {
                    const rowHeight = high - low
                    const paneHeight = rowHeight - 2 * bar
                    const frame = Transform({
                        input: dress(assets.ring({ width: w, height: rowHeight, bar, depth }), params.metal),
                        translate: [-w / 2, low, 0],
                    })
                    const louvred = params.louvre === (r === 0 ? "bottom" : "top")
                    const sashes = Array.from({ length: n }, (_, i) => {
                        const front = i === 0 || (n > 2 && i === n - 1)
                        const z = front ? -depth * 0.06 : -depth * 0.52
                        const inner = [cell - 2 * bar, paneHeight - 2 * bar]
                        const panel = Transform({
                            input: Box({ size: [inner[0] + bar, inner[1] + bar, sashDepth * 0.3] }),
                            translate: [cell / 2, paneHeight / 2, -sashDepth * 0.6],
                        })
                        const sash = [
                            dress(assets.ring({ width: cell, height: paneHeight, bar, depth: sashDepth }), params.metal),
                            dress(panel, params.pane),
                        ]
                        if (louvred) sash.push(Transform({
                            input: dress(assets.slats({
                                width: inner[0], height: inner[1], pitch,
                                thickness: pitch * 0.35, depth: sashDepth * 0.42,
                            }), params.slat),
                            translate: [bar, bar, -sashDepth * 0.03],
                        }))
                        return Transform({
                            input: Group(sash),
                            translate: [-w / 2 + bar + i * cell, low + bar, z],
                        })
                    })
                    return [frame, ...sashes]
                })
                return Group(parts)
            produces: MESHES

    # ── OPENINGS ── one record per opening in meters: where it stands and which way it faces.
    placed_openings:
        expression: |
            const ft = assets.ft
            const turn = { S: 0, E: 90, N: 180, W: -90 }
            return assets.openings.map(o => {
                const middle = (o.from + o.to) / 2 * ft
                const face = o.face * ft
                const alongX = o.side === "S" || o.side === "N"
                const y = assets.levels[o.level] + o.sill * ft
                return {
                    ...o,
                    width: (o.to - o.from) * ft,
                    height: (o.head - o.sill) * ft,
                    transom: o.transom * ft,
                    rotate: [0, turn[o.side], 0],
                    at: alongX ? [middle, y, face] : [face, y, middle],
                }
            })
    opening_cutters:
        expression: |
            const slack = 0.05
            const cutters = assets.placed_openings.map(o => Transform({
                input: Box({
                    size: [o.width, o.height, params.wall + 2 * slack],
                    anchor: [0.5, 0, (params.wall + slack) / (params.wall + 2 * slack)],
                }),
                rotate: o.rotate,
                translate: o.at,
            }))
            // The master bedroom's two windows meet at the corner, which has no pier.
            const ft = assets.ft
            const corner = assets.block({
                min: [7.2 * ft, assets.levels.first, -20.55 * ft],
                max: [7.5 * ft + params.wall, assets.levels.first + 10 * ft, -19.9 * ft],
            })
            return Union([...cutters, corner])
        produces: MESHES
    windows:
        expression: |
            return Group(assets.placed_openings.map(o => {
                const solid = o.kind === "door"
                const unit = assets.window({
                    width: o.width, height: o.height, columns: o.columns, transom: o.transom,
                    louvre: o.louvre, bar: params.frame_width, depth: params.frame_depth,
                    pitch: params.louvre_pitch, metal: assets.frame_metal,
                    pane: solid ? assets.door_panel : assets.glass, slat: assets.louvre_metal,
                })
                const recessed = Transform({ input: unit, translate: [0, 0, -params.frame_recess] })
                return Transform({ input: recessed, rotate: o.rotate, translate: o.at })
            }))
        produces: MESHES

    # ── WALLS ── hollow storeys, cut by the openings.
    basement_walls:
        expression: |
            const { base, basement, upper_ground, ground } = assets.levels
            const plan = assets.plan
            const body = Union([
                assets.prism({ outline: plan.basement, low: base, high: params.plinth_level }),
                assets.prism({ outline: plan.podium, low: base, high: upper_ground }),
                assets.prism({ outline: plan.ground_low, low: base, high: ground }),
            ])
            const room = assets.prism({
                outline: plan.basement, inset: params.wall, low: basement, high: params.plinth_level - 0.3,
            })
            return Difference([body, room, assets.opening_cutters])
        produces: MESHES
    ground_walls:
        expression: |
            const { ground, upper_ground, first_soffit } = assets.levels
            const plan = assets.plan
            const body = Union([
                assets.prism({ outline: plan.ground_low, low: ground, high: first_soffit }),
                assets.prism({ outline: plan.ground, low: upper_ground, high: first_soffit }),
            ])
            const room = Union([
                assets.prism({ outline: plan.ground_low, inset: params.wall, low: ground, high: first_soffit }),
                assets.prism({ outline: plan.ground, inset: params.wall, low: upper_ground, high: first_soffit }),
            ])
            return Difference([body, room, assets.opening_cutters])
        produces: MESHES
    upper_walls:
        expression: |
            const { first, roof } = assets.levels
            const outline = assets.plan.upper
            return Difference([
                assets.prism({ outline, low: first, high: roof }),
                assets.prism({ outline, inset: params.wall, low: first, high: roof }),
                assets.opening_cutters,
            ])
        produces: MESHES
    # The wall strip beside the stair glazing that runs down to the plinth.
    stair_return:
        expression: |
            const ft = assets.ft
            return assets.block({
                min: [50.05 * ft, params.plinth_level, -5.6 * ft],
                max: [52.16 * ft, assets.levels.upper_ground, -5.33 * ft],
            })
        produces: MESHES
    chimney:
        expression: |
            const ft = assets.ft
            return assets.block({
                min: [44.95 * ft, assets.levels.base, -30.17 * ft],
                max: [50.1 * ft, assets.levels.roof, -28.87 * ft],
            })
        produces: MESHES
    # The free-standing wall that screens the north terrace, up to +20'6".
    privacy_wall:
        expression: |
            const ft = assets.ft
            return assets.block({
                min: [15.92 * ft, params.plinth_level, -25.51 * ft],
                max: [17.2 * ft, params.first_level + 4.5 * ft, -20.4 * ft],
            })
        produces: MESHES
    walls:
        pipe:
          - op: Union
            input:
                items:
                  - asset: basement_walls
                  - asset: ground_walls
                  - asset: upper_walls
                  - asset: stair_return
                  - asset: chimney
                  - asset: privacy_wall
          - op: ApplyMaterial
            with:
                material:
                    asset: render_white

    # ── SLABS ──
    slabs:
        pipe:
          - expression: |
                const { first, first_soffit, roof, roof_top, upper_ground } = assets.levels
                const ft = assets.ft
                const plan = assets.plan
                const stair = assets.stair
                // The band under the roof that heads the stair glazing.
                const head_band = assets.block({
                    min: [36.6 * ft, roof - 0.93 * ft, -5.4 * ft],
                    max: [51.04 * ft, roof, -0.36 * ft],
                })
                // The end of the upper ground floor slab, showing at the corner of the glazing.
                const slab_end = assets.block({
                    min: [stair.east * ft, upper_ground - params.floor_slab, -1.2 * ft],
                    max: [51.04 * ft, upper_ground, -0.36 * ft],
                })
                return Group([
                    assets.prism({ outline: plan.first_slab, low: first_soffit, high: first }),
                    assets.prism({ outline: plan.roof, low: roof, high: roof_top }),
                    head_band,
                    ...(params.corner_block ? [slab_end] : []),
                ])
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: slab_white

    # ── STAIR GLAZING ──
    curtain:
        doc: |
            A run of glazing along +X from the origin: square mullions on the center line, a rail
            at foot and head, and one pane per bay. `foot` lifts the lower rail. `first` and `last` switch the end mullions.
        params:
            length: 4
            height: 3
            bays: 6
            post: 0.05
            foot: 0
            first: true
            last: true
            metal:
                op: Material
                with:
                    color: [0.2, 0.2, 0.2]
            pane:
                op: Material
                with:
                    color: [0.2, 0.3, 0.35]
        render:
            expression: |
                const length = params.length
                const height = params.height
                const bays = params.bays
                const post = params.post
                const foot = params.foot
                const bay = length / bays
                const upright = Box({ size: [post, height, post], anchor: [0.5, 0, 0.5] })
                const all = Array.from({ length: bays + 1 }, (_, i) => [i * bay, 0, 0])
                const at = all.filter((_, i) => (i > 0 || params.first) && (i < bays || params.last))
                const clear = bay - post
                const rail = Box({ size: [clear, post, post * 0.8], anchor: [0.5, 0, 0.5] })
                const mid = Array.from({ length: bays }, (_, i) => (i + 0.5) * bay)
                const pane = Box({ size: [clear, height - foot - 2 * post, post * 0.3], anchor: [0.5, 0, 0.5] })
                return Group([
                    ApplyMaterial({
                        input: Group([
                            Place({ input: upright, positions: at }),
                            Place({ input: rail, positions: mid.flatMap(x => [[x, foot, 0], [x, height - post, 0]]) }),
                        ]),
                        material: params.metal,
                    }),
                    ApplyMaterial({
                        input: Place({ input: pane, positions: mid.map(x => [x, foot + post, 0]) }),
                        material: params.pane,
                    }),
                ])
            produces: MESHES
    stair_glazing:
        expression: |
            const ft = assets.ft
            const stair = assets.stair
            const levels = assets.levels
            const style = { post: params.mullion, metal: assets.frame_metal, pane: assets.glass }
            const width = (stair.east - stair.west) * ft
            const storey = (low, high, foot) => {
                const front = assets.curtain({ length: width, height: high - low, bays: 6, foot, ...style })
                const side = assets.curtain({
                    length: (stair.south - stair.wall) * ft, height: high - low, bays: 2, foot, first: false, ...style,
                })
                return [
                    Transform({ input: front, translate: [stair.west * ft, low, stair.south * ft] }),
                    Transform({ input: side, rotate: [0, 90, 0], translate: [stair.east * ft, low, stair.south * ft] }),
                ]
            }
            return Group([
                ...storey(params.plinth_level, levels.first_soffit, 0),
                ...storey(levels.first, levels.roof - 0.93 * ft, 0.23 * ft),
            ])
        produces: MESHES
    # The glass box on the roof over the stair, with a glazed lid barred at every mullion.
    roof_enclosure:
        expression: |
            const ft = assets.ft
            const stair = assets.stair
            const levels = assets.levels
            const post = params.mullion
            const style = { post, metal: assets.frame_metal, pane: assets.glass }
            const width = (stair.east - stair.west) * ft
            const depth = (stair.south - stair.back) * ft
            const lid = 0.23 * ft
            const height = params.top_level - lid - levels.roof_top
            const long = assets.curtain({ length: width, height, bays: 6, ...style })
            const short = assets.curtain({ length: depth, height, bays: 3, first: false, last: false, ...style })
            const x0 = stair.west * ft, x1 = stair.east * ft
            const front = stair.south * ft, back = stair.back * ft
            const y = levels.roof_top, top = y + height
            const bar = Box({ size: [post, lid, depth], anchor: [0.5, 0, 0] })
            const edge = Box({ size: [width + post, lid, post], anchor: [0, 0, 0.5] })
            const bars = Place({
                input: bar,
                positions: Array.from({ length: 7 }, (_, i) => [x0 + i * width / 6, top, back]),
            })
            const edges = Place({ input: edge, positions: [[x0 - post / 2, top, back], [x0 - post / 2, top, front]] })
            const cover = assets.block({
                min: [x0, top + lid * 0.4, back],
                max: [x1, top + lid * 0.8, front],
            })
            return Group([
                Transform({ input: long, translate: [x0, y, front] }),
                Transform({ input: long, translate: [x0, y, back] }),
                Transform({ input: short, rotate: [0, 90, 0], translate: [x1, y, front] }),
                Transform({ input: short, rotate: [0, 90, 0], translate: [x0, y, front] }),
                ApplyMaterial({ input: Union([bars, edges]), material: assets.frame_metal }),
                ApplyMaterial({ input: cover, material: assets.glass }),
            ])
        produces: MESHES

    # ── LOUVRE SCREENS ── one per storey, each shifted east of the one below.
    stair_screens:
        pipe:
          - expression: |
                const ft = assets.ft
                const screens = assets.screens
                const levels = assets.levels
                const bar = 0.035
                const depth = screens.depth * ft
                const screen = ([west, east], low, high) => {
                    const width = (east - west) * ft, height = high - low
                    const slats = assets.slats({
                        width: width - 2 * bar, height: height - 2 * bar, pitch: params.screen_pitch,
                        thickness: params.screen_pitch * 0.4, depth: depth * 0.5,
                    })
                    return Transform({
                        input: Group([
                            assets.ring({ width, height, bar, depth }),
                            Transform({ input: slats, translate: [bar, bar, -depth * 0.25] }),
                        ]),
                        translate: [west * ft, low, depth],
                    })
                }
                return Group([
                    screen(screens.ground, params.plinth_level, levels.first_soffit),
                    screen(screens.first, levels.first, levels.roof),
                    screen(screens.roof, levels.roof_top, params.top_level - 0.25 * ft),
                ])
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: louvre_metal

    # ── RAILINGS ── a handrail over a stack of horizontal bars, held at the walls.
    railing:
        doc: |
            A railing along a plan path in feet, standing at `level`. Bars at or below `clear`
            are left out.
        params:
            path: [[0, 0], [1, 0]]
            level: 0
            clear: -100
            height: 0.9
            rail: 0.05
            bar: 0.025
            pitch: 0.05
            count: 12
        render:
            expression: |
                const level = params.level
                const height = params.height
                const pitch = params.pitch
                const count = params.count
                const line = params.path.map(p => [p[0] * 0.3048, p[1] * 0.3048])
                // One straight round bar per leg, joined by a ball at each corner.
                const tube = (diameter, resolution) => {
                    const radius = diameter / 2
                    const legs = line.slice(1).map(([x1, z1], i) => {
                        const [x0, z0] = line[i]
                        const leg = Cylinder({
                            radiusLow: radius, height: Math.hypot(x1 - x0, z1 - z0),
                            resolution, anchor: [0.5, 0, 0.5],
                        })
                        const yaw = Math.atan2(x1 - x0, z1 - z0) * 180 / Math.PI
                        return Transform({ input: leg, rotate: [90, yaw, 0], translate: [x0, 0, z0] })
                    })
                    const corners = line.slice(1, -1).map(([x, z]) => Transform({
                        input: Sphere({ radius, resolution }), translate: [x, 0, z],
                    }))
                    return Group([...legs, ...corners])
                }
                const top = level + height * 0.768
                const heights = Array.from({ length: count }, (_, i) => top - i * pitch)
                return Group([
                    Transform({ input: tube(params.rail, 16), translate: [0, level + height, 0] }),
                    Place({
                        input: tube(params.bar, 12),
                        positions: heights.filter(y => y - params.bar / 2 > params.clear).map(y => [0, y, 0]),
                    }),
                ])
            produces: MESHES
    all_railings:
        pipe:
          - expression: |
                const levels = assets.levels
                const railings = assets.railings
                const style = {
                    height: params.rail_height, rail: params.rail_diameter, bar: params.bar_diameter,
                    pitch: params.bar_pitch, count: params.bar_count,
                }
                return Group([
                    assets.railing({ path: railings.terrace, level: levels.upper_ground, ...style }),
                    assets.railing({ path: railings.first_north, level: levels.first, ...style }),
                    assets.railing({ path: railings.first_west, level: levels.first, ...style }),
                    assets.railing({ path: railings.roof, level: levels.roof, clear: levels.roof_top, ...style }),
                ])
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: steel

    # ── RAMP, PATIO AND RETAINING WALLS ──
    long_section:
        doc: |
            A long section, points [x, y] in meters, extruded from `north` to `south`.
        params:
            points: [[0, 0], [1, 0], [1, 1]]
            north: 0
            south: 1
        render:
            pipe:
              - op: Polygon
                with:
                    points:
                        param: points
              - op: Extrude
                with:
                    height:
                        expression: |
                            params.south - params.north
              - op: Transform
                with:
                    rotate: [-90, 0, 0]
                    translate:
                        expression: |
                            [0, 0, params.south]
    paved_area:
        pipe:
          - expression: |
                const ft = assets.ft
                const plan = assets.plan
                const levels = assets.levels
                const r = assets.ramp_plan
                const lot = r.lot * ft, crest = r.crest * ft, foot = r.foot * ft
                const ramp = assets.long_section({
                    points: [
                        [lot, 0], [lot, -params.paving], [crest, -params.paving],
                        [foot, levels.base], [foot, levels.patio], [crest, 0],
                    ],
                    north: r.north * ft,
                    south: r.south * ft,
                })
                return Group([ramp, assets.prism({ outline: plan.patio, low: levels.base, high: levels.patio })])
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: pavers
    retaining_walls:
        pipe:
          - expression: |
                const ft = assets.ft
                const levels = assets.levels
                const r = assets.ramp_plan
                const { base } = levels
                const top = params.retaining_top
                const lot = r.lot * ft, crest = r.crest * ft, foot = r.foot * ft
                // The ramp's side walls follow the underside of its paving.
                const beside_ramp = (end, north) => assets.long_section({
                    points: [
                        [lot, top], [lot, -params.paving], [crest, -params.paving],
                        [foot, base], [end * ft, base], [end * ft, top],
                    ],
                    north: north * ft,
                    south: (north + r.wall) * ft,
                })
                const outer = r.east + r.wall
                return Union([
                    beside_ramp(51.4, r.north - r.wall),
                    beside_ramp(outer, r.south),
                    assets.block({ min: [r.foot * ft, base, 0], max: [51.4 * ft, top, 5 * ft] }),
                    assets.block({ min: [r.east * ft, base, -5.99 * ft], max: [outer * ft, top, 15.6 * ft] }),
                    assets.block({
                        min: [75.38 * ft, base, -5.99 * ft],
                        max: [outer * ft, params.retaining_top_north, -5.34 * ft],
                    }),
                ])
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: concrete

render:
    pipe:
      - group:
          - part: walls
            input:
                asset: walls
          - part: floor_and_roof_slabs
            input:
                asset: slabs
          - part: windows_and_doors
            input:
                asset: windows
          - part: stair_glazing
            input:
                asset: stair_glazing
          - part: roof_enclosure
            input:
                asset: roof_enclosure
          - part: louvre_screens
            input:
                asset: stair_screens
          - part: railings
            input:
                asset: all_railings
          - part: ramp_and_patio_paving
            input:
                asset: paved_area
          - part: retaining_walls
            input:
                asset: retaining_walls
        # Center the plan on the origin; street level stays at Y = 0.
      - op: Transform
        with:
            translate: [-9.98, 0, 2.14]
