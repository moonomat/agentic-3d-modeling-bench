moon: "1.0"
doc: |
    Drive-end housing of a small car alternator: a die-cast aluminium shell with a
    mounting ear, a ribbed and windowed end face, a bearing hub, two square connector
    sockets, three screw lugs and the cast details inside the bowl.
    Meters, Y up. The scalar params are in meters. The outline tables are in millimetres,
    in plan view, as [x, z, corner radius] or [x, z, ...] rows.
params:
    # ── Shell ──
    drum_axis:
        default: [-0.0005, 0.02165]
        doc: Plan position [x, z] of the drum axis.
        category: Shell
    drum_radius: { default: 0.0652, doc: Outer radius of the drum wall at mid height., unit: m, category: Shell, min: 0.063, max: 0.068, step: 0.0001 }
    collar_radius: { default: 0.06875, doc: Outer radius of the stator collar at the open end., unit: m, category: Shell, min: 0.067, max: 0.072, step: 0.0001 }
    back_radius: { default: 0.06995, doc: Outer radius of the thicker wall under the mounting ear., unit: m, category: Shell, min: 0.068, max: 0.072, step: 0.0001 }
    bore_radius: { default: 0.0614, doc: Inner radius of the bowl at its deep end., unit: m, category: Shell, min: 0.058, max: 0.0625, step: 0.0001 }
    spigot_radius: { default: 0.0663, doc: Inner radius of the stator seat in the collar., unit: m, category: Shell, min: 0.064, max: 0.067, step: 0.0001 }
    rim_y: { default: -0.01493, doc: Height of the open rim at the bore center., unit: m, category: Shell }
    web_top: { default: 0.04345, doc: Height of the end face., unit: m, category: Shell, min: 0.042, max: 0.0445, step: 0.0001 }
    web_bottom: { default: 0.03944, doc: Height of the bowl's floor at the bore center., unit: m, category: Shell, min: 0.037, max: 0.041, step: 0.0001 }
    core_slope: { default: -0.0105, doc: Slope of the core-side faces along Z (rise per run)., category: Shell }
    # ── End face ──
    rib_top: { default: 0.04737, doc: Height of ribs and bosses and of the mounting ear., unit: m, category: End face, min: 0.045, max: 0.05, step: 0.0001 }
    ribs:
        default: [[-0.4, 21.5, -58.6, -13.75, 3.9], [-0.4, 21.5, 60, -11.6, 3.8], [0.1, 0, 0.75, -46, 5.35], [-18, 31, -55.3, 50.55, 3.7], [12, 34.4, 43.2, 66.0, 3.9]]
        doc: Ribs on the end face as [x1, z1, x2, z2, width] in mm.
        category: End face
    bosses:
        default: [[-39.05, -1.88, 8.9, 6.29], [39.07, -0.13, 8.9, 6.29], [0.4, -23.5, 5.85, 2.2], [50.45, 22.6, 8.9, 4.18], [-19.05, 52.3, 9.05, 2.65], [21.13, 60.96, 0, 6.32], [17.1, 73.75, 0, 2.15]]
        doc: Round bosses and through holes as [x, z, boss radius, hole radius] in mm. A boss radius of 0 leaves only the hole.
        category: End face
    windows:
        default:
          - [[-9.1, -36.04, 5.36], [-26.65, -30.09, 45], [-39.28, -21.14, 4.79], [-37.22, -16.29, 7.72], [-22.54, -0.97, 5.13], [-14.44, -6.37, 18.8], [-4.78, -9.48, 5.17]]
          - [[10.0, -35.5, 5.43], [27.09, -29.81, 52], [38.22, -20.72, 4.4], [39.39, -16.5, 5.05], [22.41, 0.07, 5.05], [13.72, -6.29, 25], [4.94, -9.11, 5.66]]
          - [[30.46, 28.23, 4.3], [56.07, 33.9, 5.85], [50.35, 48.22, 55], [43.85, 57.87, 4.84], [23.84, 41.93, 4.45]]
          - [[-39.28, 46.13, 4.91], [-25.13, 59.75, 2.82], [-25.66, 63.36, 1.56], [-30.51, 70.47, 4.98], [-40.89, 62.78, 58], [-49.27, 52.31, 4.82]]
        doc: Corners of the four cooling windows, in mm.
        category: End face
    # ── Mounting ear ──
    ear_center: { default: [0.00135, -0.06348], doc: "Plan position [x, z] of the pivot hole.", category: Ear }
    ear_radius: { default: 0.01378, doc: Radius of the ear around the pivot hole., unit: m, category: Ear, min: 0.011, max: 0.017, step: 0.0001 }
    ear_hole_radius: { default: 0.00495, doc: Radius of the pivot hole., unit: m, category: Ear, min: 0.003, max: 0.0065, step: 0.00005 }
    ear_feet: { default: [[-54.9, -19.4], [55.9, -16.8]], doc: Where the ear's straight flanks end on the drum., category: Ear }
    ear_bottom: { default: 0.03437, doc: "Height of the ear's underside, projected to the bore center.", unit: m, category: Ear }
    ear_pockets:
        default:
          - [[-13.37, -57.98, 1.79], [-9.99, -54.04, 1.77], [-9.08, -48.97, 0.8], [-18.58, -47.21, 2.98], [-18.97, -51.94, 3.32]]
          - [[14.99, -57.8, 1.97], [19.16, -52.68, 4.51], [20.39, -46.75, 1.79], [11.97, -48.16, 5.0], [8.85, -50.83, 2.67]]
        doc: Corners of the two shallow lightening pockets beside the pivot, in mm.
        category: Ear
    # ── Hub ──
    hub_axis: { default: [-0.00045, 0.02155], doc: "Plan position [x, z] of the shaft axis.", category: Hub }
    hub_radius: { default: 0.0218, doc: Outer radius of the bearing hub., unit: m, category: Hub, min: 0.019, max: 0.025, step: 0.0001 }
    hub_top: { default: 0.05842, doc: Height of the hub's end face., unit: m, category: Hub, min: 0.055, max: 0.063, step: 0.0001 }
    bearing_axis: { default: [-0.00041, 0.02198], doc: "Plan position [x, z] of the bearing seat.", category: Hub }
    bearing_radius: { default: 0.016, doc: Radius of the bearing seat., unit: m, category: Hub, min: 0.012, max: 0.0175, step: 0.0001 }
    # ── Connector sockets ──
    socket_top: { default: 0.05038, doc: Height of the socket walls., unit: m, category: Sockets, min: 0.046, max: 0.055, step: 0.0001 }
    socket_floor: { default: 0.0368, doc: Height of the socket floors., unit: m, category: Sockets }
    socket_size: { default: 0.0175, doc: Inside width of the square sockets., unit: m, category: Sockets, min: 0.014, max: 0.019, step: 0.0001 }
    socket_wall: { default: 0.0034, doc: Wall thickness of the sockets., unit: m, category: Sockets, min: 0.002, max: 0.0045, step: 0.0001 }
    sockets: { default: [[-1.45, 74.2], [-52.85, 20.6]], doc: "Socket centers [x, z] in mm: front, left.", category: Sockets }
    recess_floor: { default: 0.03035, doc: Height of the sunken terminal area around the front socket., unit: m, category: Sockets }
    recess_pad: { default: 0.03435, doc: Height of the raised pad around the terminal holes., unit: m, category: Sockets }
    block_bottom: { default: 0.02645, doc: Height of the core side below the sockets., unit: m, category: Sockets }
    # ── Lugs ──
    lugs:
        default: [[-60.25, -15.15, 7.75], [60.45, -12.7, 7.75], [-2.05, 91.2, 7.95]]
        doc: Screw lugs as [x, z, radius] in mm.
        category: Lugs
    lug_top: { default: 0.0054, doc: Height of the lugs' upper faces., unit: m, category: Lugs }
    lug_hole_radius: { default: 0.0025, doc: Radius of the screw holes., unit: m, category: Lugs, min: 0.0015, max: 0.0035, step: 0.00005 }
    # ── Inside details ──
    cable_clips:
        default: [[-31.25, 26.75, -62.6, 39.3], [-21.75, 43.85, 117.4, 39.4], [-11.15, 50.4, 0, 26.45], [8.35, 51.0, 180, 26.45]]
        doc: Cast cable clips inside the bowl as [x, z, turn in degrees, height of the face they hang from] in mm.
        category: Inside
    ejector_marks:
        default: [[-5.9, -34.5, 3], [7, -34.3, 3], [-25.8, 7, 4], [19.8, 6, 4], [34.4, 22.5, 4], [-51, 38.6, 4], [-26.7, 35.2, 3]]
        doc: Shallow round ejector pin marks on the bowl's floor as [x, z, radius] in mm.
        category: Inside
    # ── Finish ──
    textured: { default: true, doc: Cast grain texture on the raw surfaces. Off gives a plain finish and a much faster run., category: Finish }
    grain_size: { default: 0.02, doc: Width of one repeat of the cast grain., unit: m, category: Finish, min: 0.01, max: 0.05, step: 0.001 }
    cast_color: { default: [0.60, 0.605, 0.61, 1], doc: Tint of the raw die-cast skin (linear)., kind: color, category: Finish }
    machined_color: { default: [0.78, 0.785, 0.79, 1], doc: Tint of the machined aluminium (linear)., kind: color, category: Finish }
    steel_color: { default: [0.50, 0.49, 0.48, 1], doc: Tint of the steel bushes (linear)., kind: color, category: Finish }

assets:
    # ════════ HELPERS ════════
    rounded_polygon:
        doc: |
            A closed outline from [x, z, corner radius] rows in millimetres.
        params:
            corners: [[0, 0, 0], [10, 0, 0], [0, 10, 0]]
        render:
            expression: |
                const c = [...params.corners].map(p => [p[0] / 1000, p[1] / 1000, (p[2] ?? 0) / 1000])
                const pts = []
                c.forEach((p, i) => {
                    const a = c[(i + c.length - 1) % c.length], b = c[(i + 1) % c.length]
                    const la = Math.hypot(a[0] - p[0], a[1] - p[1]), lb = Math.hypot(b[0] - p[0], b[1] - p[1])
                    const u = [(a[0] - p[0]) / la, (a[1] - p[1]) / la], w = [(b[0] - p[0]) / lb, (b[1] - p[1]) / lb]
                    const half = Math.acos(Math.max(-1, Math.min(1, u[0] * w[0] + u[1] * w[1]))) / 2
                    if (p[2] <= 0 || half > 1.56) { pts.push([p[0], p[1]]); return }
                    const m = [u[0] + w[0], u[1] + w[1]], lm = Math.hypot(m[0], m[1])
                    const o = [p[0] + m[0] / lm * p[2] / Math.sin(half), p[1] + m[1] / lm * p[2] / Math.sin(half)]
                    const t = p[2] / Math.tan(half)
                    const a0 = Math.atan2(p[1] + u[1] * t - o[1], p[0] + u[0] * t - o[0])
                    const a1 = Math.atan2(p[1] + w[1] * t - o[1], p[0] + w[0] * t - o[0])
                    const sweep = Math.atan2(Math.sin(a1 - a0), Math.cos(a1 - a0))
                    const n = Math.max(2, Math.ceil(Math.abs(sweep) / 0.13))
                    for (let k = 0; k <= n; k++)
                        pts.push([o[0] + p[2] * Math.cos(a0 + sweep * k / n), o[1] + p[2] * Math.sin(a0 + sweep * k / n)])
                })
                return Polygon({ points: pts })
            produces: POLYGONS
    soften:
        doc: |
            Rounds the inner corners of an outline by `inner` and the outer ones by `outer` (meters).
        params:
            shape: { default: { empty: POLYGONS }, doc: Outline to round. }
            inner: 0.002
            outer: 0.001
        render:
            expression: |
                const o = (input, delta) => Offset({ input, delta, segmentsPerCorner: 10 })
                return o(o(o(params.shape, params.inner), -params.inner - params.outer), params.outer)
            produces: POLYGONS
    profiled_prism:
        doc: |
            An upright prism with drafted walls and rounded edges. The outline may have holes. Each
            profile row [y, offset] in millimetres grows the outline by the offset at that height.
        params:
            shape: { default: { empty: POLYGONS }, doc: Outline at offset 0. }
            profile: [[0, 0], [1, 0]]
        render:
            expression: |
                const prof = [...params.profile].map(r => [r[0] / 1000, r[1] / 1000])
                const least = Math.min(...prof.map(r => r[1]))
                const core = Simplify({ input: Offset({ input: params.shape, delta: least, segmentsPerCorner: 8 }), epsilon: 0.000014 })
                const n = prof.length - 1
                const m = Extrude({ input: core, height: n, divisions: n - 1 }).meshes[0]
                const V = [...m.vertices].map(v => [v[0], v[1], v[2]])
                const T = [...m.triangles].map(t => [t[0], t[1], t[2]])
                const key = v => Math.round(v[0] * 1e7) + "," + Math.round(v[2] * 1e7)
                // Outward directions of the walls that meet at each outline point.
                const walls = new Map()
                for (const t of T) {
                    const [a, b, c] = t.map(i => V[i])
                    const u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], w = [c[0] - a[0], c[1] - a[1], c[2] - a[2]]
                    const nx = u[1] * w[2] - u[2] * w[1], ny = u[2] * w[0] - u[0] * w[2], nz = u[0] * w[1] - u[1] * w[0]
                    const l = Math.hypot(nx, ny, nz)
                    if (l === 0 || Math.abs(ny) / l > 0.5) continue
                    for (const v of [a, b, c]) {
                        const list = walls.get(key(v)) ?? []
                        if (!list.some(q => Math.abs(q[0] - nx / l) + Math.abs(q[1] - nz / l) < 1e-4)) list.push([nx / l, nz / l])
                        walls.set(key(v), list)
                    }
                }
                const vertices = V.map(v => {
                    const level = Math.round(v[1]), list = walls.get(key(v)) ?? [[0, 0]]
                    let x = list.reduce((s, q) => s + q[0], 0), z = list.reduce((s, q) => s + q[1], 0)
                    const l = Math.hypot(x, z) || 1
                    x /= l; z /= l
                    const grow = (prof[level][1] - least) / Math.max(0.5, x * list[0][0] + z * list[0][1])
                    return [v[0] + x * grow, prof[level][0], v[2] + z * grow]
                })
                return Mesh({ vertices, triangles: T })
            produces: MESHES
    turned:
        doc: |
            A solid of revolution about an upright axis, from [radius, y] rows in meters.
        params:
            axis: [0, 0]
            outline: [[0, 0], [0.01, 0], [0.01, 0.01], [0, 0.01]]
            segments: 160
        render:
            expression: |
                return Transform({
                    input: Revolve({ input: Polygon({ points: [...params.outline].map(p => [p[0], p[1]]) }), resolution: params.segments }),
                    translate: [params.axis[0], 0, params.axis[1]],
                })
            produces: MESHES
    core_tilt:
        doc: |
            Slopes a solid along Z: every point moves up by slope times its distance from `pivot`.
        params:
            solid: { default: { empty: MESHES }, doc: Solid to slope. }
            slope: 0
            pivot: 0
        render:
            expression: |
                return Group(Range({ count: params.solid.length }).map(i => {
                    const m = params.solid.meshes[i]
                    return Mesh({
                        vertices: [...m.vertices].map(v => [v[0], v[1] + params.slope * (v[2] - params.pivot), v[2]]),
                        triangles: m.triangles,
                        material: m.material,
                    })
                }))
            produces: MESHES
    # Small makers shared by the parts below. Millimetres in, meters out.
    kit:
        doc: |
            One 2D stroke, disc or box in plan view, from millimetres.
        params:
            kind: { default: disc, choices: [disc, bar, box], doc: Shape to draw. }
            at: [0, 0]
            to: [0, 0]
            size: 1
        render:
            expression: |
                const [x, z] = [params.at[0] / 1000, params.at[1] / 1000], s = params.size / 1000
                const seat = (input, angle) => {
                    const c = Math.cos(angle), k = Math.sin(angle)
                    return Polygon({ points: input.map(p => [x + p[0] * c - p[1] * k, z + p[0] * k + p[1] * c]) })
                }
                if (params.kind === "disc")
                    return Polygon({ points: Range({ count: 72 }).map(i => [x + s * Math.cos(i * Math.PI / 36), z + s * Math.sin(i * Math.PI / 36)]) })
                const dx = params.to[0] / 1000 - x, dz = params.to[1] / 1000 - z
                const l = Math.hypot(dx, dz)
                return seat([[0, -s / 2], [l, -s / 2], [l, s / 2], [0, s / 2]], Math.atan2(dz, dx))
            produces: POLYGONS

    # ════════ MATERIALS ════════ procedural, tileable textures
    cast_grain:
        doc: |
            Seamless grain in 0..1: several octaves of periodic value noise.
        params:
            pixels: 256
            seed: 3
            cells: [12, 28, 64]
            weights: [0.45, 0.35, 0.2]
        render:
            expression: |
                const n = params.pixels
                const sum = new Array(n * n).fill(0)
                params.cells.forEach((c, o) => {
                    const g = [...Noise({ shape: [c, c], seed: params.seed + o * 17, scale: c * 0.93 })].map(r => [...r])
                    const s = t => t * t * (3 - 2 * t)
                    for (let y = 0; y < n; y++) {
                        const v = y * c / n, j = Math.floor(v), fy = s(v - j), j1 = (j + 1) % c
                        for (let x = 0; x < n; x++) {
                            const u = x * c / n, i = Math.floor(u), fx = s(u - i), i1 = (i + 1) % c
                            const top = g[j][i] * (1 - fx) + g[j][i1] * fx, low = g[j1][i] * (1 - fx) + g[j1][i1] * fx
                            sum[y * n + x] += params.weights[o] * (top * (1 - fy) + low * fy)
                        }
                    }
                })
                const lo = sum.reduce((a, b) => Math.min(a, b)), hi = sum.reduce((a, b) => Math.max(a, b))
                return Data(Range({ count: n }).map(y => sum.slice(y * n, y * n + n).map(v => (v - lo) / (hi - lo))))
    surface_maps:
        doc: |
            A metal finish from a grain field: color, roughness and normal map.
        params:
            grain: { default: { value: [[0, 0], [0, 0]] }, doc: Seamless grain in 0..1. }
            tint: [0.6, 0.6, 0.6, 1]
            shade: 0.12
            rough: [0.45, 0.62]
            bump: 1
            tile: 0.03
            title: metal
        render:
            expression: |
                const g = [...params.grain].map(r => [...r]), n = g.length
                const at = (y, x) => g[(y + n) % n][(x + n) % n]
                const normal = g.map((r, y) => r.map((_, x) => {
                    const dx = (at(y, x - 1) - at(y, x + 1)) * params.bump, dy = (at(y + 1, x) - at(y - 1, x)) * params.bump
                    const l = Math.hypot(dx, dy, 1)
                    return [dx / l / 2 + 0.5, dy / l / 2 + 0.5, 0.5 / l + 0.5]
                }))
                const color = g.map(r => r.map(v => [0, 1, 2].map(k => params.tint[k] * (1 + params.shade * (v - 0.6)))))
                const rough = g.map(r => r.map(v => params.rough[0] + (params.rough[1] - params.rough[0]) * (1 - v)))
                return Material({
                    color: Image({ input: Data(color), transfer: "srgb" }),
                    normal: Image(Data(normal)),
                    roughness: Image(Data(rough)),
                    metallicFactor: 1,
                    metallic: Image(Data(g.map(r => r.map(() => 1)))),
                    textureSizeInMeters: params.tile,
                    density: 2700,
                    name: params.title,
                })
            produces: MATERIAL
    cast_aluminium:
        expression: |
            return assets.surface_maps({
                grain: assets.cast_grain({ seed: 3 }), tint: params.cast_color,
                shade: 0.07, rough: [0.58, 0.68], bump: 0.32, tile: params.grain_size, title: "cast_aluminium",
            })
        produces: MATERIAL
    plain_aluminium:
        op: Material
        with:
            color: { param: cast_color }
            roughness: 0.55
            metallic: 1
            density: 2700
    machined_aluminium:
        op: Material
        with:
            color: { param: machined_color }
            roughness: 0.3
            metallic: 1
            density: 2700
    bush_steel:
        op: Material
        with:
            color: { param: steel_color }
            roughness: 0.38
            metallic: 1
            density: 7850

    # ════════ OUTSIDE ════════
    # Plan outline of the mounting ear: flanks tangent to the round tip, run down onto the drum.
    ear_outline:
        expression: |
            const [cx, cz] = params.ear_center, r = params.ear_radius
            const tangent = (p, side) => {
                const dx = p[0] / 1000 - cx, dz = p[1] / 1000 - cz, d = Math.hypot(dx, dz)
                const a = Math.atan2(dz, dx) + side * Math.acos(r / d)
                return [cx + r * Math.cos(a), cz + r * Math.sin(a)]
            }
            const [left, right] = params.ear_feet
            const wedge = Polygon({ points: [tangent(left, 1), [left[0] / 1000, left[1] / 1000], [-0.04, 0.012], [0.04, 0.012], [right[0] / 1000, right[1] / 1000], tangent(right, -1), [cx, cz]] })
            const tip = assets.kit({ at: [cx * 1000, cz * 1000], size: r * 1000 })
            return assets.soften({ shape: Union([wedge, tip]), inner: 0.0005, outer: 0.0018 })
        produces: POLYGONS
    # Collar, shoulder and drum wall up to the rounded edge of the end face.
    drum:
        expression: |
            const r = params.drum_radius, c = params.collar_radius, t = params.web_top
            const solid = assets.turned({ axis: params.drum_axis, outline: [
                [0, -0.02], [c + 0.00005, -0.02], [c - 0.0001, -0.0042], [c - 0.00045, -0.0032], [c - 0.0013, -0.0023],
                [r + 0.0009, -0.0011], [r + 0.0003, -0.0004], [r + 0.0002, 0.0005], [r + 0.0001, 0.02], [r - 0.0001, 0.038],
                [r - 0.0002, t - 0.0028], [r - 0.0005, t - 0.0017], [r - 0.0012, t - 0.0007], [r - 0.002, t - 0.0002], [r - 0.003, t], [0, t],
            ] })
            // Behind the lugs the collar ends on the ear's flanks.
            const front = Transform({ input: Box({ size: [0.2, 0.2, 0.2], anchor: [0.5, 0.5, 0] }), translate: [0, 0, -0.0165] })
            const behind = Transform({ input: Extrude({ input: assets.ear_outline, height: 0.2 }), translate: [0, -0.1, 0] })
            const slim = assets.turned({ axis: params.drum_axis, outline: [[0, -0.02], [r, -0.02], [r, t - 0.002], [0, t - 0.002]] })
            return Union([Intersection([solid, Union([front, behind])]), Intersection([solid, slim])])
        produces: MESHES
    # The thicker wall under the ear, cut to the ear's flanks.
    back_wall:
        expression: |
            const r = params.back_radius
            const wall = assets.turned({ axis: [params.drum_axis[0] + 0.0001, params.drum_axis[1] + 0.0004], outline: [[0, -0.02], [r, -0.02], [r, params.web_top], [0, params.web_top]] })
            const cut = Transform({ input: Extrude({ input: assets.ear_outline, height: 0.1 }), translate: [0, -0.05, 0] })
            return Intersection([wall, cut])
        produces: MESHES
    ear:
        expression: |
            const t = params.rib_top * 1000, b = params.ear_bottom * 1000
            const plate = assets.profiled_prism({ shape: assets.ear_outline, profile: [
                [b - 4, 0.45], [t - 3, 0.08], [t - 1.3, 0], [t - 0.6, -0.2], [t - 0.2, -0.55], [t, -1.2],
            ] })
            const [x, z] = params.ear_center.map(v => v * 1000)
            const face = assets.profiled_prism({ shape: assets.kit({ at: [x, z], size: 13.5 }), profile: [[t - 1, 0], [t + 0.25, 0], [t + 0.5, -0.25], [t + 0.62, -0.7]] })
            const under = assets.core_tilt({
                solid: Transform({ input: Box({ size: [0.2, 0.04, 0.3], anchor: [0.5, 1, 0.5] }), translate: [0, params.ear_bottom, 0] }),
                slope: params.core_slope, pivot: params.hub_axis[1],
            })
            // Above the drum the ear is part of the end face; only its rim band is raised.
            const drum = Extrude({ input: assets.kit({ at: [-0.33, 21.0], size: 64.4 }), height: 0.1 })
            return Difference([Union([plate, face]), under, drum])
        produces: MESHES
    lug_set:
        expression: |
            const t = params.lug_top * 1000
            const [ax, az] = params.drum_axis.map(v => v * 1000)
            return Union(params.lugs.map(([x, z, r]) => {
                const d = Math.hypot(ax - x, az - z), k = 13 / d
                const shape = Union([
                    assets.kit({ at: [x, z], size: r - 0.6 }),
                    assets.kit({ kind: "bar", at: [x, z], to: [x + (ax - x) * k, z + (az - z) * k], size: 2 * r - 1.2 }),
                    Intersection([assets.kit({ at: [ax, az], size: params.collar_radius * 1000 - 0.5 }), assets.kit({ at: [x, z], size: 17 })]),
                ])
                const blended = Intersection([assets.soften({ shape, inner: 0.0024, outer: 0.0005 }), assets.kit({ at: [x, z], size: r + 3.4 })])
                const upper = assets.profiled_prism({ shape: assets.soften({ shape: Union([
                    assets.kit({ at: [x, z], size: r }),
                    assets.kit({ kind: "bar", at: [x, z], to: [x + (ax - x) * k, z + (az - z) * k], size: 2 * r }),
                ]), inner: 0.0001, outer: 0.0028 }), profile: [[-20, 0.1], [-10, 0], [t - 2, -0.6], [t - 1.1, -0.85], [t - 0.45, -1.3], [t - 0.1, -1.9], [t, -2.5]] })
                const lower = assets.profiled_prism({ shape: blended, profile: [[-20, 0], [-4, 0]] })
                return Union([upper, lower])
            }))
        produces: MESHES

    # ════════ END FACE ════════
    # Ribs, bosses and the rim band of the ear, raised as one network.
    raised_outline:
        expression: |
            const k = assets.kit
            const disc = k({ at: [params.drum_axis[0] * 1000, params.drum_axis[1] * 1000], size: params.drum_radius * 1000 - 0.1 })
            const band = Difference([Union([assets.ear_outline, disc]), k({ at: [-0.33, 20.95], size: 62.7 })])
            // The band ends at the two ribs that run out to the drum's edge.
            const reach = Polygon({ points: [[-0.09, -0.1], [0.09, -0.1], [0.09, -0.0271], [0.0479, -0.0032], [0, 0.022], [-0.0504, -0.0067], [-0.09, -0.0305]] })
            const ribs = params.ribs.map(r => Union([
                k({ kind: "bar", at: [r[0], r[1]], to: [r[2], r[3]], size: r[4] }),
                k({ at: [r[2], r[3]], size: r[4] / 2 }),
            ]))
            const bosses = params.bosses.filter(b => b[2] > 0).map(b => k({ at: [b[0], b[1]], size: b[2] }))
            const limit = Union([assets.ear_outline, disc])
            return assets.soften({ shape: Intersection([limit, Union([Intersection([band, reach]), ...ribs, ...bosses])]), inner: 0.0022, outer: 0.0012 })
        produces: POLYGONS
    # Keeps raised parts inside the outer wall and rounds their outer edge.
    envelope:
        expression: |
            const r = params.drum_radius - 0.0002, t = params.rib_top
            return Union([
                assets.turned({ axis: params.drum_axis, outline: [[0, 0.02], [r, 0.02], [r, t - 0.0012], [r - 0.0003, t - 0.0005], [r - 0.0009, t], [0, t]] }),
                assets.profiled_prism({ shape: assets.ear_outline, profile: [[20, 0], [t * 1000 - 1.3, 0], [t * 1000 - 0.6, -0.2], [t * 1000 - 0.2, -0.55], [t * 1000, -1.2]] }),
            ])
        produces: MESHES
    raised_network:
        expression: |
            const t = params.rib_top * 1000, w = params.web_top * 1000
            const net = assets.profiled_prism({ shape: assets.raised_outline, profile: [
                [w - 3.5, 0.6], [w - 1, 0.6], [w - 0.25, 2.3], [w + 0.2, 1.15], [w + 0.6, 0.8], [w + 1.1, 0.6], [t - 1.2, 0.05], [t - 0.75, -0.08], [t - 0.38, -0.32], [t - 0.13, -0.68], [t, -1.15],
            ] })
            // A lower rib runs from the hub past the right-hand boss to the wall.
            const low = assets.profiled_prism({ shape: assets.soften({ shape: Union([
                assets.kit({ kind: "bar", at: [10, 22], to: [66, 22.5], size: 5.1 }), assets.kit({ at: [50.45, 22.6], size: 8.9 }),
            ]), inner: 0.0018, outer: 0.0012 }), profile: [[w - 3.5, 0.5], [w - 1, 0.5], [w - 0.2, 1.5], [w + 0.35, 0.45], [w + 1, 0], [w + 1.5, -0.25], [w + 1.8, -0.6], [w + 1.95, -1.1]] })
            const r = params.drum_radius
            const fall = assets.turned({ axis: params.drum_axis, outline: [[0, 0.03], [r - 0.0002, 0.03], [r - 0.0003, params.web_top - 0.0015], [r - 0.0007, params.web_top], [r - 0.0015, params.web_top + 0.0011], [r - 0.0027, params.web_top + 0.0017], [r - 0.0042, params.web_top + 0.00195], [0, params.web_top + 0.002]] })
            return Intersection([Union([net, Intersection([low, fall])]), assets.envelope])
        produces: MESHES
    hub:
        expression: |
            const r = params.hub_radius, t = params.hub_top, w = params.web_top
            const body = assets.turned({ axis: params.hub_axis, outline: [
                [0, 0.034], [r + 0.0002, 0.034], [r, w + 0.007], [r - 0.0003, t - 0.0027], [r - 0.0006, t - 0.0015],
                [r - 0.0012, t - 0.0007], [r - 0.0021, t - 0.0002], [r - 0.0032, t], [0, t],
            ] })
            // The foot fillet stops at the edge of the sunken terminal area.
            const foot = assets.turned({ axis: params.hub_axis, outline: [
                [0, w - 0.0025], [r + 0.0033, w - 0.0025], [r + 0.0033, w - 0.0003], [r + 0.0020, w + 0.0003], [r + 0.0012, w + 0.0010],
                [r + 0.0006, w + 0.0020], [r + 0.0002, w + 0.0032], [r - 0.0012, w + 0.0040], [0, w + 0.0040],
            ] })
            const land = Transform({ input: Box({ size: [0.1, 0.2, 0.1], anchor: [0.5, 0.5, 1] }), translate: [0, 0, params.hub_axis[1] + r - 0.0003] })
            return Union([body, Intersection([foot, land])])
        produces: MESHES

    # ════════ SOCKETS AND TERMINAL AREA ════════
    socket_outlines:
        expression: |
            const half = params.socket_size * 500 + params.socket_wall * 1000
            const square = ([x, z], h, r) => {
                const a = 1.1 * Math.PI / 180, c = Math.cos(a), s = Math.sin(a)
                return assets.rounded_polygon({ corners: [[-h, -h], [h, -h], [h, h], [-h, h]].map(p => [x + p[0] * c - p[1] * s, z + p[0] * s + p[1] * c, r]) })
            }
            const [front, left] = params.sockets
            return {
                front: square(front, half, 4.6), left: square(left, half, 4.4),
                inner: params.sockets.map(p => square(p, params.socket_size * 500, 1.5)),
            }
    # Front socket with the tall rib that ties it to the hub; left socket with its nose.
    socket_walls:
        expression: |
            const k = assets.kit, t = params.socket_top * 1000, w = params.web_top * 1000, o = assets.socket_outlines
            const top = [[w, 0.12], [t - 1.4, 0], [t - 0.6, -0.25], [t - 0.15, -0.75], [t, -1.4]]
            const [fx, fz] = params.sockets[0], [lx, lz] = params.sockets[1]
            const rib = k({ kind: "bar", at: [-1.2, 38], to: [-1.2, fz - 8], size: 3.4 })
            const front = assets.profiled_prism({ shape: assets.soften({
                shape: Union([o.front, rib, k({ at: [-1.25, 43.1], size: 3.1 })]), inner: 0.0026, outer: 0.0012,
            }), profile: [[28, 0.45], ...top] })
            const low = k({ kind: "bar", at: [-0.9, 38], to: [-0.9, fz - 8], size: 3.4 })
            const foot = assets.profiled_prism({ shape: assets.soften({ shape: low, inner: 0.0002, outer: 0.0005 }), profile: [[28, 3.1], [params.recess_floor * 1000 - 0.06, 3.1], [params.recess_floor * 1000 + 0.25, 2.3], [params.recess_floor * 1000 + 0.9, 1.5], [32.6, 1.1], [37, 0.75], [w, 0.15], [w + 4, -0.4], [w + 5, -0.6]] })
            const left = assets.profiled_prism({ shape: assets.soften({
                shape: Union([o.left, k({ at: [lx + 12.35, lz + 0.35], size: 3.1 })]), inner: 0.0045, outer: 0.0012,
            }), profile: [[34, 0.2], ...top] })
            const r = params.drum_radius
            const wall = assets.turned({ axis: params.drum_axis, outline: [[0, 0.02], [r + 0.00006, 0.02], [r - 0.00014, 0.038], [r - 0.0002, 0.0495], [r - 0.0006, 0.0502], [r - 0.0014, 0.0504], [0, 0.0505]] })
            const hubward = Transform({ input: Box({ size: [0.2, 0.2, 0.2], anchor: [0.5, 0.5, 0] }), translate: [0, 0, 0.038] })
            return Union([Intersection([Union([left, front]), wall]), Intersection([foot, hubward, wall])])
        produces: MESHES
    recess_cut:
        expression: |
            const f = params.recess_floor * 1000, w = params.web_top * 1000, k = assets.kit
            const area = assets.rounded_polygon({ corners: [
                [-9.6, 48.5, 3], [-6.6, 45.6, 2], [1.5, 43, 0], [14.7, 43.2, 3], [41.0, 71.3, 2], [66, 86, 0], [60, 110, 0], [-45, 110, 0], [-43, 89, 0], [-29.55, 79.8, 2], [-20.55, 61.9, 3], [-10, 61.4, 0],
            ] })
            const [bx, bz] = params.bosses[4]
            const neck = k({ kind: "bar", at: [bx, bz], to: [-9, 66], size: 4 })
            const shape = assets.soften({ shape: Difference([area, k({ at: [bx, bz], size: 10.1 }), neck]), inner: 0.0012, outer: 0.0018 })
            const cut = assets.profiled_prism({ shape, profile: [
                [f, -1.7], [f + 0.15, -1.15], [f + 0.6, -0.65], [f + 1.5, -0.35], [37, 0], [w - 1.7, 0.25], [w - 0.8, 0.55], [w - 0.25, 1.05], [w + 0.05, 1.5],
            ] })
            return cut
        produces: MESHES
    # Raised pad around the two terminal holes.
    recess_pad_solid:
        expression: |
            const k = assets.kit, f = params.recess_floor * 1000, p = params.recess_pad * 1000
            const [, , , , , b, s] = params.bosses
            const shape = assets.soften({ shape: Union([
                k({ at: [b[0], b[1]], size: 9.3 }), k({ at: [s[0], s[1]], size: 6 }),
                assets.rounded_polygon({ corners: [[6, 62, 0], [18, 62, 0], [20, 78, 0], [6, 78, 0]] }),
                assets.rounded_polygon({ corners: [[20.5, 51, 0], [25, 50, 0], [36, 62, 0], [31, 63.6, 0], [22, 68, 0], [14, 60, 0]] }),
            ]), inner: 0.0025, outer: 0.001 })
            const pad = assets.profiled_prism({ shape, profile: [[f - 1, 1.3], [f - 0.06, 1.3], [f + 0.35, 0.6], [f + 1.2, 0.2], [p - 0.9, -0.1], [p - 0.3, -0.5], [p, -1.2]] })
            const ring = assets.turned({ axis: params.drum_axis, outline: [[0, 0.02], [params.bore_radius + 0.001, 0.02], [params.bore_radius + 0.001, 0.04], [0, 0.04]] })
            return Intersection([pad, ring])
        produces: MESHES

    # ════════ INSIDE ════════ the bowl as one core, with the cast details left out of it
    # A cast cable clip: a bar with round ends, the crimped strap across it and a side pad.
    # Lies along Z and hangs down from y = 0.
    cable_clip:
        expression: |
            const p = (corners, profile) => assets.profiled_prism({ shape: assets.rounded_polygon({ corners }), profile })
            const drop = (d, soft) => [[-d, -soft], [-d + soft * 0.4, -soft * 0.35], [-d + soft, 0], [-0.5, 0.25], [0, 0.6], [1, 0.6]]
            const bar = p([[-1.55, -10.1, 1.5], [1.55, -10.1, 1.5], [1.55, 10.1, 1.5], [-1.55, 10.1, 1.5]], drop(3.7, 0.5))
            const strap = p([[-2.1, -4.6, 0.7], [1.6, -5.2, 0.7], [1.7, 5.2, 0.7], [-1.9, 5.2, 0.7]], drop(6.75, 0.6))
            const lip = p([[0.2, -2.6, 0.6], [2.1, -2.1, 0.8], [2.1, 2.4, 0.8], [0.2, 3.2, 0.6]], drop(4.6, 0.5))
            const pad = p([[1.2, -2.25, 0.7], [6.05, -2.25, 0.7], [6.05, 2.25, 0.7], [1.2, 2.25, 0.7]], drop(3.7, 0.5))
            return Union([bar, strap, lip, pad])
        produces: MESHES
    clip_set:
        expression: |
            return Union(params.cable_clips.map(([x, z, turn, y]) =>
                Transform({ input: assets.cable_clip, rotate: [0, turn, 0], translate: [x / 1000, y / 1000, z / 1000] })))
        produces: MESHES
    # Solid blocks under the sockets and the bosses on the bowl's floor.
    bowl_bosses:
        expression: |
            const k = assets.kit, b = params.block_bottom * 1000, w = params.web_bottom * 1000
            const hang = (y, soft, foot) => [[y, -soft], [y + soft * 0.12, -soft * 0.5], [y + soft * 0.4, -soft * 0.15], [y + soft, 0], [w - foot, 0.15], [w - foot * 0.4, 0.15 + foot * 0.2], [w, 0.15 + foot], [w + 1, 0.15 + foot]]
            const front = assets.rounded_polygon({ corners: [
                [-12.6, 40.1, 2], [15.1, 40.3, 3], [40.3, 67.0, 2], [66, 84, 0], [60, 110, 0], [-45, 110, 0], [-46, 82, 0], [-30.9, 75.5, 2], [-22.4, 59.5, 1.5], [-16.3, 58.8, 2], [-12.8, 54.5, 1],
            ] })
            const [lx, lz] = params.sockets[1]
            const left = assets.rounded_polygon({ corners: [[-80, lz - 10.9, 0], [lx + 9.8, lz - 10.8, 2.6], [lx + 9.5, lz + 10.4, 2.6], [-80, lz + 10.2, 0]] })
            const nut = assets.rounded_polygon({ corners: [[-30.5, 49.9, 1], [-30.5, 53.1, 1], [-22.6, 58.8, 1], [-12.8, 58, 1], [-12.8, 44, 1.5], [-15.2, 41.2, 1.5], [-20, 45, 1]] })
            const [nw, ne, n, e, t] = params.bosses
            // Horseshoe that keeps the terminal's M5 nut from turning.
            const hex = Polygon({ points: Range({ count: 6 }).map(i => [(t[0] - 0.35) / 1000 + 0.0046 * Math.cos(i * Math.PI / 3), t[1] / 1000 + 0.0046 * Math.sin(i * Math.PI / 3)]) })
            const mouth = assets.rounded_polygon({ corners: [[-19.5, 48.4, 0], [-28, 48.4, 0], [-28, 55.7, 0], [-19.5, 55.7, 0]] })
            const stop = assets.soften({ shape: Difference([k({ at: [t[0] - 0.55, t[1] - 0.35], size: 6.9 }), hex, mouth]), inner: 0.0002, outer: 0.0007 })
            const p = (shape, profile) => assets.profiled_prism({ shape, profile })
            return Union([
                p(front, hang(b, 1.3, 1.2)), p(left, hang(b, 1.3, 1.2)), p(nut, hang(34.85, 0.5, 0.5)),
                p(stop, [[28.2, -0.4], [28.6, 0], [35, 0.15]]),
                p(k({ at: [n[0], n[1]], size: 7.35 }), hang(35.62, 0.8, 0.8)),
                p(k({ at: [e[0], e[1]], size: 7.4 }), hang(35.7, 0.8, 1.2)),
                p(k({ at: [nw[0], nw[1]], size: 8.7 }), [[w - 0.75, -0.2], [w - 0.5, 0], [w + 1, 0.5]]),
                p(k({ at: [ne[0], ne[1]], size: 8.7 }), [[w - 0.75, -0.2], [w - 0.5, 0], [w + 1, 0.5]]),
            ])
        produces: MESHES
    # Everything the casting core removes: bowl, stator seat with three pads, details left standing.
    bowl_core:
        expression: |
            const w = params.web_bottom, r = params.bore_radius, s = params.spigot_radius, pad = 0.0624
            const axis = [params.drum_axis[0] - 0.00005, params.drum_axis[1] - 0.00025]
            const sector = (a, b) => Transform({ input: Extrude({ input: Polygon({ points: [
                [axis[0], axis[1]], ...Range({ count: 9 }).map(i => {
                    const t = (a + (b - a) * i / 8) * Math.PI / 180
                    return [axis[0] + 0.1 * Math.cos(t), axis[1] + 0.1 * Math.sin(t)]
                }),
            ] }), height: 0.1 }), translate: [0, -0.05, 0] })
            // Three pads with rounded inner corners stand in the seat.
            const ring = (lo, hi) => Difference([assets.kit({ at: [axis[0] * 1000, axis[1] * 1000], size: hi }), assets.kit({ at: [axis[0] * 1000, axis[1] * 1000], size: lo })])
            const wedge = (a, b) => Polygon({ points: [[axis[0], axis[1]], ...[a, (a + b) / 2, b].map(t => [axis[0] + 0.1 * Math.cos(t * Math.PI / 180), axis[1] + 0.1 * Math.sin(t * Math.PI / 180)])] })
            const pads = Union([[78, 104.6], [198.3, 224.4], [317.9, 344.7]].map(([a, b]) => Transform({
                input: Extrude({ input: assets.soften({ shape: Intersection([ring(61.5, 72), wedge(a, b)]), inner: 0.0001, outer: 0.0016 }), height: 0.1 }), translate: [0, -0.05, 0],
            })))
            const front = assets.turned({ axis, outline: [
                [0, -0.006], [r + 0.0005, -0.006], [r + 0.0005, 0], [r + 0.00025, 0.02], [r, 0.0375], [r - 0.00015, w - 0.0011], [r - 0.0005, w - 0.0005], [r - 0.001, w - 0.0001], [r - 0.0016, w], [0, w],
            ] })
            const back = Intersection([assets.turned({ axis: [axis[0], axis[1] + 0.0003], outline: [
                [0, -0.0036], [0.0656, -0.0036], [0.0653, 0], [0.0647, 0.02], [0.0641, 0.038], [0.0637, w - 0.0005], [0.0632, w - 0.0001], [0.0626, w], [0, w],
            ] }), sector(224.7, 317.6)])
            const seat = ApplyMaterial({ material: assets.machined_aluminium, input: Difference([
                assets.turned({ axis, outline: [[0, -0.03], [s, -0.03], [s, -0.0047], [r + 0.0007, 0], [0, 0]] }), pads,
            ]) })
            const back_seat = ApplyMaterial({ material: assets.machined_aluminium, input: Intersection([
                assets.turned({ axis: [axis[0], axis[1] + 0.0003], outline: [[0, -0.03], [0.06765, -0.03], [0.0675, -0.0049], [0.0656, -0.0034], [0, -0.0034]] }), sector(224.7, 317.6),
            ]) })
            const relief = ApplyMaterial({ material: assets.machined_aluminium, input: assets.turned({ axis, outline: [[0, -0.03], [pad, -0.03], [pad, -0.0047], [0, -0.0047]] }) })
            // The three pads end just short of the rim.
            const step = ApplyMaterial({ material: assets.machined_aluminium, input: assets.turned({ axis, outline: [[0, -0.03], [s, -0.03], [s, params.rim_y + 0.0005], [0, params.rim_y + 0.0005]] }) })
            const marks = Union(params.ejector_marks.map(([x, z, q]) => Extrude({ input: assets.kit({ at: [x, z], size: q }), height: w + 0.00025 })))
            const deep = Transform({ input: Box({ size: [0.2, 0.05, 0.2], anchor: [0.5, 0, 0.5] }), translate: [0, w - 0.004, 0] })
            const core = Difference([Union([front, back, seat, back_seat, relief, step, Intersection([marks, deep])]), assets.bowl_bosses, assets.clip_set])
            const below = ApplyMaterial({ material: assets.machined_aluminium, input: Transform({ input: Box({ size: [0.3, 0.05, 0.4], anchor: [0.5, 1, 0.5] }), translate: [0, params.rim_y, 0] }) })
            return assets.core_tilt({ solid: Union([core, below]), slope: params.core_slope, pivot: params.hub_axis[1] })
        produces: MESHES

    # ════════ OPENINGS ════════
    window_cuts:
        expression: |
            const w = params.web_top * 1000, b = params.web_bottom * 1000
            const all = params.windows.map(corners => assets.profiled_prism({
                shape: assets.rounded_polygon({ corners }),
                profile: [[b - 3, 1.1], [b - 0.2, 1.1], [b + 0.3, 0.6], [b + 1, 0.15], [b + 1.8, 0], [w - 0.4, 0], [w + 3, 0.1]],
            }))
            const pockets = params.ear_pockets.map(corners => assets.profiled_prism({
                shape: assets.rounded_polygon({ corners }),
                profile: [[w, -0.35], [w + 0.15, -0.1], [w + 1, 0], [w + 2.8, 0.2], [w + 3.5, 0.5], [w + 3.9, 1], [w + 6, 1]],
            }))
            return Union([...all, ...pockets])
        produces: MESHES
    # Bearing seat, shaft hole, screw and terminal holes: these are machined.
    machined_cuts:
        expression: |
            const turned = (axis, outline, segments = 64) => assets.turned({ axis, outline, segments })
            const mm = p => [p[0] / 1000, p[1] / 1000]
            const hub = params.hub_axis, br = params.bearing_radius
            const bearing = turned(params.bearing_axis, [[0, 0.03], [br, 0.03], [br, 0.0521], [0, 0.0521]], 128)
            const seat = turned(hub, [[0, 0.03], [0.00998, 0.03], [0.00998, 0.05335], [0.00165, 0.05335], [0.00165, 0.07], [0, 0.07]], 128)
            const dimples = [[-11.1, 15.13], [10.55, 15.57], [-0.7, 34.17]].map(p => turned(mm(p), [[0, 0.056], [0.0012, 0.056], [0.00205, 0.0574], [0.00235, 0.0586], [0, 0.0586]], 40))
            const holes = params.bosses.map(b => turned(mm(b), [[0, 0.02], [b[3] / 1000, 0.02], [b[3] / 1000, 0.055], [0, 0.055]]))
            const r = params.lug_hole_radius
            const screws = params.lugs.map(([x, z]) => turned([x / 1000, z / 1000], [[0, -0.02], [r + 0.0005, -0.02], [r + 0.0003, -0.0135], [r, -0.0128], [r, 0.0049], [r + 0.0005, 0.0056], [0, 0.0056]], 48))
            const f = params.socket_floor
            const terminals = params.sockets.map(p => turned(mm(p), [
                [0, 0.02], [0.00625, 0.02], [0.0062, params.block_bottom], [0.00505, 0.0292], [0.00505, f - 0.0014], [0.0084, f - 0.0014], [0.0084, f + 0.0005], [0, f + 0.0005],
            ]))
            const [ex, ez] = params.ear_center, er = params.ear_hole_radius
            const pivot = turned([ex, ez], [[0, 0.03], [er, 0.03], [er, 0.055], [0, 0.055]])
            // Annular groove around the insulated terminal and the two locating holes beside the hub.
            const t = params.bosses[4]
            const groove = Difference([turned(mm(t), [[0, 0.0424], [0.00605, 0.0424], [0.00605, 0.05], [0, 0.05]]), turned(mm(t), [[0, 0.04], [0.0045, 0.04], [0.0043, 0.0452], [0.0038, 0.0458], [0, 0.0458]])])
            const pins = [
                turned([-0.0196, 0.0313], [[0, 0.036], [0.00155, 0.036], [0.00155, 0.0475], [0.0028, 0.0476], [0.0029, 0.0600], [0, 0.0600]], 32),
                turned([-0.00125, 0.0435], [[0, 0.0473], [0.00145, 0.0476], [0.00165, 0.0503], [0.0024, 0.0504], [0.0024, 0.0600], [0, 0.0600]], 32),
                turned([-0.0013, 0.04395], [[0, 0.02], [0.0016, 0.02], [0.0015, 0.0283], [0, 0.0284]], 32),
            ]
            return ApplyMaterial({ input: Union([bearing, seat, ...dimples, ...holes, ...screws, ...terminals, pivot, groove, ...pins]), material: assets.machined_aluminium })
        produces: MESHES
    socket_cavities:
        expression: |
            const f = params.socket_floor * 1000, t = params.socket_top * 1000
            return Union(assets.socket_outlines.inner.map(shape => assets.profiled_prism({ shape, profile: [
                [f, -0.6], [f + 0.15, -0.4], [f + 1, -0.25], [t - 5, -0.1], [t - 0.6, 0], [t, 0.25], [t + 1, 0.25],
            ] })))
        produces: MESHES

    # ════════ PARTS ════════
    housing_shape:
        pipe:
          - expression: |
                const shell = Union([assets.drum, assets.back_wall, assets.ear, assets.lug_set])
                const face = Union([Difference([shell, assets.recess_cut]), assets.raised_network, assets.socket_walls, assets.recess_pad_solid, assets.hub])
                return Difference([face, assets.bowl_core, assets.window_cuts, assets.socket_cavities, assets.machined_cuts, assets.bush_seat])
            produces: MESHES
          - op: Smooth
            with:
                subdivisions: 0
                minSharpAngle: 38
    housing:
        part: housing
        input:
            if: { param: textured }
            then:
                pipe:
                  - asset: housing_shape
                  - expression: |
                        // Lays the grain on the surface: around the drum on the outer and inner walls,
                        // straight along X, Y or Z on everything else.
                        const [ax, az] = params.drum_axis, tile = params.grain_size, r = params.drum_radius
                        const around = Math.round(2 * Math.PI * r / tile)
                        // Swaps the long edge of needle-thin triangles with their flat neighbor, so no hairlines show.
                        // Corners closer than half a micron are one point, and triangles that shrink to a line are dropped.
                        const tidy = (V, N, all) => {
                            const ids = new Map(), first = [], id = V.map((v, i) => {
                                const key = Math.round(v[0] * 2e6) + "," + Math.round(v[1] * 2e6) + "," + Math.round(v[2] * 2e6)
                                if (!ids.has(key)) { ids.set(key, ids.size); first.push(v) }
                                const n = ids.get(key)
                                V[i] = first[n]
                                return n
                            })
                            const F = all.filter(f => id[f[0]] !== id[f[1]] && id[f[1]] !== id[f[2]] && id[f[2]] !== id[f[0]])
                            const d = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2])
                            // Longest edge and height of a triangle.
                            const flat = f => {
                                const [a, b, c] = f.map(k => V[k]), l = [d(a, b), d(b, c), d(c, a)], top = Math.max(...l), e = l.indexOf(top)
                                const u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], w = [c[0] - a[0], c[1] - a[1], c[2] - a[2]]
                                const area = Math.hypot(u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
                                return { e, h: top > 0 ? area / top : 0 }
                            }
                            const thin = 0.000003
                            const queue = []
                            F.forEach((f, t) => {
                                const a = V[f[0]], b = V[f[1]], c = V[f[2]]
                                const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], wx = c[0] - a[0], wy = c[1] - a[1], wz = c[2] - a[2]
                                const nx = uy * wz - uz * wy, ny = uz * wx - ux * wz, nz = ux * wy - uy * wx
                                const far = Math.max(ux * ux + uy * uy + uz * uz, wx * wx + wy * wy + wz * wz)
                                if (nx * nx + ny * ny + nz * nz <= 4 * thin * thin * far) queue.push(t)
                            })
                            if (queue.length === 0) return F
                            const edges = new Map(), name = (a, b) => id[a] * 1e6 + id[b]
                            F.forEach((f, t) => [0, 1, 2].forEach(k => edges.set(name(f[k], f[(k + 1) % 3]), t)))
                            for (let pass = 0; pass < 4; pass++) queue.forEach(t => {
                                const f = F[t]
                                const { e, h } = flat(f)
                                if (h > thin) return
                                const a = f[e], b = f[(e + 1) % 3], c = f[(e + 2) % 3], o = edges.get(name(b, a))
                                if (o === undefined || o === t) return
                                const g = F[o], j = [0, 1, 2].find(k => id[g[k]] === id[b] && id[g[(k + 1) % 3]] === id[a])
                                if (j === undefined) return
                                const gb = g[j], ga = g[(j + 1) % 3], x = g[(j + 2) % 3], gc = V.length
                                if (id[x] === id[c] || edges.has(name(c, x)) || edges.has(name(x, c))) return
                                const one = [ga, x, gc], two = [x, gb, gc]
                                V.push(V[c])
                                id.push(id[c])
                                N.push(N[ga])
                                if (Math.min(flat(one).h, flat(two).h) < h) { V.pop(); id.pop(); N.pop(); return }
                                const s = d(V[ga], V[c]) / Math.max(1e-12, d(V[ga], V[c]) + d(V[gb], V[c]))
                                const n = [0, 1, 2].map(k => N[ga][k] * (1 - s) + N[gb][k] * s), l = Math.hypot(...n) || 1
                                N[gc] = n.map(v => v / l)
                                edges.delete(name(a, b))
                                edges.delete(name(b, a))
                                F[t] = one
                                F[o] = two
                                for (const [q, i] of [[one, t], [two, o]]) [0, 1, 2].forEach(k => edges.set(name(q[k], q[(k + 1) % 3]), i))
                            })
                            return F
                        }
                        return Group(Range({ count: input.length }).map(i => {
                            const m = input.meshes[i]
                            const V = [...m.vertices].map(v => [v[0], v[1], v[2]]), N = [...m.normals].map(v => [v[0], v[1], v[2]])
                            const faces = tidy(V, N, [...m.triangles].map(t => [t[0], t[1], t[2]]))
                            const vertices = [], normals = [], uv = [], seen = new Map()
                            const triangles = faces.map(f => {
                                const [a, b, c] = f.map(k => V[k])
                                const u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], w = [c[0] - a[0], c[1] - a[1], c[2] - a[2]]
                                const n = [Math.abs(u[1] * w[2] - u[2] * w[1]), Math.abs(u[2] * w[0] - u[0] * w[2]), Math.abs(u[0] * w[1] - u[1] * w[0])]
                                const x = (a[0] + b[0] + c[0]) / 3 - ax, z = (a[2] + b[2] + c[2]) / 3 - az
                                const mid = Math.atan2(z, x), wall = n[1] < 0.8 * Math.hypot(n[0], n[2]) && Math.hypot(x, z) > 0.059 && Math.hypot(x, z) < 0.072
                                const side = wall ? (mid > 0 ? 3 : 4) : n[1] >= Math.max(n[0], n[2]) ? 1 : n[0] > n[2] ? 0 : 2
                                return f.map(k => {
                                    const key = k * 5 + side
                                    let at = seen.get(key)
                                    if (at === undefined) {
                                        const p = V[k]
                                        at = vertices.length
                                        seen.set(key, at)
                                        vertices.push(p)
                                        normals.push(N[k])
                                        if (side > 2) {
                                            let turn = Math.atan2(p[2] - az, p[0] - ax)
                                            if (turn - mid > Math.PI) turn -= 2 * Math.PI
                                            if (mid - turn > Math.PI) turn += 2 * Math.PI
                                            uv.push([turn / (2 * Math.PI) * around, -p[1] / tile])
                                        } else uv.push(side === 1 ? [p[0] / tile, p[2] / tile] : side === 0 ? [p[2] / tile, -p[1] / tile] : [p[0] / tile, -p[1] / tile])
                                    }
                                    return at
                                })
                            })
                            return Mesh({ vertices, triangles, normals, materialUVs: uv, material: m.material })
                        }))
                    produces: MESHES
                  - op: ApplyMaterial
                    with: { material: { asset: cast_aluminium } }
            else:
                pipe:
                  - asset: housing_shape
                  - op: ApplyMaterial
                    with: { material: { asset: plain_aluminium } }
    bush_seat:
        expression: |
            const [x, z] = params.ear_center
            return assets.turned({ axis: [x, z], outline: [[0, 0.03], [0.00765, 0.03], [0.00765, 0.055], [0, 0.055]] })
        produces: MESHES
    # Slotted steel bush pressed into the mounting ear.
    pivot_bush:
        pipe:
          - expression: |
                const r = params.ear_hole_radius, o = 0.00765, t = params.rib_top + 0.0007
                const b = params.ear_bottom + params.core_slope * (params.ear_center[1] - params.hub_axis[1]) + 0.0006
                return assets.turned({ axis: params.ear_center, segments: 96, outline: [
                    [r, b + 0.0004], [r + 0.0004, b], [o - 0.0004, b], [o, b + 0.0004], [o, t - 0.0005], [o - 0.0005, t], [r + 0.0004, t], [r, t - 0.0004],
                ] })
            produces: MESHES
          - op: Smooth
            with:
                subdivisions: 0
                minSharpAngle: 30
          - op: ApplyMaterial
            with:
                material:
                    asset: bush_steel
          - part: bush
render:
    pipe:
      - group:
          - asset: housing
          - asset: pivot_bush
      - op: RigidBody
