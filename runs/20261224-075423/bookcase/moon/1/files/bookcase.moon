moon: "1.0"
doc: |
    A tall open bookcase in brown-stained wood: four square posts on tapered feet, five
    shelves with a deep front edge, X-braces in the open sides, a screwed-on plywood
    back in five boards and a cove cornice on the front and sides.
    Metres, Y up, front facing +Z, standing on y = 0. Width and depth are taken over the cornice.
params:
    width:
        default: 0.805
        doc: Overall width, over the cornice.
        unit: m
        category: Size
        min: 0.5
        max: 1.2
        step: 0.005
    height:
        default: 1.905
        doc: Overall height.
        unit: m
        category: Size
        min: 1.6
        max: 2.3
        step: 0.005
    depth:
        default: 0.335
        doc: Overall depth, from the back to the front of the cornice.
        unit: m
        category: Size
        min: 0.25
        max: 0.5
        step: 0.005
    post_width:
        default: 0.040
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
        max: 0.058
        step: 0.001
    foot_taper:
        default: 0.012
        doc: How far the inner sides of a foot curve in at the floor.
        unit: m
        category: Frame
        min: 0
        max: 0.02
        step: 0.001
    side_rail_height:
        default: 0.045
        doc: Height of the side rails that carry the lower, second and third shelf.
        unit: m
        category: Frame
        min: 0.035
        max: 0.07
        step: 0.001
    side_rail_thickness:
        default: 0.018
        doc: Thickness of the side rails.
        unit: m
        category: Frame
        min: 0.014
        max: 0.024
        step: 0.001
    brace_width:
        default: 0.019
        doc: Width of the X-brace bars.
        unit: m
        category: Frame
        min: 0.012
        max: 0.035
        step: 0.001
    brace_thickness:
        default: 0.016
        doc: Thickness of the X-brace bars.
        unit: m
        category: Frame
        min: 0.010
        max: 0.018
        step: 0.001
    bottom_shelf_height:
        default: 0.095
        doc: Height of the top of the lowest shelf.
        unit: m
        category: Shelves
        min: 0.095
        max: 0.15
        step: 0.005
    shelf_pitch:
        default: 0.360
        doc: Distance from one shelf top to the next.
        unit: m
        category: Shelves
        min: 0.28
        max: 0.36
        step: 0.005
    shelf_edge_height:
        default: 0.033
        doc: Height of the solid front edge of a shelf.
        unit: m
        category: Shelves
        min: 0.02
        max: 0.045
        step: 0.001
    shelf_thickness:
        default: 0.016
        doc: Thickness of the shelf board behind the front edge.
        unit: m
        category: Shelves
        min: 0.010
        max: 0.02
        step: 0.001
    cornice_height:
        default: 0.022
        doc: Height of the cornice.
        unit: m
        category: Cornice
        min: 0.018
        max: 0.05
        step: 0.001
    cornice_overhang:
        default: 0.0225
        doc: How far the cornice stands out over the posts at the front and sides.
        unit: m
        category: Cornice
        min: 0.015
        max: 0.05
        step: 0.0005
    frame_color:
        default: [0.645, 0.505, 0.405]
        doc: Stain colour of the solid wood (sRGB values).
        kind: color
        category: Finish
    back_color:
        default: [0.60, 0.48, 0.395]
        doc: Stain colour of the plywood back (sRGB values).
        kind: color
        category: Finish
    shelf_tint:
        default: [0.50, 0.46, 0.43, 1]
        doc: Linear factor that darkens the shelf boards against the frame.
        kind: color
        category: Finish
assets:
    # ── MEASUREMENTS ── shared by several parts. x is measured from the middle, z from the middle of the depth.
    dims:
        expression: |
            const X = params.width / 2 - params.cornice_overhang          // outer face of the posts
            const zb = -params.depth / 2                             // back face
            const zf = params.depth / 2 - params.cornice_overhang         // front face of the posts
            const top = params.height - params.cornice_height             // underside of the cornice
            const railOut = X - 0.002                           // outer face of the side rails
            const railIn = railOut - params.side_rail_thickness
            const shelves = [0, 1, 2, 3, 4].map(i => params.bottom_shelf_height + i * params.shelf_pitch)
            const railTop = i => shelves[i] - params.shelf_edge_height + params.side_rail_height
            const railBottom = i => shelves[i] - params.shelf_edge_height
            return {
                X, zb, zf, top, railOut, railIn, shelves,
                xi: X - params.post_width,                           // inner face of the posts
                zFrontIn: zf - params.post_depth, zBackIn: zb + params.post_depth,
                topRail: 0.030, frontRail: 0.025,               // heights of the rails under the cornice
                backThickness: 0.005, backInset: 0.002, rabbet: 0.0125,
                backFace: zb + 0.007,                           // front face of the plywood
                edgeFront: zf - 0.004, edgeDepth: 0.026,
                rails: [0, 2, 3].map(i => ({ y0: railBottom(i), y1: railTop(i) })),
                bays: [{ y0: railTop(0), y1: railBottom(2) }, { y0: railTop(3), y1: top - 0.030 }],
            }

    # ── MATERIALS ── procedural textures, see parts/.
    solid_wood:
        use:
            import: ./parts/solid_wood.moon
        with:
            base:
                param: frame_color
            roughness: 0.48
    # The same wood sheet, darkened: the shelf boards are stained deeper than the frame.
    shelf_wood:
        use:
            import: ./parts/solid_wood.moon
        with:
            base:
                param: frame_color
            roughness: 0.62
            specular: 0.45
            tint:
                param: shelf_tint
    plywood:
        use:
            import: ./parts/plywood.moon
        with:
            base:
                param: back_color
    black_steel:
        op: Material
        with:
            color: [0.018, 0.016, 0.015, 1]
            roughness: 0.42
            metallic: 0.6
    brass:
        op: Material
        with:
            color: [0.80, 0.56, 0.22, 1]
            roughness: 0.28
            metallic: 1
    grain:
        import: ./parts/grain.moon

    # ── POSTS ── drawn as the left front post, outer corner at the origin: +x and -z point inwards.
    # A straight piece of post whose two inner sides are curved in towards the floor.
    foot:
        expression: |
            const w = params.post_width, d = params.post_depth, h = params.foot_height
            const bar = assets.post_bar({ width: w, depth: d, y0: 0, y1: h, divisions: 14 }).meshes[0]
            const [x, y, z] = Split({ input: bar.vertices, axis: 1 })
            const c = Clamp({ input: 1 - y / h, min: 0, max: 1 }) ** 1.9 * params.foot_taper
            return Mesh({
                vertices: StackAxis({ input: [x * (1 - c / w), y, z * (1 - c / d)], axis: 1 }),
                triangles: bar.triangles,
            })
        produces: MESHES
    post_bar:
        doc: |
            A piece of post between two heights, with softly rounded long edges, set in by `inset`.
        params:
            width: 0.04
            depth: 0.038
            y0: 0
            y1: 1
            inset: 0
            divisions: 0
        render:
            pipe:
              - op: Rect
                with:
                    size:
                        expression: |
                            [params.width - 2 * params.inset, params.depth - 2 * params.inset]
                    cornerRadius: [0.002, 0.002]
                    resolution: 16
              - op: Extrude
                with:
                    divisions:
                        param: divisions
                    height:
                        expression: |
                            params.y1 - params.y0
              - op: Transform
                with:
                    translate:
                        expression: |
                            [params.width / 2, params.y0, -params.depth / 2]
    front_post:
        expression: |
            const width = params.post_width, depth = params.post_depth, f = params.foot_height
            return Union([
                assets.foot,
                assets.post_bar({ width, depth, y0: f - 0.001, y1: f + 0.004, inset: 0.0015 }),
                assets.post_bar({ width, depth, y0: f + 0.003, y1: assets.dims.top }),
            ])
        produces: MESHES
    # The back posts are the front ones turned round, with a rabbet for the plywood.
    back_post:
        expression: |
            const w = params.post_width
            const { rabbet, zb, backFace, top, shelves } = assets.dims
            const y0 = shelves[0] - params.shelf_thickness - 0.0005
            const post = Mirror({ input: assets.front_post, normal: [0, 0, 1] })
            const cut = Transform({
                input: Box({ size: [0.05, top - y0 + 0.01, 0.05], anchor: [0, 0, 1] }),
                translate: [w - rabbet - 0.0003, y0, backFace - zb],
            })
            return Difference([post, cut])
        produces: MESHES
    posts:
        expression: |
            const { X, zf, zb } = assets.dims
            const material = assets.solid_wood
            const place = (post, z, right, seed) => {
                const left = Transform({ input: post, translate: [-X, 0, z] })
                return assets.grain({
                    part: right ? Mirror({ input: left, normal: [1, 0, 0] }) : left,
                    material, along: [0, 1, 0], side: [0, 0, 1], seed,
                })
            }
            return Group([
                place(assets.front_post, zf, false, 1), place(assets.front_post, zf, true, 2),
                place(assets.back_post, zb, false, 3), place(assets.back_post, zb, true, 4),
            ])
        produces: MESHES

    # ── RAILS ── straight bars given by two corners.
    bar:
        doc: |
            A bar between two corners with softly rounded edges, grained along its length.
        params:
            from: [0, 0, 0]
            to: [1, 0.02, 0.02]
            along: [1, 0, 0]
            seed: 1
            radius: 0.0015
            material:
                op: Material
                with:
                    color: [0.5, 0.4, 0.3, 1]
            top_material:
                default: null
                doc: Material of the upper face, if it differs.
        assets:
            grain:
                import: ./parts/grain.moon
        render:
            expression: |
                const size = params.to - params.from
                return assets.grain({
                    part: Transform({
                        input: RoundedBox({ size, radius: params.radius, resolution: 12 }),
                        translate: (params.from + params.to) / 2,
                    }),
                    material: params.material, top_material: params.top_material,
                    along: params.along, side: [0, 1, 0], seed: params.seed,
                })
            produces: MESHES
    side_rails:
        expression: |
            const { rails, railOut, railIn, zFrontIn, zBackIn, top, topRail } = assets.dims
            const all = [...rails, { y0: top - topRail, y1: top }]
            return Group([-1, 1].flatMap(s => all.map((r, i) => assets.bar({
                from: [Math.min(s * railOut, s * railIn), r.y0, zBackIn],
                to: [Math.max(s * railOut, s * railIn), r.y1, zFrontIn],
                along: [0, 0, 1], seed: 20 + i + (s > 0 ? 7 : 0), material: assets.solid_wood, top_material: assets.shelf_wood,
            }))))
        produces: MESHES
    top_rails:
        expression: |
            const { xi, top, frontRail, edgeFront, backFace } = assets.dims
            const rail = (z0, z1, seed) => assets.bar({
                from: [-xi, top - frontRail, z0], to: [xi, top, z1], seed, material: assets.solid_wood,
            })
            return Group([rail(edgeFront - 0.022, edgeFront, 40), rail(backFace, backFace + 0.020, 41)])
        produces: MESHES
    # Cleats inside the top side rails, screwed on with two brass screws each.
    cleats:
        expression: |
            const { railIn, xi, top, frontRail, zFrontIn, zBackIn } = assets.dims
            return Group([-1, 1].map(s => {
                const a = s * (railIn + 0.0008), b = s * (xi - 0.004)
                return assets.bar({
                    from: [Math.min(a, b), top - frontRail, zBackIn], to: [Math.max(a, b), top, zFrontIn],
                    along: [0, 0, 1], seed: 50 + s, material: assets.solid_wood,
                })
            }))
        produces: MESHES

    # ── X-BRACES ── drawn in the side plane: 2D x = z, 2D y = height. One bar runs through, the other is
    # cut around it, as in a halved joint.
    braces:
        expression: |
            const { bays, zFrontIn, zBackIn, railOut } = assets.dims
            const w = params.brace_width, t = params.brace_thickness, rt = params.side_rail_thickness
            const gap = 0.001, span = zFrontIn - zBackIn, zm = (zFrontIn + zBackIn) / 2
            return Group([-1, 1].flatMap(s => bays.flatMap((bay, k) => {
                const H = bay.y1 - bay.y0
                // the horizontal cut width depends on the slope, so settle both together
                let run = span - w
                for (let i = 0; i < 20; i++) run = span - 2 * gap - w * Math.hypot(1, run / H)
                const cut = w * Math.hypot(1, run / H), l = Math.hypot(run, H)
                const outline = d => Polygon({ points: [
                    [-d * run / 2 - cut / 2, 0], [-d * run / 2 + cut / 2, 0],
                    [d * run / 2 + cut / 2, H], [d * run / 2 - cut / 2, H],
                ] })
                const solid = d => Extrude({ input: outline(d), height: t })
                const soft = d => Chamfer({ input: solid(d), distance: 0.001 })
                // stand up: extrusion direction (y) to world x, 2D x to z, 2D y to y
                const stand = m => Transform({
                    input: Transform({ input: m, rotate: [-90, 0, 0] }), rotate: [0, -90, 0],
                    translate: [s * (railOut - rt / 2) - t / 2, bay.y0, zm],
                })
                const dress = (m, d, seed) => assets.grain({
                    part: stand(m), material: assets.solid_wood,
                    along: [0, H / l, d * run / l], side: [1, 0, 0], seed,
                })
                const seed = 60 + 4 * k + (s > 0 ? 2 : 0)
                return [dress(soft(1), 1, seed), dress(Difference([soft(-1), solid(1)]), -1, seed + 1)]
            })))
        produces: MESHES

    # ── SHELVES ── a board notched round the posts and a deep solid front edge.
    # The second and fourth shelf have no side rail: their ends show behind the X-braces.
    shelf_boards:
        expression: |
            const { shelves, xi, railIn, railOut, zFrontIn, zBackIn, edgeFront, edgeDepth, backFace } = assets.dims
            const t = params.shelf_thickness, rt = params.side_rail_thickness, bt = params.brace_thickness
            const z0 = backFace, z1 = edgeFront - edgeDepth
            return Group(shelves.map((y, i) => {
                const wide = i === 1 || i === 4 ? railOut - rt / 2 - bt / 2 : railIn
                const board = Extrude({ height: t, input: Polygon({ points: [
                    [-xi, z0], [xi, z0], [xi, zBackIn], [wide, zBackIn], [wide, zFrontIn], [xi, zFrontIn],
                    [xi, z1], [-xi, z1], [-xi, zFrontIn], [-wide, zFrontIn], [-wide, zBackIn], [-xi, zBackIn],
                ] }) })
                // the board lies a hair below the front edge, which draws the joint line
                return assets.grain({
                    part: Transform({ input: board, translate: [0, y - t - 0.0005, 0] }),
                    material: assets.shelf_wood, along: [1, 0, 0], side: [0, 1, 0], seed: 80 + i,
                })
            }))
        produces: MESHES
    shelf_edges:
        expression: |
            const { shelves, xi, edgeFront, edgeDepth } = assets.dims
            return Group(shelves.map((y, i) => assets.bar({
                from: [-xi, y - params.shelf_edge_height, edgeFront - edgeDepth], to: [xi, y, edgeFront],
                seed: 90 + i, radius: 0.002, material: assets.solid_wood, top_material: assets.shelf_wood,
            })))
        produces: MESHES

    # ── BACK ── five plywood boards that meet behind the shelves.
    back_joints:
        expression: |
            const { shelves, top } = assets.dims
            return [shelves[0] - params.shelf_thickness, ...shelves.slice(1).map(y => y - 0.002), top]
    back_boards:
        expression: |
            const { xi, rabbet, zb, backInset, backThickness } = assets.dims
            const y = assets.back_joints
            const w = 2 * (xi + rabbet)
            return Group([0, 1, 2, 3, 4].map(i => assets.grain({
                part: Transform({
                    input: Box({ size: [w, y[i + 1] - y[i] - (i < 4 ? 0.0008 : 0), backThickness], anchor: [0.5, 0, 0] }),
                    translate: [0, y[i], zb + backInset],
                }),
                material: assets.plywood, along: [1, 0, 0], side: [0, 0, 1], seed: 101 + i, sheet: [1.48, 1.9],
            })))
        produces: MESHES

    # ── SCREWS ── a domed head with a cross recess, facing +Z.
    screw:
        doc: |
            A screw head lying on the plane z = 0.
        params:
            radius: 0.003
            height: 0.001
        render:
            pipe:
              - op: Difference
                input:
                    items:
                      - op: Cylinder
                        with:
                            radiusLow:
                                param: radius
                            radiusHigh:
                                expression: |
                                    params.radius * 0.75
                            height:
                                param: height
                            anchor: [0.5, 0, 0.5]
                            resolution: 24
                      - op: Box
                        with:
                            size:
                                expression: |
                                    [params.radius * 1.1, params.height, params.radius * 0.28]
                            anchor: [0.5, -0.4, 0.5]
                      - op: Box
                        with:
                            size:
                                expression: |
                                    [params.radius * 0.28, params.height, params.radius * 1.1]
                            anchor: [0.5, -0.4, 0.5]
              - op: Transform
                with:
                    rotate: [90, 0, 0]
    back_screws:
        pipe:
          - op: Place
            with:
                positions:
                    expression: |
                        const { xi, rabbet, zb, backInset, top } = assets.dims
                        const y = assets.back_joints, z = zb + backInset
                        const side = xi + rabbet - 0.0065
                        const sides = [0, 1, 2, 3, 4].flatMap(i => {
                            const a = y[i] + 0.055, b = y[i + 1] - 0.050
                            return [a, (a + b) / 2, b].flatMap(h => [[-side, h, z], [side, h, z]])
                        })
                        const middle = [1, 2, 3, 4].map(i => [0, y[i] - 0.006, z])
                        const ends = [[y[0] + 0.007], [top - 0.006]].flatMap(([h]) => [-0.302, 0, 0.302].map(k =>
                            [k * (side / 0.346), h, z]))
                        return [...sides, ...middle, ...ends]
            input:
                op: Transform
                with:
                    rotate: [0, 180, 0]
                input:
                    asset: screw_head
          - op: ApplyMaterial
            with:
                material:
                    asset: black_steel
    screw_head:
        use:
            asset: screw
    cleat_screws:
        pipe:
          - expression: |
                const { xi, top, frontRail, zf, zb } = assets.dims
                const head = assets.screw({ radius: 0.004, height: 0.0012 })
                return Group([-1, 1].flatMap(s => [zb + 0.056, zf - 0.058].map(z => Transform({
                    input: head, rotate: [0, -90 * s, 0], translate: [s * (xi - 0.004), top - frontRail / 2, z],
                }))))
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: brass

    # ── CORNICE ── outline from the bottom inside to the top: [distance out from the posts, height].
    cornice_outline:
        expression: |
            const o = params.cornice_overhang, h = params.cornice_height
            const lip = 0.003, bead = Math.min(0.0075, h * 0.36), r = 0.0028
            const x0 = lip + 0.0015, x1 = o - 0.003, y0 = 0.0035, y1 = h - bead
            // the hollow: between a straight slope and a quarter round
            const cove = Range({ count: 11 }).map(i => {
                const t = i / 10, a = t * Math.PI / 2, k = 0.55
                return [
                    x0 + (x1 - x0) * (k * (1 - Math.cos(a)) + (1 - k) * t),
                    y0 + (y1 - y0) * (k * Math.sin(a) + (1 - k) * t),
                ]
            })
            const arc = (cy, from) => Range({ count: 9 }).map(i => {
                const a = (from + i * 11.25) * Math.PI / 180
                return [o - r + r * Math.cos(a), cy + r * Math.sin(a)]
            })
            return [[lip, 0], [lip, y0], ...cove, ...arc(y1 + r + 0.0005, -90), ...arc(h - r, 0), [o - r - 0.004, h]]
    # Three mitred mouldings in one solid with the top board: the outline runs round the left,
    # front and right side; the back is cut flush.
    cornice:
        expression: |
            const { X, zf, zb, top } = assets.dims
            const P = assets.cornice_outline
            const ring = ([o, y]) => [[-X - o, top + y, zb], [-X - o, top + y, zf + o], [X + o, top + y, zf + o], [X + o, top + y, zb]]
            const rings = P.map(ring), n = rings.length
            // strip k: corners k and k + 1 of every ring; faces look away from the middle
            const strip = k => {
                const vertices = [], triangles = []
                rings.forEach((r, i) => {
                    if (i === n - 1) return
                    const b = vertices.length, q = rings[i + 1]
                    vertices.push(r[k], r[k + 1], q[k + 1], q[k])
                    triangles.push([b, b + 1, b + 2], [b, b + 2, b + 3])
                })
                return assets.grain({
                    part: Mesh({ vertices, triangles }), material: assets.solid_wood,
                    along: k === 1 ? [1, 0, 0] : [0, 0, 1], side: [0, 1, 0], seed: 120 + k,
                })
            }
            const flat = (vertices, triangles, side, seed, material) => assets.grain({
                part: Mesh({ vertices, triangles }), material, along: [1, 0, 0], side, seed,
            })
            const lid = rings[n - 1], base = rings[0]
            // back: the outline of both ends as one flat face
            const left = rings.map(r => r[0]), right = rings.map(r => r[3])
            const backTris = left.slice(1).flatMap((_, i) => [[i, i + 1, n + i + 1], [i, n + i + 1, n + i]])
            return Group([
                strip(0), strip(1), strip(2),
                flat(lid, [[0, 1, 2], [0, 2, 3]], [0, 1, 0], 124, assets.solid_wood),
                flat(base, [[0, 2, 1], [0, 3, 2]], [0, 1, 0], 125, assets.shelf_wood),
                flat([...left, ...right], backTris, [0, 0, 1], 126, assets.solid_wood),
            ])
        produces: MESHES

render:
    group:
      - part: frame
        name: Posts
        input:
            asset: posts
      - part: frame
        name: Side rails
        input:
            asset: side_rails
      - part: frame
        name: Top rails and cleats
        input:
            group:
              - asset: top_rails
              - asset: cleats
      - part: frame
        name: X-braces
        input:
            asset: braces
      - part: shelf
        name: Shelves
        input:
            group:
              - asset: shelf_boards
              - asset: shelf_edges
      - part: back
        name: Back boards
        input:
            asset: back_boards
      - part: cornice
        name: Cornice
        input:
            asset: cornice
      - part: hardware
        name: Screws
        input:
            group:
              - asset: back_screws
              - asset: cleat_screws
