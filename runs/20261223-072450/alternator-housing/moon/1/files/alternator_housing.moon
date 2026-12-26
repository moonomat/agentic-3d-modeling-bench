moon: "1.0"
doc: |
    Rear end housing of a car alternator: a die-cast aluminium cup with a bearing
    hub, radial ribs, cooling windows, two square terminal boxes, a sunken terminal
    pocket, a hanger lug with a pressed-in steel bushing, three bolt ears, a hollow
    rivet and the rubber ring of the bearing seat.
    Parameters are in meters. The parts are built in millimetres in the housing's own
    frame (origin on the bearing axis, lug towards -Z) and posed once at the end.
params:
    wall_radius:
        default: 0.0653
        doc: Outer radius of the cylindrical wall at its foot.
        unit: m
        category: Body
        min: 0.063
        max: 0.067
        step: 0.0001
    rim_radius:
        default: 0.0684
        doc: Outer radius of the thicker rim at the open end.
        unit: m
        category: Body
        min: 0.0675
        max: 0.071
        step: 0.0001
    cavity_radius:
        default: 0.0619
        doc: Inner radius of the cup just above the rim.
        unit: m
        category: Body
        min: 0.06
        max: 0.063
        step: 0.0001
    pilot_radius:
        default: 0.0665
        doc: Radius of the machined recess in the rim that takes the stator.
        unit: m
        category: Body
        min: 0.065
        max: 0.067
        step: 0.0001
    rim_bottom:
        default: -0.01485
        doc: Height of the machined end face of the rim.
        unit: m
        category: Heights
    floor_bottom:
        default: 0.03946
        doc: Height of the inner face of the end plate.
        unit: m
        category: Heights
    floor_top:
        default: 0.04343
        doc: Height of the outer face of the end plate.
        unit: m
        category: Heights
        min: 0.042
        max: 0.0445
        step: 0.0001
    rib_top:
        default: 0.0474
        doc: Height of the ribs, round bosses and hanger plate.
        unit: m
        category: Heights
        min: 0.046
        max: 0.049
        step: 0.0001
    box_top:
        default: 0.05035
        doc: Height of the two square terminal boxes.
        unit: m
        category: Heights
        min: 0.049
        max: 0.056
        step: 0.0001
    hub_top:
        default: 0.0584
        doc: Height of the bearing hub.
        unit: m
        category: Heights
        min: 0.056
        max: 0.065
        step: 0.0001
    pocket_top:
        default: 0.0303
        doc: Height of the outer face of the sunken terminal pocket.
        unit: m
        category: Heights
    pocket_bottom:
        default: 0.0264
        doc: Height of the inner face of the sunken terminal pocket.
        unit: m
        category: Heights
    hub_radius:
        default: 0.0218
        doc: Outer radius of the bearing hub.
        unit: m
        category: Hub
        min: 0.021
        max: 0.0235
        step: 0.0001
    bearing_radius:
        default: 0.016
        doc: Radius of the bearing seat.
        unit: m
        category: Hub
        min: 0.014
        max: 0.0165
        step: 0.0001
    lug_distance:
        default: 0.085
        doc: Distance from the bearing axis to the hanger bolt.
        unit: m
        category: Lug
        min: 0.082
        max: 0.1
        step: 0.001
    lug_radius:
        default: 0.0139
        doc: Radius of the rounded end of the hanger lug.
        unit: m
        category: Lug
        min: 0.012
        max: 0.016
        step: 0.0001
    lug_bolt_radius:
        default: 0.005
        doc: Bore radius of the lug's steel bushing.
        unit: m
        category: Lug
        min: 0.004
        max: 0.006
        step: 0.0001
    ear_circle_radius:
        default: 0.0697
        doc: Radius of the circle on which the three bolt ears sit.
        unit: m
        category: Ears
        min: 0.069
        max: 0.072
        step: 0.0001
    ear_bolt_radius:
        default: 0.00265
        doc: Radius of the through holes in the bolt ears.
        unit: m
        category: Ears
        min: 0.002
        max: 0.0035
        step: 0.0001
    window_inner_radius:
        default: 0.0308
        doc: Radius of the inner edge of the cooling windows.
        unit: m
        category: Windows
        min: 0.027
        max: 0.036
        step: 0.0005
    window_outer_radius:
        default: 0.0571
        doc: Radius of the outer edge of the cooling windows.
        unit: m
        category: Windows
        min: 0.05
        max: 0.0575
        step: 0.0005
    terminal_hole_radius:
        default: 0.0063
        doc: Radius of the three round terminal holes.
        unit: m
        category: Windows
        min: 0.004
        max: 0.007
        step: 0.0001
    interior_tilt:
        default: 0.54
        doc: Lean of the inside and the rim face against the outside, as on the scanned part. 0 makes both square.
        unit: deg
        category: Placement
        min: 0
        max: 1
        step: 0.01
    yaw:
        default: -1.18
        doc: Turn of the housing about the vertical axis.
        unit: deg
        category: Placement
    origin:
        default: [-0.00055, 0, 0.0214]
        doc: Position of the bearing axis.
        kind: position
        unit: m
        category: Placement
    cast_color:
        default: [0.53, 0.54, 0.55, 1]
        doc: Tint of the raw casting.
        kind: color
        category: Finish
    cast_roughness:
        default: 0.6
        doc: Roughness of the raw casting.
        category: Finish
        min: 0.2
        max: 1
        step: 0.05
assets:
    # ── MEASUREMENTS ── every length parameter in millimetres.
    d:
        expression: |
            const mm = 1000
            return {
                wall_radius: params.wall_radius * mm,
                rim_radius: params.rim_radius * mm,
                cavity_radius: params.cavity_radius * mm,
                pilot_radius: params.pilot_radius * mm,
                rim_bottom: params.rim_bottom * mm,
                floor_bottom: params.floor_bottom * mm,
                floor_top: params.floor_top * mm,
                rib_top: params.rib_top * mm,
                box_top: params.box_top * mm,
                hub_top: params.hub_top * mm,
                pocket_top: params.pocket_top * mm,
                pocket_bottom: params.pocket_bottom * mm,
                hub_radius: params.hub_radius * mm,
                bearing_radius: params.bearing_radius * mm,
                lug_distance: params.lug_distance * mm,
                lug_radius: params.lug_radius * mm,
                lug_bolt_radius: params.lug_bolt_radius * mm,
                ear_circle_radius: params.ear_circle_radius * mm,
                ear_bolt_radius: params.ear_bolt_radius * mm,
                window_inner_radius: params.window_inner_radius * mm,
                window_outer_radius: params.window_outer_radius * mm,
                terminal_hole_radius: params.terminal_hole_radius * mm,
            }

    # ── HELPERS ──
    soften:
        doc: |
            Rounds a 2D outline: outside corners by `convex`, inside corners by `concave`.
        params:
            profile:
                op: Circle
                with:
                    radius: 10
            convex: 1
            concave: 1
        render:
            produces: POLYGONS
            expression: |
                const grown = Offset({ input: params.profile, delta: params.concave })
                const shrunk = Offset({ input: grown, delta: -params.concave - params.convex })
                return Offset({ input: shrunk, delta: params.convex })
    prism:
        doc: |
            An upright casting feature: a 2D outline raised from y0 to y1. A positive
            `bottom` or `top` rounds that edge, a negative one flares it out into a foot
            (or, on a cutter, into a rounded mouth). `draft` narrows the outline towards
            the top. `below` and `above` lengthen it past its ends, to overlap a neighbor.
        params:
            profile:
                op: Circle
                with:
                    radius: 10
            y0: 0
            y1: 10
            bottom: 0
            top: 0
            draft: 0
            below: 0
            above: 0
            steps: 4
        render:
            produces: MESHES
            expression: |
                const area = c => { let s = 0; for (let i = 0; i < c.length; i++) { const a = c[i], b = c[(i + 1) % c.length]; s += a[0] * b[1] - b[0] * a[1] } return s / 2 }
                const plain = c => { const o = []; for (let i = 0; i < c.length; i++) o.push([c[i][0], c[i][1]]); return o }

                // The outline at each height: [height, how far it is grown].
                const levels = (bottom, top, draft, below, above) => {
                    const rb = Math.abs(bottom), rt = Math.abs(top), h = params.y1 - params.y0
                    const out = []
                    const put = (y, grow) => out.push([y, grow - draft * Math.min(1, Math.max(0, (y - params.y0) / h))])
                    if (below > 0) put(params.y0 - below, -bottom)
                    if (rb > 0) for (let i = 0; i < params.steps; i++) { const a = i / params.steps * Math.PI / 2; put(params.y0 + rb * (1 - Math.cos(a)), -bottom * (1 - Math.sin(a))) }
                    put(params.y0 + rb, 0)
                    if (h - rb - rt > 1e-6) put(params.y1 - rt, 0)
                    if (rt > 0) for (let i = 1; i <= params.steps; i++) { const a = i / params.steps * Math.PI / 2; put(params.y1 - rt + rt * Math.sin(a), -top * (1 - Math.cos(a))) }
                    if (above > 0) put(params.y1 + above, -top)
                    return out
                }

                // Ear clipping: the triangles of a simple counter-clockwise outline.
                const cap = pts => {
                    const idx = pts.map((_, i) => i), tris = []
                    const cross = (a, b, c) => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
                    let at = 0, idle = 0
                    while (idx.length > 3) {
                        const n = idx.length
                        const i0 = idx[(at + n - 1) % n], i1 = idx[at % n], i2 = idx[(at + 1) % n]
                        const a = pts[i0], b = pts[i1], c = pts[i2]
                        let ear = cross(a, b, c) > (idle > n ? -1e-9 : 1e-9)
                        if (ear) {
                            const x0 = Math.min(a[0], b[0], c[0]), x1 = Math.max(a[0], b[0], c[0]), z0 = Math.min(a[1], b[1], c[1]), z1 = Math.max(a[1], b[1], c[1])
                            for (let k = 0; k < n && ear; k++) {
                                const ik = idx[k]; if (ik === i0 || ik === i1 || ik === i2) continue
                                const q = pts[ik]; if (q[0] < x0 || q[0] > x1 || q[1] < z0 || q[1] > z1) continue
                                if (cross(a, b, q) >= 0 && cross(b, c, q) >= 0 && cross(c, a, q) >= 0) ear = false
                            }
                        }
                        if (ear || idle > 2 * n) { tris.push([i0, i1, i2]); idx.splice(at % n, 1); at = at % n; if (at >= idx.length) at = 0; else at = (at + 1) % idx.length; idle = 0 }
                        else { at = (at + 1) % n; idle++ }
                    }
                    tris.push([idx[0], idx[1], idx[2]])
                    return tris
                }

                const solid = (contour, bottom, top, draft, below, above) => {
                    // Points closer than 0.01 mm to a straight run add triangles, not shape.
                    const lean = shape => Simplify({ input: shape, epsilon: 0.01 })
                    const base = lean(Polygon({ points: contour }))
                    const verts = [], tris = [], rings = []
                    for (const [y, grow] of levels(bottom, top, draft, below, above)) {
                        const grown = Math.abs(grow) < 1e-9 ? base : lean(Offset({ input: base, delta: grow }))
                        let best = null, bestArea = 0
                        for (const c of grown.contours.Items) { const q = plain(c), s = area(q); if (s > bestArea) { best = q; bestArea = s } }
                        const start = verts.length
                        for (const q of best) verts.push([q[0], y, q[1]])
                        rings.push({ start, pts: best })
                    }
                    for (const t of cap(rings[0].pts)) tris.push([t[0], t[1], t[2]])
                    const last = rings[rings.length - 1]
                    for (const t of cap(last.pts)) tris.push([last.start + t[2], last.start + t[1], last.start + t[0]])
                    for (let r = 0; r + 1 < rings.length; r++) {
                        const A = rings[r], B = rings[r + 1], n = A.pts.length, m = B.pts.length
                        const gap = (u, v) => (u[0] - v[0]) ** 2 + (u[1] - v[1]) ** 2
                        let j0 = 0, near = 1e18
                        for (let j = 0; j < m; j++) { const g = gap(A.pts[0], B.pts[j]); if (g < near) { near = g; j0 = j } }
                        let i = 0, j = 0
                        while (i < n || j < m) {
                            const a = A.pts[i % n], b = B.pts[(j0 + j) % m], a1 = A.pts[(i + 1) % n], b1 = B.pts[(j0 + j + 1) % m]
                            const stepA = j >= m || (i < n && gap(a1, b) <= gap(a, b1))
                            const ia = A.start + i % n, ib = B.start + (j0 + j) % m
                            if (stepA) { tris.push([A.start + (i + 1) % n, ia, ib]); i++ }
                            else { tris.push([ia, ib, B.start + (j0 + j + 1) % m]); j++ }
                        }
                    }
                    return Mesh({ vertices: verts, triangles: tris })
                }

                const outer = [], holes = []
                for (const c of params.profile.contours.Items) { const q = plain(c); if (area(q) > 0) outer.push(q); else holes.push(q.reverse()) }
                const body = outer.map(c => solid(c, params.bottom, params.top, params.draft, params.below, params.above))
                const cuts = holes.map(c => solid(c, -params.bottom, -params.top, -params.draft, params.below + 1, params.above + 1))
                const whole = body.length > 1 ? Union(body) : body[0]
                return cuts.length ? Difference([whole, ...cuts]) : whole
    sector:
        doc: |
            A pie slice about the axis, from angle a0 to a1 in degrees (0 = +X, 90 = +Z).
        params:
            a0: 0
            a1: 90
            radius: 120
        render:
            produces: POLYGONS
            expression: |
                const pts = [[0, 0]]
                for (let i = 0; i <= 12; i++) { const a = (params.a0 + (params.a1 - params.a0) * i / 12) * Math.PI / 180; pts.push([params.radius * Math.cos(a), params.radius * Math.sin(a)]) }
                return Polygon({ points: pts })
    disc:
        doc: A 2D circle of radius r about [x, z].
        params:
            r: 10
            x: 0
            z: 0
        render:
            produces: POLYGONS
            expression: |
                const n = params.r > 40 ? 240 : params.r > 12 ? 120 : 64
                return Transform({ input: Circle({ radius: params.r, resolution: n }), translate: [params.x, params.z] })
    bar:
        doc: A 2D strip of half width w, running from radius r0 to r1 at `angle` degrees about the axis.
        params:
            angle: 0
            r0: 0
            r1: 60
            w: 2
        render:
            produces: POLYGONS
            expression: |
                return Transform({ input: Rect({ size: [params.r1 - params.r0, 2 * params.w], anchor: [0, 0.5] }), translate: [params.r0 * Math.cos(params.angle * Math.PI / 180), params.r0 * Math.sin(params.angle * Math.PI / 180)], degrees: params.angle })
    rod:
        doc: A round cutter or pin of radius r about [x, z], from y0 to y1. r1 is the radius at y1.
        params:
            r: 5
            r1: 0
            x: 0
            z: 0
            y0: 0
            y1: 10
        render:
            produces: MESHES
            expression: |
                return Transform({ input: Cylinder({ radiusLow: params.r, radiusHigh: params.r1 > 0 ? params.r1 : params.r, height: params.y1 - params.y0, anchor: [0.5, 0, 0.5], resolution: params.r > 40 ? 240 : params.r > 12 ? 160 : 64 }), translate: [params.x, params.y0, params.z] })

    dressed:
        doc: |
            Final surface data for a solid. Shading: normals are averaged only across edges
            flatter than `crease` degrees, so machined edges stay crisp and fillets smooth.
            Texture: box projection, each triangle takes the two axes it faces least, with
            one texture repeat per `size` millimetres.
        params:
            shape:
                op: Box
                with:
                    size: [1, 1, 1]
            size: 30
            crease: 35
        render:
            produces: MESHES
            expression: |
                const k = 1 / params.size, limit = Math.cos(params.crease * Math.PI / 180)
                const read = t => JSON.parse(JSON.stringify(t))
                const parts = [], weld = new Map(), fans = [], sides = new Map()
                const side = (a, b) => a < b ? a * 1e7 + b : b * 1e7 + a
                const folds = new Map(), raw = []
                for (let n = 0; n < params.shape.length; n++) {
                    const m = params.shape.meshes[n], V = read(m.vertices), id = []
                    for (const p of V) {
                        const key = p[0] + ' ' + p[1] + ' ' + p[2]
                        let at = weld.get(key)
                        if (at === undefined) { at = fans.length; weld.set(key, at); fans.push([]); fans[at].p = p }
                        id.push(at)
                    }
                    // Corners at the same place are one corner, whatever mesh they come from.
                    const T = read(m.triangles).map(t => [id[t[0]], id[t[1]], id[t[2]]]).filter(t => t[0] !== t[1] && t[1] !== t[2] && t[2] !== t[0])
                    for (const t of T) {
                        const [a, b, c] = t[0] < t[1] && t[0] < t[2] ? t : t[1] < t[2] ? [t[1], t[2], t[0]] : [t[2], t[0], t[1]]
                        const flat = side(b, c) + '/' + a, turn = b < c ? 1 : -1
                        t.pair = flat; t.way = turn; folds.set(flat, (folds.get(flat) ?? 0) + turn)
                    }
                    raw.push({ all: T, material: m.material })
                }
                for (const { all, material } of raw) {
                    // Two triangles back to back enclose nothing: drop both.
                    const T = all.filter(t => folds.get(t.pair) !== 0)
                    const faces = T.map(t => {
                        const a = fans[t[0]].p, b = fans[t[1]].p, c = fans[t[2]].p
                        const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], wx = c[0] - a[0], wy = c[1] - a[1], wz = c[2] - a[2]
                        const x = uy * wz - uz * wy, y = uz * wx - ux * wz, z = ux * wy - uy * wx, l = Math.hypot(x, y, z)
                        const e = [Math.hypot(ux, uy, uz), Math.hypot(c[0] - b[0], c[1] - b[1], c[2] - b[2]), Math.hypot(wx, wy, wz)]
                        const far = e[0] >= e[1] && e[0] >= e[2] ? 0 : e[1] >= e[2] ? 1 : 2
                        const face = [x / (l || 1), y / (l || 1), z / (l || 1), l, l / e[far] < 0.04]
                        face.long = side(t[far], t[(far + 1) % 3]); face.edges = [side(t[0], t[1]), side(t[1], t[2]), side(t[2], t[0])]
                        for (const q of t) fans[q].push(face)
                        for (const q of face.edges) { const list = sides.get(q); if (list) list.push(face); else sides.set(q, [face]) }
                        return face
                    })
                    parts.push({ T, faces, material })
                }
                // A needle-thin triangle has no direction of its own: it follows the face across its long edge.
                const lead = face => {
                    let at = face, edge = face.long
                    for (let hop = 0; hop < 12 && at[4]; hop++) {
                        const next = sides.get(edge).find(g => g !== at)
                        if (!next) break
                        const from = edge
                        at = next
                        if (at[4]) edge = at.long !== from ? at.long : at.edges.filter(q => q !== from).sort((a, b) => Math.max(0, ...sides.get(b).filter(g => g !== at).map(g => g[3])) - Math.max(0, ...sides.get(a).filter(g => g !== at).map(g => g[3])))[0]
                    }
                    return at
                }
                const meshes = parts.map(({ T, faces, material }) => {
                    const slot = new Map(), vertices = [], normals = [], materialUVs = [], triangles = []
                    T.forEach((t, ti) => {
                        const f = faces[ti][4] ? lead(faces[ti]) : faces[ti]
                        const nx = Math.abs(f[0]), ny = Math.abs(f[1]), nz = Math.abs(f[2])
                        const axis = ny >= nx && ny >= nz ? 1 : nx >= nz ? 0 : 2
                        triangles.push(t.map(i => {
                            let x = 0, y = 0, z = 0
                            for (const g of fans[i]) if (!g[4] && g[0] * f[0] + g[1] * f[1] + g[2] * f[2] > limit) { x += g[0] * g[3]; y += g[1] * g[3]; z += g[2] * g[3] }
                            const l = Math.hypot(x, y, z)
                            const normal = l > 0 ? [x / l, y / l, z / l] : [f[0], f[1], f[2]]
                            const key = ((((i * 3 + axis) * 201 + Math.round(normal[0] * 100) + 100) * 201) + Math.round(normal[1] * 100) + 100) * 201 + Math.round(normal[2] * 100) + 100
                            let at = slot.get(key)
                            if (at === undefined) {
                                const p = fans[i].p
                                at = vertices.length; slot.set(key, at)
                                vertices.push(p); normals.push(normal)
                                materialUVs.push(axis === 1 ? [p[0] * k, p[2] * k] : axis === 0 ? [p[2] * k, p[1] * k] : [p[0] * k, p[1] * k])
                            }
                            return at
                        }))
                    })
                    return { vertices, triangles, normals, materialUVs, material }
                })
                return { meshes }

    # ── LAYOUT ── positions in millimetres in the housing's own frame.
    at:
        expression: |
            const { ear_circle_radius: ec, lug_distance: lug } = assets.d
            const polar = (r, deg) => [r * Math.cos(deg * Math.PI / 180), r * Math.sin(deg * Math.PI / 180)]
            return {
                lug: [0, -lug],
                ears: [polar(ec, 90), polar(ec, -30.4), polar(ec, 210.4)],
                rear_terminals: [polar(45.1, -30), polar(45.1, 210)],   // the two round holes on the ribs
                side_boss: [51.1, 0.1],                                // boss on the right rib
                rear_boss: [0, -44.9],                                 // small boss on the lug rib
                front_box: [0.1, 52.8],                                // square terminal boxes
                side_box: [-52.4, 0.2],
                pillar: [-18.1, 31.2],                                 // counterbored boss with the hollow rivet
                pocket_terminal: [22.6, 39],                           // holes in the sunken pocket
                pocket_screw: [18.8, 52],
                pin_holes: [[-19.3, 10.6], [-0.2, 22.4]],
                hub: [0.15, 0.25],
            }

    # ── OUTLINES ──
    hanger_outline:
        doc: The triangular plate around the lug, seen from above.
        params:
            lug_z: -85
            lug_r: 13.9
        render:
            produces: POLYGONS
            expression: |
                // Tangents from the lug circle to the plate's two corners.
                const L = [0, params.lug_z], r = params.lug_r, corner = [52.9, -39.6], rc = 1.9
                const dx = corner[0] - L[0], dz = corner[1] - L[1], dist = Math.hypot(dx, dz)
                const lean = Math.atan2(dz, dx) - Math.PI / 2 + Math.asin((r - rc) / dist)
                const n = [Math.cos(lean), Math.sin(lean)]
                const right = [[L[0] + r * n[0], L[1] + r * n[1]], [corner[0] + rc * n[0], corner[1] + rc * n[1]]]
                const pts = [right[0], right[1], [corner[0] + rc, corner[1]], [corner[0] + 1.2, corner[1] + 2.6], [0, 0]]
                const mirrored = [[-corner[0] - 1.2, corner[1] + 2.6], [-corner[0] - rc, corner[1]], [-right[1][0], right[1][1]], [-right[0][0], right[0][1]]]
                return Polygon({ points: [...pts, ...mirrored] }) + assets.disc({ r, x: 0, z: params.lug_z })
        assets:
            disc:
                doc: A 2D circle.
                params:
                    r: 1
                    x: 0
                    z: 0
                render:
                    produces: POLYGONS
                    expression: |
                        Transform({ input: Circle({ radius: params.r, resolution: 120 }), translate: [params.x, params.z] })
    hanger:
        use:
            asset: hanger_outline
        with:
            lug_z:
                expression: |
                    -assets.d.lug_distance
            lug_r:
                expression: |
                    assets.d.lug_radius
    windows:
        produces: POLYGONS
        expression: |
            const { window_inner_radius: ri, window_outer_radius: ro } = assets.d
            const ring = assets.disc({ r: ro }) - assets.disc({ r: ri })
            const rear = Polygon({ points: [[5.6, -29], [9.3, -59], [40, -70], [60, -59], [0.5, 0.3]] })
            const front = Polygon({ points: [[20, 3.7], [70, 14.0], [70, 54.0], [17, 14.0]] })
            const slot = (assets.disc({ r: ro }) - assets.disc({ r: 45.4 })) & assets.sector({ a0: 119.8, a1: 147.6 })
            const cut = shape => assets.soften({ profile: shape, convex: 3.8, concave: 0.5 })
            const right = cut(ring & rear)
            return Union([right, Transform({ input: right, scale: [-1, 1] }), cut(ring & front), cut(slot)])
    ribs:
        produces: POLYGONS
        expression: |
            // Everything that stands at rib height: hub foot, ribs, round bosses, hanger plate.
            const d = assets.d, at = assets.at
            const foot = assets.disc({ r: d.hub_radius + 0.3, x: at.hub[0], z: at.hub[1] })
            const crescent = (assets.hanger + (assets.disc({ r: d.wall_radius, z: 0.7 }) & assets.sector({ a0: 209, a1: 331 }))) & assets.sector({ a0: 209, a1: 331, radius: 200 })
            const plate = crescent - assets.disc({ r: 62.8 })
            const boss = ([x, z], r) => assets.disc({ r, x, z })
            const web = Union([
                foot, plate,
                assets.bar({ angle: -90, r0: 0, r1: 66, w: 2.9 }),
                assets.bar({ angle: -30, r0: 0, r1: d.wall_radius - 0.6, w: 2.6 }),
                assets.bar({ angle: 210, r0: 0, r1: d.wall_radius - 0.6, w: 2.6 }),
                assets.bar({ angle: 44.2, r0: 0, r1: 64, w: 2.1 }),
                assets.bar({ angle: 150.3, r0: 0, r1: 64, w: 2.05 }),
                boss(at.rear_terminals[0], 9), boss(at.rear_terminals[1], 9),
                boss(at.rear_boss, 5.9), boss(at.pin_holes[0], 3.7),
            ])
            return assets.soften({ profile: web, convex: 1.9, concave: 1.6 }) + boss(at.pillar, 9.1) + boss(at.side_boss, 9)
    pocket_opening:
        produces: POLYGONS
        expression: |
            // The part of the end plate that is missing above the sunken terminal pocket.
            const shape = Polygon({ points: [[-37, 77], [-19.9, 42.4], [-17.5, 41.4], [-12.7, 40.2], [-9.5, 38], [-8, 32], [-7.7, 28.5], [-6, 25.5], [-4, 24.3], [0, 21.9], [16.4, 21.9], [68, 75.3]] })
            return assets.soften({ profile: shape, convex: 1.6, concave: 1 })
    box_outline:
        doc: |
            Outline of a square terminal box about [x, z].
        params:
            x: 0
            z: 0
            half: 12
            corner: 5
        render:
            produces: POLYGONS
            expression: |
                return Transform({ input: Rect({ size: [2 * params.half, 2 * params.half], cornerRadius: [params.corner, params.corner] }), translate: [params.x, params.z] })

    # ── CASTING, OUTSIDE ──
    cup:
        produces: MESHES
        expression: |
            // Wall, rim and end plate in one turned profile; the rim cone sits between y = -3 and 0.
            const { wall_radius: w, rim_radius: rim, floor_top: top } = assets.d
            const r = 3.4, pts = [[0, -18], [rim, -18], [rim, -4.5], [rim - 0.5, -3], [w + 0.2, 0], [w - 0.45, top - r]]
            for (let i = 1; i <= 8; i++) { const a = i / 8 * Math.PI / 2; pts.push([w - 0.45 - r + r * Math.cos(a), top - r + r * Math.sin(a)]) }
            pts.push([0, top])
            return Transform({ input: Revolve({ input: Polygon({ points: pts }), resolution: 240 }), translate: [0, 0, 0.8] })
    end_plate:
        produces: MESHES
        expression: |
            const d = assets.d
            const opening = assets.prism({ profile: assets.pocket_opening, y0: d.pocket_top, y1: d.floor_top, bottom: 1.3, top: -1.2, above: 10 })
            return assets.cup - opening
    rear_wall:
        produces: MESHES
        expression: |
            // Below the hanger plate the wall is thicker and follows the plate's outline.
            const round = assets.disc({ r: 69.9, z: 0.5 })
            const behind = Transform({ input: Rect({ size: [140, 60], anchor: [0.5, 1] }), translate: [0, -47] })
            // Set back a hair from the plate above, so the two never share a face.
            const wall = Offset({ input: assets.hanger, delta: -0.12 }) & round
            const corners = wall + (Offset({ input: assets.hanger, delta: 1.1 }) & round & behind)
            return assets.prism({ profile: wall, y0: -18, y1: 42 }) + assets.prism({ profile: assets.soften({ profile: corners, convex: 0.3, concave: 0.3 }), y0: -18, y1: 36 })
    hanger_plate:
        produces: MESHES
        expression: |
            const d = assets.d, at = assets.at
            const plate = assets.prism({ profile: Offset({ input: assets.hanger, delta: -0.03 }), y0: 35.3, y1: d.rib_top - 1.4, bottom: 1 })
            const pad = assets.prism({ profile: assets.disc({ r: 13.2, x: at.lug[0], z: at.lug[1] }), y0: d.rib_top - 1, y1: d.rib_top + 0.6, top: 0.5 })
            const inner = assets.rod({ r: 64.2, y0: 30, y1: 60 })
            return (plate + pad) - inner
    ribbing:
        produces: MESHES
        expression: |
            const d = assets.d
            const web = assets.prism({ profile: assets.ribs, y0: d.floor_top, y1: d.rib_top, bottom: -1.5, top: 1.3, below: 3.6 })
            const low = assets.prism({ profile: assets.bar({ angle: 0, r0: 15, r1: d.wall_radius, w: 2.3 }), y0: d.floor_top, y1: d.floor_top + 2, bottom: -0.8, top: 0.9, below: 3 })
            // Nothing sticks out past the wall or the hanger plate.
            const limit = assets.disc({ r: d.wall_radius - 0.35, z: 0.8 }) + assets.hanger
            return (web + low) & Extrude({ input: limit, height: 80 })
    hub:
        produces: MESHES
        expression: |
            const d = assets.d, at = assets.at
            return assets.prism({ profile: assets.disc({ r: d.hub_radius + 0.2, x: at.hub[0], z: at.hub[1] }), y0: 41, y1: d.hub_top, top: 1.9, draft: 0.4 })
    pillar:
        produces: MESHES
        expression: |
            const d = assets.d, at = assets.at
            return assets.prism({ profile: assets.disc({ r: 10.2, x: at.pillar[0], z: at.pillar[1] }), y0: d.pocket_top, y1: d.floor_top + 1, bottom: -1.2, top: 1.1, below: 2 })
    ears:
        produces: MESHES
        expression: |
            const d = assets.d, at = assets.at
            const spots = at.ears.map(([x, z]) => assets.disc({ r: 7.9, x, z }))
            const stem = assets.disc({ r: 0.1 }) + Transform({ input: Rect({ size: [15.6, 12] }), translate: [0, d.ear_circle_radius - 6] })
            const around = r => assets.soften({ profile: Union([assets.disc({ r, z: 0.8 }), stem, Offset({ input: assets.hanger, delta: -0.3 }) & assets.disc({ r: 69.5, z: 0.5 }), ...spots]), convex: 1, concave: 1.8 })
            const upper = assets.prism({ profile: around(d.wall_radius - 0.3), y0: -18, y1: 5.3, top: 1.4 })
            const lower = assets.prism({ profile: around(d.rim_radius - 0.2), y0: -18, y1: -2.2, top: 1.6 })
            return upper + lower
    terminal_boxes:
        produces: MESHES
        expression: |
            const d = assets.d, at = assets.at
            const front = assets.box_outline({ x: at.front_box[0], z: at.front_box[1], half: 12.1 })
            const nub = assets.disc({ r: 4.6, x: at.side_box[0] + 10.9, z: at.side_box[1] })
            const side = assets.soften({ profile: assets.box_outline({ x: at.side_box[0], z: at.side_box[1], half: 12.1 }) + nub, convex: 2, concave: 1.6 })
            const boxes = assets.prism({ profile: front, y0: d.pocket_top, y1: d.box_top, bottom: -1.3, top: 1.1, below: 2, draft: 0.3 })
                + assets.prism({ profile: side, y0: d.floor_top, y1: d.box_top, bottom: -1.3, top: 1.1, below: 2, draft: 0.2 })
            return boxes & assets.rod({ r: d.wall_radius - 0.4, z: 0.8, y0: 0, y1: 80 })
    pocket_rib:
        produces: MESHES
        expression: |
            // The tall tapered rib from the hub to the front box.
            const d = assets.d
            const half = [[4.6, 20], [2.9, 24.6], [2.9, 37.6], [6, 41.6]]
            const profile = Polygon({ points: [...half, ...half.map(([x, z]) => [-x, z]).reverse()] })
            return assets.prism({ profile: assets.soften({ profile, convex: 0.2, concave: 1.5 }), y0: d.pocket_top, y1: d.box_top, bottom: -1.3, top: 1.0, draft: 1.3, below: 2 })
    pocket_bosses:
        produces: MESHES
        expression: |
            // The raised pad around the two pocket holes, and the bridge from the pillar to the front box.
            const d = assets.d, at = assets.at
            const [t, s] = [at.pocket_terminal, at.pocket_screw]
            const wall = Polygon({ points: [[17, 21.9], [44, 49.8], [48, 49.8], [48, 20], [17, 20]] })
            const box = assets.box_outline({ x: at.front_box[0], z: at.front_box[1], half: 12 })
            const joined = assets.soften({ profile: Union([assets.disc({ r: 9, x: t[0], z: t[1] }), assets.disc({ r: 5.9, x: s[0], z: s[1] }), wall, box]), convex: 1, concave: 2 })
            const pad = assets.prism({ profile: joined - Offset({ input: wall, delta: -1.5 }), y0: d.pocket_top, y1: d.pocket_top + 4.15, bottom: -1.2, top: 0.9, below: 2 })
            const bridge = Polygon({ points: [[-15, 36], [-9.6, 36.6], [-5, 42], [-8, 46], [-11.6, 44.5], [-12.6, 40.6]] })
            return (pad & assets.rod({ r: d.wall_radius - 0.4, z: 0.8, y0: 0, y1: 80 })) + assets.prism({ profile: bridge, y0: d.pocket_top - 2, y1: d.floor_top, top: 0.8 })
    outside:
        op: Union
        input:
            items:
              - asset: end_plate
              - asset: rear_wall
              - asset: hanger_plate
              - asset: ribbing
              - asset: hub
              - asset: pillar
              - asset: ears
              - asset: terminal_boxes
              - asset: pocket_rib
              - asset: pocket_bosses

    # ── CASTING, INSIDE ── the hollow, less what stands in it.
    hollow:
        produces: MESHES
        expression: |
            const { cavity_radius: c, floor_bottom: f } = assets.d
            const turned = (rim, low, r0, high, r1) => Revolve({ input: Polygon({ points: [[0, -5.5], [rim, -5.5], [rim, low], [r0, high], [r1, f - 1.6], [r1 - 0.5, f - 0.5], [r1 - 1.6, f], [0, f]] }), resolution: 240 })
            const rear = Transform({ input: Box({ size: [91.8, 100, 80], anchor: [0.5, 0.5, 1] }), translate: [0, 0, -20] })
            return turned(c + 4.25, -4.7, c, -0.2, c - 0.8) + (turned(c + 4.7, -3.6, c + 3.2, -1.9, c + 2.1) & rear)
    tees:
        produces: MESHES
        expression: |
            // T-shaped locating ribs under the end plate: a 20 mm bar with a deeper middle and a side stub.
            const tee = (x, z, angle, y, side) => {
                const slab = (len, wide, cz, deep, r) => assets.prism({ profile: Transform({ input: Rect({ size: [len, wide], cornerRadius: [r, r] }), translate: [0, cz] }), y0: y - deep, y1: y + 2, bottom: 0.45, steps: 3 })
                const shape = Union([slab(20.2, 3.1, 0, 3.95, 1.4), slab(10, 3.8, 0, 7.1, 0.7), slab(5, 6, side * 3, 3.95, 0.8)])
                return Transform({ input: shape, rotate: [0, -angle, 0], translate: [x, 0, z] })
            }
            const plate = assets.d.floor_bottom, sump = assets.d.pocket_bottom
            return Union([tee(9.6, 29.2, 90, sump, 1), tee(-9.7, 29.2, 90, sump, -1), tee(-30.6, 5.7, -28, plate, 1), tee(-21.2, 22.3, -28, plate, -1)])
    inner_features:
        produces: MESHES
        expression: |
            const d = assets.d, at = assets.at
            const under = d.floor_bottom, low = d.pocket_bottom
            const hang = (profile, y0, round, flare) => assets.prism({ profile, y0, y1: under, bottom: round, top: -flare, above: 3 })
            const sump = assets.soften({ profile: Polygon({ points: [[-35.5, 69], [-22, 39.6], [-19.8, 37.9], [-11.5, 34], [-11.5, 18.6], [16.6, 18.6], [62, 66.5], [10, 90]] }), convex: 1.6, concave: 1 })
            const boxFoot = assets.soften({ profile: Transform({ input: Rect({ size: [40, 21.2] }), translate: [at.side_box[0] - 10.2, at.side_box[1] - 0.2] }), convex: 2.5, concave: 0 })
            const nutBlock = assets.soften({ profile: Polygon({ points: [[-29.4, 25.5], [-29.4, 32.3], [-21.6, 37.4], [-19, 41], [-9, 41], [-9, 19], [-16, 19]] }), convex: 0.8, concave: 0.5 })
            const nutRing = assets.prism({ profile: assets.disc({ r: 6.6, x: at.pillar[0] - 0.3, z: at.pillar[1] - 0.1 }), y0: 27.9, y1: under + 2, bottom: 0.6 })
            const nut = Transform({ input: Cylinder({ radiusLow: 4.75, height: 7.2, resolution: 6, anchor: [0.5, 0, 0.5] }), translate: [at.pillar[0] - 0.5, 27.8, at.pillar[1] - 0.1] })
            const slot = Transform({ input: Box({ size: [12, 7.2, 8.227], anchor: [1, 0, 0.5] }), translate: [at.pillar[0] - 0.5, 27.8, at.pillar[1] - 0.1] })
            const spot = ([x, z], r) => assets.disc({ r, x, z })
            // Three lands inside the rim, one behind each bolt ear, center the stator.
            const lands = [[76, 104], [-44.5, -16.6], [196.6, 224.5]].map(([a0, a1]) => assets.soften({ profile: (assets.disc({ r: 75 }) - assets.disc({ r: d.cavity_radius + 0.85 })) & assets.sector({ a0, a1 }), convex: 2, concave: 0 }))
            return Union([
                hang(sump, low, 1, 1), hang(boxFoot, low, 1, 1),
                hang(spot(at.rear_boss, 7.4), 36, 1, 1.4), hang(spot(at.side_boss, 7.5), 35.9, 1, 1.4),
                hang(spot(at.rear_terminals[0], 8.9), 38.85, 0.2, 0.2), hang(spot(at.rear_terminals[1], 8.9), 38.85, 0.2, 0.2),
                hang(nutBlock, 34.7, 0.6, 0.5), nutRing - (nut + slot),
                assets.tees,
                ...lands.map(profile => assets.prism({ profile, y0: -20, y1: 0.5 })),
            ])
    window_mouths:
        produces: MESHES
        expression: |
            return assets.prism({ profile: assets.windows, y0: assets.d.floor_bottom, y1: 47, bottom: -1, below: 1 })
    square:
        doc: |
            Leans a part of the inside by the interior tilt.
        params:
            tilt: 0
            shape:
                op: Box
                with:
                    size: [1, 1, 1]
        render:
            produces: MESHES
            expression: |
                Transform({ input: params.shape, rotate: [params.tilt, 0, 0], pivot: [0, 15, 0] })

    # ── OPENINGS THROUGH THE CASTING ──
    cast_openings:
        produces: MESHES
        expression: |
            const d = assets.d, at = assets.at
            const boxes = [at.front_box, at.side_box].map(([x, z]) => {
                const mouth = assets.box_outline({ x, z, half: 8.6, corner: 2 })
                return Union([
                    assets.prism({ profile: mouth, y0: 36.6, y1: d.box_top, top: -0.6, bottom: 0.3, draft: -0.3, above: 5 }),
                    assets.rod({ r: 8.3, x, z, y0: 35.6, y1: 40 }),
                    assets.rod({ r: 5.05, x, z, y0: 20, y1: 40 }),
                    assets.rod({ r: 6.6, r1: 5.05, x, z, y0: 25.5, y1: 29.3 }),
                ])
            })
            const recess = Polygon({ points: [[0, -79.6], [3.2, -77.6], [5.9, -70.2], [4, -68], [-6.4, -69.6], [-6.4, -73]] })
            const recesses = [-14.5, 14.4].map(x => assets.prism({ profile: assets.soften({ profile: Transform({ input: recess, translate: [x, 0] }), convex: 1.6, concave: 0 }), y0: d.floor_top, y1: d.rib_top, bottom: 1, top: -0.9, above: 5 }))
            const dimples = [90, 210, 330].map(a => assets.rod({ r: 1.2, r1: 2.4, x: at.hub[0] + 12.3 * Math.cos(a * Math.PI / 180), z: at.hub[1] + 12.3 * Math.sin(a * Math.PI / 180), y0: d.hub_top - 2.35, y1: d.hub_top + 0.05 }))
            return Union([...boxes, ...recesses, ...dimples])
    drilled_openings:
        produces: MESHES
        expression: |
            const d = assets.d, at = assets.at
            const hole = ([x, z], r, y0, y1, r1 = 0) => assets.rod({ r, r1, x, z, y0, y1 })
            const th = d.terminal_hole_radius
            return Union([
                ...at.rear_terminals.map(p => hole(p, th, 30, 60)), hole(at.pocket_terminal, th, 20, 45),
                hole(at.pocket_screw, 2.15, 20, 45), hole(at.pocket_screw, 2.15, d.pocket_top + 3.6, d.pocket_top + 4.8, 3.1),
                hole(at.side_boss, 4.15, 30, 60), hole(at.side_boss, 4.1, d.rib_top - 1, d.rib_top + 0.1, 5),
                hole(at.rear_boss, 2.1, 30, 60), hole(at.rear_boss, 2.05, d.rib_top - 1.2, d.rib_top + 0.1, 3),
                ...at.pin_holes.map(p => hole(p, 1.6, 20, 70)),
                ...at.ears.flatMap(p => [hole(p, d.ear_bolt_radius, -20, 10), hole(p, 4.2, -15.2, -12.4, d.ear_bolt_radius)]),
                hole(at.pillar, 6, 42.5, 60), hole(at.pillar, 2.9, 30, 50),
                hole(at.lug, 7.45, 20, 60),
            ])
    # Machined from below, square to the rim face.
    turned_openings:
        produces: MESHES
        expression: |
            const d = assets.d, at = assets.at
            const rim = assets.rod({ r: d.pilot_radius, y0: -20, y1: -5 })
            const rearRim = assets.rod({ r: 66.9, y0: -20, y1: -4 }) & Transform({ input: Box({ size: [97, 100, 80], anchor: [0.5, 0.5, 1] }), translate: [0, 0, -30] })
            const face = Transform({ input: Box({ size: [240, 20, 240], anchor: [0.5, 1, 0.5] }), translate: [0, d.rim_bottom, 0] })
            const b = d.bearing_radius
            const seat = Union([
                assets.rod({ r: b, z: 0.25, y0: 30, y1: d.hub_top - 6.3 }),
                assets.rod({ r: b * 0.62, z: 0.25, y0: 40, y1: d.hub_top - 5 }),
                assets.rod({ r: 1.35, z: 0.25, y0: 40, y1: d.hub_top + 5 }),
                assets.rod({ r: b + 1.9, x: 0.5, z: 1.3, y0: 44.6, y1: 47.9 }),
            ])
            return Union([(rim + rearRim) - assets.inner_features, face, seat])

    # ── MATERIALS ── grain is a periodic value noise computed here, so it tiles without seams.
    grain:
        expression: |
            const n = 256, h = new Array(n * n).fill(0)
            const rnd = (i, j, s) => { let v = Math.imul(i * 374761393 + j * 668265263 + s * 974634777, 1274126177); v = Math.imul(v ^ (v >>> 13), 1103515245); return ((v ^ (v >>> 16)) >>> 0) / 4294967295 }
            for (const [cells, amp, s] of [[16, 0.2, 1], [48, 0.45, 2], [128, 0.35, 3]]) {
                const g = []
                for (let j = 0; j < cells; j++) for (let i = 0; i < cells; i++) g.push(rnd(i, j, s))
                for (let y = 0; y < n; y++) {
                    const v = y / n * cells, j = Math.floor(v), fy = v - j, ty = fy * fy * (3 - 2 * fy), j0 = j * cells, j1 = ((j + 1) % cells) * cells
                    for (let x = 0; x < n; x++) {
                        const u = x / n * cells, i = Math.floor(u), fx = u - i, tx = fx * fx * (3 - 2 * fx), i1 = (i + 1) % cells
                        h[y * n + x] += amp * ((g[j0 + i] * (1 - tx) + g[j0 + i1] * tx) * (1 - ty) + (g[j1 + i] * (1 - tx) + g[j1 + i1] * tx) * ty)
                    }
                }
            }
            const normal = [], tone = [], rough = []
            for (let y = 0; y < n; y++) {
                const nr = [], tr = [], rr = []
                for (let x = 0; x < n; x++) {
                    const dx = (h[y * n + (x + 1) % n] - h[y * n + (x + n - 1) % n]) * 0.5, dy = (h[((y + 1) % n) * n + x] - h[((y + n - 1) % n) * n + x]) * 0.5
                    const l = 1 / Math.hypot(dx, dy, 1), v = h[y * n + x]
                    nr.push([0.5 - dx * l / 2, 0.5 + dy * l / 2, 0.5 + l / 2]); tr.push([0.86 + 0.14 * v, 0.86 + 0.14 * v, 0.86 + 0.14 * v]); rr.push([0.82 + 0.18 * (1 - v)])
                }
                normal.push(nr); tone.push(tr); rough.push(rr)
            }
            return { normal, tone, rough }
    cast_aluminium:
        produces: MATERIAL
        expression: |
            const { normal, tone, rough } = assets.grain
            return Material({
                name: 'cast aluminium', color: Image({ input: tone, transfer: 'srgb' }), normal: Image(normal), roughness: Image(rough),
                colorFactor: params.cast_color, roughnessFactor: params.cast_roughness, metallicFactor: 0.85, textureSizeInMeters: 0.03, density: 2700,
            })
    machined_aluminium:
        op: Material
        with:
            name: machined aluminium
            color: [0.74, 0.75, 0.76, 1]
            roughness: 0.32
            metallic: 1
            density: 2700
    zinc_steel:
        op: Material
        with:
            name: zinc-plated steel
            color: [0.6, 0.59, 0.55, 1]
            roughness: 0.36
            metallic: 1
            density: 7850
    black_rubber:
        op: Material
        with:
            name: black rubber
            color: [0.018, 0.018, 0.02, 1]
            roughness: 0.75
            metallic: 0
            density: 1200

    # ── PARTS ──
    housing_shape:
        produces: MESHES
        expression: |
            const lean = shape => assets.square({ shape, tilt: params.interior_tilt })
            const raw = Difference([assets.outside, lean(assets.hollow - assets.inner_features), lean(assets.window_mouths), assets.cast_openings])
            const machined = shape => ApplyMaterial({ input: shape, material: assets.machined_aluminium })
            const cut = Difference([ApplyMaterial({ input: raw, material: assets.cast_aluminium }), machined(lean(assets.turned_openings)), machined(assets.drilled_openings)])
            return cut
    weight:
        expression: |
            // kg: cubic millimetres times the density of aluminium, steel and rubber.
            const part = name => Volume(name) * 1e-6
            return part(assets.housing_shape) * 2.7 + (part(assets.bushing) + part(assets.rivet)) * 7.85 + part(assets.seat_ring) * 1.2
    housing:
        part: housing
        name: Alternator end housing
        input:
            use:
                asset: dressed
            with:
                shape:
                    asset: housing_shape
    bushing:
        part: bushing
        name: Lug bushing
        input:
            produces: MESHES
            expression: |
                const d = assets.d, at = assets.at
                const r = d.lug_bolt_radius, R = 7.4, y0 = 35.9, y1 = d.rib_top + 0.65, c = 0.4
                const ring = Revolve({ input: Polygon({ points: [[r + c, y0], [R - c, y0], [R, y0 + c], [R, y1 - c], [R - c, y1], [r + c, y1], [r, y1 - c], [r, y0 + c]] }), resolution: 96 })
                return ApplyMaterial({ input: Transform({ input: ring, translate: [at.lug[0], 0, at.lug[1]] }), material: assets.zinc_steel })
    rivet:
        part: rivet
        name: Hollow rivet
        input:
            produces: MESHES
            expression: |
                const [x, z] = assets.at.pillar
                const ring = Revolve({ input: Polygon({ points: [[2.45, 35.4], [2.85, 35.4], [2.85, 42.55], [4.2, 42.55], [4.1, 44.2], [3.95, 45.2], [3.5, 45.75], [2.95, 45.75], [2.5, 45.1]] }), resolution: 64 })
                return ApplyMaterial({ input: Transform({ input: ring, translate: [x, 0, z] }), material: assets.zinc_steel })
    seat_ring:
        part: seal_ring
        name: Bearing seat ring
        input:
            produces: MESHES
            expression: |
                // Sits in an off-center groove, so it stands proud of the seat on one side only.
                const wire = Transform({ input: Circle({ radius: 1.4, resolution: 20 }), translate: [assets.d.bearing_radius + 0.85, 46.2] })
                const ring = Transform({ input: Revolve({ input: wire, resolution: 160 }), translate: [0.5, 0, 1.3] })
                return ApplyMaterial({ input: assets.square({ shape: ring, tilt: params.interior_tilt }), material: assets.black_rubber })
render:
    pipe:
      - group:
          - asset: housing
          - asset: bushing
          - asset: rivet
          - asset: seat_ring
      - op: Transform
        with:
            scale: [0.001, 0.001, 0.001]
            rotate:
                expression: |
                    [0, params.yaw, 0]
            translate:
                param: origin
      - op: RigidBody
        with:
            mass:
                asset: weight
