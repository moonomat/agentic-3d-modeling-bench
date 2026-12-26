moon: "1.0"
doc: |
    Two crossed braces in the Y-Z plane, half-lapped in one plane, their ends cut level to
    sit on the rails above and below. Centered on x = 0.
params:
    low: 0
    high: 0.7
    rear: -0.12
    front: 0.12
    width: 0.02
    thickness: 0.02
    seed: 1
assets:
    prism:
        import: ./prism.moon
    wood:
        import: ./wood.moon
    rising:
        expression: |
            const low = params.low, high = params.high, rear = params.rear, front = params.front, width = params.width, thickness = params.thickness
            return assets.prism({
                points: [[rear, low], [rear + width, low], [front, high], [front - width, high]],
                length: thickness, along: "x",
            })
        produces: MESHES
    falling:
        expression: |
            const low = params.low, high = params.high, rear = params.rear, front = params.front, width = params.width, thickness = params.thickness
            return assets.prism({
                points: [[front - width, low], [front, low], [rear + width, high], [rear, high]],
                length: thickness, along: "x",
            })
        produces: MESHES
render:
    expression: |
        const low = params.low, high = params.high, rear = params.rear, front = params.front, width = params.width, seed = params.seed
        const run = front - rear - width, rise = high - low, len = Math.hypot(run, rise)
        const eased = part => Chamfer({ input: part, distance: 0.0007 })
        return Group([
            assets.wood({ part: eased(assets.rising), grain: [0, rise / len, run / len], side: [1, 0, 0], seed }),
            assets.wood({
                part: eased(assets.falling) - assets.rising,
                grain: [0, rise / len, -run / len], side: [1, 0, 0], seed: seed + 1,
            }),
        ])
    produces: MESHES
