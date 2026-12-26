moon: "1.0"
doc: |
    Procedural stained rotary-cut plywood for the back boards. The image is a sheet of
    2 x 5 board windows (1.48 m wide, 1.90 m high): ragged growth-ring contours with
    pale rims, soft cloudy stain, a few knots and short dark pores along the grain (X).
params:
    base:
        default: [0.60, 0.48, 0.395]
        doc: Middle stain colour, sRGB 0..1.
        kind: color
    roughness: 0.5
    seed: 40
    rows: 1920
    cols: 1536
assets:
    knots:
        doc: Knot centres and radii in the sheet, metres (x, y from the top, radius).
        render:
            value: [[0.50, 0.88, 0.040], [0.43, 1.00, 0.026], [0.55, 0.80, 0.022], [0.93, 1.22, 0.034], [1.02, 1.33, 0.024], [1.12, 0.10, 0.026], [0.20, 1.62, 0.022]]
    fields:
        expression: |
            const H = params.rows, W = params.cols, S = params.seed
            const stretched = (seed, cells, w, type) => {
                const n = Noise({ shape: [H, w], seed: S + seed, scale: cells, type, octaves: 4 })
                const t = Range({ count: W }) * ((w - 1.001) / (W - 1))
                const i = Floor(t)
                const f = Reshape({ input: t - i, newShape: [1, W] })
                return Gather({ input: n, indices: i, axis: 1 }) * (1 - f)
                     + Gather({ input: n, indices: i + 1, axis: 1 }) * f
            }
            const [px, py] = Coords({ shape: [H, W], normalize: true })
            const x = px * 1.48, y = py * 1.9
            let bump = Zeros({ shape: [H, W] }), dark = Zeros({ shape: [H, W] })
            for (const [kx, ky, r] of assets.knots()) {
                const dx = (x - kx) / (r * 1.25), dy = (y - ky) / r
                const d2 = dx * dx + dy * dy
                bump = bump + Exp(d2 * -0.45)
                dark = dark + Exp(d2 * -1.1) * 0.6 + Exp(d2 * -14) * 0.8
            }
            // growth-ring height: its level lines are the figure of peeled veneer
            const h = stretched(1, 8, 290, "perlin") * 6 + stretched(9, 20, 420, "perlin") * 0.9
                    + stretched(2, 70, 520, "fbm") * 0.55 + stretched(3, 330, 260, "perlin") * 0.10 + bump * 1.5
            // most contours fade away along their length
            const show = Smoothstep({ input: stretched(4, 9, 520, "perlin"), edge0: 0.42, edge1: 0.72 })
            const ring = h - Floor(h)
            const rim = Smoothstep({ input: ring, edge0: 0.62, edge1: 0.96 }) * (1 - Smoothstep({ input: ring, edge0: 0.97, edge1: 1 })) * (show * 0.75 + 0.12)
            const ring2 = h * 3.3 - Floor(h * 3.3)
            const fine = Smoothstep({ input: ring2, edge0: 0.55, edge1: 0.95 }) * (1 - Smoothstep({ input: ring2, edge0: 0.95, edge1: 1 })) * show
            const cloud = Noise({ shape: [H, W], seed: S + 5, scale: 13, type: "fbm" }) - 0.5
            const fibre = stretched(6, 620, 120, "perlin") - 0.5
            const pores = Smoothstep({ input: stretched(7, 640, 190, "perlin"), edge0: 0.72, edge1: 0.86 })
                        * Smoothstep({ input: stretched(8, 22, 520, "perlin"), edge0: 0.45, edge1: 0.7 })
            return { ring, rim, fine, cloud, fibre, pores, dark: Clamp({ input: dark, min: 0, max: 1 }) }
    color_map:
        expression: |
            const { ring, rim, fine, cloud, fibre, pores, dark } = assets.fields
            const k = (1 + cloud * 0.30 + fibre * 0.09 + (ring - 0.5) * 0.07 + rim * 0.10 + fine * 0.04)
                    * (1 - pores * 0.13) * (1 - dark * 0.36)
            const warm = rim * 0.06 + fine * 0.045 + (ring - 0.5) * 0.04
            const c = params.base
            return Image(StackAxis({ input: [
                k * c[0] * (1 + warm * 0.3), k * c[1], k * c[2] * (1 - warm * 1.3),
            ], axis: 2 }))
        produces: IMAGE
    rough_map:
        expression: |
            const { cloud, pores, fibre } = assets.fields
            return Image(Clamp({ input: params.roughness - cloud * 0.15 + fibre * 0.08 + pores * 0.15, min: 0, max: 1 }))
        produces: IMAGE
render:
    op: Material
    with:
        specularFactor: 0.7
        color:
            asset: color_map
        roughness:
            asset: rough_map
        density: 550
