moon: "1.0"
doc: |
    A [rows, cols] noise field around 0, `across` cells over the columns and
    `along` cells over the rows, so few `along` cells give long fibres.
params:
    rows: 1024
    cols: 1024
    across: 40
    along: 4
    seed: 1
render:
    expression: |
        const h = Math.round(params.along * 8), w = Math.round(params.across * 8)
        const field = Noise({ shape: [h, w], seed: params.seed, scale: Math.max(h, w) / 8, type: "perlin" })
        const image = Resize({ input: Image(field), size: [params.rows, params.cols] })
        return Reshape({ input: image.values, newShape: [params.rows, params.cols] }) - 0.5
