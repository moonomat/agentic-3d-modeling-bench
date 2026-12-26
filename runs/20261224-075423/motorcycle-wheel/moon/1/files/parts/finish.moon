moon: "1.0"
doc: |
    Gives a finished assembly its texture coordinates. The surface is unrolled around the
    +Y axis like a disc, so the procedural textures run over it without a seam.
params:
    input:
        default:
            empty: MESHES
        doc: Assembly around the +Y axis with its materials applied.
    tile:
        default: 0.2
        doc: Size of one texture repeat.
        unit: m
    axial:
        default: 0.9
        doc: How far a step along the axis moves the texture outward, relative to a radial step.
    torus:
        default: [0, 0]
        doc: |
            Section radius and height of a tyre-like body. When set, the texture follows the
            angle around that section instead of the radius.
    crease:
        default: 45
        doc: Edges sharper than this angle (deg) are shaded as edges, others as smooth.
assets:
    shaded:
        op: Smooth
        with:
            subdivisions: 0
            minSharpAngle:
                param: crease
        input:
            param: input
render:
    expression: |
        return Group(assets.shaded.meshes.map(m => {
            const [x, y, z] = Split({ input: m.vertices, axis: 1 })
            const r = Sqrt(x * x + z * z)
            const R = params.torus[0], H = params.torus[1]
            // on a torus the texture runs to and fro between two turning lines on the sidewalls
            const a = Atan2({ input: y - H, other: r - R })
            const d = R > 0
                ? Acos(Cos(a - 1.75) * 0.999999) * 0.052 + 0.1
                : r + y * params.axial + 0.01
            // the small sideways shift keeps flat radial faces, such as ribs, from smearing the texture
            const uv = StackAxis({ input: [(x / (r + 1e-6) * d + y * 0.4) / params.tile, (z / (r + 1e-6) * d - y * 0.09) / params.tile], axis: 1 })
            return Mesh({ ...m, materialUVs: uv })
        }))
    produces: MESHES
