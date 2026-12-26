moon: "1.0"
doc: |
    Three-level flat-roofed house with a sunken garage patio, a 14 % entrance ramp and
    railed terraces, taken from the plan and elevation sheets.
    Everything is modelled in feet, as dimensioned on the sheets: x = 0 is the west face
    and z = 0 the south face of the ground floor, y = 0 the street level.
    The last step converts to metres. Y is up and the south front faces +Z.
params:
    # ── Levels ──
    basement_level:
        default: -8.8333
        doc: Basement floor level (-8'10").
        unit: ft
    slab_bottom:
        default: -9.5
        doc: Underside of the basement and patio slab, 14'6" below the upper ground floor.
        unit: ft
    stair_base:
        default: 1.95
        doc: Top of the basement under the stair glazing.
        unit: ft
    ground_level:
        default: 3
        unit: ft
    upper_ground_level:
        default: 5
        unit: ft
    first_level:
        default: 16
        unit: ft
    roof_level:
        default: 27
        doc: Underside of the roof slab (the ROOF LEVEL line).
        unit: ft
    top_level:
        default: 34.25
        doc: Top of the glazed stair head (34'3").
        unit: ft
    floor_slab:
        default: 0.92
        doc: Thickness of the first floor slab.
        unit: ft
    roof_slab:
        default: 1
        doc: Thickness of the roof slab.
        unit: ft
    # ── Walls and overhangs ──
    wall:
        default: 1.33
        doc: Thickness of the outer walls.
        unit: ft
    house_length:
        default: 69.9
        unit: ft
    terrace_overhang:
        default: 5
        doc: Projection of the first floor slab beyond the west wall.
        unit: ft
    master_setback:
        default: 7.3
        doc: Distance of the upper west wall from the lower one.
        unit: ft
    roof_overhang:
        default: 4.75
        doc: Projection of the roof beyond the upper west wall (4'9").
        unit: ft
    upper_projection:
        default: 2.28
        doc: Projection of the upper floor beyond the south wall.
        unit: ft
    # ── Ramp and patio ──
    ramp_width:
        default: 10
        unit: ft
    ramp_top_x:
        default: -12.83
        doc: Where the ramp starts to fall from street level.
        unit: ft
    lot_limit_x:
        default: -14.97
        unit: ft
    patio_end_x:
        default: 79.7
        doc: Inner face of the east patio wall.
        unit: ft
    retaining_wall:
        default: 0.67
        doc: Thickness of the retaining walls (8").
        unit: ft
    retaining_top:
        default: 0.3
        doc: Top level of the retaining walls.
        unit: ft
    # ── Joinery, railings, louvers ──
    frame_width:
        default: 0.1
        unit: ft
    handrail_height:
        default: 3
        doc: Height of the handrail axis above the floor level.
        unit: ft
    handrail_diameter:
        default: 0.17
        unit: ft
    rail_rods:
        default: 12
        doc: Number of horizontal rods in a terrace railing.
    rail_pitch:
        default: 0.168
        unit: ft
    rod_diameter:
        default: 0.085
        unit: ft
    screen_pitch:
        default: 0.197
        doc: Vertical spacing of the slats in the stair sun screens.
        unit: ft
    louver_pitch:
        default: 0.232
        doc: Vertical spacing of the window louvers.
        unit: ft
    feet_to_metres:
        default: 0.3048

assets:
    # ── MATERIALS ──
    stucco:
        op: Material
        with:
            color: [0.9, 0.89, 0.86, 1]
            roughness: 0.85
    concrete:
        op: Material
        with:
            color: [0.62, 0.61, 0.58, 1]
            roughness: 0.9
    pavers:
        op: Material
        with:
            color: [0.5, 0.52, 0.44, 1]
            roughness: 0.95
    aluminium:
        op: Material
        with:
            color: [0.1, 0.105, 0.115, 1]
            roughness: 0.45
            metallic: 0.5
    louver_metal:
        op: Material
        with:
            color: [0.42, 0.43, 0.44, 1]
            roughness: 0.5
            metallic: 0.5
    steel:
        op: Material
        with:
            color: [0.55, 0.56, 0.58, 1]
            roughness: 0.35
            metallic: 0.8
    glass:
        op: Material
        with:
            color: [0.16, 0.23, 0.28, 1]
            roughness: 0.08
    door_paint:
        op: Material
        with:
            color: [0.36, 0.37, 0.38, 1]
            roughness: 0.6

    # ── SHARED MEASUREMENTS ──
    dims:
        expression: |
            return {
                ceiling: params.first_level - params.floor_slab,      // underside of the first floor slab
                roofTop: params.roof_level + params.roof_slab,
                patioTop: params.basement_level - 0.04,          // patio is 1/2" below the garage
                east: params.house_length,
                // north faces, stepping back from east to west
                n1: -20.46, n2: -25.5, n3: -30,
                // stair recess in the south front
                stairW: 36.7, stairE: 50.24, stairS: -1.18, stairN: -5.39,
                bayE: 52.13, bayS: -4.38,                   // south-east bay
                basementE: 51.35,                           // basement wall beside the patio
                garageS: -5.39,
                terraceE: 75.37, terraceN: -29.5, terraceW: 36.6,
                rampN: 5.43,                                // ramp side of the planter wall
            }

    # One row per opening. dir: side it faces; plane: wall face; a0..a1: extent along the
    # wall; y0..y1: sill and head; cols: panels; transom: height of the crossbar (0 = none);
    # louver: row with slats; cut0: extra cut before a0 (corner window); leaf: glass or solid.
    openings:
        expression: |
            const d = assets.dims
            const G = params.upper_ground_level, F = params.first_level, C = d.ceiling
            const row = (dir, plane, a0, a1, y0, y1, cols, more) => ({
                dir, plane, a0, a1, y0, y1, cols,
                transom: 0, louver: "none", cut0: 0, leaf: "glass", ...(more ?? {}),
            })
            const south = params.upper_projection, west = params.master_setback
            return [
                // south
                row("S", 0, 9.78, 33.87, G, 11.05, 4, { transom: 8.5, louver: "bottom" }),
                row("S", d.bayS, 56.27, 64.3, 7.96, C, 2),
                row("S", d.bayS, 56.27, 64.3, 17.96, 24, 2),
                row("S", d.garageS, 52.13, 70.1, params.basement_level, -0.82, 1, { leaf: "solid" }),
                // west
                row("W", 0, -19.11, -6.13, params.ground_level, C, 4, { transom: 11.05, louver: "top" }),
                row("W", 0, -5.42, -1.35, params.ground_level, C, 1, { transom: 11.05, louver: "top" }),
                row("W", west, -19.96, -9.98, F, 26.1, 2, { cut0: 0.6 }),
                row("W", 50.04, -28.52, -25.55, F, 23, 1, { leaf: "solid" }),
                row("W", 34.63, -23.82, -20.76, F, 23, 1, { leaf: "solid" }),
                // north
                row("N", d.n1, 7.92, 14, G, 11.03, 2),
                row("N", d.n2, 26.7, 48.73, G, C, 4),
                row("N", -22.02, 56.25, 64.31, G, C, 2),
                row("N", d.n1, west, 15.65, F, 26.1, 2),
                row("N", d.n1, 24.09, 32.15, F, 26.1, 2),
                row("N", d.n2, 39.25, 47.28, F, 26.1, 2),
                row("N", d.n3, 56.25, 64.31, 17.96, 24.01, 2),
                row("N", d.terraceN, 58.18, 62.26, -5.2, 0.87, 1, { leaf: "solid" }),
                // east
                row("E", d.basementE, -4.42, -1.63, params.basement_level, params.basement_level + 7, 1, { leaf: "solid" }),
            ]

    # ── BUILDING BLOCKS ──
    prism:
        doc: |
            A plan outline, given as [x, z] points, raised from one level to another.
        params:
            outline: [[0, 0], [1, 0], [1, 1]]
            from: 0
            to: 1
            inset: 0
        render:
            pipe:
              - op: Polygon
                with:
                    points:
                        param: outline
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
                            params.to - params.from
              - op: Transform
                with:
                    translate:
                        expression: |
                            [0, params.from, 0]
    block:
        doc: |
            An axis-aligned block given by its two opposite corners.
        params:
            lo: [0, 0, 0]
            hi: [1, 1, 1]
        render:
            op: Transform
            with:
                translate:
                    param: lo
            input:
                op: Box
                with:
                    size:
                        expression: |
                            [0, 1, 2].map(i => params.hi[i] - params.lo[i])
                    anchor: [0, 0, 0]
    profile_z:
        doc: |
            A side profile, given as [x, y] points, extruded between two z positions.
        params:
            outline: [[0, 0], [1, 0], [1, 1]]
            from: 0
            to: 1
        render:
            pipe:
              - op: Polygon
                with:
                    points:
                        param: outline
              - op: Extrude
                with:
                    height:
                        expression: |
                            params.to - params.from
              - op: Transform
                with:
                    rotate: [-90, 0, 0]
                    translate:
                        expression: |
                            [0, 0, params.to]
    flat_shaded:
        doc: |
            The same solid with one normal per triangle, so flat walls stay flat in shading.
        params:
            item:
                default:
                    empty: MESHES
        render:
            expression: |
                const flat = (mesh) => {
                    const n = mesh.triangles.shape[0]
                    const indices = Reshape({ input: mesh.triangles, newShape: [n * 3] })
                    const vertices = Gather({ input: mesh.vertices, indices })
                    const corners = Reshape({ input: vertices, newShape: [n, 3, 3] })
                    const [a, b, c] = Split({ input: corners, axis: 1 })
                    const [ux, uy, uz] = Split({ input: b - a, axis: 1 })
                    const [vx, vy, vz] = Split({ input: c - a, axis: 1 })
                    const cross = StackAxis({ input: [uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx], axis: 1 })
                    const length = Reshape({ input: Norm({ input: cross, axis: 1 }), newShape: [n, 1] })
                    // zero-area slivers left by the booleans get an upward normal
                    const isFlat = Step({ input: length, edge: 1e-7 })
                    const normal = cross / (length + 1 - isFlat) * isFlat + (1 - isFlat) * Data([[0, 1, 0]])
                    const normals = Gather({ input: normal, indices: Floor(Range({ count: n * 3 }) / 3 + 1e-6) })
                    const triangles = Reshape({ input: Range({ count: n * 3 }), newShape: [n, 3] })
                    return { vertices, triangles, normals }
                }
                return { meshes: params.item.meshes.map(flat) }
            produces: MESHES
    on_wall:
        doc: |
            Poses a part built facing +Z, with its lower left corner at the origin, on a wall.
        params:
            item:
                default:
                    empty: MESHES
            dir: S
            plane: 0
            a0: 0
            a1: 1
            y: 0
        render:
            op: Transform
            with:
                rotate:
                    expression: |
                        [0, { S: 0, N: 180, W: -90, E: 90 }[params.dir], 0]
                translate:
                    expression: |
                        const dir = params.dir, plane = params.plane, a0 = params.a0, a1 = params.a1, y = params.y
                        return { S: [a0, y, plane], N: [a1, y, plane], W: [plane, y, a0], E: [plane, y, a1] }[dir]
            input:
                param: item

    # ── WALLS AND SLABS ──
    basement_outline:
        expression: |
            const d = assets.dims
            return [[0, 0], [d.basementE, 0], [d.basementE, d.garageS], [d.terraceE, d.garageS],
                [d.terraceE, d.terraceN], [d.terraceW, d.terraceN], [d.terraceW, d.n2],
                [15.95, d.n2], [15.95, d.n1], [0, d.n1]]
    ground_outline:
        expression: |
            const d = assets.dims
            return [[0, 0], [d.stairW, 0], [d.stairW, d.stairS], [d.stairE, d.stairS],
                [d.stairE, d.stairN], [d.bayE, d.stairN], [d.bayE, d.bayS], [d.east, d.bayS],
                [d.east, -22.02], [51.4, -22.02], [51.4, d.n2], [15.95, d.n2], [15.95, d.n1], [0, d.n1]]
    upper_outline:
        expression: |
            const d = assets.dims, w = params.master_setback, s = params.upper_projection
            return [[w, s], [d.stairW, s], [d.stairW, d.stairS], [d.stairE, d.stairS],
                [d.stairE, d.stairN], [d.bayE, d.stairN], [d.bayE, d.bayS], [d.east, d.bayS],
                [d.east, d.n3], [50.04, d.n3], [50.04, d.n2], [34.63, d.n2], [34.63, d.n1], [w, d.n1]]
    basement:
        use:
            asset: prism
        with:
            outline:
                asset: basement_outline
            from:
                param: slab_bottom
            to:
                param: stair_base
    # Garage roof carrying the ground floor terrace.
    terrace_podium:
        expression: |
            const d = assets.dims
            return assets.block({
                lo: [d.terraceW, params.stair_base, d.terraceN],
                hi: [d.terraceE, params.upper_ground_level, d.garageS],
            })
        produces: MESHES
    ground_floor:
        use:
            asset: prism
        with:
            outline:
                asset: ground_outline
            from:
                param: stair_base
            to:
                expression: |
                    assets.dims.ceiling
    first_floor_slab:
        use:
            asset: prism
        with:
            outline:
                expression: |
                    const d = assets.dims, w = -params.terrace_overhang, s = params.upper_projection
                    return [[w, s], [51.05, s], [51.05, d.bayS], [d.east, d.bayS],
                        [d.east, d.n3], [15.95, d.n3], [15.95, -20.62], [w, -20.62]]
            from:
                expression: |
                    assets.dims.ceiling
            to:
                param: first_level
    upper_floor:
        use:
            asset: prism
        with:
            outline:
                asset: upper_outline
            from:
                param: first_level
            to:
                param: roof_level
    roof:
        use:
            asset: prism
        with:
            outline:
                expression: |
                    const d = assets.dims, s = params.upper_projection
                    const w = params.master_setback - params.roof_overhang
                    return [[w, s], [d.bayE, s], [d.bayE, d.bayS], [d.east, d.bayS], [d.east, d.n3],
                        [49.3, d.n3], [49.3, -26.19], [34.42, -26.19], [34.42, -21.21], [w, -21.21]]
            from:
                param: roof_level
            to:
                expression: |
                    assets.dims.roofTop
    # Beam under the roof around the head of the stair glazing.
    stair_header:
        expression: |
            const d = assets.dims
            return assets.block({ lo: [d.stairW, 26.08, d.stairN], hi: [51.05, params.roof_level, -0.36] })
        produces: MESHES
    # Stub of the upper ground floor slab at the outer corner of the stair glazing.
    stair_ledge:
        expression: |
            const d = assets.dims, y = params.upper_ground_level
            return assets.block({ lo: [d.stairE - 0.1, y - 0.92, d.stairS - 0.1], hi: [51.05, y, -0.36] })
        produces: MESHES
    # Short wall between the stair glazing and the south-east bay, above the patio.
    stair_return:
        expression: |
            const d = assets.dims
            return assets.block({
                lo: [d.stairE, params.stair_base, d.stairN - 0.2],
                hi: [d.bayE, params.upper_ground_level, d.stairN + 0.12],
            })
        produces: MESHES
    chimney:
        use:
            asset: block
        with:
            lo:
                expression: |
                    [44.98, params.slab_bottom, -30.18]
            hi:
                expression: |
                    [50.06, params.roof_level, -28.88]
    # Wall between the two north terraces, rising above the first floor.
    west_fin:
        expression: |
            assets.block({ lo: [15.92, params.stair_base, -25.54], hi: [17.2, 20.5, assets.dims.n1] })
        produces: MESHES

    # ── OPENINGS ──
    opening_cutters:
        expression: |
            const depth = params.wall + 0.3
            return Group(assets.openings.map(o => {
                const cut = o.leaf === "solid" ? 0.4 : depth
                const w = o.a1 - o.a0 + o.cut0
                return assets.on_wall({
                    item: Box({ size: [w, o.y1 - o.y0, cut + 0.5], anchor: [0, 0, cut / (cut + 0.5)] }),
                    dir: o.dir, plane: o.plane, a0: o.a0 - o.cut0, a1: o.a1, y: o.y0,
                })
            }))
        produces: MESHES
    # Clears the south and east walls where the stair is glazed.
    stair_cutter:
        expression: |
            const d = assets.dims
            const cut = (y0, y1) => assets.block({
                lo: [d.stairW, y0, d.stairN], hi: [d.stairE + 0.01, y1, d.stairS + 0.01],
            })
            return Group([cut(params.stair_base, d.ceiling), cut(params.first_level, 26.08)])
        produces: MESHES
    # The south-east bay oversails the garage wall above the upper ground floor level.
    bay_undercut:
        expression: |
            const d = assets.dims
            return assets.block({
                lo: [d.bayE, params.stair_base - 0.01, d.garageS],
                hi: [d.east + 1, params.upper_ground_level, d.bayS + 1],
            })
        produces: MESHES
    # Interior voids of the two glazed floors, so that the walls have their real thickness.
    rooms:
        expression: |
            const d = assets.dims, step = 34.2
            const room = (outline, from, to) => assets.prism({ outline, from, to, inset: params.wall })
            const low = Intersection([
                room(assets.ground_outline, params.ground_level, params.upper_ground_level + 0.1),
                assets.block({ lo: [-1, 0, -40], hi: [step, 10, 5] }),
            ])
            return Group([
                low,
                room(assets.ground_outline, params.upper_ground_level, d.ceiling),
                room(assets.upper_outline, params.first_level, params.roof_level),
            ])
        produces: MESHES
    house_solid:
        op: Difference
        input:
          items:
            - op: Union
              input:
                items:
                  - asset: basement
                  - asset: terrace_podium
                  - asset: ground_floor
                  - asset: first_floor_slab
                  - asset: upper_floor
                  - asset: roof
                  - asset: chimney
                  - asset: west_fin
            - asset: rooms
            - asset: opening_cutters
            - asset: stair_cutter
            - asset: bay_undercut
    house_body:
        pipe:
          - use:
                asset: flat_shaded
            with:
                item:
                    asset: house_solid
          - op: ApplyMaterial
            with:
                material:
                    asset: stucco
          - part: house_body
    stair_trims:
        pipe:
          - group:
              - asset: stair_header
              - asset: stair_ledge
              - asset: stair_return
          - op: ApplyMaterial
            with:
                material:
                    asset: stucco
          - part: stair_trim

    # ── WINDOWS AND DOORS ──
    window:
        doc: |
            Framed window or door filling an opening of w by h; wall face at z = 0.
        params:
            w: 8
            h: 6
            cols: 2
            transom: 0
            louver: none
            leaf: glass
            t: 0.1
            pitch: 0.232
            frame:
                default:
                    op: Material
                    with:
                        color: [0.5, 0.5, 0.5, 1]
            pane:
                default:
                    op: Material
                    with:
                        color: [0.5, 0.5, 0.5, 1]
            slat:
                default:
                    op: Material
                    with:
                        color: [0.5, 0.5, 0.5, 1]
            door:
                default:
                    op: Material
                    with:
                        color: [0.5, 0.5, 0.5, 1]
        assets:
            border:
                doc: |
                    Rectangular frame in the XY plane, lower left corner at the origin, front at z = 0.
                params:
                    w: 3
                    h: 3
                    t: 0.1
                    depth: 0.15
                render:
                    expression: |
                        const w = params.w, h = params.h, t = params.t, depth = params.depth
                        return Difference([
                            Box({ size: [w, h, depth], anchor: [0, 0, 1] }),
                            Transform({
                                input: Box({ size: [w - 2 * t, h - 2 * t, depth + 0.2], anchor: [0, 0, 1] }),
                                translate: [t, t, 0.1],
                            }),
                        ])
                    produces: MESHES
        render:
            expression: |
                const w = params.w, h = params.h, cols = params.cols, transom = params.transom, louver = params.louver, leaf = params.leaf, t = params.t, pitch = params.pitch
                const move = (input, x, y, z) => Transform({ input, translate: [x, y, z] })
                const slab = (sx, sy, sz, x, y, z) =>
                    move(Box({ size: [sx, sy, sz], anchor: [0, 0, 1] }), x, y, z)
                const paint = (input, material) => ApplyMaterial({ input, material })
                const metal = [move(assets.border({ w, h, t, depth: leaf === "solid" ? 0.3 : 0.45 }), 0, 0, -0.05)]
                if (leaf === "solid")
                    return Group([paint(Group(metal), params.frame),
                        paint(slab(w - 2 * t, h - 2 * t, 0.12, t, t, -0.18), params.door)])
                const rows = transom > 0
                    ? [[t, transom - t, "bottom"], [transom + t, h - t, "top"]]
                    : [[t, h - t, "all"]]
                if (transom > 0) metal.push(slab(w - 2 * t, 2 * t, 0.45, t, transom - t, -0.05))
                const cw = (w - 2 * t) / cols
                const panes = [], slats = []
                for (const [y0, y1, name] of rows) {
                    for (let i = 0; i < cols; i++) {
                        const inner = cols === 4 ? i === 1 || i === 2 : i % 2 === 1
                        const x = t + i * cw, z = inner ? -0.27 : -0.12, sh = y1 - y0
                        metal.push(move(assets.border({ w: cw, h: sh, t, depth: 0.14 }), x, y0, z))
                        panes.push(slab(cw - 2 * t, sh - 2 * t, 0.04, x + t, y0 + t, z - 0.06))
                        if (louver === name) {
                            const count = Math.floor((sh - 2 * t) / pitch)
                            const first = y0 + t + (sh - 2 * t - (count - 1) * pitch) / 2 - 0.05
                            for (let k = 0; k < count; k++)
                                slats.push(slab(cw - 2 * t, 0.1, 0.09, x + t, first + k * pitch, z + 0.02))
                        }
                    }
                }
                const parts = [paint(Group(metal), params.frame), paint(Group(panes), params.pane)]
                if (slats.length) parts.push(paint(Group(slats), params.slat))
                return Group(parts)
            produces: MESHES
    windows:
        part: windows_and_doors
        input:
            expression: |
                Group(assets.openings.map(o => assets.on_wall({
                    item: assets.window({
                        w: o.a1 - o.a0, h: o.y1 - o.y0, cols: o.cols,
                        transom: o.transom > 0 ? o.transom - o.y0 : 0,
                        louver: o.louver, leaf: o.leaf, t: params.frame_width, pitch: params.louver_pitch,
                        frame: assets.aluminium, pane: assets.glass, slat: assets.louver_metal, door: assets.door_paint,
                    }),
                    dir: o.dir, plane: o.plane, a0: o.a0, a1: o.a1, y: o.y0,
                })))
            produces: MESHES

    # ── STAIR GLAZING ──
    glazing:
        doc: |
            Row of glass panes between square posts, outer face at z = 0, posts on the bay
            lines from number first to number last.
        params:
            length: 10
            h: 10
            bays: 4
            first: 0
            last: 4
            post: 0.17
            frame:
                default:
                    op: Material
                    with:
                        color: [0.5, 0.5, 0.5, 1]
            pane:
                default:
                    op: Material
                    with:
                        color: [0.5, 0.5, 0.5, 1]
        render:
            expression: |
                const length = params.length, h = params.h, bays = params.bays, first = params.first, last = params.last, post = params.post
                const step = length / bays
                const box = (sx, sy, sz, x, y, z) => Transform({
                    input: Box({ size: [sx, sy, sz], anchor: [0.5, 0, 0.5] }), translate: [x, y, z],
                })
                const metal = Range({ count: last - first + 1 }).map(i =>
                    box(post, h, post, (first + i) * step, 0, -post / 2))
                metal.push(box(length - post, 0.12, 0.12, length / 2, 0, -post / 2))
                metal.push(box(length - post, 0.12, 0.12, length / 2, h - 0.12, -post / 2))
                return Group([
                    ApplyMaterial({ input: Group(metal), material: params.frame }),
                    ApplyMaterial({
                        input: box(length - post, h - 0.24, 0.05, length / 2, 0.12, -post / 2),
                        material: params.pane,
                    }),
                ])
            produces: MESHES
    stair_glazing:
        part: stair_glazing
        input:
            expression: |
                const d = assets.dims, post = 0.17
                const x0 = d.stairW + 0.02, x1 = d.stairE - post / 2, len = x1 - x0
                const mats = { frame: assets.aluminium, pane: assets.glass }
                const bay = 2.08, zs = d.stairS - post / 2
                const side = (dir, y, h, bays, last) => assets.on_wall({
                    item: assets.glazing({ ...mats, length: bays * bay, h, bays, first: 0, last }),
                    dir, plane: dir === "E" ? d.stairE : x0 - post / 2,
                    a0: zs - bays * bay, a1: zs, y,
                })
                const front = (y, h) => assets.on_wall({
                    item: assets.glazing({ ...mats, length: len, h, bays: 6, first: 0, last: 5 }),
                    dir: "S", plane: d.stairS, a0: x0, a1: x1, y,
                })
                const depth = 3 * bay, zn = zs - depth
                const headTop = 33.98
                // ground floor, first floor, stair head above the roof
                return Group([
                    front(params.stair_base, d.ceiling - params.stair_base),
                    side("E", params.stair_base, d.ceiling - params.stair_base, 2, 1),
                    front(params.first_level + 0.25, 26.08 - params.first_level - 0.25),
                    side("E", params.first_level + 0.25, 26.08 - params.first_level - 0.25, 2, 1),
                    front(d.roofTop, headTop - d.roofTop),
                    side("E", d.roofTop, headTop - d.roofTop, 3, 2),
                    side("W", d.roofTop, headTop - d.roofTop, 3, 2),
                    assets.on_wall({
                        item: assets.glazing({ ...mats, length: len, h: headTop - d.roofTop, bays: 6, first: 0, last: 5 }),
                        dir: "N", plane: zn - post / 2, a0: x0, a1: x1, y: d.roofTop,
                    }),
                ])
            produces: MESHES
    # Low curb that lifts the first floor stair glazing off the slab.
    stair_curb:
        expression: |
            const d = assets.dims, y = params.first_level
            const bar = (lo, hi) => assets.block({ lo, hi })
            return ApplyMaterial({
                input: assets.flat_shaded({ item: Union([
                    bar([d.stairW, y, d.stairS - 0.15], [d.stairE - 0.02, y + 0.25, d.stairS - 0.02]),
                    bar([d.stairE - 0.15, y, d.stairN], [d.stairE - 0.02, y + 0.25, d.stairS - 0.02]),
                ]) }),
                material: assets.aluminium,
            })
        produces: MESHES
    stair_head_roof:
        part: stair_head_roof
        input:
            expression: |
                const d = assets.dims, y0 = 33.98
                const x0 = d.stairW - 0.03, x1 = d.stairE - 0.04, z1 = d.stairS - 0.04, z0 = z1 - 6.33
                const outer = assets.block({ lo: [x0, y0, z0], hi: [x1, params.top_level, z1] })
                const hole = assets.block({ lo: [x0 + 0.17, y0 - 1, z0 + 0.17], hi: [x1 - 0.17, 40, z1 - 0.17] })
                return Group([
                    ApplyMaterial({ input: Difference([outer, hole]), material: assets.aluminium }),
                    ApplyMaterial({
                        input: assets.block({ lo: [x0 + 0.17, y0 + 0.1, z0 + 0.17], hi: [x1 - 0.17, y0 + 0.2, z1 - 0.17] }),
                        material: assets.glass,
                    }),
                ])
            produces: MESHES

    # ── SUN SCREENS ──
    sun_screen:
        doc: |
            Louvered panel between two stiles, back face at z = 0.
        params:
            w: 6
            h: 12
            pitch: 0.197
            depth: 0.33
        render:
            expression: |
                const w = params.w, h = params.h, pitch = params.pitch, depth = params.depth
                const stile = Box({ size: [0.12, h, depth], anchor: [0, 0, 0] })
                const count = Math.floor(h / pitch)
                const slat = Box({ size: [w - 0.24, 0.085, depth - 0.06], anchor: [0, 0.5, 0] })
                const ys = Range({ count }).map(i => [0.12, h / 2 + (i - (count - 1) / 2) * pitch, 0.03])
                return Group([
                    stile, Transform({ input: stile, translate: [w - 0.12, 0, 0] }),
                    Place({ input: slat, positions: ys }),
                ])
            produces: MESHES
    sun_screens:
        pipe:
          - expression: |
                const d = assets.dims
                const screen = (x0, x1, y0, y1) => Transform({
                    input: assets.sun_screen({ w: x1 - x0, h: y1 - y0, pitch: params.screen_pitch }),
                    translate: [x0, y0, 0],
                })
                return Group([
                    screen(38.36, 44.44, params.stair_base, d.ceiling),
                    screen(39.62, 45.77, params.first_level, params.roof_level),
                    screen(41.8, 48.04, d.roofTop, 33.97),
                ])
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: louver_metal
          - part: sun_screen

    # ── RAILINGS ──
    railing:
        doc: |
            Handrail and closely spaced horizontal rods along a line of [x, z] points.
        params:
            line: [[0, 0], [5, 0]]
            level: 0
            from_rod: 0
            rods: 12
            pitch: 0.168
            rod: 0.085
            handrail: 0.17
            height: 3
        assets:
            bar:
                doc: |
                    Round bar along the line at height 0: straight lengths with ball corners.
                params:
                    line: [[0, 0], [5, 0]]
                    radius: 0.05
                    sides: 12
                render:
                    expression: |
                        const section = Circle({ radius: params.radius, resolution: params.sides })
                        const at = ([x, z]) => [x, 0, z]
                        const ball = Sphere({ radius: params.radius, resolution: params.sides })
                        const n = params.line.length
                        return Group([
                            ...params.line.slice(1).map((end, i) =>
                                Sweep({ input: section, path: [at(params.line[i]), at(end)] })),
                            ...params.line.slice(1, n - 1).map(corner =>
                                Transform({ input: ball, translate: at(corner) })),
                        ])
                    produces: MESHES
            top:
                op: Transform
                with:
                    translate:
                        expression: |
                            [0, params.level + params.height, 0]
                input:
                    use:
                        asset: bar
                    with:
                        line:
                            param: line
                        radius:
                            expression: |
                                params.handrail / 2
                        sides: 16
            rods_group:
                op: Place
                with:
                    positions:
                        expression: |
                            Range({ count: params.rods - params.from_rod }).map(i =>
                                [0, params.level + 0.494 + (i + params.from_rod) * params.pitch, 0])
                input:
                    use:
                        asset: bar
                    with:
                        line:
                            param: line
                        radius:
                            expression: |
                                params.rod / 2
                        sides: 10
        render:
            group:
              - asset: top
              - asset: rods_group
    railings:
        pipe:
          - expression: |
                const d = assets.dims, w = -params.terrace_overhang
                const s = params.upper_projection - 0.04
                const rail = (level, line, from_rod) => assets.railing({
                    line, level, from_rod: from_rod ?? 0, rods: params.rail_rods, pitch: params.rail_pitch,
                    rod: params.rod_diameter, handrail: params.handrail_diameter, height: params.handrail_height,
                })
                return Group([
                    // ground floor terrace, both sides of the chimney
                    rail(params.upper_ground_level, [[36.98, d.n2], [36.98, -29.17], [75.04, -29.17],
                        [75.04, -5.7], [d.east, -5.7]]),
                    // first floor: west terrace, then north terrace up to the chimney
                    rail(params.first_level, [[params.master_setback, s], [w, s], [w, -20.62], [15.94, -20.62]]),
                    rail(params.first_level, [[16.02, -25.5], [16.02, -29.64], [45, -29.64]]),
                    // roof terrace: the roof top is one slab above its level, which hides the lowest rods
                    rail(params.roof_level, [[d.stairW, -1.27], [22.33, -1.27], [22.33, -19.63],
                        [50.12, -19.63], [50.12, -7.5]], 3),
                ])
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: steel
          - part: railing

    # ── RAMP, PATIO, RETAINING WALLS ──
    ramp:
        pipe:
          - expression: |
                const d = assets.dims, t = d.patioTop - params.slab_bottom
                const foot = d.basementE - params.retaining_wall
                return assets.profile_z({
                    outline: [[params.lot_limit_x, 0], [params.ramp_top_x, 0], [foot, d.patioTop], [d.basementE, d.patioTop],
                        [d.basementE, params.slab_bottom], [params.ramp_top_x, -t], [params.lot_limit_x, -t]],
                    from: d.rampN, to: d.rampN + params.ramp_width,
                })
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: pavers
          - part: ramp
    patio:
        pipe:
          - expression: |
                const d = assets.dims
                return assets.block({
                    lo: [d.basementE, params.slab_bottom, d.garageS],
                    hi: [params.patio_end_x, d.patioTop, d.rampN + params.ramp_width],
                })
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: pavers
          - part: patio
    # Channel across the foot of the ramp.
    drain:
        expression: |
            const d = assets.dims, x = d.basementE - params.retaining_wall
            return ApplyMaterial({
                input: assets.block({
                    lo: [x, d.patioTop - 0.1, d.rampN], hi: [x + 0.33, d.patioTop + 0.02, d.rampN + params.ramp_width],
                }),
                material: assets.louver_metal,
            })
        produces: MESHES
    retaining_walls:
        pipe:
          - expression: |
                const d = assets.dims, t = params.retaining_wall, top = params.retaining_top
                const under = d.patioTop - params.slab_bottom, south = d.rampN + params.ramp_width, end = params.patio_end_x
                // the walls beside the ramp follow its underside
                const beside = (east, z0) => assets.profile_z({
                    outline: [[params.lot_limit_x, top], [east, top], [east, params.slab_bottom], [d.basementE, params.slab_bottom],
                        [params.ramp_top_x, -under], [params.lot_limit_x, -under]],
                    from: z0, to: z0 + t,
                })
                const north = assets.profile_z({
                    outline: [[params.lot_limit_x, top], [d.basementE, top], [d.basementE, params.slab_bottom],
                        [params.ramp_top_x, -under], [params.lot_limit_x, -under]],
                    from: d.rampN - t, to: d.rampN,
                })
                return assets.flat_shaded({ item: Union([
                    north,
                    beside(end + t, south),
                    assets.block({ lo: [d.basementE - t, params.slab_bottom, 0], hi: [d.basementE, top, d.rampN] }),
                    assets.block({ lo: [end, params.slab_bottom, d.garageS - t], hi: [end + t, top, south + t] }),
                    assets.block({ lo: [d.terraceE, params.slab_bottom, d.garageS - t], hi: [end + t, 1.3, d.garageS] }),
                ]) })
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: concrete
          - part: retaining_wall

render:
    pipe:
      - group:
          - asset: house_body
          - asset: stair_trims
          - asset: windows
          - asset: stair_glazing
          - asset: stair_curb
          - asset: stair_head_roof
          - asset: sun_screens
          - asset: railings
          - asset: ramp
          - asset: patio
          - asset: drain
          - asset: retaining_walls
        # Feet to metres, with the plan centred on the origin and street level at y = 0.
      - op: Transform
        with:
            scale:
                expression: |
                    [params.feet_to_metres, params.feet_to_metres, params.feet_to_metres]
            translate:
                expression: |
                    [-32.7 * params.feet_to_metres, 0, 7.05 * params.feet_to_metres]
