moon: "1.0"
doc: |
    An upright rectangular frame: its lower left front corner at the origin, front at Z = 0.
params:
    width: 1
    height: 1
    bar: 0.03
    depth: 0.1
render:
    expression: |
        const w = params.width
        const h = params.height
        const b = params.bar
        const d = params.depth
        const outer = Box({ size: [w, h, d], anchor: [0, 0, 1] })
        const hole = Transform({
            input: Box({ size: [w - 2 * b, h - 2 * b, d * 3], anchor: [0, 0, 0.5] }),
            translate: [b, b, 0],
        })
        return Difference([outer, hole])
    produces: MESHES
