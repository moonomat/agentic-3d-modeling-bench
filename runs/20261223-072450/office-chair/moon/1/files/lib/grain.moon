moon: "1.0"
doc: |
    A seamless surface grain computed from cells: pebbled leather or moulded
    plastic. Returns a normal map, or a roughness or colour map of the same grain.
params:
    map:
        default: normal
        choices: [normal, roughness, color]
    size:
        default: 512
        doc: Side of the image.
        unit: px
    cells:
        default: 56
        doc: Grain cells along one side.
    relief:
        default: 1
        doc: Steepness of the grain in the normal map.
    crease:
        default: 0.35
        doc: Width of the valleys between the grains, as a fraction of a cell.
    seed:
        default: 3
    base:
        default: [0.02, 0.02, 0.022]
        doc: Linear colour for the colour map, or the roughness value in the first entry.
    variation:
        default: 0.12
        doc: Relative darkening (or roughening) of the valleys.
assets:
    # height of the grain, 0 in the valleys: distance between the two nearest cell
    # centres, evaluated for all pixels at once
    field:
        expression: |
            const n = params.size, c = params.cells
            const hash = (a, b, k) => { let h = Math.imul(a + 1, 374761393) ^ Math.imul(b + 1, 668265263) ^ Math.imul(params.seed + k, 1274126177); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296 }
            const grid = f => Data(Array.from({ length: c }, (_, j) => Array.from({ length: c }, (_, i) => f(i, j))))
            const px = grid((i, j) => 0.12 + 0.76 * hash(i, j, 1)), py = grid((i, j) => 0.12 + 0.76 * hash(i, j, 2))
            const hi = grid((i, j) => hash(i, j, 3))
            const pos = Array.from({ length: n }, (_, i) => i / n * c), cell = pos.map(Math.floor)
            const u = Data([pos.map((p, i) => p - cell[i])]), v = Data(pos.map((p, i) => [p - cell[i]]))
            const pick = (t, a, b) => Gather({ input: Gather({ input: t, indices: cell.map(k => (k + b + c) % c), axis: 0 }), indices: cell.map(k => (k + a + c) % c), axis: 1 })
            let d1 = Fill({ value: 9, shape: [n, n] }), d2 = d1, top = Zeros({ shape: [n, n] })
            for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) {
                const dx = pick(px, a, b) + a - u, dy = pick(py, a, b) + b - v
                const d = Sqrt(dx * dx + dy * dy)
                top = Mix({ input: top, target: pick(hi, a, b), t: Step({ input: d1 - d, edge: 0 }) })
                d2 = Minimum({ input: d2, other: Maximum({ input: d1, other: d }) })
                d1 = Minimum({ input: d1, other: d })
            }
            const t = Clamp({ input: (d2 - d1) / params.crease, min: 0, max: 1 })
            return t * (2 - t) * (0.75 + 0.25 * top)
render:
    expression: |
        const F = assets.field, n = params.size, b = Array.from(params.base)
        const idx = d => Array.from({ length: n }, (_, i) => (i + d + n) % n)
        const roll = (axis, d) => Gather({ input: F, indices: idx(d), axis })
        if (params.map === 'normal') {
            const dx = (roll(1, 1) - roll(1, -1)) * params.relief, dy = (roll(0, 1) - roll(0, -1)) * params.relief
            const l = Sqrt(dx * dx + dy * dy + 1)
            return Image(StackAxis({ input: [0.5 - dx / l / 2, 0.5 + dy / l / 2, 0.5 + 0.5 / l], axis: 2 }))
        }
        const shade = 1 - F
        if (params.map === 'roughness') return Image(Clamp({ input: b[0] * (1 + params.variation * shade), min: 0, max: 1 }))
        const tone = 1 - params.variation * shade
        return Image({ input: StackAxis({ input: b.map(v => tone * v), axis: 2 }), transfer: 'srgb' })
    produces: IMAGE
