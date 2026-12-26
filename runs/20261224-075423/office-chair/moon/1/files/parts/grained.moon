moon: "1.0"
doc: |
    A grained surface material (leather, molded plastic) with computed color, roughness and
    normal maps.
params:
    color:
        default: [0.02, 0.02, 0.021]
        doc: Linear base color.
    roughness:
        default: 0.5
    size:
        default: 0.06
        doc: Size of one texture tile.
        unit: m
    px: 512
    cells: 46
    seed: 11
    crease: 0.32
    depth:
        default: 0.6
        doc: Strength of the relief.
    specular: 1
assets:
    grain:
        import: ./grain.moon
    height:
        expression: |
            assets.grain({ px: params.px, cells: params.cells, seed: params.seed, crease: params.crease })
    color_map:
        expression: |
            const h = assets.height * 0.22 + 0.78, c = params.color
            return Image({ input: StackAxis({ input: [h * c[0], h * c[1], h * c[2]], axis: 2 }), transfer: "srgb" })
        produces: IMAGE
    rough_map:
        expression: |
            Image(Clamp({ input: params.roughness + (1 - assets.height) * 0.12, min: 0, max: 1 }))
        produces: IMAGE
    normal_map:
        expression: |
            const h = assets.height, n = params.px
            const next = Range({ count: n }).map(i => (i + 1) % n), prev = Range({ count: n }).map(i => (i + n - 1) % n)
            const d = (axis) => Gather({ input: h, indices: next, axis }) - Gather({ input: h, indices: prev, axis })
            const gx = d(1) * -params.depth, gy = d(0) * params.depth
            const l = Sqrt(gx ** 2 + gy ** 2 + 1)
            return Image(StackAxis({ input: [gx / l * 0.5 + 0.5, gy / l * 0.5 + 0.5, 1 / l * 0.5 + 0.5], axis: 2 }))
        produces: IMAGE
render:
    op: Material
    with:
        color:
            asset: color_map
        roughness:
            asset: rough_map
        normal:
            asset: normal_map
        textureSizeInMeters:
            param: size
        specularFactor:
            param: specular
