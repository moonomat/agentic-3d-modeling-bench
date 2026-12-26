moon: "1.0"
doc: |
    A square post on a foot that curves in on its two inner sides, with a groove between
    them. Outer side face at x = 0, inside towards -X, outer front or rear face at z = 0,
    inside towards `inner` (-1 for a front post, 1 for a rear post).
params:
    width: 0.04
    depth: 0.038
    height: 1.885
    foot: 0.052
    taper: 0.0135
    inner: -1
    rabbet: [0, 0, 0]        # step in the rear inner edge for the back: x, z, start height
    seed: 1
assets:
    prism:
        import: ./prism.moon
    # Side view of the foot, [distance inwards, up]: straight outside, curved inside.
    outline:
        expression: |
            const taper = params.taper, foot = params.foot
            const curve = [[0, 1], [0.12, 0.84], [0.25, 0.62], [0.4, 0.38], [0.55, 0.18], [0.7, 0.07], [0.85, 0.015], [1, 0]]
            return curve.map(([t, k]) => [taper * k, t * foot])
    foot_shape:
        expression: |
            const width = params.width, depth = params.depth, foot = params.foot, inner = params.inner
            const cut = assets.outline
            const view = (size, along) => assets.prism({
                points: [[0.01, 0], ...cut.map(([k, y]) => [k - size, y]), [0.01, foot]], length: 0.2, along,
            })
            const blank = Transform({
                input: RoundedBox({ size: [width, foot, depth], radius: 0.0012, resolution: 12, anchor: [1, 0, 1] }),
            })
            const front = Intersection([blank, view(width, "z"), view(depth, "x")])
            return inner < 0 ? front : Mirror({ input: front, normal: [0, 0, 1] })
        produces: MESHES
    shaft:
        expression: |
            const width = params.width, depth = params.depth, height = params.height, foot = params.foot, inner = params.inner, rabbet = params.rabbet
            const groove = 0.0025, dip = 0.0012
            const block = (y0, y1, inset, radius) => Transform({
                input: RoundedBox({
                    size: [width - 2 * inset, y1 - y0, depth - 2 * inset], radius, resolution: 12, anchor: [0.5, 0, 0.5],
                }),
                translate: [-width / 2, y0, inner * depth / 2],
            })
            const post = Union([block(foot - 0.004, foot + groove + 0.004, dip, 0.0006), block(foot + groove, height, 0, 0.0018)])
            if (rabbet[0] === 0) return post
            const step = Box({ size: [rabbet[0] + 0.01, height, rabbet[1] + 0.01], anchor: [1, 0, 0] })
            return post - Transform({ input: step, translate: [-width + rabbet[0], rabbet[2], -0.01] })
        produces: MESHES
render:
    use:
        import: ./wood.moon
    with:
        part:
            op: Union
            input:
                items:
                  - asset: foot_shape
                  - asset: shaft
        grain: [0, 1, 0]
        side: [1, 0, 0]
        seed:
            param: seed
