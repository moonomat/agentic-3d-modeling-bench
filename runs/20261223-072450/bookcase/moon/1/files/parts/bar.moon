moon: "1.0"
doc: |
    A straight piece of solid wood with eased edges, between two corners.
params:
    low: [0, 0, 0]
    high: [1, 0.1, 0.1]
    radius: 0.0015
    grain: [1, 0, 0]
    side: [0, 1, 0]
    seed: 1
render:
    use:
        import: ./wood.moon
    with:
        part:
            op: Transform
            with:
                translate:
                    param: low
            input:
                op: RoundedBox
                with:
                    size:
                        expression: |
                            params.high - params.low
                    radius:
                        param: radius
                    resolution: 12
                    anchor: [0, 0, 0]
        grain:
            param: grain
        side:
            param: side
        seed:
            param: seed
