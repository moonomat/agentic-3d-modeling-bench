moon: "1.0"
doc: |
    A tileable embossed grain, computed as jittered cells divided by creases. Returns
    the height field, its normal map and a tint map.
params:
    size:
        default: 512
        unit: px
    cells:
        default: 40
        doc: Cells along one side of the tile.
    depth:
        default: 1.2
        doc: Strength of the relief in the normal map.
    crease:
        default: 0.3
        doc: Width of the creases as a share of a cell.
    seed: 7
    shade:
        default: 0.25
        doc: How much darker the creases are.
render:
    expression: |
        const n = params.size, c = params.cells
        let s = params.seed * 7919 + 17
        const rnd = () => { s = (s * 48271) % 2147483647; return s / 2147483647 }
        const jx = Data(Array.from({ length: c * c }, () => 0.1 + 0.8 * rnd()))
        const jy = Data(Array.from({ length: c * c }, () => 0.1 + 0.8 * rnd()))
        const line = Range({ count: n * n })
        const py = Floor(line / n), px = line - py * n
        const gx = (px + 0.5) * (c / n), gy = (py + 0.5) * (c / n), ix = Floor(gx), iy = Floor(gy)
        let f1 = Fill({ value: 9, shape: [n * n] }), f2 = f1
        for (const dx of [-1, 0, 1]) for (const dy of [-1, 0, 1]) {
            const id = ((iy + dy + c) % c) * c + (ix + dx + c) % c
            const x = ix + dx + Gather({ input: jx, indices: id }) - gx, y = iy + dy + Gather({ input: jy, indices: id }) - gy
            const d = Sqrt(x * x + y * y)
            f2 = Minimum({ input: f2, other: Maximum({ input: f1, other: d }) })
            f1 = Minimum({ input: f1, other: d })
        }
        const h = Smoothstep({ input: f2 - f1, edge0: 0, edge1: params.crease }) * (1 - 0.35 * f1)
        const roll = (dx, dy) => Gather({ input: h, indices: ((py + dy + n) % n) * n + (px + dx + n) % n })
        const k = params.depth, a = (roll(-1, 0) - roll(1, 0)) * k, b = (roll(0, 1) - roll(0, -1)) * k
        const l = Sqrt(a * a + b * b + 1)
        const pack = v => Reshape({ input: StackAxis({ input: v, axis: 1 }), newShape: [n, n, 3] })
        const t = 1 - params.shade + params.shade * h
        return {
            normal: Image(pack([a / l * 0.5 + 0.5, b / l * 0.5 + 0.5, 1 / l * 0.5 + 0.5])),
            tint: Image(pack([t, t, t])),
            rough: Image(Reshape({ input: 1 - 0.18 * h, newShape: [n, n, 1] })),
        }
