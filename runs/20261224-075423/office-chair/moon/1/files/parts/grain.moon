moon: "1.0"
doc: |
    Procedural pebble grain, tileable: random cells whose borders are creases. Returns the
    height field [px, px] in 0..1, from which the color, roughness and normal maps are made.
params:
    px:
        default: 512
        doc: Texture size in pixels.
    cells:
        default: 46
        doc: Grains along one side of the tile.
    seed:
        default: 11
    crease:
        default: 0.32
        doc: Width of the creases relative to a grain.
render:
    expression: |
        const n = params.px, C = params.cells
        const [cx, cy] = Coords({ shape: [n, n] })
        const x = cx * (C / n), y = cy * (C / n)
        const ix = Floor(x), iy = Floor(y)
        const jit = s => Clamp({ input: RandomNormal({ shape: [C * C], seed: params.seed + s }) * 0.24, min: -0.48, max: 0.48 })
        const jx = jit(0), jy = jit(1)
        let f1 = null, f2 = null
        for (const dy of [-1, 0, 1]) for (const dx of [-1, 0, 1]) {
            const gx = (ix + dx + C) % C, gy = (iy + dy + C) % C
            const id = Reshape({ input: Round(gy * C + gx + Zeros({ shape: [n, n] })), newShape: [n * n] })
            const px = Reshape({ input: Gather({ input: jx, indices: id }), newShape: [n, n] })
            const py = Reshape({ input: Gather({ input: jy, indices: id }), newShape: [n, n] })
            const d = Sqrt((ix + dx + 0.5 + px - x) ** 2 + (iy + dy + 0.5 + py - y) ** 2)
            if (f1 === null) { f1 = d; f2 = d * 0 + 9 } else {
                f2 = Minimum({ input: f2, other: Maximum({ input: f1, other: d }) })
                f1 = Minimum({ input: f1, other: d })
            }
        }
        const plateau = Smoothstep({ input: f2 - f1, edge0: 0, edge1: params.crease })
        return plateau * 0.8 + (1 - Clamp({ input: f1, min: 0, max: 1 })) * 0.2
