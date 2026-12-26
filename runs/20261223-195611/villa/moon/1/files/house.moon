moon: "1.0"
doc: |
    A modern three-level house with roof terrace, terraces, glazed stair tower, driveway
    ramp and sunken patio. All dimensions are decimal feet as on the drawing sheets; the
    last step converts to meters. X = east, Y = up, Z = south (front). Origin: the
    south-west corner of the ground floor at street level +0'-0".
params:
    # ── LEVELS ──
    basement_level:
        default: -8.8333
        doc: Basement floor level (-8'10").
        unit: ft
        category: Levels
    patio_level:
        default: -8.875
        doc: Patio paving level, half an inch below the garage floor.
        unit: ft
        category: Levels
    ledge_level:
        default: 2
        doc: Top of the basement below the stair glazing.
        unit: ft
        category: Levels
    ground_level:
        default: 3
        doc: Ground floor level (hall and office).
        unit: ft
        category: Levels
    upper_ground_level:
        default: 5
        doc: Upper ground floor level (kitchen, living room, terrace).
        unit: ft
        category: Levels
    first_level:
        default: 16
        doc: First floor level.
        unit: ft
        category: Levels
    roof_level:
        default: 27
        doc: Roof level, underside of the roof slab.
        unit: ft
        category: Levels
    top_level:
        default: 34.25
        doc: Top of the glazed roof lantern (+34'3").
        unit: ft
        category: Levels
    floor_slab:
        default: 0.9167
        doc: First floor slab thickness (12'-1" clear above the ground floor).
        unit: ft
        category: Levels
    roof_slab:
        default: 1
        doc: Roof slab thickness.
        unit: ft
        category: Levels
    # ── PLAN ──
    wall:
        default: 1.33
        doc: Outer wall thickness.
        unit: ft
        category: Plan
        min: 1.2
        max: 1.5
    west_terrace:
        default: 5.02
        doc: Overhang of the first floor terrace beyond the west wall (5').
        unit: ft
        category: Plan
        min: 1
        max: 9
    roof_overhang_west:
        default: 4.76
        doc: Overhang of the roof beyond the master bedroom (4'-9").
        unit: ft
        category: Plan
        min: 0
        max: 9
    terrace_east:
        default: 75.39
        doc: East edge of basement and ground floor terrace.
        unit: ft
        category: Plan
    # ── RAILINGS ──
    rail_height:
        default: 3
        doc: Handrail axis above the floor level.
        unit: ft
        category: Railings
        min: 2.5
        max: 4
    rail_bars:
        default: 12
        doc: Number of horizontal bars below the handrail.
        category: Railings
        min: 2
        max: 20
        step: 1
    post_spacing:
        default: 6
        doc: Largest distance between the slim posts (not drawn on the sheets).
        unit: ft
        category: Railings
        min: 2
        max: 12
    # ── LOUVRES ──
    screen_pitch:
        default: 0.2
        doc: Vertical pitch of the slats of the three stair screens.
        unit: ft
        category: Louvres
        min: 0.12
        max: 1
    window_louvre_pitch:
        default: 0.235
        doc: Vertical pitch of the slats in the louvred window panes.
        unit: ft
        category: Louvres
        min: 0.12
        max: 1
    # ── SITE ──
    ramp_slope:
        default: 13.9
        doc: Ramp gradient from the patio up to the street (14% on the plan).
        unit: percent
        category: Site
        min: 13.7
        max: 25
    ramp_width:
        default: 10
        doc: Clear width of the ramp.
        unit: ft
        category: Site
    patio_width:
        default: 29
        doc: Patio from the foot of the ramp to the east retaining wall.
        unit: ft
        category: Site
    retaining_wall:
        default: 0.67
        doc: Thickness of the retaining walls (8").
        unit: ft
        category: Site
    retaining_top:
        default: 0.34
        doc: Top of the retaining walls.
        unit: ft
        category: Site
    # ── FINISHES ──
    wall_color:
        default: [0.9, 0.89, 0.86, 1]
        doc: Color of the rendered walls and slabs.
        kind: color
        category: Finishes
    glass_color:
        default: [0.35, 0.47, 0.52, 0.45]
        doc: Color and opacity of the glass.
        kind: color
        category: Finishes

assets:
    # ── MATERIALS ──
    render_white:
        op: Material
        with:
            color:
                param: wall_color
            roughness: 0.85
    concrete:
        op: Material
        with:
            color: [0.62, 0.61, 0.59, 1]
            roughness: 0.9
    frame_metal:
        op: Material
        with:
            color: [0.1, 0.1, 0.11, 1]
            roughness: 0.45
            metallic: 0.5
    slat_metal:
        op: Material
        with:
            color: [0.33, 0.33, 0.34, 1]
            roughness: 0.45
            metallic: 0.5
    glass:
        op: Material
        with:
            color:
                param: glass_color
            roughness: 0.08
    door_panel:
        op: Material
        with:
            color: [0.42, 0.42, 0.43, 1]
            roughness: 0.6
    pavers:
        op: Material
        with:
            color: [0.5, 0.52, 0.46, 1]
            roughness: 0.95

    # ── SHARED MEASUREMENTS ── grid lines read from the plans.
    dims:
        expression: |
            return {
                slabUnder: params.first_level - params.floor_slab,
                roofTop: params.roof_level + params.roof_slab,
                footing: params.patio_level - 0.63,
                officeN: -20.44, kitchenN: -25.44, terraceN: -29.49, livingN: -22, bedN: -29.95,
                jogX: 16.01, livingX: 51.4, livingE: 69.9,
                livingS: -4.35, recessS: -5.34, basementS: -5.34,
                stairW: 36.65, stairE: 50.21, stairS: -1.18, stairN: -7.6, basementE: 51.39,
                masterW: 7.3, masterS: 2.31, bed2W: 34.65, bed1W: 50.05,
                rampFoot: 51.05, rampN: 5.47,
            }

    # ── HELPERS ──
    block:
        doc: |
            A box given by its extents on the three axes.
        params:
            x: [0, 1]
            y: [0, 1]
            z: [0, 1]
        render:
            expression: |
                const [x0, x1] = [params.x[0], params.x[1]]
                const [y0, y1] = [params.y[0], params.y[1]]
                const [z0, z1] = [params.z[0], params.z[1]]
                return Transform({
                    input: Box({ size: [x1 - x0, y1 - y0, z1 - z0] }),
                    translate: [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2],
                })
            produces: MESHES
    prism:
        doc: |
            A plan outline of [x, z] points raised from level y0 to y1.
        params:
            points: [[0, 0], [1, 0], [1, 1]]
            y0: 0
            y1: 1
        render:
            expression: |
                return Transform({
                    input: Extrude({ input: Polygon({ points: params.points }), height: params.y1 - params.y0 }),
                    translate: [0, params.y0, 0],
                })
            produces: MESHES
    profile:
        doc: |
            A side outline of [x, y] points extended from z0 south to z1.
        params:
            points: [[0, 0], [1, 0], [1, 1]]
            z0: 0
            z1: 1
        render:
            expression: |
                return Transform({
                    input: Extrude({ input: Polygon({ points: params.points }), height: params.z1 - params.z0 }),
                    rotate: [-90, 0, 0],
                    translate: [0, 0, params.z1],
                })
            produces: MESHES

    # ── OPENINGS ── one schedule cuts the walls and fills the openings.
    # face: side it looks to; a: extent along the wall (x or z); at: outer wall plane;
    # leaves: panes side by side; transom: level of the cross bar; louvre: slatted row.
    openings:
        expression: |
            const d = assets.dims
            const U = d.slabUnder, G = params.upper_ground_level, F = params.first_level
            const head = params.roof_level - 0.93, deep = params.wall - 0.03
            const o = (host, face, at, a, y, leaves, more) => ({
                host, face, at, a0: a[0], a1: a[1], y0: y[0], y1: y[1], leaves,
                transom: 0, louvre: "none", solid: false, lining: deep, ...more,
            })
            return [
                // south
                o("ground", "S", 0, [9.81, 33.81], [G, G + 6], 4, { transom: 3.4, louvre: "lower" }),
                o("ground", "S", d.livingS, [56.31, 64.31], [G + 3, U], 2),
                o("upper", "S", d.livingS, [56.31, 64.31], [F + 2, F + 8], 2),
                // north
                o("ground", "N", d.officeN, [7.98, 13.98], [G, G + 6], 2),
                o("ground", "N", d.kitchenN, [26.7, 48.7], [G, U], 4),
                o("ground", "N", d.livingN, [56.31, 64.31], [G, U], 2),
                o("upper", "N", d.bedN, [56.31, 64.31], [F + 2, F + 8], 2),
                o("upper", "N", d.kitchenN, [39.3, 47.3], [F, head], 2),
                o("upper", "N", d.officeN, [24.13, 32.13], [F, head], 2),
                o("upper", "N", d.officeN, [d.masterW + 0.02, 15.62], [F, head], 2, { lining: 0.5 }),
                o("base", "N", d.terraceN, [58.24, 62.24], [-5.1, 0.82], 1),
                // west
                o("ground", "W", 0, [-19.11, -6.21], [params.ground_level, U], 4, { transom: 8.1, louvre: "upper" }),
                o("ground", "W", 0, [-5.42, -1.34], [params.ground_level, U], 1, { transom: 8.1, louvre: "upper" }),
                o("upper", "W", d.masterW, [d.officeN + 0.5, -10.04], [F, head], 2, { lining: 0.5 }),
                o("upper", "W", d.bed2W, [-23.79, -20.79], [F, F + 7], 1),
                o("upper", "W", d.bed1W, [-28.53, -25.54], [F, F + 7], 1),
                // basement doors
                o("base", "S", d.basementS, [52.13, 70.13], [params.basement_level, params.basement_level + 7.95], 1, { solid: true, lining: 0.3 }),
                o("base", "E", d.basementE, [-4.51, -1.51], [params.basement_level, params.basement_level + 7.95], 1, { solid: true, lining: 0.3 }),
            ]
    cutters:
        doc: |
            The solids to subtract from the walls of one host.
        params:
            openings: []
            host: ground
            wall: 1.33
        render:
            expression: |
                const block = ({ x, y, z }) => Transform({
                    input: Box({ size: [x[1] - x[0], y[1] - y[0], z[1] - z[0]] }),
                    translate: [(x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2],
                })
                const list = params.openings.filter(o => o.host === params.host)
                return Group(list.map(o => {
                    const depth = o.solid ? o.lining : params.wall + 0.05
                    const out = o.face === "S" || o.face === "E" ? 1 : -1
                    const n = [o.at + 0.1 * out, o.at - depth * out].sort((a, b) => a - b)
                    const a = [o.a0, o.a1], y = [o.y0, o.y1]
                    return o.face === "S" || o.face === "N"
                        ? block({ x: a, y, z: n })
                        : block({ x: n, y, z: a })
                }))
            produces: MESHES

    # ── WINDOW ── local frame: x along the wall, y up, z = 0 the outer wall face.
    window:
        doc: |
            A framed opening: a lining, sliding leaves on two tracks, glass or a solid panel,
            an optional cross bar and slats in the row below or above it.
        params:
            w: 8
            h: 6
            leaves: 2
            transom: 0
            louvre: none
            solid: false
            lining: 1.3
            pitch: 0.235
            frame: null
            slat: null
            glass: null
            panel: null
        render:
            expression: |
                const block = ({ x, y, z }) => Transform({
                    input: Box({ size: [x[1] - x[0], y[1] - y[0], z[1] - z[0]] }),
                    translate: [(x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2],
                })
                const { w, h, leaves, transom, solid, lining, pitch } = {
                    w: params.w, h: params.h, leaves: params.leaves, transom: params.transom,
                    solid: params.solid, lining: params.lining, pitch: params.pitch,
                }
                const B = (x0, x1, y0, y1, z0, z1) => block({ x: [x0, x1], y: [y0, y1], z: [z0, z1] })
                const f = 0.1, t = 0.06, front = -0.01
                const bars = [
                    B(0, f, 0, h, -lining, front), B(w - f, w, 0, h, -lining, front),
                    B(f, w - f, h - f, h, -lining, front),
                ]
                if (!solid) bars.push(B(f, w - f, 0, f, -lining, front))
                const slats = [], panes = []
                if (solid) {
                    return Group([
                        ApplyMaterial({ input: Group(bars), material: params.frame }),
                        ApplyMaterial({ input: B(f, w - f, 0, h - f, -0.27, -0.13), material: params.panel }),
                    ])
                }
                const step = (w - 2 * f) / leaves
                for (let i = 0; i < leaves; i++) {
                    const outer = i === 0 || i === leaves - 1 && leaves > 2
                    const z = outer ? -0.23 : -0.36
                    const x0 = f + i * step, x1 = x0 + step
                    const rows = transom > 0 ? [[f, transom], [transom, h - f]] : [[f, h - f]]
                    bars.push(B(x0, x0 + f, f, h - f, z - t, z + t), B(x1 - f, x1, f, h - f, z - t, z + t))
                    rows.forEach(([y0, y1], r) => {
                        bars.push(B(x0 + f, x1 - f, y0, y0 + f, z - t, z + t), B(x0 + f, x1 - f, y1 - f, y1, z - t, z + t))
                        panes.push(B(x0 + f, x1 - f, y0 + f, y1 - f, z - 0.045, z - 0.015))
                        const slatted = params.louvre === "lower" && r === 0 || params.louvre === "upper" && r === 1
                        if (slatted) {
                            const n = Math.floor((y1 - y0 - 2 * f) / pitch)
                            const s = (y1 - y0 - 2 * f) / n
                            for (let k = 0; k < n; k++) {
                                const y = y0 + f + (k + 0.5) * s
                                slats.push(B(x0 + f, x1 - f, y - 0.04, y + 0.04, z, z + 0.1))
                            }
                        }
                    })
                }
                const parts = [
                    ApplyMaterial({ input: Group(bars), material: params.frame }),
                    ApplyMaterial({ input: Group(panes), material: params.glass }),
                ]
                if (slats.length) parts.push(ApplyMaterial({ input: Group(slats), material: params.slat }))
                return Group(parts)
            produces: MESHES
    windows:
        expression: |
            const turn = { S: 0, E: 90, N: 180, W: -90 }
            return Group(assets.openings.map(o => {
                const unit = assets.window({
                    w: o.a1 - o.a0, h: o.y1 - o.y0, leaves: o.leaves, transom: o.transom,
                    louvre: o.louvre, solid: o.solid, lining: o.lining, pitch: params.window_louvre_pitch,
                    frame: assets.frame_metal, slat: assets.slat_metal,
                    glass: assets.glass, panel: assets.door_panel,
                })
                const at = {
                    S: [o.a0, o.y0, o.at], N: [o.a1, o.y0, o.at],
                    W: [o.at, o.y0, o.a0], E: [o.at, o.y0, o.a1],
                }[o.face]
                return Transform({ input: unit, rotate: [0, turn[o.face], 0], translate: at })
            }))
        produces: MESHES

    # ── BASEMENT AND PLINTH ── stepped top: stair ledge, ground floor, upper ground floor.
    plinth:
        pipe:
          - expression: |
                const d = assets.dims, T = params.terrace_east
                const north = [[T, d.basementS], [T, d.terraceN], [d.stairW, d.terraceN], [d.stairW, d.kitchenN], [d.jogX, d.kitchenN]]
                const stair = [[d.stairW, 0], [d.stairW, d.stairS - 0.18], [d.stairE - 0.17, d.stairS - 0.18], [d.stairE - 0.17, d.recessS]]
                const G = params.ground_level, U = params.upper_ground_level
                const body = Union([
                    assets.prism({ y0: params.basement_level, y1: params.ledge_level,
                        points: [[0, 0], [d.basementE, 0], [d.basementE, d.basementS], ...north, [d.jogX, d.officeN], [0, d.officeN]] }),
                    assets.prism({ y0: params.ledge_level - 1, y1: G,
                        points: [[0, 0], ...stair, ...north, [d.jogX, d.officeN], [0, d.officeN]] }),
                    assets.prism({ y0: G - 1, y1: U,
                        points: [[34.19, 0], ...stair, ...north, [d.jogX, -6], [24.9, -6], [24.9, -params.wall], [34.19, -params.wall]] }),
                    // two steps between hall and dining room
                    assets.block({ x: [23.98, 25], y: [G - 0.5, G + (U - G) * 2 / 3], z: [-6, -params.wall] }),
                    assets.block({ x: [23.07, 24], y: [G - 0.5, G + (U - G) / 3], z: [-6, -params.wall] }),
                ])
                const garage = assets.block({
                    x: [46.4, T - params.wall], y: [params.basement_level + 0.2, U - 1], z: [d.terraceN + params.wall, d.basementS - params.wall],
                })
                const holes = assets.cutters({ openings: assets.openings, host: "base", wall: params.wall })
                return Difference([body, garage, holes])
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: concrete

    # ── GROUND FLOOR WALLS ──
    ground_walls:
        pipe:
          - expression: |
                const d = assets.dims, t = params.wall
                const y = [params.ground_level, d.slabUnder]
                const w = (x, z) => assets.block({ x, y, z })
                const E = d.livingE, N = d.officeN, K = d.kitchenN, L = d.livingN, S = d.livingS
                const walls = Union([
                    w([0, t], [N, 0]),
                    w([0, d.stairW], [-t, 0]),
                    w([0, d.jogX + t], [N, N + t]),
                    w([d.jogX, d.jogX + t], [K, N + t]),
                    w([d.jogX, d.livingX], [K, K + t]),
                    w([d.livingX - t, d.livingX], [K, L + t]),
                    w([d.livingX - t, E], [L, L + t]),
                    w([E - t, E], [L, S]),
                    w([52.13, E], [S - t, S]),
                    w([d.stairE - 0.15, 52.5], [d.recessS - 0.34, d.recessS]),
                ])
                const low = [-1, params.upper_ground_level]
                return Difference([
                    walls,
                    assets.block({ x: [34.19, 80], y: low, z: [-40, 5] }),
                    assets.block({ x: [d.jogX - 1, 34.19], y: low, z: [-40, N] }),
                    assets.block({ x: [d.jogX, 34.19], y: low, z: [-40, -6] }),
                    assets.cutters({ openings: assets.openings, host: "ground", wall: t }),
                ])
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: render_white

    # ── FIRST FLOOR WALLS ── with the beam over the stair glazing.
    upper_walls:
        pipe:
          - expression: |
                const d = assets.dims, t = params.wall
                const y = [params.first_level, params.roof_level]
                const w = (x, z) => assets.block({ x, y, z })
                const E = d.livingE, N = d.officeN, K = d.kitchenN, S = d.livingS, W = d.masterW, B = d.bedN
                const beam = [params.roof_level - 0.95, params.roof_level]
                const walls = Union([
                    w([W, W + t], [N, d.masterS]),
                    w([W, d.stairW], [d.masterS - t, d.masterS]),
                    w([d.stairW - t, d.stairW], [d.stairS - 0.16, d.masterS]),
                    w([W, d.bed2W + t], [N, N + t]),
                    w([d.bed2W, d.bed2W + t], [K, d.stairS - 0.16]),
                    w([d.bed2W, d.bed1W + t], [K, K + t]),
                    w([d.bed1W, d.bed1W + t], [B, K + t]),
                    w([d.bed1W, E], [B, B + t]),
                    w([E - t, E], [B, S]),
                    w([52.15, E], [S - t, S]),
                    w([d.stairE - 0.15, 52.5], [d.recessS - 0.34, d.recessS]),
                    assets.block({ x: [d.stairW - 0.5, 51.03], y: beam, z: [d.stairS - 0.16, -0.35] }),
                    assets.block({ x: [d.stairE - 0.15, 51.03], y: beam, z: [d.recessS - 0.1, -0.35] }),
                ])
                return Difference([
                    walls,
                    assets.cutters({ openings: assets.openings, host: "upper", wall: t }),
                    // the corner window wraps round the north-west corner
                    assets.block({ x: [W - 1, W + t + 0.05], y: [params.first_level, params.roof_level - 0.93], z: [N - 1, N + 0.6] }),
                ])
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: render_white

    # ── SLABS ──
    stairwell:
        expression: |
            const d = assets.dims
            return assets.block({ x: [39.3, d.stairE - 0.2], y: [10, 40], z: [-7.33, d.stairS - 0.2] })
        produces: MESHES
    first_slab:
        pipe:
          - expression: |
                const d = assets.dims, W = -params.west_terrace
                return Difference([
                    assets.prism({ y0: d.slabUnder, y1: params.first_level, points: [
                        [W, d.masterS], [51.03, d.masterS], [51.03, d.livingS], [d.livingE, d.livingS],
                        [d.livingE, d.bedN], [16, d.bedN], [16, -20.55], [W, -20.55],
                    ] }),
                    assets.stairwell,
                ])
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: render_white
    roof_plate:
        pipe:
          - expression: |
                const d = assets.dims, W = d.masterW - params.roof_overhang_west
                return Difference([
                    assets.prism({ y0: params.roof_level, y1: d.roofTop, points: [
                        [W, d.masterS], [52.12, d.masterS], [52.12, d.livingS], [d.livingE, d.livingS],
                        [d.livingE, d.bedN], [49.29, d.bedN], [49.29, -26.12], [34.4, -26.12],
                        [34.4, -21.19], [W, -21.19],
                    ] }),
                    assets.stairwell,
                ])
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: render_white

    # ── CHIMNEY AND TERRACE PIER ──
    masonry:
        pipe:
          - expression: |
                const d = assets.dims
                return Group([
                    assets.block({ x: [44.96, 50.04], y: [params.basement_level + 0.02, params.roof_level], z: [-30.16, -28.87] }),
                    assets.block({ x: [15.93, 17.21], y: [2.4, params.first_level + 4.5], z: [-25.54, d.officeN] }),
                ])
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: render_white

    # ── GLAZED STAIR ── a curtain wall runs between two plan points with even posts.
    curtain:
        doc: |
            Posts at even spacing between two points, with bottom and top rails and glass.
        params:
            from: [0, 0]
            to: [1, 0]
            bays: 6
            y0: 0
            y1: 10
            sill: 0.1
            head: 0.12
            ends: [true, true]
            frame: null
            glass: null
        render:
            expression: |
                const block = ({ x, y, z }) => Transform({
                    input: Box({ size: [x[1] - x[0], y[1] - y[0], z[1] - z[0]] }),
                    translate: [(x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2],
                })
                const [ax, az, bx, bz] = [params.from[0], params.from[1], params.to[0], params.to[1]]
                const n = params.bays, { y0, y1 } = { y0: params.y0, y1: params.y1 }
                const h = 0.08, frames = [], panes = []
                const alongX = Math.abs(bx - ax) > Math.abs(bz - az)
                const L = alongX ? bx - ax : bz - az
                const B = (a0, a1, c0, c1, r) => alongX
                    ? block({ x: [ax + a0, ax + a1], y: [c0, c1], z: [az - r, az + r] })
                    : block({ x: [ax - r, ax + r], y: [c0, c1], z: [az + a0, az + a1] })
                for (let i = 0; i <= n; i++) {
                    if (i === 0 && !params.ends[0] || i === n && !params.ends[1]) continue
                    frames.push(B(i * L / n - h, i * L / n + h, y0, y1, h))
                }
                for (let i = 0; i < n; i++) {
                    const a0 = i * L / n + h, a1 = (i + 1) * L / n - h
                    frames.push(B(a0, a1, y0, y0 + params.sill, 0.06), B(a0, a1, y1 - params.head, y1, 0.06))
                    panes.push(B(a0, a1, y0 + params.sill, y1 - params.head, 0.02))
                }
                return Group([
                    ApplyMaterial({ input: Group(frames), material: params.frame }),
                    ApplyMaterial({ input: Group(panes), material: params.glass }),
                ])
            produces: MESHES
    stair_glazing:
        expression: |
            const d = assets.dims
            const kit = { frame: assets.frame_metal, glass: assets.glass }
            const x0 = d.stairW + 0.01, x1 = d.stairE - 0.08, z0 = d.stairS - 0.08
            const south = (y0, y1, sill) => assets.curtain({ ...kit, from: [x0, z0], to: [x1, z0], bays: 6, y0, y1, sill })
            const east = (y0, y1, sill) => assets.curtain({ ...kit, from: [x1, d.recessS + 0.01], to: [x1, z0], bays: 2, y0, y1, sill, ends: [true, false] })
            const beam = params.roof_level - 0.95
            return Group([
                south(params.ledge_level, d.slabUnder, 0.12), east(params.ledge_level, d.slabUnder, 0.12),
                south(params.first_level, beam, 0.42), east(params.first_level, beam, 0.42),
            ])
        produces: MESHES
    lantern:
        expression: |
            const d = assets.dims
            const kit = { frame: assets.frame_metal, glass: assets.glass }
            const x0 = d.stairW + 0.01, x1 = d.stairE - 0.08, z1 = d.stairS - 0.08, z0 = d.stairN + 0.08
            const y0 = d.roofTop, y1 = params.top_level - 0.18, top = params.top_level
            const wall = (from, to, bays, ends) => assets.curtain({ ...kit, from, to, bays, y0, y1, sill: 0.1, head: 0.17, ends })
            const e = 0.12, bar = 0.16, bays = 6, s = (x1 - x0) / bays
            const rim = [
                assets.block({ x: [x0 - e, x1 + e], y: [y1, top], z: [z1 - bar / 2, z1 + e] }),
                assets.block({ x: [x0 - e, x1 + e], y: [y1, top], z: [z0 - e, z0 + bar / 2] }),
                ...[...Array(bays + 1).keys()].map(i => {
                    const a = i === 0 ? x0 - e : x0 + i * s - bar / 2
                    const b = i === bays ? x1 + e : x0 + i * s + bar / 2
                    return assets.block({ x: [a, b], y: [y1, top], z: [z0 + bar / 2, z1 - bar / 2] })
                }),
            ]
            const roofGlass = [...Array(bays).keys()].map(i => assets.block({
                x: [x0 + i * s + bar / 2, x0 + (i + 1) * s - bar / 2], y: [y1 + 0.07, y1 + 0.11], z: [z0 + bar / 2, z1 - bar / 2],
            }))
            return Group([
                wall([x0, z1], [x1, z1], bays, [true, true]), wall([x0, z0], [x1, z0], bays, [true, true]),
                wall([x0, z0], [x0, z1], 3, [false, false]), wall([x1, z0], [x1, z1], 3, [false, false]),
                ApplyMaterial({ input: Group(rim), material: assets.frame_metal }),
                ApplyMaterial({ input: Group(roofGlass), material: assets.glass }),
            ])
        produces: MESHES

    # ── STAIR ── two flights per storey, seen through the glass.
    flight:
        doc: |
            A straight flight rising toward +X from the origin, `width` deep toward +Z.
        params:
            risers: 9
            rise: 0.6
            going: 0.92
            width: 2.9
        render:
            expression: |
                const { n, r, g } = { n: params.risers, r: params.rise, g: params.going }
                const pts = [[0, 0]]
                for (let i = 1; i < n; i++) pts.push([(i - 1) * g, i * r], [i * g, i * r])
                pts.push([(n - 1) * g, (n - 1) * r - 0.5], [g * 0.8, 0])
                return Transform({
                    input: Extrude({ input: Polygon({ points: pts }), height: params.width }),
                    rotate: [-90, 0, 0],
                    translate: [0, 0, params.width],
                })
            produces: MESHES
    stairs:
        pipe:
          - expression: |
                const d = assets.dims
                const x0 = 39.3, going = 0.92, risers = 9, x1 = x0 + going * (risers - 1)
                const z0 = -7.3, z1 = d.stairS - 0.25, width = 2.9
                const storey = (low, high) => {
                    const rise = (high - low) / (2 * risers), mid = (low + high) / 2
                    const f = assets.flight({ risers, rise, going, width })
                    return [
                        Transform({ input: f, translate: [x0, low, z0] }),
                        assets.block({ x: [x1, d.stairE - 0.2], y: [mid - 0.5, mid], z: [z0, z1] }),
                        Transform({ input: Mirror({ input: f, normal: [1, 0, 0] }), translate: [x1, mid, z1 - width] }),
                    ]
                }
                return Group([...storey(params.upper_ground_level, params.first_level), ...storey(params.first_level, d.roofTop)])
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: concrete

    # ── LOUVRE SCREENS ── three panels, each shifted east of the one below.
    screen:
        doc: |
            A panel of horizontal slats between two stiles, 4 inches deep, base at z = 0.
        params:
            x: [0, 6]
            y: [0, 10]
            pitch: 0.2
        render:
            expression: |
                const block = ({ x, y, z }) => Transform({
                    input: Box({ size: [x[1] - x[0], y[1] - y[0], z[1] - z[0]] }),
                    translate: [(x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2],
                })
                const [x0, x1, y0, y1] = [params.x[0], params.x[1], params.y[0], params.y[1]]
                const n = Math.round((y1 - y0) / params.pitch), s = (y1 - y0) / n
                const first = block({ x: [x0 + 0.1, x1 - 0.1], y: [y0 + s / 2 - 0.05, y0 + s / 2 + 0.05], z: [0.03, 0.3] })
                return Group([
                    block({ x: [x0, x0 + 0.1], y: [y0, y1], z: [0, 0.33] }),
                    block({ x: [x1 - 0.1, x1], y: [y0, y1], z: [0, 0.33] }),
                    Place({ input: first, positions: [...Array(n).keys()].map(i => [0, i * s, 0]) }),
                ])
            produces: MESHES
    screens:
        pipe:
          - expression: |
                const d = assets.dims, kit = { pitch: params.screen_pitch }
                return Group([
                    assets.screen({ ...kit, x: [38.41, 44.41], y: [params.ledge_level, d.slabUnder] }),
                    assets.screen({ ...kit, x: [39.65, 45.65], y: [params.first_level, params.roof_level] }),
                    assets.screen({ ...kit, x: [41.8, 47.8], y: [d.roofTop, params.top_level - 0.22] }),
                ])
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: slat_metal

    # ── RAILINGS ── a handrail pipe over horizontal bars, along a plan path.
    railing:
        doc: |
            A railing along [x, z] points standing on level `base`; `height`, `bars` and the
            bar levels are measured from `level`.
        params:
            path: [[0, 0], [5, 0]]
            level: 0
            base: 0
            height: 3
            bars: 12
            spacing: 6
        render:
            expression: |
                const path = params.path.map(q => [q[0], q[1]])
                // one straight bar per side, lapped by its radius at the corners
                const run = (y, r, sides) => Group(path.slice(1).map(([x2, z2], i) => {
                    const [x, z] = path[i]
                    const start = i === 0 ? 0 : r, end = i === path.length - 2 ? 0 : r
                    const L = Math.hypot(x2 - x, z2 - z)
                    const bar = Cylinder({ radiusLow: r, height: L + start + end, anchor: [0.5, 0, 0.5], resolution: sides })
                    return Transform({
                        input: Transform({ input: bar, translate: [0, -start, 0] }),
                        rotate: [90, Math.atan2(x2 - x, z2 - z) * 180 / Math.PI, 0],
                        translate: [x, y, z],
                    })
                }))
                const parts = [run(params.level + params.height, 0.085, 16)]
                const low = 0.46, high = 2.32
                for (let i = 0; i < params.bars; i++) {
                    const y = params.level + low + (high - low) * i / (params.bars - 1)
                    if (y - 0.05 > params.base) parts.push(run(y, 0.048, 8))
                }
                // slim posts at the corners and between them
                const top = params.level + params.height - 0.04
                const post = Cylinder({ radiusLow: 0.04, height: top - params.base, anchor: [0.5, 0, 0.5], resolution: 10 })
                const spots = []
                path.forEach(([x, z], i) => {
                    if (i === path.length - 1) return
                    const [x2, z2] = path[i + 1]
                    const L = Math.hypot(x2 - x, z2 - z), n = Math.ceil(L / params.spacing)
                    const inset = 0.12
                    for (let k = i === 0 ? 0 : 1; k <= n; k++) {
                        let a = k * L / n
                        if (i === 0 && k === 0) a = inset
                        if (i === path.length - 2 && k === n) a = L - inset
                        spots.push([x + (x2 - x) * a / L, params.base, z + (z2 - z) * a / L])
                    }
                })
                parts.push(Place({ input: post, positions: spots }))
                return Group(parts)
            produces: MESHES
    railings:
        pipe:
          - expression: |
                const d = assets.dims
                const kit = { height: params.rail_height, bars: params.rail_bars, spacing: params.post_spacing }
                const rail = (level, base, path) => assets.railing({ ...kit, level, base, path })
                const G = params.upper_ground_level, F = params.first_level, R = params.roof_level
                const W = 0.05 - params.west_terrace, S = d.masterS - 0.05, E = params.terrace_east - 0.33, N = -29.15
                return Group([
                    // ground floor terrace, interrupted by the chimney
                    rail(G, G, [[37, d.kitchenN], [37, N], [44.96, N]]),
                    rail(G, G, [[50.04, N], [E, N], [E, -5.67], [d.livingE, -5.67]]),
                    // first floor: west terrace, north terrace
                    rail(F, F, [[d.masterW, S], [W, S], [W, -20.5], [15.93, -20.5]]),
                    rail(F, F, [[16.07, -25.54], [16.07, -29.62], [44.96, -29.62]]),
                    // roof terrace, tied to the lantern
                    rail(R, d.roofTop, [[d.stairW - 0.07, -1.1], [22.27, -1.1], [22.27, -19.6], [50.13, -19.6], [50.13, d.stairN]]),
                ])
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: frame_metal

    # ── RAMP, PATIO, RETAINING WALLS ──
    site:
        expression: |
            const d = assets.dims
            const foot = d.rampFoot, thick = params.patio_level - d.footing
            const street = -14.9, head = foot + params.patio_level / (params.ramp_slope / 100)
            const n = d.rampN, s = n + params.ramp_width, w = params.retaining_wall, top = params.retaining_top
            const east = foot - 0.33 + params.patio_width
            return { foot, thick, street, head, n, s, w, top, east, bottom: d.footing }
    paving:
        pipe:
          - expression: |
                const d = assets.dims, q = assets.site
                return Group([
                    assets.profile({ z0: q.n, z1: q.s, points: [
                        [q.street, 0], [q.head, 0], [q.foot, params.patio_level],
                        [q.foot, q.bottom], [q.head, -q.thick], [q.street, -q.thick],
                    ] }),
                    assets.prism({ y0: q.bottom, y1: params.patio_level, points: [
                        [q.foot, q.n], [d.basementE, q.n], [d.basementE, d.basementS], [q.east, d.basementS],
                        [q.east, q.s], [q.foot, q.s],
                    ] }),
                ])
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: pavers
    retaining_walls:
        pipe:
          - expression: |
                const d = assets.dims, q = assets.site
                // the walls along the ramp are founded level with its underside
                const along = (x1, z0, z1) => assets.profile({ z0, z1, points: [
                    [q.street, q.top], [x1, q.top], [x1, q.bottom], [q.foot, q.bottom],
                    [q.head, -q.thick], [q.street, -q.thick],
                ] })
                const y = [q.bottom, q.top]
                return Union([
                    along(d.basementE, q.n - q.w, q.n),
                    along(q.east + q.w, q.s, q.s + q.w),
                    assets.block({ x: [d.basementE - q.w, d.basementE], y, z: [0, q.n] }),
                    assets.block({ x: [q.east, q.east + q.w], y, z: [d.basementS - q.w, q.s + q.w] }),
                    assets.block({ x: [params.terrace_east, q.east + q.w], y: [q.bottom, 1.32], z: [d.basementS - q.w, d.basementS] }),
                ])
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: concrete

render:
    pipe:
      - group:
          - part: basement_and_plinth
            input:
                asset: plinth
          - part: ground_floor_walls
            input:
                asset: ground_walls
          - part: first_floor_walls
            input:
                asset: upper_walls
          - part: first_floor_slab
            input:
                asset: first_slab
          - part: roof_slab
            input:
                asset: roof_plate
          - part: chimney_and_pier
            input:
                asset: masonry
          - part: windows_and_doors
            input:
                asset: windows
          - part: stair_glazing
            input:
                asset: stair_glazing
          - part: roof_lantern
            input:
                asset: lantern
          - part: stairs
            input:
                asset: stairs
          - part: louvre_screens
            input:
                asset: screens
          - part: railings
            input:
                asset: railings
          - part: ramp_and_patio
            input:
                asset: paving
          - part: retaining_walls
            input:
                asset: retaining_walls
        # feet to meters
      - op: Transform
        with:
            scale: [0.3048, 0.3048, 0.3048]
