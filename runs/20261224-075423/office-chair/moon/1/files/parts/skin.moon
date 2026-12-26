moon: "1.0"
doc: |
    Closed body from a stack of closed rings, with end caps. Rings run counter-clockwise
    seen against the stacking direction (from the end). Optional texture coordinates in meters.
params:
    rings:
        default: [[[0, 0, 0], [0, 0, 1], [1, 0, 1]], [[0, 1, 0], [0, 1, 1], [1, 1, 1]]]
        doc: "[ring][point][x, y, z]"
    uvs:
        default: []
        doc: "[ring][point][u, v] in meters; empty for none."
    tile:
        default: 0.06
        doc: Texture size the coordinates are divided by.
        unit: m
    flip:
        default: false
        doc: Turn the surface inside out.
render:
    expression: |
        const R = params.rings, rows = R.length, cols = R[0].length
        const verts = [], uv = [], tris = [], has = params.uvs.length > 0, T = params.tile
        const add = (a, b, c) => tris.push(params.flip ? [a, c, b] : [a, b, c])
        for (let i = 0; i < rows; i++) {
            const row = [...R[i]], ur = has ? [...params.uvs[i]] : null
            for (let j = 0; j < cols; j++) {
                verts.push([...row[j]])
                if (has) { const q = ur[j]; uv.push([q[0] / T, q[1] / T]) }
            }
        }
        for (let i = 0; i < rows - 1; i++) for (let j = 0; j < cols; j++) {
            const j1 = (j + 1) % cols, a = i * cols + j, b = i * cols + j1, c = a + cols, d = b + cols
            add(a, d, b); add(a, c, d)
        }
        for (const [i, s] of [[0, 1], [rows - 1, 0]]) {
            const o = verts.length, c = [0, 0, 0]
            for (let j = 0; j < cols; j++) for (let k = 0; k < 3; k++) c[k] += verts[i * cols + j][k] / cols
            verts.push(c)
            if (has) uv.push([0, 0])
            // the cap has its own rim points, so its edge stays crisp
            for (let j = 0; j < cols; j++) { verts.push(verts[i * cols + j]); if (has) uv.push(uv[i * cols + j]) }
            if (has) uv[o] = Array.from({ length: 2 }, (_, k) => { let q = 0; for (let j = 0; j < cols; j++) q += uv[i * cols + j][k] / cols; return q })
            for (let j = 0; j < cols; j++) {
                const a = o + 1 + j, b = o + 1 + (j + 1) % cols
                if (s) add(o, a, b); else add(o, b, a)
            }
        }
        return Mesh(has ? { vertices: verts, triangles: tris, materialUVs: uv } : { vertices: verts, triangles: tris })
    produces: MESHES
