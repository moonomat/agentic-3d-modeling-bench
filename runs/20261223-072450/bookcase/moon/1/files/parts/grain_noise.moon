moon: "1.0"
doc: |
    A noise field drawn out along the grain: made narrow, then stretched to full width.
params:
    height: 1024
    width: 4096
    stretch: 16
    scale: 40
    seed: 1
    octaves: 3
render:
    expression: |
        const height = params.height, width = params.width, stretch = params.stretch, scale = params.scale, seed = params.seed, octaves = params.octaves
        const field = Noise({
            shape: [height, Math.round(width / stretch)], seed, scale, type: "fbm", octaves,
        })
        return Resize({ input: Image(field), size: [height, width] })
    produces: IMAGE
