moon: "1.0"
doc: test
assets:
    m:
        op: ApplyMaterial
        with:
            material:
                op: Material
                with:
                    color: [1, 0, 0]
                    roughness: 0.42
                    name: abc
        input:
            op: Box
            with:
                size: [1, 1, 1]
render:
    expression: |
        const m = assets.m.meshes[0].material
        return { k: Object.keys(m), n: `${m.name}`, r: `${m.flatRoughness}`, d: `${m.roughness}` }
