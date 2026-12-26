moon: "1.0"
doc: |
    The triangles of a part that face `direction` (keep: true), or all the others
    (keep: false), so that one solid can carry two finishes.
params:
    part:
        default:
            empty: MESHES
    direction: [0, 1, 0]
    keep: true
render:
    expression: |
        return Group(Range({ count: params.part.length }).map(i => {
            const m = params.part.meshes[i], n = m.triangles.length
            const corners = Reshape({ input: m.triangles, newShape: [n * 3] })
            const N = Gather({ input: m.normals, indices: corners })
            const facing = Reshape({ input: Sum({ input: N * params.direction, axis: 1 }), newShape: [n, 3] })
            const low = Min({ input: facing, axis: 1 })
            const chosen = Range({ count: n }).filter(t => (low[t] > 0.999) === params.keep)
            return Mesh({ ...m, triangles: Gather({ input: m.triangles, indices: Data([...chosen]) }) })
        }))
    produces: MESHES
