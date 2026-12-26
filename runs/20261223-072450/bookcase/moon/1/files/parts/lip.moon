moon: "1.0"
doc: |
    The solid strip along the front of a shelf: rounded at the front and the ends, flat at
    the rear where it meets the board. Top at y = 0, front face at z = 0.
params:
    length: 0.68
    height: 0.035
    depth: 0.023
    seed: 1
render:
    use:
        import: ./wood.moon
    with:
        part:
            pipe:
              - op: RoundedBox
                with:
                    size:
                        expression: |
                            [params.length, params.height, params.depth + 0.005]
                    radius: 0.0018
                    resolution: 12
                    anchor: [0.5, 1, 1]
              - op: TrimByPlane
                with:
                    normal: [0, 0, 1]
                    originOffset:
                        expression: |
                            -params.depth
        grain: [1, 0, 0]
        side: [0, 1, 0]
        seed:
            param: seed
