moon: "1.0"
doc: |
    A five-tier open bookcase in brown stained wood: four square posts with tapered
    feet, a moulded top, X-braced sides, five lipped shelves and a screwed-on plywood
    back in five panels. Meters, Y up, front facing +Z, standing on Y = 0.
params:
    width:
        default: 0.805
        doc: Overall width, across the top moulding.
        unit: m
        category: Size
        min: 0.5
        max: 1.4
        step: 0.005
    height:
        default: 1.905
        doc: Overall height, floor to top.
        unit: m
        category: Size
        min: 1.85
        max: 2.2
        step: 0.005
    depth:
        default: 0.335
        doc: Overall depth, back panel to front of the top moulding.
        unit: m
        category: Size
        min: 0.25
        max: 0.5
        step: 0.005
    top_overhang:
        default: 0.022
        doc: How far the top moulding stands out at the front and the sides.
        unit: m
        category: Top
        min: 0.012
        max: 0.04
        step: 0.001
    top_thickness:
        default: 0.02
        doc: Thickness of the moulded top.
        unit: m
        category: Top
        min: 0.018
        max: 0.04
        step: 0.001
    post_width:
        default: 0.04
        doc: Post size seen from the front.
        unit: m
        category: Frame
        min: 0.03
        max: 0.06
        step: 0.001
    post_depth:
        default: 0.038
        doc: Post size seen from the side.
        unit: m
        category: Frame
        min: 0.03
        max: 0.06
        step: 0.001
    foot_height:
        default: 0.052
        doc: Height of the tapered foot below the groove.
        unit: m
        category: Frame
        min: 0.03
        max: 0.055
        step: 0.001
    foot_taper:
        default: 0.0135
        doc: How much the foot narrows to the floor on its two inner sides.
        unit: m
        category: Frame
        min: 0
        max: 0.02
        step: 0.0005
    rail_height:
        default: 0.044
        doc: Height of the side rails.
        unit: m
        category: Frame
        min: 0.036
        max: 0.07
        step: 0.001
    top_rail_height:
        default: 0.03
        doc: Height of the side rails under the top.
        unit: m
        category: Frame
        min: 0.02
        max: 0.06
        step: 0.001
    front_rail_height:
        default: 0.025
        doc: Height of the front rail under the top.
        unit: m
        category: Frame
        min: 0.015
        max: 0.06
        step: 0.001
    side_inset:
        default: 0.004
        doc: Setback of the side rails and braces from the outer face of the posts.
        unit: m
        category: Frame
        min: 0.001
        max: 0.01
        step: 0.0005
    side_thickness:
        default: 0.02
        doc: Thickness of the side rails and braces.
        unit: m
        category: Frame
        min: 0.01
        max: 0.03
        step: 0.001
    brace_width:
        default: 0.02
        doc: Width of an X brace, measured along the rail it ends on.
        unit: m
        category: Frame
        min: 0.012
        max: 0.04
        step: 0.001
    bottom_shelf_top:
        default: 0.096
        doc: Height of the lowest shelf surface.
        unit: m
        category: Shelves
        min: 0.09
        max: 0.2
        step: 0.001
    shelf_pitch:
        default: 0.36
        doc: Distance from one shelf surface to the next.
        unit: m
        category: Shelves
        min: 0.28
        max: 0.4
        step: 0.005
    shelf_thickness:
        default: 0.016
        doc: Thickness of the shelf boards.
        unit: m
        category: Shelves
        min: 0.01
        max: 0.025
        step: 0.001
    lip_height:
        default: 0.035
        doc: Height of the solid lip along the front of each shelf.
        unit: m
        category: Shelves
        min: 0.026
        max: 0.06
        step: 0.001
    lip_depth:
        default: 0.023
        doc: Depth of that lip, front to back.
        unit: m
        category: Shelves
        min: 0.01
        max: 0.03
        step: 0.001
    front_setback:
        default: 0.003
        doc: Setback of the shelf lips and the front rail from the front of the posts.
        unit: m
        category: Shelves
        min: 0.0005
        max: 0.01
        step: 0.0005
    panel_thickness:
        default: 0.005
        doc: Thickness of the plywood back panels.
        unit: m
        category: Back
        min: 0.003
        max: 0.01
        step: 0.0005
    screw_diameter:
        default: 0.006
        doc: Head diameter of the screws.
        unit: m
        category: Back
        min: 0.004
        max: 0.009
        step: 0.0005
    wood_tint:
        default: [1, 1, 1, 1]
        doc: Tint over the wood of the frame, lips and top.
        kind: color
        category: Finish
    shelf_tint:
        default: [0.55, 0.51, 0.5, 1]
        doc: Tint over the wood of the shelf surfaces, which are stained darker.
        kind: color
        category: Finish
    panel_tint:
        default: [1, 1, 1, 1]
        doc: Tint over the plywood of the back.
        kind: color
        category: Finish
assets:
    # ── MEASUREMENTS ── shared by several parts. x is a half width, z runs back to front.
    dims:
        expression: |
            const hb = params.width / 2 - params.top_overhang       // outer face of the posts
            const back = -params.depth / 2                     // rear face of the posts
            const front = params.depth / 2 - params.top_overhang    // front face of the posts
            const under = params.height - params.top_thickness      // underside of the moulding
            const panelFront = back + 0.0008 + params.panel_thickness
            const tops = [0, 1, 2, 3, 4].map(i => params.bottom_shelf_top + i * params.shelf_pitch)
            const railLow = i => tops[i] - params.lip_height   // side rails share the lip's underside
            return {
                hb, back, front, under, panelFront, tops,
                postIn: hb - params.post_width,
                sideX: hb - params.side_inset - params.side_thickness / 2,
                sideIn: hb - params.side_inset - params.side_thickness,
                backZ: back + params.post_depth,
                frontZ: front - params.post_depth,
                lipFront: front - params.front_setback,
                lipBack: front - params.front_setback - params.lip_depth,
                panelHalf: hb - params.post_width * 0.65,
                panelLow: params.bottom_shelf_top - params.shelf_thickness,
                boardLow: under - 0.011,                  // underside of the board under the top
                rails: [0, 2, 3].map(railLow),
                braces: [
                    [railLow(0) + params.rail_height, railLow(2)],
                    [railLow(3) + params.rail_height, under - params.top_rail_height],
                ],
            }

    # ── TEXTURES ── computed from seeded noise. Solid wood: 2 m along the grain (u) by 0.5 m.
    grain_noise:
        import: ./parts/grain_noise.moon
    wood_layers:
        expression: |
            const f = (scale, stretch, seed, octaves) =>
                Reshape({ input: assets.grain_noise({ scale, stretch, seed, octaves }).values, newShape: [1024, 4096] })
            const broad = f(14, 24, 11, 3)
            const fibre = f(330, 32, 23, 2)
            const pore = Smoothstep({ input: f(620, 18, 37, 1), edge0: 0.7, edge1: 0.9 })
                * Smoothstep({ input: f(30, 8, 41, 2), edge0: 0.38, edge1: 0.62 })
            const ring = 0.5 + 0.5 * Sin(f(9, 20, 53, 2) * 95)
            return { broad, fibre, pore, ring }
    wood_color:
        expression: |
            const { broad, fibre, pore, ring } = assets.wood_layers
            const tone = 1 + (broad - 0.5) * 0.34 + (fibre - 0.5) * 0.2 + (ring - 0.5) * 0.07 - pore * 0.2
            const warm = (broad - 0.5) * 0.1 + (ring - 0.5) * 0.03
            return Image(StackAxis({
                input: [tone * (0.6 + warm * 0.35), tone * 0.464, tone * (0.368 - warm * 0.45)], axis: 2,
            }))
        produces: IMAGE
    wood_roughness:
        expression: |
            const { broad, fibre, pore } = assets.wood_layers
            return Image(0.52 + (fibre - 0.5) * 0.16 + (broad - 0.5) * 0.08 + pore * 0.2)
        produces: IMAGE
    wood_normal:
        expression: |
            const { fibre, pore } = assets.wood_layers
            const h = fibre * 0.5 - pore * 0.6
            const next = Range({ count: 1024 }).map(i => Math.min(i + 1, 1023))
            const slope = (Gather({ input: h, indices: Data(next), axis: 0 }) - h) * 0.12
            return Image(StackAxis({
                input: [Fill({ value: 0.5, shape: [1024, 4096] }), 0.5 + slope * 0.5, 1 - slope * slope * 0.25], axis: 2,
            }))
        produces: IMAGE

    # Rotary-cut plywood: contour lines of a warped field, 0.8 m along the grain by 2 m.
    ply_layers:
        expression: |
            const H = 2560, W = 1024
            const f = (scale, stretch, seed, octaves) => Reshape({
                input: assets.grain_noise({ height: H, width: W, scale, stretch, seed, octaves }).values, newShape: [H, W],
            })
            const [x, y] = Coords({ shape: [H, W], normalize: true })
            const u = x * 0.8, v = y * 2
            // Knots bend the figure around them: [u, v, radius].
            const knots = [[0.55, 0.93, 0.05], [0.47, 0.99, 0.035], [0.2, 1.32, 0.045], [0.27, 1.43, 0.03]]
            const bump = knots.map(([ku, kv, r]) =>
                Exp(-((u - ku) ** 2 / (2.4 * r * r) + (v - kv) ** 2 / (r * r)))).reduce((a, b) => a + b)
            const q = v * 5 + f(9, 3, 71, 3) * 11 + f(110, 5, 73, 2) * 0.62 + f(520, 12, 79, 1) * 0.16 + bump * 3.2
            const saw = q - Floor(q)
            const line = Smoothstep({ input: saw, edge0: 0.86, edge1: 0.985 }) * f(26, 4, 83, 2) * 1.7
            const cloud = f(16, 1, 89, 4), fibre = f(900, 16, 97, 2)
            const pore = Smoothstep({ input: f(1500, 14, 101, 1), edge0: 0.72, edge1: 0.92 })
            return { saw, line, cloud, fibre, pore, bump }
    ply_color:
        expression: |
            const { saw, line, cloud, fibre, pore, bump } = assets.ply_layers
            const tone = 1.03 - saw * 0.13 + line * 0.17 + (cloud - 0.5) * 0.36
                + (fibre - 0.5) * 0.13 - pore * 0.14 - bump * 0.13
            return Image(StackAxis({
                input: [tone * (0.6 + line * 0.03), tone * (0.47 + line * 0.005), tone * (0.384 - line * 0.022)], axis: 2,
            }))
        produces: IMAGE
    ply_roughness:
        expression: |
            const { cloud, fibre, line } = assets.ply_layers
            return Image(0.5 + (cloud - 0.5) * 0.14 + (fibre - 0.5) * 0.1 + line * 0.05)
        produces: IMAGE

    # ── MATERIALS ──
    stained_wood:
        op: Material
        with:
            color:
                asset: wood_color
            normal:
                asset: wood_normal
            roughness:
                asset: wood_roughness
            colorFactor:
                param: wood_tint
            density: 550
    dark_shelf_wood:
        op: Material
        with:
            color:
                asset: wood_color
            normal:
                asset: wood_normal
            roughness:
                asset: wood_roughness
            roughnessFactor: 1
            specularFactor: 0.5
            colorFactor:
                param: shelf_tint
            density: 550
    plywood:
        op: Material
        with:
            color:
                asset: ply_color
            roughness:
                asset: ply_roughness
            colorFactor:
                param: panel_tint
            density: 550
    joint_shadow:
        op: Material
        with:
            color: [0.03, 0.018, 0.012, 1]
            roughness: 1
            specular: 0.2
            density: 550
    dark_steel:
        op: Material
        with:
            color: [0.035, 0.03, 0.028, 1]
            roughness: 0.45
            metallic: 0.7
            density: 7850
    brass:
        op: Material
        with:
            color: [0.72, 0.5, 0.18, 1]
            roughness: 0.3
            metallic: 1
            density: 8500

    # ── PARTS ── each in its own file under parts/.
    wood:
        import: ./parts/wood.moon
    bar:
        import: ./parts/bar.moon
    post:
        import: ./parts/post.moon
    x_brace:
        import: ./parts/x_brace.moon
    board:
        import: ./parts/board.moon
    lip:
        import: ./parts/lip.moon
    moulded_top:
        import: ./parts/moulded_top.moon
    screw_head:
        use:
            import: ./parts/screw.moon
        with:
            diameter:
                param: screw_diameter

    # ── SIDE FRAMES ── built for the right side (+X), mirrored for the left.
    side_wood:
        doc: |
            The wood of the right side: two posts, the side rails, two X braces and the
            cleat that the top is screwed to.
        params:
            p: 0
            d: 0
            seed: 1
        assets:
            post:
                import: ./parts/post.moon
            bar:
                import: ./parts/bar.moon
            x_brace:
                import: ./parts/x_brace.moon
        render:
            expression: |
                const p = params.p, d = params.d, seed = params.seed
                const post = { width: p.post_width, depth: p.post_depth, height: d.under, foot: p.foot_height, taper: p.foot_taper }
                const rail = (y0, y1, x0, x1, s) => assets.bar({
                    low: [x0, y0, d.backZ], high: [x1, y1, d.frontZ], grain: [0, 0, 1], side: [1, 0, 0], seed: seed + s,
                })
                const outer = d.hb - p.side_inset
                return Group([
                    Transform({ input: assets.post({ ...post, inner: -1, seed }), translate: [d.hb, 0, d.front] }),
                    Transform({
                        input: assets.post({
                            ...post, inner: 1, seed: seed + 1,
                            rabbet: [d.panelHalf + 0.0004 - d.postIn, d.panelFront - d.back, d.panelLow - 0.0004],
                        }),
                        translate: [d.hb, 0, d.back],
                    }),
                    ...d.rails.map((y, i) => rail(y, y + p.rail_height, d.sideIn, outer, 10 + i)),
                    rail(d.under - p.top_rail_height, d.under, d.sideIn, outer, 14),
                    rail(d.under - p.top_rail_height + 0.0005, d.boardLow, d.postIn, d.sideIn, 15),
                    ...d.braces.map(([low, high], i) => Transform({
                        input: assets.x_brace({
                            low, high, rear: d.backZ + 0.001, front: d.frontZ - 0.001,
                            width: p.brace_width, thickness: p.side_thickness, seed: seed + 20 + 3 * i,
                        }),
                        translate: [d.sideX, 0, 0],
                    })),
                ])
            produces: MESHES
    side_sizes:
        expression: |
            ({
                post_width: params.post_width, post_depth: params.post_depth, foot_height: params.foot_height,
                foot_taper: params.foot_taper, side_inset: params.side_inset, side_thickness: params.side_thickness,
                rail_height: params.rail_height, top_rail_height: params.top_rail_height, brace_width: params.brace_width,
            })
    sides:
        pipe:
          - expression: |
                const p = assets.side_sizes, d = assets.dims
                return Group([
                    assets.side_wood({ p, d, seed: 1 }),
                    Mirror({ input: assets.side_wood({ p, d, seed: 51 }), normal: [1, 0, 0] }),
                ])
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: stained_wood

    # ── TOP ── the moulded top, the rails under it and the board inside them.
    top:
        pipe:
          - expression: |
                const d = assets.dims
                return Group([
                    Transform({
                        input: assets.moulded_top({
                            half_body: d.hb, back: d.back, front: d.front,
                            overhang: params.top_overhang, thickness: params.top_thickness, seed: 101,
                        }),
                        translate: [0, d.under, 0],
                    }),
                    assets.bar({
                        low: [-d.postIn + 0.0003, d.under - params.front_rail_height, d.lipBack],
                        high: [d.postIn - 0.0003, d.under, d.lipFront], seed: 102,
                    }),
                    assets.bar({
                        low: [-d.postIn, d.boardLow - 0.021, d.panelFront],
                        high: [d.postIn, d.boardLow, d.panelFront + 0.018], seed: 103,
                    }),
                ])
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: stained_wood
    top_board:
        pipe:
          - expression: |
                const d = assets.dims
                return Transform({
                    input: assets.board({
                        half_wide: d.sideIn, half_narrow: d.postIn, rear: d.panelFront, rear_post: d.backZ,
                        front_post: d.frontZ, front: d.lipBack, thickness: d.under - d.boardLow, seed: 104,
                    }),
                    translate: [0, d.under, 0],
                })
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: dark_shelf_wood

    # ── SHELVES ── a thin dark board with a deeper solid lip in front, five times.
    shelf_boards:
        pipe:
          - expression: |
                const d = assets.dims, seam = 0.0004
                return Group(d.tops.map((y, i) => Transform({
                    input: Group([
                        assets.board({
                            half_wide: d.sideIn, half_narrow: d.postIn, rear: d.panelFront, rear_post: d.backZ,
                            front_post: d.frontZ, front: d.lipBack - seam, thickness: params.shelf_thickness, seed: 60 + i,
                        }),
                        // A tongue below the surface closes the fine seam behind the lip.
                        Transform({
                            input: Box({ size: [2 * d.postIn - 0.004, params.shelf_thickness * 0.4, 0.002], anchor: [0.5, 0.5, 1] }),
                            translate: [0, -params.shelf_thickness * 0.5, d.lipBack],
                        }),
                    ]),
                    translate: [0, y, 0],
                })))
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: dark_shelf_wood
    shelf_lip_solids:
        expression: |
            const d = assets.dims
            return Group(d.tops.map((y, i) => Transform({
                input: assets.lip({ length: 2 * d.postIn - 0.0006, height: params.lip_height, depth: params.lip_depth, seed: 80 + i }),
                translate: [0, y, d.lipFront],
            })))
        produces: MESHES
    facing:
        import: ./parts/facing.moon
    # The upper face of each lip carries the dark stain of the board behind it.
    shelf_lip_tops:
        pipe:
          - expression: |
                assets.facing({ part: assets.shelf_lip_solids, direction: [0, 1, 0], keep: true })
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: dark_shelf_wood
    shelf_lip_faces:
        pipe:
          - expression: |
                assets.facing({ part: assets.shelf_lip_solids, direction: [0, 1, 0], keep: false })
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: stained_wood

    # ── BACK ── five plywood panels that meet at the shelf surfaces, [low, high] each.
    panel_spans:
        expression: |
            const d = assets.dims
            const edges = [d.panelLow, ...d.tops.slice(1), d.under]
            return [0, 1, 2, 3, 4].map(i => [edges[i], edges[i + 1] - (i < 4 ? 0.0006 : 0)])
    back_panels:
        pipe:
          - expression: |
                const d = assets.dims
                const w = 2 * d.panelHalf, order = [1, 4, 2, 3, 0]
                return Group(assets.panel_spans.map(([low, high], i) => {
                    const box = Transform({
                        input: Box({ size: [w, high - low, params.panel_thickness], anchor: [0.5, 0, 1] }),
                        translate: [0, low, d.panelFront],
                    })
                    // The figure of each panel comes from another part of the plywood sheet.
                    return Group(Range({ count: box.length }).map(k => {
                        const m = box.meshes[k]
                        const [x, y, z] = Split({ input: m.vertices, axis: 1 })
                        const u = (x + w / 2 + 0.02) / Math.max(0.8, w + 0.04)
                        const v = (order[i] * 0.4 + 0.395 - (y - low) + (z - d.panelFront) * 0.5) / 2
                        return Mesh({ ...m, materialUVs: StackAxis({ input: [u, v], axis: 1 }) })
                    }))
                }))
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: plywood

    # The open joints between the panels read as dark lines.
    panel_seams:
        pipe:
          - expression: |
                const d = assets.dims, t = params.panel_thickness - 0.0003
                return Place({
                    input: Box({ size: [2 * d.panelHalf, 0.0006, t], anchor: [0.5, 1, 1] }),
                    positions: assets.panel_spans.slice(1).map(([low]) => [0, low, d.panelFront]),
                })
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: joint_shadow

    # ── SCREWS ── dark ones around each back panel, brass ones through the cleats into the top.
    back_screws:
        pipe:
          - expression: |
                const d = assets.dims, spans = assets.panel_spans, x = d.panelHalf - 0.006
                const at = []
                spans.forEach(([low, high]) => {
                    for (const y of [low + 0.05, (low + high) / 2, high - 0.05]) at.push([x, y], [-x, y])
                    at.push([0, high - 0.006])
                })
                const span = d.panelHalf * 0.87
                at.push([span, d.under - 0.006], [-span, d.under - 0.006])
                for (const s of [-1, 0, 1]) at.push([s * d.panelHalf * 0.9, d.panelLow + 0.005])
                const head = Transform({ input: assets.screw_head, rotate: [0, 180, 0] })
                return Place({ input: head, positions: at.map(([px, y]) => [px, y, d.panelFront - params.panel_thickness]) })
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: dark_steel
    cleat_screws:
        pipe:
          - expression: |
                const d = assets.dims, y = (d.boardLow + d.under - params.top_rail_height) / 2
                const z = [d.backZ + 0.02, d.frontZ - 0.02]
                const right = Place({
                    input: Transform({ input: assets.screw_head, rotate: [0, -90, 0] }),
                    positions: z.map(k => [d.postIn, y, k]),
                })
                return Group([right, Mirror({ input: right, normal: [1, 0, 0] })])
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: brass

render:
    op: RigidBody
    input:
        group:
          - asset: sides
          - asset: top
          - asset: top_board
          - asset: shelf_boards
          - asset: shelf_lip_tops
          - asset: shelf_lip_faces
          - asset: back_panels
          - asset: panel_seams
          - asset: back_screws
          - asset: cleat_screws
