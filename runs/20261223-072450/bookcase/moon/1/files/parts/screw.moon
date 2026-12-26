moon: "1.0"
doc: |
    A cross-head screw head on the X-Y plane, facing +Z.
params:
    diameter: 0.006
render:
    expression: |
        const r = params.diameter / 2
        const head = Transform({
            input: Cylinder({ radiusLow: r, radiusHigh: r * 0.75, height: 0.0007, resolution: 24, anchor: [0.5, 0, 0.5] }),
            rotate: [90, 0, 0],
        })
        const slot = s => Transform({ input: Box({ size: s }), translate: [0, 0, 0.0007] })
        return Difference([head, slot([r * 1.1, r * 0.24, 0.0008]), slot([r * 0.24, r * 1.1, 0.0008])])
    produces: MESHES
