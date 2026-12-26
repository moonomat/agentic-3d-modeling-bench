moon: "1.0"
doc: |
    Lays the solid wood texture on a part so that the grain follows `grain`, at
    real size. `side` is any direction square to it. `seed` picks the piece of
    the texture, kept inside its borders so that no seam shows.
params:
    part:
        default:
            empty: MESHES
    grain: [1, 0, 0]
    side: [0, 1, 0]
    seed: 1
render:
    expression: |
        const g = params.grain, a = params.side
        const b = Data([
            g[1] * a[2] - g[2] * a[1], g[2] * a[0] - g[0] * a[2], g[0] * a[1] - g[1] * a[0],
        ])
        const pick = (k) => { const s = Math.sin(params.seed * 127.1 + k * 311.7) * 43758.5; return s - Math.floor(s) }
        // Extent of the whole part along a direction, so that all its meshes share one texture placement.
        const extent = d => {
            const all = Range({ count: params.part.length }).map(i => Sum({ input: params.part.meshes[i].vertices * d, axis: 1 }))
            const lo = Math.min(...all.map(c => Min(c))), hi = Math.max(...all.map(c => Max(c)))
            return { lo, span: hi - lo }
        }
        const eg = extent(g), ea = extent(a), eb = extent(b)
        const place = (c, e, size, k) => (c - e.lo + pick(k) * Math.max(0, size - e.span)) / size
        return Group(Range({ count: params.part.length }).map(i => {
            const m = params.part.meshes[i]
            // Booleans can leave slivers without area: leave them out.
            const edge = (j, k) => Gather({ input: m.vertices, indices: Split({ input: m.triangles, axis: 1 })[j] })
                - Gather({ input: m.vertices, indices: Split({ input: m.triangles, axis: 1 })[k] })
            const [px, py, pz] = Split({ input: edge(1, 0), axis: 1 })
            const [qx, qy, qz] = Split({ input: edge(2, 0), axis: 1 })
            const area = (py * qz - pz * qy) ** 2 + (pz * qx - px * qz) ** 2 + (px * qy - py * qx) ** 2
            const solid = Range({ count: m.triangles.length }).filter(t => area[t] > 1e-17)
            const triangles = Gather({ input: m.triangles, indices: Data([...solid]) })
            const n = triangles.length * 3
            const idx = Reshape({ input: triangles, newShape: [n] })
            const P = Gather({ input: m.vertices, indices: idx })
            const N = Gather({ input: m.normals, indices: idx })
            const along = (T, d) => Sum({ input: T * d, axis: 1 })
            // The true normal of each triangle, repeated for its three corners.
            const corner = k => Gather({ input: P, indices: Range({ count: n / 3, start: k, step: 3 }) })
            const [ex, ey, ez] = Split({ input: corner(1) - corner(0), axis: 1 })
            const [fx, fy, fz] = Split({ input: corner(2) - corner(0), axis: 1 })
            const cross = [ey * fz - ez * fy, ez * fx - ex * fz, ex * fy - ey * fx]
            const size = Sqrt(cross[0] ** 2 + cross[1] ** 2 + cross[2] ** 2) + 1e-15
            const F = StackAxis({ input: cross.map(c => Repeat({ input: c / size, repeats: 3 })), axis: 1 })
            const ng = Abs(along(F, g)), na = Abs(along(F, a)), nb = Abs(along(F, b))
            // Flat faces shade flat; only eased edges and curves keep their smooth normals.
            const most = Maximum({ input: ng, other: Maximum({ input: na, other: nb }) })
            const isFlat = Reshape({ input: Step({ input: most, edge: 0.99995 }), newShape: [n, 1] })
            // An eased edge starts tangent to the face it runs into: snap its border normals to that face.
            const axes = [g, a, b].map(d => {
                const c = Reshape({ input: along(N, d), newShape: [n, 1] })
                const near = Step({ input: Abs(c), edge: 0.975 })
                return { near, normal: near * (Step({ input: c, edge: 0 }) * 2 - 1) * Reshape({ input: Data([d[0], d[1], d[2]]), newShape: [1, 3] }) }
            })
            const near = axes[0].near + axes[1].near + axes[2].near
            const eased = axes[0].normal + axes[1].normal + axes[2].normal + N * (1 - near)
            const shade = F * isFlat + eased * (1 - isFlat)
            const cg = along(P, g), ca = along(P, a), cb = along(P, b)
            const isG = Step({ input: ng - Maximum({ input: na, other: nb }), edge: 0.001 })
            const isA = (1 - isG) * Step({ input: na - nb, edge: 0 })
            const isB = 1 - isG - isA
            const u = isG * place(cb, eb, 2, 1) + (1 - isG) * place(cg, eg, 2, 2)
            const v = isG * place(ca, ea, 0.5, 3) + isA * place(cb, eb, 0.5, 4) + isB * place(ca, ea, 0.5, 5)
            return Mesh({
                vertices: P, normals: shade,
                triangles: Reshape({ input: Range({ count: n }), newShape: [n / 3, 3] }),
                materialUVs: StackAxis({ input: [u, v], axis: 1 }),
            })
        }))
    produces: MESHES
