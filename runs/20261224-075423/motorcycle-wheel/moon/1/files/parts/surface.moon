moon: "1.0"
doc: |
    A worn surface as a procedural, seamless texture: a base colour, dirt patches of a
    second colour and fine grain. Metal turns non-metallic and rough where it is dirty.
params:
    base: [0.5, 0.5, 0.5]
    dirt: [0.3, 0.25, 0.2]
    amount:
        default: 0.4
        doc: Share of the surface covered by dirt or rust, 0 to 1.
    softness: 0.25
    grain: 0.06
    roughness: [0.4, 0.8]
    metallic: [1, 0]
    patches:
        default: 5
        doc: Number of patches across one tile.
    seed: 1
    tile:
        default: 0.2
        doc: Size of the texture on the object.
        unit: m
    size: 192
assets:
    # noise made seamless by mirroring it in both directions
    field:
        doc: |
            Seamless noise in 0..1.
        params:
            size: 192
            seed: 1
            scale: 4
        render:
            expression: |
                const n = params.size, idx = [...Array(n).keys()], both = Data([...idx, ...idx.slice().reverse()])
                const f = Noise({ shape: [n, n], seed: params.seed, scale: params.scale, type: "fbm", octaves: 5, persistence: 0.6 })
                return Gather({ input: Gather({ input: f, indices: both, axis: 0 }), indices: both, axis: 1 })
    mask:
        expression: |
            const f = assets.field({ size: params.size, seed: params.seed, scale: params.patches })
            const lo = Min(f), hi = Max(f), edge = 1 - params.amount
            return Smoothstep({ input: (f - lo) / (hi - lo), edge0: edge - params.softness, edge1: edge + params.softness })
    fine:
        expression: |
            assets.field({ size: params.size, seed: params.seed + 17, scale: params.size / 5 }) - 0.5
render:
    expression: |
        const m = assets.mask, g = assets.fine
        const ch = i => m * (params.dirt[i] - params.base[i]) + params.base[i] + g * params.grain * 2
        const mixed = p => m * (p[1] - p[0]) + p[0]
        return Material({
            color: Image(StackAxis({ input: [ch(0), ch(1), ch(2)], axis: 2 })),
            roughness: Image(mixed(params.roughness) + g * 0.2),
            metallic: Image(mixed(params.metallic)),
            textureSizeInMeters: params.tile,
        })
    produces: MATERIAL
