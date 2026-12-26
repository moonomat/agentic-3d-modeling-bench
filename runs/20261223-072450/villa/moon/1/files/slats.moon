moon: "1.0"
doc: |
    Horizontal louvre slats filling a width and height, front edge at Z = 0.
params:
    width: 1
    height: 1
    pitch: 0.07
    thickness: 0.02
    depth: 0.04
render:
    expression: |
        const width = params.width
        const height = params.height
        const pitch = params.pitch
        const thickness = params.thickness
        const depth = params.depth
        const count = Math.max(1, Math.floor((height - thickness) / pitch))
        const start = (height - (count - 1) * pitch) / 2
        const slat = Box({ size: [width, thickness, depth], anchor: [0, 0.5, 1] })
        const at = Array.from({ length: count }, (_, i) => [0, start + i * pitch, 0])
        return Place({ input: slat, positions: at })
    produces: MESHES
