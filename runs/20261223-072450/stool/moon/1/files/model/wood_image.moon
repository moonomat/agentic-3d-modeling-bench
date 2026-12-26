moon: "1.0"
doc: |
    A procedural wood colour map. The grain runs along the image height (v); the image
    width (u) runs across the grain. With faces: 4 the width holds the four long sides
    of a bar side by side (+Z, -X, -Z, +X), so one image dresses one bar.
params:
    size:
        default: [512, 512]
        doc: Image size as [height, width] in pixels.
    seed:
        default: 1
        doc: Noise seed; each value is another board.
    grain_cells:
        default: 60
        doc: Number of fine grain fibres across the image width.
    rings:
        default: 7
        doc: Number of growth ring bands across the image width.
    dark:
        default: [0.40, 0.26, 0.12]
        doc: sRGB colour of the late wood.
        kind: color
    mid:
        default: [0.58, 0.39, 0.20]
        doc: sRGB base colour.
        kind: color
    light:
        default: [0.74, 0.53, 0.30]
        doc: sRGB colour of the sapwood.
        kind: color
    contrast:
        default: 1
        doc: Strength of the colour variation.
    laminated:
        default: false
        doc: Show glued laminations on the two X sides of a four sided bar.
    streaks:
        default: [[0, 0, 0, 0, 0]]
        doc: Sapwood streaks as rows of [u at v=1, u at v=0, width in u, v where it tapers out, strength].
    knots:
        default: [[0, 0, 0.01, 0.01, 0]]
        doc: Knots as rows of [u, v, radius in u, radius in v, strength].
assets:
    # Noise stretched along the grain: a short field, interpolated to the full height.
    stretched:
        doc: |
            A noise field [h, w] whose features are longer along v than across u.
        params:
            h: 512
            w: 512
            cells: 8
            stretch: 16
            seed: 1
            type: perlin
        render:
            expression: |
                const n = Math.max(8, Math.round(params.h / params.stretch))
                const cells = params.cells * Math.max(n, params.w) / params.w
                const f = Noise({ shape: [n, params.w], seed: params.seed, scale: cells, type: params.type })
                const at = Range({ count: params.h }) * ((n - 1) / (params.h - 1))
                const i0 = Minimum({ input: Floor(at), other: Fill({ value: n - 2, shape: [params.h] }) })
                const t = Reshape({ input: at - i0, newShape: [params.h, 1] })
                const a = Gather({ input: f, indices: i0, axis: 0 })
                const b = Gather({ input: f, indices: i0 + 1, axis: 0 })
                return Mix({ input: a, target: b, t })
render:
    expression: |
        const [h, w] = [params.size[0], params.size[1]]
        const field = (cells, stretch, k, type) => assets.stretched({
            h, w, cells, stretch, seed: params.seed * 31 + k, type: type || "perlin" })
        const [u, v] = Coords({ shape: [h, w], normalize: true })

        // Knots push the rings aside and darken the wood around their core.
        let push = Zeros({ shape: [h, w] })
        let core = Zeros({ shape: [h, w] })
        let eyes = Zeros({ shape: [h, w] })
        for (const k of params.knots) {
            const du = (u - k[0]) / k[2]
            const dv = (v - k[1]) / k[3]
            const d2 = du * du + dv * dv
            const near = Exp(d2 * -0.45) * k[4]
            push = push + near
            core = core + Exp(d2 * d2 * -0.8) * k[4]
            eyes = eyes + Sin(Sqrt(d2 + 0.01) * 11) * near
        }

        const broad = field(4, 40, 1) - 0.5
        const bend = field(2, 60, 2) - 0.5
        const streak = field(params.grain_cells * 0.45, 70, 3) - 0.5
        const fibre = field(params.grain_cells * 1.3, 40, 4) - 0.5
        const fine = field(params.grain_cells * 2.4, 9, 5) - 0.5
        const ring = Sin((u * params.rings + bend * 2.2 + push * 0.9) * 6.2832)

        let tone = (broad * 0.6 + ring * 0.045 + streak * 0.42 + fibre * 0.42 + fine * 0.36) * params.contrast

        // Laminations: strips of a different board, parted by a thin pale glue line.
        if (params.laminated) {
            const face = Floor(Minimum({ input: u * 4, other: Fill({ value: 3.999, shape: [h, w] }) }))
            const f = u * 4 - face
            const odd = face % 2
            const cut = [0.31, 0.66]
            const strip = Step({ input: f, edge: cut[0] }) * 0.16 - Step({ input: f, edge: cut[1] }) * 0.25
            const glue = Exp(((f - cut[0]) / 0.018) ** 2 * -1) + Exp(((f - cut[1]) / 0.018) ** 2 * -1)
            tone = tone + odd * (strip + glue * 0.26 - 0.06)
        }
        for (const s of params.streaks) {
            const mid = v * (s[0] - s[1]) + s[1] + bend * 0.012
            const open = Smoothstep({ input: v, edge0: s[3], edge1: s[3] + 0.55 })
            const half = open * s[2] / 2 + 0.0001
            const inside = 1 - Smoothstep({ input: Abs(u - mid) / half, edge0: 0.55, edge1: 1.15 })
            tone = tone + inside * Step({ input: v, edge: s[3] }) * s[4]
        }
        tone = tone - core * 0.5 + eyes * 0.2

        // Pores: short dark dashes along the grain.
        const pores = Smoothstep({ input: field(params.grain_cells * 3, 7, 6), edge0: 0.70, edge1: 0.82 })
        tone = Clamp({ input: tone - pores * 0.16 * params.contrast, min: -0.5, max: 0.5 })

        const lift = Reshape({ input: Clamp({ input: tone * 2, min: 0, max: 1 }), newShape: [h, w, 1] })
        const sink = Reshape({ input: Clamp({ input: tone * -2, min: 0, max: 1 }), newShape: [h, w, 1] })
        const rgb = (c) => Data([c[0], c[1], c[2]])
        const warm = Mix({ input: rgb(params.mid), target: rgb(params.light), t: lift })
        return Image(Mix({ input: warm, target: rgb(params.dark), t: sink }))
    produces: IMAGE
