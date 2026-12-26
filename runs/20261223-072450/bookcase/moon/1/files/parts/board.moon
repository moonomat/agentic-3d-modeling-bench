moon: "1.0"
doc: |
    A shelf board that fills the space between the side rails and is notched around the
    four posts. Top face at y = 0.
params:
    half_wide: 0.356         # half width between the side rails
    half_narrow: 0.34        # half width between the posts
    rear: -0.162
    rear_post: -0.13
    front_post: 0.107
    front: 0.119
    thickness: 0.016
    seed: 1
render:
    use:
        import: ./wood.moon
    with:
        part:
            pipe:
              - op: Polygon
                with:
                    points:
                        expression: |
                            const w = params.half_wide, n = params.half_narrow, rear = params.rear, a = params.rear_post, b = params.front_post, front = params.front
                            return [[-n, rear], [n, rear], [n, a], [w, a], [w, b], [n, b], [n, front],
                                [-n, front], [-n, b], [-w, b], [-w, a], [-n, a]]
              - op: Extrude
                with:
                    height:
                        param: thickness
              - op: Transform
                with:
                    translate:
                        expression: |
                            [0, -params.thickness, 0]
        grain: [1, 0, 0]
        side: [0, 1, 0]
        seed:
            param: seed
