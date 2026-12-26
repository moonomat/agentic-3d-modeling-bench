moon: "1.0"
doc: |
    A profile drawn in side view, [across, up], extruded `length` centered along X
    (across = Z) or along Z (across = X).
params:
    points: [[0, 0], [1, 0], [0, 1]]
    length: 1
    along: x
render:
    pipe:
      - op: Polygon
        with:
            points:
                param: points
      - op: Extrude
        with:
            height:
                param: length
      - op: Transform
        with:
            translate:
                expression: |
                    [0, -params.length / 2, 0]
      - op: Transform
        with:
            rotate:
                expression: |
                    params.along === "x" ? [-90, -90, 0] : [-90, 0, 0]
