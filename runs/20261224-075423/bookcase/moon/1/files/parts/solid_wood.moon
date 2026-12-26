moon: "1.0"
doc: |
    Procedural stained solid wood. The texture covers 2.0 m along the grain (image X)
    by 0.5 m across it (image Y): broad tone, streaks, fibres and short dark pores.
params:
    base:
        default: [0.645, 0.505, 0.405]
        doc: Middle stain colour, sRGB 0..1.
        kind: color
    tint:
        default: [1, 1, 1, 1]
        doc: Linear factor on the texture, for darker parts.
        kind: color
    roughness: 0.5
    specular: 0.8
    seed: 11
    rows: 1024
    cols: 2048
assets:
    fields:
        expression: |
            const H = params.rows, W = params.cols
            // Noise with `cells` cells across the grain, stretched along the grain from `w` columns.
            const streak = (seed, cells, w) => {
                const n = Noise({ shape: [H, w], seed: params.seed + seed, scale: cells, type: "perlin" })
                const t = Range({ count: W }) * ((w - 1.001) / (W - 1))
                const i = Floor(t)
                const f = Reshape({ input: t - i, newShape: [1, W] })
                const s = f * f * (3 - f * 2)
                return Gather({ input: n, indices: i, axis: 1 }) * (1 - s)
                     + Gather({ input: n, indices: i + 1, axis: 1 }) * s
            }
            const broad = streak(1, 14, 260) - 0.5
            const mid = streak(2, 90, 70) - 0.5
            const fibre = streak(3, 330, 110) - 0.5
            const pores = Smoothstep({ input: streak(4, 480, 230), edge0: 0.66, edge1: 0.86 })
                        * Smoothstep({ input: streak(5, 24, 200), edge0: 0.35, edge1: 0.65 })
            const blotch = Noise({ shape: [H, W], seed: params.seed + 6, scale: 22, type: "fbm" }) - 0.5
            return { tone: broad * 0.20 + mid * 0.13 + fibre * 0.13 + blotch * 0.18, pores,
                     relief: fibre * 0.5 - pores }
    color_map:
        expression: |
            const { tone, pores } = assets.fields
            const k = (1 + tone) * (1 - pores * 0.24)
            const c = params.base
            // darker streaks turn slightly redder, lighter ones yellower
            return Image(StackAxis({ input: [
                k * c[0], k * c[1] * (1 + tone * 0.10), k * c[2] * (1 - tone * 0.05),
            ], axis: 2 }))
        produces: IMAGE
    rough_map:
        expression: |
            const { tone, pores } = assets.fields
            return Image(Clamp({ input: params.roughness - tone * 0.25 + pores * 0.18, min: 0, max: 1 }))
        produces: IMAGE
    normal_map:
        expression: |
            const h = assets.fields.relief
            const H = params.rows, W = params.cols
            const next = n => Minimum({ input: Range({ count: n }) + 1, other: Fill({ value: n - 1, shape: [n] }) })
            const dx = (Gather({ input: h, indices: next(W), axis: 1 }) - h) * -0.10
            const dy = (Gather({ input: h, indices: next(H), axis: 0 }) - h) * 0.22
            return Image(StackAxis({ input: [dx * 0.5 + 0.5, dy * 0.5 + 0.5, Fill({ value: 1, shape: [H, W] })], axis: 2 }))
        produces: IMAGE
render:
    op: Material
    with:
        color:
            asset: color_map
        roughness:
            asset: rough_map
        normal:
            asset: normal_map
        colorFactor:
            param: tint
        specularFactor:
            param: specular
        density: 550
