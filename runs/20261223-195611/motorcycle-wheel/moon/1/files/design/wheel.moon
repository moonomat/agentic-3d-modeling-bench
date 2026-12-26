moon: "1.0"
doc: |
    A spoked motorcycle rear wheel: tyre with cut tread, aluminium rim, 36 crossed
    spokes, drum-brake hub, chain sprocket, valve and spoke balance weight.
    Built around the Y axis (sprocket side up, y = 0 near the sprocket-side flange),
    then stood up into the pose of the scan. Angles run counter-clockwise as seen
    from the sprocket side, starting at +X. Meters.
params:
    position:
        default: [0.00469, -0.0005, 0]
        doc: Point of the wheel axis at hub height zero, in the scan's coordinates.
        kind: position
        unit: m
        category: Pose
    rotation:
        default: [88.1555, -0.8871, 0.0286]
        doc: Rotation that stands the wheel up; 90, 0, 0 is an axis exactly along Z.
        kind: rotation
        unit: deg
        category: Pose
    mid_plane:
        default: -0.0297
        doc: Height of the centre plane of rim and tyre on the wheel axis.
        unit: m
        category: Pose
    segments:
        default: 184
        doc: Segments around the full circle of the turned parts.
        category: Quality
        min: 46
        max: 368
        step: 2
    tread_pitches:
        default: 46
        doc: Number of tread blocks around the tyre.
        category: Tyre
        min: 20
        max: 70
        step: 1
    tread_phase:
        default: -176.91
        doc: Angle of a gap between shoulder blocks on the sprocket side.
        unit: deg
        category: Tyre
    block_groove_depth:
        default: 0.0055
        doc: Depth of the grooves around the shoulder blocks.
        unit: m
        category: Tyre
        min: 0.001
        max: 0.007
        step: 0.0005
    rib_groove_depth:
        default: 0.0029
        doc: Depth of the stepped grooves beside the centre rib.
        unit: m
        category: Tyre
        min: 0.0005
        max: 0.005
        step: 0.0001
    centre_groove_depth:
        default: 0.0013
        doc: Depth of the centre groove.
        unit: m
        category: Tyre
        min: 0.0003
        max: 0.004
        step: 0.0001
    tie_bars:
        default: [-106.5, -12, 73.5, 167.25]
        doc: Angles in degrees of the wear bars that interrupt the centre and drum-side grooves.
        category: Tyre
    spokes_per_ring:
        default: 9
        doc: Spokes in each of the four rings (outer and inner on both flanges).
        category: Spokes
        min: 5
        max: 12
        step: 1
    spoke_phase:
        default: 2
        doc: Angle of the first spoke hole.
        unit: deg
        category: Spokes
    spoke_diameter:
        default: 0.0039
        doc: Diameter of the spoke wire.
        unit: m
        category: Spokes
        min: 0.002
        max: 0.006
        step: 0.0001
    spoke_hole_radius:
        default: 0.0955
        doc: Radius of the spoke hole circle in the hub flanges.
        unit: m
        category: Spokes
    rusty_spokes:
        default: [0, 1, 2, 4, 6, 9, 11, 12, 13, 14, 18, 21, 24, 27, 28, 32]
        doc: Spokes that are rusty instead of grey, numbered ring by ring.
        category: Spokes
    teeth:
        default: 38
        doc: Number of sprocket teeth.
        category: Sprocket
        min: 24
        max: 60
        step: 1
    tooth_phase:
        default: -2.44
        doc: Angle of one tooth tip.
        unit: deg
        category: Sprocket
    tip_radius:
        default: 0.1001
        doc: Radius at the tooth tips.
        unit: m
        category: Sprocket
    root_radius:
        default: 0.0919
        doc: Radius at the bottom of the tooth gaps.
        unit: m
        category: Sprocket
    lightening_radius:
        default: 0.01575
        doc: Radius of the eight round holes in the sprocket.
        unit: m
        category: Sprocket
        min: 0.005
        max: 0.017
        step: 0.0005
    bolt_phase:
        default: 57.1
        doc: Angle of the first sprocket bolt; the ribs inside the drum follow it.
        unit: deg
        category: Hub
    bolt_circle:
        default: 0.0527
        doc: Radius of the circle of the four sprocket bolts.
        unit: m
        category: Hub
    valve_angle:
        default: -153.2
        doc: Angle of the tyre valve.
        unit: deg
        category: Rim
    weight_spoke:
        default: 7
        doc: Index of the outer sprocket-side spoke that carries the balance weight.
        category: Spokes
        min: 0
        max: 8
        step: 1

assets:
    # ── MATERIALS ── procedural colour, roughness and relief from seeded noise.
    worn:
        doc: |
            A worn surface: `base` mixed towards `grime` where a blotchy noise is high,
            with fine grain. The noise is mirrored so that the texture tiles.
        params:
            base:
                default: [0.5, 0.5, 0.5]
                doc: Clean colour, sRGB.
            grime:
                default: [0.3, 0.25, 0.2]
                doc: Colour of dirt or rust, sRGB.
            amount:
                default: 0.5
                doc: Share of the surface covered by grime.
            metal:
                default: 0.8
                doc: Metalness of the clean surface.
            rough:
                default: [0.4, 0.8]
                doc: Roughness of the clean and of the grimy surface.
            grain:
                default: 0.06
                doc: Strength of the fine brightness grain.
            relief:
                default: 1
                doc: Strength of the surface relief.
            size:
                default: 0.12
                doc: Size of one texture tile.
                unit: m
            seed: 1
        assets:
            field:
                expression: |
                    const n = 256
                    const idx = Data(Array.from({ length: 2 * n }, (_, i) => i < n ? i : 2 * n - 1 - i))
                    const tile = f => Gather({ input: Gather({ input: f, indices: idx, axis: 0 }), indices: idx, axis: 1 })
                    const norm = f => (f - Min(f)) / (Max(f) - Min(f))
                    const blot = norm(Noise({ shape: [n, n], seed: params.seed, scale: 5, type: "fbm", octaves: 5, persistence: 0.6 }))
                    const fine = norm(Noise({ shape: [n, n], seed: params.seed + 7, scale: 64, type: "fbm", octaves: 2 }))
                    const edge = 1 - params.amount
                    const mask = Smoothstep({ input: blot * 0.95 + fine * 0.05, edge0: edge - 0.45, edge1: edge + 0.45 })
                    return { mask: tile(mask), fine: tile(fine) }
        render:
            op: Material
            with:
                color:
                    expression: |
                        const { mask, fine } = assets.field
                        const shade = 1 + (fine - 0.5) * 2 * params.grain
                        const ch = i => (params.base[i] * (1 - mask) + params.grime[i] * mask) * shade
                        return Image(Clamp({ input: StackAxis({ input: [ch(0), ch(1), ch(2)], axis: 2 }), min: 0, max: 1 }))
                    produces: IMAGE
                roughness:
                    expression: |
                        const { mask, fine } = assets.field
                        return Image(Clamp({ input: params.rough[0] * (1 - mask) + params.rough[1] * mask + (fine - 0.5) * 0.08, min: 0.05, max: 1 }))
                    produces: IMAGE
                metallic:
                    expression: |
                        return Image(params.metal * (1 - assets.field.mask * 0.35))
                    produces: IMAGE
                normal:
                    expression: |
                        const n = 512
                        const h = assets.field.fine * 0.5 + assets.field.mask
                        const next = Data(Array.from({ length: n }, (_, i) => (i + 1) % n))
                        const k = params.relief
                        const dx = (h - Gather({ input: h, indices: next, axis: 1 })) * k
                        const dy = (Gather({ input: h, indices: next, axis: 0 }) - h) * k
                        const l = Sqrt(dx * dx + dy * dy + 1)
                        return Image(StackAxis({ input: [dx / l * 0.5 + 0.5, dy / l * 0.5 + 0.5, 1 / l * 0.5 + 0.5], axis: 2 }))
                    produces: IMAGE
                textureSizeInMeters:
                    param: size
    rubber:
        use:
            asset: worn
        with:
            base: [0.215, 0.208, 0.195]
            grime: [0.285, 0.262, 0.225]
            amount: 0.42
            metal: 0
            rough: [0.52, 0.72]
            grain: 0.05
            relief: 0.6
            size: 0.2
            seed: 11
    rim_metal:
        use:
            asset: worn
        with:
            base: [0.52, 0.525, 0.52]
            grime: [0.44, 0.43, 0.405]
            amount: 0.38
            metal: 0.85
            rough: [0.34, 0.46]
            grain: 0.03
            relief: 0.25
            size: 0.16
            seed: 23
    cast_metal:
        use:
            asset: worn
        with:
            base: [0.51, 0.485, 0.44]
            grime: [0.4, 0.37, 0.32]
            amount: 0.42
            metal: 0.5
            rough: [0.5, 0.65]
            grain: 0.04
            relief: 0.8
            size: 0.14
            seed: 31
    spoke_metal:
        use:
            asset: worn
        with:
            base: [0.415, 0.4, 0.365]
            grime: [0.35, 0.32, 0.27]
            amount: 0.45
            metal: 0.55
            rough: [0.45, 0.7]
            grain: 0.06
            relief: 0.5
            size: 0.18
            seed: 43
    spoke_rust:
        use:
            asset: worn
        with:
            base: [0.345, 0.285, 0.225]
            grime: [0.31, 0.235, 0.175]
            amount: 0.5
            metal: 0.25
            rough: [0.65, 0.88]
            grain: 0.08
            relief: 0.6
            size: 0.18
            seed: 47
    sprocket_steel:
        use:
            asset: worn
        with:
            base: [0.365, 0.335, 0.285]
            grime: [0.29, 0.255, 0.2]
            amount: 0.5
            metal: 0.4
            rough: [0.48, 0.65]
            grain: 0.05
            relief: 0.8
            size: 0.1
            seed: 53
    greasy_steel:
        use:
            asset: worn
        with:
            base: [0.26, 0.235, 0.195]
            grime: [0.185, 0.165, 0.13]
            amount: 0.5
            metal: 0.4
            rough: [0.35, 0.65]
            grain: 0.06
            relief: 0.8
            size: 0.07
            seed: 61
    drum_steel:
        use:
            asset: worn
        with:
            base: [0.31, 0.28, 0.225]
            grime: [0.25, 0.2, 0.14]
            amount: 0.5
            metal: 0.5
            rough: [0.45, 0.85]
            grain: 0.04
            relief: 0.4
            size: 0.1
            seed: 71
    brass:
        op: Material
        with:
            color: [0.17, 0.135, 0.085, 1]
            roughness: 0.45
            metallic: 0.8
    lead:
        op: Material
        with:
            color: [0.14, 0.13, 0.11, 1]
            roughness: 0.6
            metallic: 0.5

    # ── TYRE ── half cross-section [radius, distance from the mid-plane], crown to bead.
    tyre_section:
        value:
          - [0.3146, 0]
          - [0.3146, 0.0046]
          - [0.3145, 0.0093]
          - [0.3141, 0.014]
          - [0.3133, 0.0187]
          - [0.3121, 0.0233]
          - [0.3107, 0.0281]
          - [0.3089, 0.0328]
          - [0.3062, 0.0371]
          - [0.3028, 0.0408]
          - [0.2989, 0.044]
          - [0.295, 0.0472]
          - [0.291, 0.0501]
          - [0.2852, 0.0497]
          - [0.2796, 0.0485]
          - [0.2748, 0.0477]
          - [0.2703, 0.0467]
          - [0.266, 0.0454]
          - [0.262, 0.0439]
          - [0.2583, 0.0423]
          - [0.2549, 0.0405]
          - [0.2516, 0.0387]
          - [0.2487, 0.0367]
          - [0.2461, 0.0342]
          - [0.2441, 0.0312]
    tyre_blank:
        pipe:
          - op: Polygon
            with:
                points:
                    expression: |
                        // Smooth the half section with a Catmull-Rom spline, keeping the
                        // shoulder edge (row 12) sharp, then mirror it.
                        const p = assets.tyre_section.map(q => [q[0], q[1]]), edge = 12, fine = []
                        const at = (i, j) => (j < 0 ? [p[1][0], -p[1][1]] : j >= p.length ? p[p.length - 1]
                            : (i < edge && j > edge) || (i >= edge && j < edge) ? p[edge] : p[j])
                        for (let i = 0; i < p.length - 1; i++) {
                            const [a, b, c, d] = [at(i, i - 1), p[i], p[i + 1], at(i, i + 2)]
                            for (const t of [0, 0.5]) fine.push([0, 1].map(k => 0.5 * (2 * b[k] + (c[k] - a[k]) * t
                                + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t * t * t)))
                        }
                        fine.push(p[p.length - 1], [0.2405, 0.0305])
                        const y = params.mid_plane
                        return [...fine.map(q => [q[0], y - q[1]]).reverse(), ...fine.slice(1).map(q => [q[0], y + q[1]])]
          - op: Revolve
            with:
                resolution:
                    param: segments
    # Every groove is a strip cutter that follows the tyre surface: stations of
    # [angle, section angle, half width on top, half width at the floor, depth].
    tread_cutters:
        expression: |
            const sec = assets.tyre_section.map(q => [q[0], q[1]]), rc = 0.262, rad = Math.PI / 180
            const polar = sec.map(q => [Math.atan2(q[1], q[0] - rc) / rad, Math.hypot(q[1], q[0] - rc)])
            const rho = phi => {
                const f = Math.abs(phi)
                let i = 0
                while (i < polar.length - 2 && polar[i + 1][0] < f) i++
                const [a, b] = [polar[i], polar[i + 1]], t = (f - a[0]) / (b[0] - a[0])
                return a[1] + (b[1] - a[1]) * t
            }
            const point = (th, phi, lift) => {
                const s = rho(phi) + lift, r = rc + s * Math.cos(phi * rad)
                return [r * Math.cos(th * rad), params.mid_plane + s * Math.sin(phi * rad), -r * Math.sin(th * rad)]
            }
            const sub = (a, b) => a.map((v, i) => v - b[i])
            const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
            const unit = a => { const l = Math.hypot(...a); return a.map(v => v / l) }
            const strip = (st, closed) => {
                const n = st.length, vertices = [], triangles = []
                const over = 0.0025
                st.forEach(([th, phi, top, floor, depth], i) => {
                    const prev = st[closed ? (i + n - 1) % n : Math.max(i - 1, 0)]
                    const next = st[closed ? (i + 1) % n : Math.min(i + 1, n - 1)]
                    const c = point(th, phi, 0)
                    const up = unit(sub(point(th, phi, 0.001), c))
                    const dirs = [sub(c, point(prev[0], prev[1], 0)), sub(point(next[0], next[1], 0), c)]
                        .filter(d => Math.hypot(...d) > 1e-7).map(unit)
                    const along = unit(dirs.length > 1 ? dirs[0].map((v, k) => v + dirs[1][k]) : dirs[0])
                    const side = unit(cross(up, along))
                    const miter = 1 / Math.max(0.6, Math.abs(cross(up, dirs[0]).reduce((s, v, k) => s + v * side[k], 0)))
                    const wide = top + (top - floor) * over / Math.max(depth, 0.001)
                    for (const [w, h] of [[-wide, over], [-floor, -depth], [floor, -depth], [wide, over]])
                        vertices.push(c.map((v, k) => v + side[k] * w * miter + up[k] * h))
                })
                for (let i = 0; i < (closed ? n : n - 1); i++) {
                    const a = 4 * i, b = 4 * ((i + 1) % n)
                    for (let k = 0; k < 4; k++) {
                        const l = (k + 1) % 4
                        triangles.push([a + k, b + l, b + k], [a + k, a + l, b + l])
                    }
                }
                if (!closed) {
                    const e = 4 * (n - 1)
                    triangles.push([0, 2, 1], [0, 3, 2], [e, e + 1, e + 2], [e, e + 2, e + 3])
                }
                return Mesh({ vertices, triangles })
            }
            const N = params.tread_pitches, pitch = 360 / N, cutters = []
            const bars = Array.from(params.tie_bars), barHalf = 1.4
            const offBar = th => bars.every(b => Math.abs((((th - b) % 360) + 540) % 360 - 180) > barHalf)
            // Splits a closed run of stations where the wear bars bridge the groove.
            const bridged = st => {
                const start = st.findIndex((s, i) => !offBar(s[0]) && offBar(st[(i + 1) % st.length][0]))
                if (start < 0) return cutters.push(strip(st, true))
                let run = []
                for (let i = 1; i <= st.length; i++) {
                    const s = st[(start + i) % st.length]
                    if (offBar(s[0])) run.push(s)
                    else { if (run.length > 1) cutters.push(strip(run, false)); run = [] }
                }
                if (run.length > 1) cutters.push(strip(run, false))
            }
            for (const side of [1, -1]) {
                const phase = params.tread_phase + (side > 0 ? 0 : pitch / 2)
                const ribs = [], blocks = []
                for (let i = 0; i < N; i++) {
                    const th = u => phase + (i + u) * pitch
                    const D = params.rib_groove_depth, B = params.block_groove_depth
                    // Stepped groove beside the centre rib: long outer runs, short inner runs.
                    for (const [u, phi, d] of [[-0.26, 26.8, D], [-0.13, 27, D], [0, 27, D], [0.13, 27, D], [0.26, 26.8, D],
                        [0.31, 25.6, D * 0.95], [0.38, 21.8, D * 0.7], [0.43, 20.9, D * 0.6], [0.5, 20.8, D * 0.6], [0.57, 20.9, D * 0.6],
                        [0.62, 21.8, D * 0.7], [0.69, 25.6, D * 0.95]])
                        ribs.push([th(u), side * phi, 0.0027, 0.0012, d])
                    // Zigzag groove between tread and shoulder blocks.
                    for (const [u, phi] of [[-0.12, 50.1], [0, 50.8], [0.12, 50.1], [0.31, 46.9], [0.5, 43.6], [0.69, 46.9]])
                        blocks.push([th(u), side * phi, 0.0039, 0.0017, B])
                    // Gap between two shoulder blocks, running out on the sidewall.
                    cutters.push(strip([[49, 0.96], [54, 0.94], [59.9, 1], [62, 0.8], [65, 0.55], [70, 0.21], [75, 0.03], [79, -0.12]]
                        .map(([phi, d], k) => [th(0), side * phi, 0.0056 + k * 0.00018, 0.0038 + k * 0.00018, B * d]), false))
                }
                cutters.push(strip(blocks, true))
                side > 0 ? cutters.push(strip(ribs, true)) : bridged(ribs)
            }
            bridged(Array.from({ length: 360 }, (_, i) => [i - 180, 0, 0.0019, 0.0003, params.centre_groove_depth]))
            return Union(cutters)
        produces: MESHES
    tyre_cut:
        pipe:
          - op: Difference
            input:
                items:
                  - asset: tyre_blank
                  - asset: tread_cutters
          - op: Smooth
            with:
                subdivisions: 0
                minSharpAngle: 35
    tyre:
        pipe:
          - expression: |
                // Wraps the rubber texture around the tyre: u follows the angle (a whole
                // number of tiles, so it closes), v the way around the cross-section.
                const pi = Math.PI, size = 0.2
                return Group(assets.tyre_cut.meshes.map(m => {
                    const n = m.vertexCount
                    const [x, y, z] = Split({ input: m.vertices, axis: 1 })
                    const ang = Atan2({ input: z, other: x }) / (2 * pi)
                    const sec = Atan2({ input: y - params.mid_plane, other: Sqrt(x * x + z * z) - 0.262 }) / (2 * pi)
                    // A second copy of every vertex, one turn on, serves the triangles across the seam.
                    const twice = Range({ count: 2 * n }) % n
                    const turn = Floor(Range({ count: 2 * n }) / n)
                    const copy = a => Gather({ input: a, indices: twice, axis: 0 })
                    const flat = Reshape({ input: m.triangles, newShape: [-1] })
                    const corner = Reshape({ input: Gather({ input: ang, indices: flat, axis: 0 }), newShape: [-1, 3] })
                    const behind = Step({ input: Reshape({ input: Max({ input: corner, axis: 1 }), newShape: [-1, 1] }) - corner, edge: 0.5 })
                    return Mesh({
                        vertices: copy(m.vertices), normals: copy(m.normals), material: assets.rubber,
                        triangles: m.triangles + Round(behind) * n,
                        materialUVs: StackAxis({ input: [(copy(ang) + turn) * Math.round(2 * pi * 0.3 / size), copy(sec) * Math.round(2 * pi * 0.05 / size)], axis: 1 }),
                    })
                }))
            produces: MESHES
          - part: tyre

    # ── RIM ── visible face as [radius, distance from the mid-plane], well to edge.
    rim_blank:
        pipe:
          - op: Polygon
            with:
                points:
                    expression: |
                        const half = [
                            [0.219, 0], [0.2192, 0.003], [0.2202, 0.0055], [0.2212, 0.0072], [0.222, 0.0087], [0.2229, 0.0102],
                            [0.2238, 0.0117], [0.2246, 0.0132], [0.2253, 0.0147], [0.2259, 0.0162], [0.2263, 0.0177],
                            [0.2268, 0.0207], [0.2274, 0.0247], [0.228, 0.0297], [0.2284, 0.0315], [0.2291, 0.033],
                            [0.2303, 0.0345], [0.2322, 0.0353], [0.235, 0.0354], [0.2385, 0.0351], [0.241, 0.0344],
                            [0.2427, 0.0331], [0.2435, 0.0318], [0.2434, 0.0308], [0.2405, 0.0305],
                        ]
                        const y = params.mid_plane
                        return [...half.map(q => [q[0], y - q[1]]).reverse(), ...half.slice(1).map(q => [q[0], y + q[1]])]
          - op: Revolve
            with:
                resolution:
                    param: segments

    # ── SPOKES ── four rings: outer and inner spokes on both hub flanges. Holes and
    # nipples share one angular grid; each spoke spans one full step of its ring.
    spoke_table:
        expression: |
            const step = 360 / params.spokes_per_ring, rad = Math.PI / 180, list = []
            const at = (th, r, y) => [r * Math.cos(th * rad), y, -r * Math.sin(th * rad)]
            // [hole offset in quarter steps, turn, height of the wire at the hub, height of the head, height at the rim]
            const rings = [
                [2, -1, 0.0018, -0.0086, -0.0259],
                [0, 1, -0.0113, -0.002, -0.026],
                [3, 1, -0.0628, -0.0535, -0.0337],
                [1, -1, -0.05, -0.0591, -0.0339],
            ]
            rings.forEach(([q, turn, wire, head, end], ring) => {
                for (let i = 0; i < params.spokes_per_ring; i++) {
                    const a = params.spoke_phase + q * step / 4 + i * step
                    const hub = at(a, params.spoke_hole_radius, wire), rim = at(a + turn * step, 0.214, end)
                    const d = rim.map((v, k) => v - hub[k]), l = Math.hypot(...d)
                    list.push({ ring, i, angle: a, hub, rim, head: at(a, params.spoke_hole_radius, head), dir: d.map(v => v / l), length: l })
                }
            })
            return list
    along:
        doc: |
            Points the local Y axis of a part at `dir` and moves its origin to `at`.
        params:
            shape:
                default:
                    op: Box
                    with:
                        size: [0.01, 0.01, 0.01]
                doc: The part, built along +Y.
            dir: [0, 1, 0]
            at: [0, 0, 0]
        render:
            expression: |
                const [x, y, z] = [0, 1, 2].map(i => params.dir[i])
                const tilt = Math.acos(y) * 180 / Math.PI, turn = Math.atan2(x, z) * 180 / Math.PI
                return Transform({ input: Transform({ input: params.shape, rotate: [tilt, 0, 0] }), rotate: [0, turn, 0], translate: params.at })
            produces: MESHES
    spoke_wires:
        pipe:
          - expression: |
                const r = params.spoke_diameter / 2, rusty = Array.from(params.rusty_spokes)
                const profile = Circle({ radius: r, resolution: 12 })
                const build = s => {
                    const go = t => s.hub.map((v, k) => v + s.dir[k] * t)
                    const towards = Math.sign(s.head[1] - s.hub[1])
                    // The elbow: a quadratic curve from the flange hole into the straight wire.
                    const p0 = [s.hub[0], s.hub[1] + towards * 0.0032, s.hub[2]], p1 = go(0), p2 = go(0.0032)
                    const elbow = [0, 0.17, 0.33, 0.5, 0.67, 0.83, 1].map(t => p1.map((v, k) => (1 - t) ** 2 * p0[k] + 2 * t * (1 - t) * v + t * t * p2[k]))
                    const wire = Sweep({ input: profile, path: [s.head, ...elbow, go(s.length)] })
                    const head = Transform({ input: Cylinder({ radiusLow: 0.0033, radiusHigh: 0.0025, height: 0.0014, resolution: 20 }),
                        rotate: [towards > 0 ? 0 : 180, 0, 0], translate: s.head })
                    return Group([wire, head])
                }
                const isRusty = s => rusty.includes(s.ring * params.spokes_per_ring + s.i)
                return Group([
                    ApplyMaterial({ input: Group(assets.spoke_table.filter(isRusty).map(build)), material: assets.spoke_rust }),
                    ApplyMaterial({ input: Group(assets.spoke_table.filter(s => !isRusty(s)).map(build)), material: assets.spoke_metal }),
                ])
            produces: MESHES
          - op: Smooth
            with:
                subdivisions: 0
                minSharpAngle: 45
          - op: TileMaterial
          - part: spokes
    nipple_shape:
        pipe:
          - op: Polygon
            with:
                points: [[0, -0.0085], [0.0022, -0.0085], [0.0029, -0.0068], [0.0033, -0.0055], [0.0033, 0.0055], [0, 0.0055]]
          - op: Revolve
            with:
                resolution: 16
    nipples:
        pipe:
          - expression: |
                return Group(assets.spoke_table.map(s => assets.along({ shape: assets.nipple_shape, dir: s.dir, at: s.rim })))
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: spoke_metal
          - op: TileMaterial
          - part: nipples
    # Raised dimples pressed into the rim well, one under every nipple.
    dimple_shape:
        pipe:
          - op: Polygon
            with:
                points: [[0, 0.0042], [0.0032, 0.0042], [0.0042, 0.0052], [0.0057, 0.0069], [0.0072, 0.0085], [0.0088, 0.0099], [0.0088, 0.0125], [0, 0.0125]]
          - op: Revolve
            with:
                resolution: 24
    rim:
        pipe:
          - expression: |
                return Union([assets.rim_blank, ...assets.spoke_table.map(s => assets.along({ shape: assets.dimple_shape, dir: s.dir, at: s.rim }))])
            produces: MESHES
          - op: Smooth
            with:
                subdivisions: 0
                minSharpAngle: 40
          - op: ApplyMaterial
            with:
                material:
                    asset: rim_metal
          - op: TileMaterial
          - part: rim
    weight:
        pipe:
          - op: Polygon
            with:
                points: [[0, -0.0208], [0.0032, -0.0208], [0.0043, -0.0198], [0.0056, -0.0135], [0.0067, -0.0075], [0.0068, -0.0045], [0.0058, -0.0024], [0.0046, -0.0015], [0.0046, 0.0005], [0, 0.0005]]
          - op: Revolve
            with:
                resolution: 32
          - expression: |
                const s = assets.spoke_table[Math.min(params.weight_spoke, params.spokes_per_ring - 1)]
                return assets.along({ shape: input, dir: s.dir, at: s.rim })
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: lead
          - part: balance_weight

    # ── VALVE ── built along +Y towards the hub: nut, threaded stem.
    valve:
        pipe:
          - group:
              - op: Cylinder
                with:
                    radiusLow: 0.0066
                    height: 0.0045
                    resolution: 6
                    anchor: [0.5, 0, 0.5]
              - op: Revolve
                with:
                    resolution: 24
                input:
                    op: Polygon
                    with:
                        points:
                            expression: |
                                const p = [[0, 0.001], [0.0037, 0.001]]
                                for (let y = 0.0055; y < 0.0165; y += 0.001) p.push([0.0037, y], [0.0034, y + 0.0005])
                                return [...p, [0.0036, 0.0172], [0.0036, 0.0192], [0.0026, 0.0202], [0, 0.0202]]
          - expression: |
                const a = params.valve_angle * Math.PI / 180, r = 0.2193
                return assets.along({ shape: input, dir: [-Math.cos(a), 0, Math.sin(a)], at: [r * Math.cos(a), params.mid_plane, -r * Math.sin(a)] })
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: brass
          - part: valve

    # ── HUB ── turned casting, four ribs and bolt bosses inside the drum, fins outside.
    hub_turned:
        pipe:
          - op: Polygon
            with:
                points:
                    expression: |
                        const inside = [
                            [0, -0.0615], [0.0245, -0.0615], [0.0245, -0.0707], [0.0302, -0.0707], [0.031, -0.0699], [0.0312, -0.061],
                            [0.0325, -0.03], [0.0337, 0.015], [0.0343, 0.033], [0.036, 0.037], [0.0385, 0.0386], [0.047, 0.039],
                            [0.05, 0.038], [0.0511, 0.034], [0.0517, 0.028], [0.053, 0.0262], [0.0543, 0.028], [0.0549, 0.034],
                            [0.056, 0.038], [0.059, 0.039], [0.0625, 0.0388], [0.065, 0.037], [0.0662, 0.033], [0.0672, 0.02],
                            [0.068, 0.0098], [0.0707, 0.005], [0.074, 0.0013], [0.0768, -0.001], [0.0776, -0.004], [0.078, -0.0225],
                            [0.0788, -0.026], [0.0801, -0.0268], [0.0835, -0.0268], [0.0835, -0.0672], [0.0847, -0.0676], [0.0851, -0.0725],
                            [0.0856, -0.0731], [0.0875, -0.0731], [0.0881, -0.0725], [0.0888, -0.063],
                        ]
                        const drumFlange = [
                            [0.0905, -0.0624], [0.093, -0.061], [0.1, -0.0599], [0.105, -0.0587], [0.1068, -0.0575], [0.1075, -0.0565],
                            [0.1077, -0.0553], [0.1075, -0.0541], [0.1068, -0.053], [0.105, -0.0521], [0.094, -0.0519], [0.0905, -0.0512],
                        ]
                        const waves = Array.from({ length: 29 }, (_, i) => {
                            const y = -0.0494 + i * 0.00108
                            return [0.0906 + 0.0022 * Math.cos((y + 0.02) / 0.0103 * 2 * Math.PI), y]
                        })
                        const chainFlange = [
                            [0.088, -0.0181], [0.0855, -0.0165], [0.0843, -0.0137], [0.0855, -0.011], [0.088, -0.0099], [0.095, -0.0094],
                            [0.105, -0.0089], [0.1068, -0.0078], [0.1075, -0.0067], [0.1077, -0.0055], [0.1075, -0.0044], [0.1068, -0.0035],
                            [0.104, -0.0025], [0.098, -0.0012], [0.092, 0.0002], [0.088, 0.0011], [0.084, 0.0017], [0.082, 0.0022],
                            [0.079, 0.0033], [0.076, 0.0052], [0.073, 0.0083], [0.0715, 0.0102], [0.0708, 0.012], [0.0702, 0.016],
                            [0.0698, 0.038], [0.0694, 0.0405], [0.0685, 0.042], [0.067, 0.0427], [0, 0.0427],
                        ]
                        return [...inside, ...drumFlange, ...waves, ...chainFlange]
          - op: Revolve
            with:
                resolution:
                    param: segments
    # One rib and one bolt boss on the +X axis; repeated on the four bolts.
    drum_rib:
        pipe:
          - op: Polygon
            with:
                points: [[0.03, -0.061], [0.0322, -0.0605], [0.0337, -0.045], [0.0352, -0.0375], [0.0375, -0.031], [0.0404, -0.0275], [0.0438, -0.0245], [0.047, -0.0222], [0.0505, -0.0204], [0.053, -0.0192], [0.056, -0.0185], [0.062, -0.0182], [0.068, -0.019], [0.071, -0.0199], [0.074, -0.0215], [0.077, -0.0248], [0.0785, -0.0265], [0.0785, -0.003], [0.0775, 0.0005], [0.0745, 0.0035], [0.0715, 0.007], [0.0692, 0.011], [0.069, 0.0408], [0.03, 0.0408]]
          - op: Extrude
            with:
                height: 0.0044
          - op: Transform
            with:
                rotate: [-90, 0, 0]
          - op: Transform
            with:
                translate: [0, 0, 0.0022]
    bolt_boss:
        op: Difference
        input:
            items:
              - pipe:
                  - op: Polygon
                    with:
                        points: [[0.032, -0.0085], [0.0385, -0.01], [0.0455, -0.0155], [0.0505, -0.0195], [0.0575, -0.0205], [0.0615, -0.0165], [0.0662, -0.0165], [0.0662, 0.0165], [0.0615, 0.0165], [0.0575, 0.0205], [0.0505, 0.0195], [0.0455, 0.0155], [0.0385, 0.01], [0.032, 0.0085]]
                  - op: Extrude
                    with:
                        height: 0.0305
                  - op: Transform
                    with:
                        translate: [0, 0.0103, 0]
              - op: Transform
                with:
                    translate:
                        expression: |
                            [params.bolt_circle, 0.0103, 0]
                input:
                    op: Difference
                    input:
                        items:
                          - op: Cylinder
                            with:
                                radiusLow: 0.0118
                                height: 0.006
                                resolution: 40
                          - op: Cylinder
                            with:
                                radiusLow: 0.0082
                                height: 0.02
                                resolution: 40
              - op: Transform
                with:
                    translate:
                        expression: |
                            [params.bolt_circle, 0.0103, 0]
                input:
                    op: Cylinder
                    with:
                        radiusLow: 0.0083
                        height: 0.0024
                        resolution: 40
    neck_fin:
        op: Transform
        with:
            translate: [0.0896, -0.0355, 0]
        input:
            op: Box
            with:
                size: [0.0064, 0.033, 0.0034]
    hub:
        pipe:
          - expression: |
                const quarter = shape => [0, 1, 2, 3].map(i => Transform({ input: shape, rotate: [0, params.bolt_phase + 90 * i, 0] }))
                const hole = Cylinder({ radiusLow: 0.0035, height: 0.012, resolution: 20 })
                const holes = assets.spoke_table.map(s => Transform({ input: hole, translate: [s.hub[0], s.ring < 2 ? -0.005 : -0.056, s.hub[2]] }))
                const solid = Union([assets.hub_turned, ...quarter(assets.drum_rib), ...quarter(assets.bolt_boss), ...quarter(assets.neck_fin)])
                return Difference([solid, ...holes])
            produces: MESHES
          - op: Smooth
            with:
                subdivisions: 0
                minSharpAngle: 40
          - op: ApplyMaterial
            with:
                material:
                    asset: cast_metal
          - op: TileMaterial
          - part: hub
    # Axle bearing on the drum side: two steel races with a dark seal between them.
    bearing:
        pipe:
          - expression: |
                const ring = (a, b, y) => Revolve({ resolution: 72, input: Polygon({ points: [[a, y], [b, y], [b, -0.0615], [a, -0.0615]] }) })
                return Group([
                    ApplyMaterial({ input: Group([ring(0.0084, 0.0125, -0.0709), ring(0.0215, 0.0245, -0.0709)]), material: assets.rim_metal }),
                    ApplyMaterial({ input: ring(0.0125, 0.0215, -0.0705), material: assets.greasy_steel }),
                ])
            produces: MESHES
          - op: TileMaterial
          - part: bearing
    brake_drum:
        pipe:
          - op: Polygon
            with:
                points: [[0.0802, -0.0268], [0.0835, -0.0268], [0.0835, -0.0626], [0.0812, -0.0624], [0.0802, -0.0614]]
          - op: Revolve
            with:
                resolution:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: drum_steel
          - op: TileMaterial
          - part: brake_drum
    # Bearing seat, circlip and seal in the middle of the sprocket, with the axle spacer.
    carrier:
        pipe:
          - expression: |
                const ear = Box({ size: [0.0045, 0.003, 0.0055] })
                const turned = pts => Revolve({ input: Polygon({ points: pts }), resolution: 96 })
                return Union([
                    turned([[0, 0.0427], [0.0424, 0.0427], [0.0424, 0.0581], [0.0405, 0.0585],
                        [0.0402, 0.0593], [0.0375, 0.0597], [0.0355, 0.0601], [0.0352, 0.0606], [0.0352, 0.0645], [0.0344, 0.0652], [0.029, 0.0652],
                        [0.0276, 0.0645], [0.0265, 0.0635], [0.025, 0.063], [0.0157, 0.0629], [0.0157, 0.0781], [0.0151, 0.0787],
                        [0.0088, 0.0787], [0.0082, 0.0781], [0.0082, 0.0615], [0, 0.0615]]),
                    ...[14.8, -9.7].map(a => Transform({ input: Transform({ input: ear, translate: [0.0393, 0.0596, 0] }), rotate: [0, a, 0] })),
                ])
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: greasy_steel
          - op: TileMaterial
          - part: bearing_carrier

    # Shoulder of the hub that centres the sprocket.
    pilot_ring:
        pipe:
          - op: Polygon
            with:
                points: [[0.0424, 0.0427], [0.0488, 0.0427], [0.0488, 0.056], [0.0482, 0.0566], [0.0424, 0.0566]]
          - op: Revolve
            with:
                resolution: 96
          - op: ApplyMaterial
            with:
                material:
                    asset: sprocket_steel
          - op: TileMaterial
          - part: pilot_ring

    # ── SPROCKET ── tooth outline extruded, trimmed to the chamfered side profile, drilled.
    sprocket:
        pipe:
          - expression: |
                const rad = Math.PI / 180, pitch = 360 / params.teeth, out = []
                const h = params.tip_radius - params.root_radius
                // One tooth from tip to tip: [share of the pitch, share of the tooth height].
                const flank = [[0.04, 1], [0.09, 0.9], [0.14, 0.7], [0.2, 0.44], [0.26, 0.21], [0.33, 0.07], [0.41, 0.01], [0.5, 0]]
                const tooth = [[-0.04, 1], ...flank, ...flank.slice(1, -1).reverse().map(([u, v]) => [1 - u, v])]
                for (let i = 0; i < params.teeth; i++) for (const [u, v] of tooth) {
                    const a = -(params.tooth_phase + (i + u) * pitch) * rad, r = params.root_radius + v * h
                    out.push([r * Math.cos(a), r * Math.sin(a)])
                }
                const blank = Transform({ input: Extrude({ input: Polygon({ points: out.reverse() }), height: 0.02 }), translate: [0, 0.04, 0] })
                const side = Revolve({ resolution: 152, input: Polygon({ points: [[0.0493, 0.0448], [0.092, 0.0448],
                    [0.095, 0.0461], [0.098, 0.0476], [0.1005, 0.0492], [0.1005, 0.0528], [0.099, 0.054], [0.0965, 0.0549],
                    [0.0935, 0.0556], [0.0905, 0.0563], [0.0885, 0.0565], [0.0493, 0.0565]] }) })
                const hole = Cylinder({ radiusLow: params.lightening_radius, height: 0.04, resolution: 64 })
                const holes = [0, 1, 2, 3].flatMap(i => [-27, 27].map(o => Transform({
                    input: Transform({ input: hole, translate: [0.065, 0.05, 0] }), rotate: [0, params.bolt_phase + 90 * i + o, 0] })))
                return Difference([Intersection([blank, side]), ...holes])
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: sprocket_steel
          - op: TileMaterial
          - part: sprocket
    bolts:
        pipe:
          - expression: |
                const cap = Revolve({ resolution: 48, input: Polygon({ points: [[0, 0.056], [0.0106, 0.056], [0.0106, 0.0616], [0.0086, 0.063], [0, 0.063]] }) })
                // The spacer under the sprocket is hidden from most sides, but it carries the plate.
                const spacer = Transform({ input: Cylinder({ radiusLow: 0.0095, height: 0.0024, resolution: 32 }), translate: [0, 0.0434, 0] })
                const nut = Union([
                    Intersection([Transform({ input: Cylinder({ radiusLow: 0.0104, height: 0.02, resolution: 6 }), translate: [0, 0.06, 0] }), cap]),
                    spacer,
                    Revolve({ resolution: 24, input: Polygon({ points: [[0, 0.06], [0.0049, 0.06], [0.0049, 0.0642], [0.0042, 0.065], [0, 0.065]] }) }),
                ])
                return Group([17, 0, 2, 12].map((turn, i) => Transform({
                    input: Transform({ input: Transform({ input: nut, rotate: [0, turn, 0] }), translate: [params.bolt_circle, 0.0003, 0] }),
                    rotate: [0, params.bolt_phase + 90 * i, 0] })))
            produces: MESHES
          - op: ApplyMaterial
            with:
                material:
                    asset: sprocket_steel
          - op: TileMaterial
          - part: bolts

render:
    pipe:
      - group:
          - asset: tyre
          - asset: rim
          - asset: spoke_wires
          - asset: nipples
          - asset: weight
          - asset: valve
          - asset: hub
          - asset: bearing
          - asset: brake_drum
          - asset: carrier
          - asset: pilot_ring
          - asset: sprocket
          - asset: bolts
      - op: Transform
        with:
            rotate:
                param: rotation
            translate:
                param: position
