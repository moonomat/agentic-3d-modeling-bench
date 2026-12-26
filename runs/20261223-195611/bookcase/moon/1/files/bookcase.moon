moon: "1.0"
doc: |
    A tall open bookcase in brown-stained wood: four posts with tapered feet, five
    shelves, X braces in both sides, a moulded top overhanging at the front and
    sides, and a screwed plywood back. Meters, Y up, standing on y = 0, facing +Z.
params:
    width:
        default: 0.805
        doc: Overall width across the top moulding.
        category: Overall size
        unit: m
        min: 0.5
        max: 1.3
        step: 0.005
    height:
        default: 1.905
        doc: Overall height from the floor to the top.
        category: Overall size
        unit: m
        min: 1.5
        max: 2.3
        step: 0.005
    depth:
        default: 0.335
        doc: Overall depth from the back to the front edge of the moulding.
        category: Overall size
        unit: m
        min: 0.25
        max: 0.5
        step: 0.005
    post:
        default: 0.039
        doc: Side of the square corner posts.
        category: Frame
        unit: m
        min: 0.03
        max: 0.06
        step: 0.001
    top_thickness:
        default: 0.023
        doc: Height of the moulded top.
        category: Frame
        unit: m
        min: 0.018
        max: 0.04
        step: 0.001
    overhang:
        default: 0.022
        doc: Overhang of the top past the posts at the front and sides.
        category: Frame
        unit: m
        min: 0.018
        max: 0.04
        step: 0.001
    foot_height:
        default: 0.051
        doc: Height of the groove that separates foot and post.
        category: Frame
        unit: m
        min: 0.035
        max: 0.058
        step: 0.001
    foot_taper:
        default: 0.013
        doc: How far the two inner faces of a foot curve in at the floor.
        category: Frame
        unit: m
        min: 0
        max: 0.02
        step: 0.001
    side_rail_height:
        default: 0.044
        doc: Height of the side rails at the fixed shelves.
        category: Frame
        unit: m
        min: 0.035
        max: 0.06
        step: 0.001
    side_rail_thickness:
        default: 0.02
        doc: Thickness of the side rails.
        category: Frame
        unit: m
        min: 0.014
        max: 0.024
        step: 0.001
    side_setback:
        default: 0.005
        doc: How far the side rails sit behind the outer post faces.
        category: Frame
        unit: m
        min: 0
        max: 0.01
        step: 0.001
    top_side_rail_height:
        default: 0.031
        doc: Height of the rails under the top at the sides and the back.
        category: Frame
        unit: m
        min: 0.02
        max: 0.06
        step: 0.001
    top_front_rail_height:
        default: 0.025
        doc: Height of the rail under the top at the front.
        category: Frame
        unit: m
        min: 0.02
        max: 0.06
        step: 0.001
    brace_width:
        default: 0.02
        doc: Horizontal width of the diagonal braces.
        category: Frame
        unit: m
        min: 0.012
        max: 0.04
        step: 0.001
    edge_radius:
        default: 0.0018
        doc: Rounding of the solid wood edges.
        category: Frame
        unit: m
        min: 0.0005
        max: 0.004
        step: 0.0001
    floor_gap:
        default: 0.06
        doc: Clearance under the lowest shelf.
        category: Shelves
        unit: m
        min: 0.055
        max: 0.15
        step: 0.005
    shelf_edge_height:
        default: 0.033
        doc: Height of the front rail of a shelf.
        category: Shelves
        unit: m
        min: 0.02
        max: 0.05
        step: 0.001
    shelf_edge_depth:
        default: 0.024
        doc: Depth of the front rail of a shelf.
        category: Shelves
        unit: m
        min: 0.015
        max: 0.034
        step: 0.001
    shelf_setback:
        default: 0.004
        doc: How far the shelf fronts sit behind the front post faces.
        category: Shelves
        unit: m
        min: 0
        max: 0.01
        step: 0.001
    shelf_thickness:
        default: 0.016
        doc: Thickness of the shelf panels.
        category: Shelves
        unit: m
        min: 0.01
        max: 0.025
        step: 0.001
    back_thickness:
        default: 0.005
        doc: Thickness of the plywood back.
        category: Back
        unit: m
        min: 0.003
        max: 0.01
        step: 0.001
    back_lap:
        default: 0.0135
        doc: How far the back lies in the rabbet of each rear post.
        category: Back
        unit: m
        min: 0.008
        max: 0.02
        step: 0.0005
    back_bottom:
        default: 0.07
        doc: Height of the lower edge of the back.
        category: Back
        unit: m
        min: 0.06
        max: 0.1
        step: 0.001
    screw_diameter:
        default: 0.0065
        doc: Head diameter of the screws in the back.
        category: Back
        unit: m
        min: 0.004
        max: 0.01
        step: 0.0005
    solid_tint:
        default: [1, 1, 1, 1]
        doc: Tint multiplied onto the solid wood.
        category: Finish
        kind: color
    ply_tint:
        default: [1, 1, 1, 1]
        doc: Tint multiplied onto the plywood back.
        category: Finish
        kind: color
    shelf_tint:
        default: [0.6, 0.57, 0.58, 1]
        doc: Tint multiplied onto the darker shelf panels and top underside.
        category: Finish
        kind: color
    roughness:
        default: 0.56
        doc: Roughness of the satin lacquer.
        category: Finish
        min: 0.1
        max: 1
        step: 0.01
assets:
    # Measurements shared by several parts.
    d:
        expression: |
            const xo = params.width / 2 - params.overhang          // outer faces of the posts
            const xi = xo - params.post                       // inner faces of the posts
            const zb = -params.depth / 2                      // back of the bookcase
            const zf = params.depth / 2 - params.overhang          // front faces of the posts
            const under = params.height - params.top_thickness     // underside of the top
            const lip = params.side_rail_height - params.shelf_edge_height
            const first = params.floor_gap + params.shelf_edge_height
            const pitch = (under + lip - first) / 5
            const tops = [0, 1, 2, 3, 4].map(i => first + i * pitch)   // shelf surfaces, bottom up
            const backFace = zb + 0.0015                 // rear face of the plywood
            return {
                xo, xi, zb, zf, under, tops, backFace,
                backFront: backFace + params.back_thickness,
                railOut: xo - params.side_setback,
                railIn: xo - params.side_setback - params.side_rail_thickness,
            }

    # Solid wood: straight fine grain, soft mottling and short dark pores.
    wood_maps:
        expression: |
            // 2.0 m along the grain (columns) by 0.5 m across it (rows).
            const H = 1024, W = 2048
            // Noise stretched along the grain: drawn on few columns, then interpolated.
            const [cx] = Coords({ shape: [1, W] })
            const streak = (f, scale, seed, type) => {
                const n = Noise({ shape: [H, W / f + 2], seed, scale, type: type ?? "perlin" })
                const at = Reshape({ input: cx / f, newShape: [W] })
                const i = Floor(at)
                const t = Smoothstep({ input: at - i, edge0: 0, edge1: 1 })
                return Mix({ input: Gather({ input: n, indices: i, axis: 1 }), target: Gather({ input: n, indices: i + 1, axis: 1 }), t })
            }
            const mottle = Noise({ shape: [H, W], seed: 11, scale: 14, type: "fbm" }) - 0.5
            const bands = streak(32, 45, 21, "fbm") - 0.5
            const fibre = streak(32, 420, 31) - 0.5
            const fleck = streak(8, 640, 41)
            const patch = Smoothstep({ input: Noise({ shape: [H, W], seed: 51, scale: 22, type: "perlin" }), edge0: 0.35, edge1: 0.7 })
            const pores = Smoothstep({ input: fleck, edge0: 0.66, edge1: 0.84 }) * (0.2 + patch * 0.8)
            const tone = 1 + mottle * 0.3 + bands * 0.32 + fibre * 0.14 - pores * 0.24
            const warm = bands * 0.05 + mottle * 0.03
            const base = [0.6, 0.462, 0.362]
            return {
                color: Image(StackAxis({ input: [tone * base[0], tone * (base[1] - warm * 0.3), tone * (base[2] - warm)], axis: 2 })),
                rough: Image(0.92 + pores * 0.08 - mottle * 0.15 + fibre * 0.06),
            }

    # Plywood: rotary-cut veneer with contour-like figure.
    ply_maps:
        expression: |
            // 1.44 m along the grain by 1.08 m across it: room for six back panels.
            const H = 1536, W = 2048
            const [x, y] = Coords({ shape: [H, W] })
            const [cx] = Coords({ shape: [1, W] })
            const streak = (f, scale, seed, type) => {
                const n = Noise({ shape: [H, W / f + 2], seed, scale, type: type ?? "perlin" })
                const at = Reshape({ input: cx / f, newShape: [W] })
                const i = Floor(at)
                const t = Smoothstep({ input: at - i, edge0: 0, edge1: 1 })
                return Mix({ input: Gather({ input: n, indices: i, axis: 1 }), target: Gather({ input: n, indices: i + 1, axis: 1 }), t })
            }
            // Rotary-cut veneer shows the growth rings as contour lines of a gentle relief.
            const relief = streak(4, 9, 7, "fbm")
            const swell = Noise({ shape: [H, W], seed: 17, scale: 5, type: "perlin" })
            const jag = streak(8, 130, 27, "fbm") - 0.5
            const h = relief * 4 + swell * 2.2 + jag * 0.5 + y / H * 2
            const ring = h - Floor(h)
            const show = Smoothstep({ input: Noise({ shape: [H, W], seed: 37, scale: 7, type: "perlin" }), edge0: 0.3, edge1: 0.65 })
            const rise = Smoothstep({ input: ring, edge0: 0.3, edge1: 0.95 }) * show
            const line = Smoothstep({ input: ring, edge0: 0.86, edge1: 0.97 }) * show
            const fibre = streak(16, 420, 47) - 0.5
            const fleck = Smoothstep({ input: streak(8, 640, 57), edge0: 0.68, edge1: 0.86 })
            const cloud = Noise({ shape: [H, W], seed: 67, scale: 8, type: "fbm" }) - 0.5
            const tone = 0.97 + cloud * 0.3 + fibre * 0.09 - fleck * 0.09 + rise * 0.06 + line * 0.07
            const r = tone * (0.578 + rise * 0.014 + line * 0.03)
            const g = tone * (0.458 + line * 0.014)
            const b = tone * (0.372 - rise * 0.012 - line * 0.028)
            return {
                color: Image(StackAxis({ input: [r, g, b], axis: 2 })),
                rough: Image(0.9 + fleck * 0.08 - cloud * 0.15 + fibre * 0.05),
            }

    solid_wood:
        op: Material
        with:
            color:
                expression: assets.wood_maps.color
                produces: IMAGE
            roughness:
                expression: assets.wood_maps.rough
                produces: IMAGE
            colorFactor:
                param: solid_tint
            roughnessFactor:
                param: roughness
            specularFactor: 0.7
            density: 550

    shelf_wood:
        op: Material
        with:
            color:
                expression: assets.wood_maps.color
                produces: IMAGE
            roughness:
                expression: assets.wood_maps.rough
                produces: IMAGE
            colorFactor:
                param: shelf_tint
            roughnessFactor:
                param: roughness
            specularFactor: 0.4
            density: 550

    plywood:
        op: Material
        with:
            color:
                expression: assets.ply_maps.color
                produces: IMAGE
            roughness:
                expression: assets.ply_maps.rough
                produces: IMAGE
            colorFactor:
                param: ply_tint
            roughnessFactor:
                param: roughness
            specularFactor: 0.7
            density: 550

    black_screw:
        op: Material
        with:
            color: [0.012, 0.011, 0.011, 1]
            roughness: 0.45
            metallic: 0.6
    brass:
        op: Material
        with:
            color: [0.72, 0.46, 0.14, 1]
            roughness: 0.32
            metallic: 1

    # Lays a wood texture on a part so that the grain follows the part.
    wooden:
        doc: |
            `mesh` in `material`, with the grain along `grain`; `across` is a second,
            perpendicular axis of the board and `size` the texture size in meters.
        params:
            mesh:
                empty: MESHES
            material:
                op: Material
                with:
                    color: [0.3, 0.2, 0.1, 1]
            grain: [1, 0, 0]
            across: [0, 1, 0]
            size: [2, 0.5]
            seed: 1
        render:
            expression: |
                // Every triangle is projected along the axis it faces, with the texture's u
                // running along the grain. The seed picks which piece of the board is used.
                const g = params.grain, a = params.across
                const b = [g[1] * a[2] - g[2] * a[1], g[2] * a[0] - g[0] * a[2], g[0] * a[1] - g[1] * a[0]]
                const dot = (v, k) => Sum({ input: v * Reshape({ input: Data([k[0], k[1], k[2]]), newShape: [1, 3] }), axis: 1 })
                const rand = n => { const s = Math.sin(n * 12.9898 + 4.1) * 43758.5453; return s - Math.floor(s) }
                const normalsOf = pos => {
                    const count = pos.shape[0] / 3
                    const [p0, p1, p2] = Split({ input: Reshape({ input: pos, newShape: [count, 3, 3] }), axis: 1 })
                    const [ux, uy, uz] = Split({ input: p1 - p0, axis: 1 })
                    const [vx, vy, vz] = Split({ input: p2 - p0, axis: 1 })
                    return StackAxis({ input: [uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx], axis: 1 })
                }
                const out = []
                for (let k = 0; k < params.mesh.length; k++) {
                    const m = params.mesh.meshes[k]
                    const count = m.triangleCount
                    const flat = Reshape({ input: m.triangles, newShape: [count * 3] })
                    const pos = Gather({ input: m.vertices, indices: flat })
                    const nor = Gather({ input: m.normals, indices: flat })
                    const cross = normalsOf(pos)
                    const face = cross / Reshape({ input: Norm({ input: cross, axis: 1 }) + 1e-16, newShape: [count, 1] })
                    const nG = Abs(dot(face, g)), nA = Abs(dot(face, a)), nB = Abs(dot(face, b))
                    const end = Repeat({ input: Step({ input: nG - Maximum({ input: nA, other: nB }) * 1.001, edge: 0 }), repeats: 3 })
                    const onA = Repeat({ input: Step({ input: nA - nB, edge: 0 }), repeats: 3 })
                    // The flat faces of a board keep one normal; only its rounded edges shade smoothly.
                    const level = Step({ input: Maximum({ input: Maximum({ input: nA, other: nB }), other: nG }), edge: 0.9998 })
                    const spread = t => Reshape({ input: StackAxis({ input: [t, t, t], axis: 1 }), newShape: [count * 3, t.shape[1]] })
                    const flatness = spread(Reshape({ input: level, newShape: [count, 1] }))
                    // Where a rounded edge meets an outer face, it takes that face's normal.
                    const lo = Reshape({ input: Min({ input: pos, axis: 0 }), newShape: [1, 3] })
                    const hi = Reshape({ input: Max({ input: pos, axis: 0 }), newShape: [1, 3] })
                    const outer = Step({ input: pos - hi, edge: -2e-6 }) * Step({ input: nor, edge: 0.6 })
                        - Step({ input: lo - pos, edge: -2e-6 }) * Step({ input: -nor, edge: 0.6 })
                    const size = Reshape({ input: Norm({ input: outer, axis: 1 }), newShape: [count * 3, 1] })
                    const touches = Step({ input: size, edge: 0.5 })
                    const edgeNormal = outer / (size + 1e-9) * touches + nor * (1 - touches)
                    const shade = spread(face) * flatness + edgeNormal * (1 - flatness)
                    const pg = dot(pos, g), pa = dot(pos, a), pb = dot(pos, b)
                    const u0 = pg * (1 - end) + (pa * 0.2 + Min(pg)) * end
                    const v0 = pb * onA + pa * (1 - onA)
                    const uMin = Min(u0), vMin = Min(v0)
                    const spareU = Math.max(0, params.size[0] - (Max(u0) - uMin)), spareV = Math.max(0, params.size[1] - (Max(v0) - vMin))
                    const u = (u0 - uMin + spareU * rand(params.seed + k * 7)) / params.size[0]
                    const v = (v0 - vMin + spareV * rand(params.seed + k * 7 + 0.37)) / params.size[1]
                    out.push({ vertices: pos, normals: shade, triangles: Reshape({ input: Range({ count: count * 3 }), newShape: [count, 3] }), materialUVs: StackAxis({ input: [u, v], axis: 1 }) })
                }
                return ApplyMaterial({ input: Group(out.map(r => Mesh(r))), material: params.material })
            produces: MESHES

    # A board from its min corner to its max corner, with rounded edges.
    board:
        doc: |
            A rounded box between two corners.
        params:
            from: [0, 0, 0]
            to: [1, 1, 1]
            radius: 0.001
        render:
            expression: |
                const a = params.from, b = params.to
                return Transform({
                    input: RoundedBox({ size: [b[0] - a[0], b[1] - a[1], b[2] - a[2]], radius: params.radius, resolution: 12 }),
                    translate: [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2],
                })
            produces: MESHES

    # A flat outline drawn in width and height, given a thickness along Z.
    plate:
        doc: |
            Outline `points` as [x, y], extruded from z = 0 to z = `length`.
        params:
            points: [[0, 0], [1, 0], [0, 1]]
            length: 1
        render:
            expression: |
                return Transform({
                    input: Extrude({ input: Polygon({ points: params.points }), height: params.length }),
                    rotate: [-90, 0, 0], translate: [0, 0, params.length],
                })
            produces: MESHES

    # TOP: a moulding profile run along the front and both sides, mitred at the front corners.
    top:
        part: tabletop
        input:
            expression: |
                // Edge profile: [inset from the outermost edge, drop below the top].
                const t = params.top_thickness / 0.023, o = params.overhang / 0.022
                const cove = [0, 1, 2, 3, 4, 5, 6, 7, 8].map(i => {
                    const a = i / 8 * Math.PI / 2
                    return [2.2 + 12.3 * (0.45 * (1 - Math.cos(a)) + 0.55 * i / 8), 7.4 + 10.4 * (0.45 * Math.sin(a) + 0.55 * i / 8)]
                })
                const edge = [[2.4, 0], [1.1, 0.35], [0.3, 1.1], [0, 2.2], [0, 5], [0.35, 6.2], [1.1, 7],
                    ...cove, [14.6, 18.6], [15.2, 19], [15.2, 21.6], [15.8, 22.6], [16.8, 23]]
                    .map(q => [q[0] * 0.001 * o, params.height - q[1] * 0.001 * t])
                const hw = params.width / 2, zb = assets.d.zb, zt = params.depth / 2
                const sides = [...edge.map(q => [hw - q[0], q[1]]), ...edge.map(q => [q[0] - hw, q[1]]).reverse()]
                const front = [[zb, params.height], ...edge.map(q => [zt - q[0], q[1]]), [zb, assets.d.under]]
                const along = Transform({ input: assets.plate({ points: sides, length: params.depth }), translate: [0, 0, zb] })
                const across = Transform({ input: assets.plate({ points: front, length: params.width }), rotate: [0, -90, 0], translate: [hw, 0, 0] })
                // Split along the mitres, so that the grain runs along each moulding.
                const m = params.overhang, flip = input => Mirror({ input, normal: [1, 0, 0] })
                const wedge = Transform({
                    input: Extrude({ input: Polygon({ points: [[hw - m, zb - 0.01], [hw + 0.01, zb - 0.01], [hw + 0.01, zt + 0.01], [hw - m, zt - m]] }), height: 0.1 }),
                    translate: [0, params.height - 0.05, 0],
                })
                const right = Intersection([along, wedge])
                const left = flip(right)
                const middle = Difference([across, wedge, flip(wedge)])
                const material = assets.solid_wood
                return Group([
                    assets.wooden({ mesh: middle, material, seed: 3 }),
                    assets.wooden({ mesh: right, material, grain: [0, 0, 1], seed: 4 }),
                    assets.wooden({ mesh: left, material, grain: [0, 0, 1], seed: 5 }),
                ])
            produces: MESHES

    # POSTS: rounded square, grooved all round, the two inner faces curving in below the groove.
    post_shape:
        expression: |
            // Outer corner on the Y axis, inner faces at +X and +Z.
            const p = params.post, f = params.foot_height, t = params.foot_taper, top = assets.d.under + 0.002
            const groove = [[0, -0.0024], [0.0004, -0.0018], [0.0015, -0.0006], [0.0015, 0.0006], [0.0004, 0.0018], [0, 0.0024]]
            const curve = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9].map(i => {
                const y = i / 10
                return [p - 0.0006 - t * (1 - y) ** 2.1, y * f * 0.94]
            })
            const outline = [
                [0.0008, 0], ...curve,
                ...groove.map(q => [p - q[0] - (q[1] < 0 ? 0.0004 : 0), f + q[1]]), [p, top], [0, top],
                ...groove.map(q => [q[0], f + q[1]]).reverse(), [0.0004, 0.004],
            ]
            const alongZ = assets.plate({ points: outline, length: p })
            const alongX = Transform({ input: alongZ, rotate: [0, -90, 0], translate: [p, 0, 0] })
            const r = params.edge_radius
            const round = Extrude({ input: Rect({ size: [p, p], anchor: [0, 0], cornerRadius: [r, r], resolution: 24 }), height: top })
            return Intersection([round, alongZ, alongX])
        produces: MESHES

    # Four posts; the rear pair is rabbeted for the back.
    posts:
        part: post
        input:
            expression: |
                const { xo, xi, zb, zf, under, backFace, backFront } = assets.d
                const front = Transform({ input: Mirror({ input: Mirror({ input: assets.post_shape, normal: [1, 0, 0] }), normal: [0, 0, 1] }), translate: [xo, 0, zf] })
                const rabbet = Transform({
                    input: Box({ size: [params.back_lap + 0.02, under - params.back_bottom + 0.01, backFront - zb + 0.01], anchor: [1, 0, 1] }),
                    translate: [xi + params.back_lap, params.back_bottom, backFront],
                })
                const rear = Difference([Transform({ input: Mirror({ input: assets.post_shape, normal: [1, 0, 0] }), translate: [xo, 0, zb] }), rabbet])
                const flip = input => Mirror({ input, normal: [1, 0, 0] })
                return Group([front, flip(front), rear, flip(rear)].map((mesh, i) => assets.wooden({
                    mesh, material: assets.solid_wood, grain: [0, 1, 0], across: [1, 0, 0], seed: 10 + i * 3,
                })))
            produces: MESHES

    # FRONT RAILS: one per shelf, one under the top, and its twin at the back.
    front_rails:
        part: rail
        input:
            expression: |
                const { xi, zf, zb, tops, under, backFront } = assets.d
                const radius = params.edge_radius, z1 = zf - params.shelf_setback, z0 = z1 - params.shelf_edge_depth
                const x = xi + 0.002
                const rails = [
                    ...tops.map(y => assets.board({ from: [-x, y - params.shelf_edge_height, z0], to: [x, y, z1], radius })),
                    assets.board({ from: [-x, under - params.top_front_rail_height, z0], to: [x, under + 0.002, z1], radius }),
                    assets.board({ from: [-x, under - params.top_side_rail_height, backFront], to: [x, under + 0.002, backFront + 0.02], radius }),
                ]
                return Group(rails.map((mesh, i) => assets.wooden({ mesh, material: assets.solid_wood, seed: 30 + i * 2.3 })))
            produces: MESHES

    # SIDE RAILS: at the lowest, third and fourth shelf and under the top. They stand above the shelves as a lip.
    side_rails:
        part: rail
        input:
            expression: |
                const { railIn, railOut, zb, zf, tops, under } = assets.d
                const radius = params.edge_radius, z0 = zb + params.post - 0.002, z1 = zf - params.post + 0.002
                const bottoms = [0, 2, 3].map(i => tops[i] - params.shelf_edge_height)
                const right = [
                    ...bottoms.map(y => assets.board({ from: [railIn, y, z0], to: [railOut, y + params.side_rail_height, z1], radius })),
                    assets.board({ from: [railIn, under - params.top_side_rail_height, z0], to: [railOut, under + 0.002, z1], radius }),
                ]
                const all = [...right, ...right.map(input => Mirror({ input, normal: [1, 0, 0] }))]
                return Group(all.map((mesh, i) => assets.wooden({ mesh, material: assets.solid_wood, grain: [0, 0, 1], seed: 50 + i * 1.7 })))
            produces: MESHES

    # BRACES: the X pairs in the sides.
    braces:
        part: brace
        input:
            expression: |
                // Each X fills the opening between two side rails, corner to corner. One
                // diagonal runs through; the other is cut in two where they cross.
                const { railOut, zb, zf, tops, under } = assets.d
                const z0 = zb + params.post, z1 = zf - params.post, w = params.brace_width
                const inset = 0.0005, thick = params.side_rail_thickness - 2 * inset, bite = 0.0015
                const lift = params.side_rail_height - params.shelf_edge_height
                const openings = [[tops[0] + lift, tops[2] - params.shelf_edge_height], [tops[3] + lift, under - params.top_side_rail_height]]
                const parts = []
                openings.forEach((o, n) => {
                    const lo = o[0] - bite, hi = o[1] + bite
                    const run = z1 - z0 - w, rise = hi - lo, len = Math.hypot(run, rise)
                    const bar = flat => Transform({ input: assets.plate({ points: flat, length: thick }), rotate: [0, -90, 0], translate: [railOut - inset, 0, 0] })
                    const soft = input => Chamfer({ input, distance: 0.0009 })
                    const through = bar([[z1 - w, lo], [z1, lo], [z0 + w, hi], [z0, hi]])
                    const crossing = bar([[z0, lo], [z0 + w, lo], [z1, hi], [z1 - w, hi]])
                    const mid = (lo + hi) / 2
                    const half = up => TrimByPlane({ input: Difference([soft(crossing), through]), normal: [0, up, 0], originOffset: up * mid })
                    const dir = [0, rise / len, -run / len], back = [0, rise / len, run / len]
                    parts.push([soft(through), dir], [half(1), back], [half(-1), back])
                })
                return Group([1, -1].flatMap(side => parts.map((q, i) => assets.wooden({
                    mesh: side > 0 ? q[0] : Mirror({ input: q[0], normal: [1, 0, 0] }),
                    material: assets.solid_wood, grain: q[1], across: [1, 0, 0], seed: 70 + i * 1.9 + side * 5,
                }))))
            produces: MESHES

    # SHELF PANELS.
    shelf_panels:
        part: shelf
        input:
            expression: |
                // Notched round the posts, meeting the front rail, side rails and the back.
                const { xi, xo, zb, zf, railIn, backFront, tops } = assets.d
                const wide = railIn + 0.001, p = params.post
                const zFront = zf - params.shelf_setback - params.shelf_edge_depth
                const right = [[xi, backFront], [xi, zb + p], [wide, zb + p], [wide, zf - p], [xi, zf - p], [xi, zFront]]
                const outline = Polygon({ points: [...right, ...right.map(q => [-q[0], q[1]]).reverse()] })
                const panel = Chamfer({ input: Extrude({ input: outline, height: params.shelf_thickness }), distance: 0.0004 })
                return Group(tops.map((y, i) => assets.wooden({
                    mesh: Transform({ input: panel, translate: [0, y - params.shelf_thickness, 0] }),
                    material: assets.shelf_wood, seed: 90 + i * 3.1,
                })))
            produces: MESHES

    # CLEATS: the strips that hold the top, inside the upper side rails.
    cleats:
        part: cleat
        input:
            expression: |
                const { xi, railIn, zb, zf, under } = assets.d
                const right = assets.board({ from: [xi, under - 0.019, zb + params.post], to: [railIn + 0.0005, under, zf - params.post], radius: 0.001 })
                return Group([right, Mirror({ input: right, normal: [1, 0, 0] })].map((mesh, i) => assets.wooden({
                    mesh, material: assets.solid_wood, grain: [0, 0, 1], seed: 120 + i,
                })))
            produces: MESHES

    # BACK: five plywood panels that meet at the shelves.
    back_panels:
        part: back_panel
        input:
            expression: |
                const { xi, tops, under, backFace, backFront } = assets.d
                const x = xi + params.back_lap
                const levels = [params.back_bottom, ...tops.slice(1), under]
                return Group([0, 1, 2, 3, 4].map(i => assets.wooden({
                    mesh: Transform({
                        input: Chamfer({ input: Box({ size: [2 * x, levels[i + 1] - levels[i] - 0.0008, backFront - backFace], anchor: [0.5, 0, 0] }), distance: 0.0003 }),
                        translate: [0, levels[i], backFace],
                    }),
                    material: assets.plywood, size: [1.44, 1.08], seed: 200 + i * 5.3,
                })))
            produces: MESHES

    # SCREWS: a low countersunk head with a cross recess, facing +Y.
    screw_head:
        doc: |
            A cross-head screw head, 1.4 mm high, seated 0.7 mm deep.
        params:
            diameter: 0.0065
        render:
            expression: |
                const r = params.diameter / 2
                const head = Cylinder({ radiusLow: r, radiusHigh: r * 0.82, height: 0.0014, resolution: 24 })
                const slot = Transform({ input: Box({ size: [r * 1.2, 0.0012, r * 0.28] }), translate: [0, 0.0007, 0] })
                return Difference([head, slot, Transform({ input: slot, rotate: [0, 90, 0] })])
            produces: MESHES

    # Black screws round the back.
    back_screws:
        part: screw
        input:
            expression: |
                const { xi, tops, under, backFace } = assets.d
                const half = xi + params.back_lap, x = half - 0.0065
                const levels = [params.back_bottom, ...tops.slice(1), under]
                const at = []
                for (let i = 0; i < 5; i++) {
                    const lo = levels[i], hi = levels[i + 1]
                    for (const f of [0.143, 0.5, 0.857]) at.push([-x, lo + (hi - lo) * f], [x, lo + (hi - lo) * f])
                    at.push([0, hi - 0.0055])
                }
                for (const s of [-1, 1]) at.push([s * (half - 0.052), under - 0.0055], [s * (half - 0.033), params.back_bottom + 0.007])
                at.push([0, params.back_bottom + 0.007])
                const head = Transform({ input: assets.screw_head({ diameter: params.screw_diameter }), rotate: [-90, 0, 0] })
                return ApplyMaterial({
                    input: Place({ input: head, positions: at.map(q => [q[0], q[1], backFace]) }),
                    material: assets.black_screw,
                })
            produces: MESHES

    # Brass screws in the cleats.
    cleat_screws:
        part: screw
        input:
            expression: |
                const { xi, zb, zf, under } = assets.d
                const head = Transform({ input: assets.screw_head({ diameter: 0.0075 }), rotate: [0, 0, 90] })
                const right = Place({ input: head, positions: [zb + params.post + 0.02, zf - params.post - 0.022].map(z => [xi, under - 0.0095, z]) })
                return ApplyMaterial({ input: Group([right, Mirror({ input: right, normal: [1, 0, 0] })]), material: assets.brass })
            produces: MESHES

render:
    op: RigidBody
    input:
        part: bookcase
        input:
            group:
              - asset: top
              - asset: posts
              - asset: front_rails
              - asset: side_rails
              - asset: braces
              - asset: shelf_panels
              - asset: cleats
              - asset: back_panels
              - asset: back_screws
              - asset: cleat_screws
