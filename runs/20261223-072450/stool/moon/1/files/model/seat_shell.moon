moon: "1.0"
doc: |
    The bent plywood seat: a rounded rectangle, flat from the front edge and curled up at
    the back. `face` picks which skin is built: top, bottom or edge. Together
    they close the shell. UVs: u across the seat, v from the front edge to the lip;
    on the edge u runs around the outline and v through the plies.
params:
    face:
        default: top
        doc: Which skin to build.
        choices: [top, bottom, edge]
    half_width: 0.19
    thickness: 0.015
    front: 0.187
    underside: 0.5795
    top: 0.65
    back: -0.226
    bend_start: -0.14
    bend_pull_low: 0.08
    bend_pull_high: 0.02
    lip_angle: 78
    front_radius: 0.032
    back_radius: 0.026
    arris: 0.001
render:
    expression: |
        const w = params.half_width, t = params.thickness
        const vertices = [], normals = [], uvs = [], triangles = []
        // ── Side profile of the underside, as a function of the length s from the front edge ──
        const lip = params.lip_angle * Math.PI / 180
        const end = [params.back, params.top - t * Math.cos(lip)]
        const b0 = [params.bend_start, params.underside], b1 = [params.bend_start - params.bend_pull_low, params.underside]
        const b2 = [end[0] + params.bend_pull_high * Math.cos(lip), end[1] - params.bend_pull_high * Math.sin(lip)]
        const flat = params.front - params.bend_start
        const curve = []
        for (let i = 0; i <= 200; i++) {
            const q = i / 200, o = 1 - q
            const at = k => o * o * o * b0[k] + 3 * o * o * q * b1[k] + 3 * o * q * q * b2[k] + q * q * q * end[k]
            const d = k => o * o * (b1[k] - b0[k]) + 2 * o * q * (b2[k] - b1[k]) + q * q * (end[k] - b2[k])
            const len = Math.hypot(d(0), d(1))
            const prev = curve[i - 1]
            const z = at(0), y = at(1)
            curve.push({ z, y, dz: d(0) / len, dy: d(1) / len,
                s: prev ? prev.s + Math.hypot(z - prev.z, y - prev.y) : flat })
        }
        const total = curve[200].s
        const profile = s => {
            if (s <= flat) return { z: params.front - s, y: params.underside, dz: -1, dy: 0 }
            let i = 1
            while (i < 200 && curve[i].s < s) i++
            const a = curve[i - 1], b = curve[i], q = Math.min(1, (s - a.s) / (b.s - a.s))
            const mix = k => a[k] + (b[k] - a[k]) * q
            const len = Math.hypot(mix("dz"), mix("dy"))
            return { z: mix("z"), y: mix("y"), dz: mix("dz") / len, dy: mix("dy") / len }
        }
        // A point of the shell: across x, along s, h above the underside; n = up normal.
        const place = (x, s, h) => {
            const c = profile(s)
            return { p: [x, c.y - c.dz * h, c.z + c.dy * h], n: [0, -c.dz, c.dy], along: [0, c.dy, c.dz] }
        }
        // ── Outline: half width, s and in-plane normal (across, along) per row ──
        const rows = [], steps = 10
        for (let i = 0; i <= steps; i++) {
            const a = Math.PI / 2 * i / steps, r = params.front_radius
            rows.push({ x: w - r + r * Math.sin(a), s: r - r * Math.cos(a), nx: Math.sin(a), ns: -Math.cos(a) })
        }
        for (let i = 1; i < 6; i++) rows.push({ x: w, s: params.front_radius + (flat - params.front_radius) * i / 6, nx: 1, ns: 0 })
        const stop = total - params.back_radius
        for (let i = 0; i < 40; i++) rows.push({ x: w, s: flat + (stop - flat) * i / 40, nx: 1, ns: 0 })
        for (let i = 0; i <= steps; i++) {
            const a = Math.PI / 2 * i / steps, r = params.back_radius
            rows.push({ x: w - r + r * Math.cos(a), s: stop + r * Math.sin(a), nx: Math.cos(a), ns: Math.sin(a) })
        }
        const a = params.arris
        if (params.face !== "edge") {
            const h = params.face === "top" ? t : 0, sign = params.face === "top" ? 1 : -1, cols = 6
            rows.forEach((r, i) => {
                for (let j = 0; j <= cols; j++) {
                    const x = (r.x - a * r.nx) * (j / cols * 2 - 1), s = r.s - a * r.ns
                    const { p, n } = place(x, s, h)
                    vertices.push(p)
                    normals.push(n.map(c => c * sign))
                    uvs.push([x / (2 * w) + 0.5, s / total])
                    if (i > 0 && j > 0) {
                        const v = i * (cols + 1) + j, m = cols + 1
                        triangles.push([v, v - 1, v - m - 1], [v, v - m - 1, v - m])
                    }
                }
            })
        } else {
            const left = rows.map(r => ({ ...r, x: -r.x, nx: -r.nx }))
            const loop = [rows[rows.length - 1], ...left.slice().reverse(), ...rows]
            const section = [0, 45, 90].map(d => d * Math.PI / 180).flatMap(q => [[q, 1]])
                .concat([90, 45, 0].map(d => [d * Math.PI / 180, -1]))
            let run = 0
            const lengths = loop.map((r, i) => {
                if (i > 0) run += Math.hypot(r.x - loop[i - 1].x, r.s - loop[i - 1].s)
                return run
            })
            const m = section.length
            loop.forEach((r, i) => section.forEach(([q, side], j) => {
                const inset = a * (1 - Math.sin(q)), drop = a * (1 - Math.cos(q))
                const h = side > 0 ? t - drop : drop
                const { p, n, along } = place(r.x - inset * r.nx, r.s - inset * r.ns, h)
                const c = Math.cos(q) * side, o = Math.sin(q)
                vertices.push(p)
                normals.push([0, 1, 2].map(k => n[k] * c + o * ((k === 0 ? r.nx : 0) + along[k] * r.ns)))
                uvs.push([lengths[i] / run, 1 - h / t])
                if (i > 0 && j > 0) {
                    const v = i * m + j
                    triangles.push([v, v - 1, v - m - 1], [v, v - m - 1, v - m])
                }
            }))
        }
        const wound = triangles.map(([i, j, k]) => {
            const [p, q, r] = [vertices[i], vertices[j], vertices[k]]
            const s = [0, 1, 2].map(c => q[c] - p[c]), d = [0, 1, 2].map(c => r[c] - p[c])
            const g = [s[1] * d[2] - s[2] * d[1], s[2] * d[0] - s[0] * d[2], s[0] * d[1] - s[1] * d[0]]
            const n = [0, 1, 2].map(c => normals[i][c] + normals[j][c] + normals[k][c])
            return g[0] * n[0] + g[1] * n[1] + g[2] * n[2] < 0 ? [i, k, j] : [i, j, k]
        })
        return Mesh({ vertices: Data(vertices), normals: Data(normals), materialUVs: Data(uvs), triangles: Data(wound) })
    produces: MESHES
