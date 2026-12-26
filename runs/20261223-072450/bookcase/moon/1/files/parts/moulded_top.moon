moon: "1.0"
doc: |
    The top board with its moulding on the front and both sides, mitred at the corners and
    flat at the rear: a rounded nose, a cove and a small bead. Underside at y = 0.
params:
    half_body: 0.3805        # half width over the posts
    back: -0.1675
    front: 0.1455            # front face of the posts
    overhang: 0.022
    thickness: 0.02
    seed: 1
assets:
    prism:
        import: ./prism.moon
    # Moulding outline, [out from the body, up], from the underside to the top.
    outline:
        expression: |
            const o = params.overhang, t = params.thickness
            const bead = o * 0.2, beadTop = t * 0.13, noseLow = t * 0.62, nose = t - noseLow, r = nose / 2
            const arc = [0, 15, 30, 45, 60, 75, 90].map(a => a * Math.PI / 180)
            // Cove: a quarter ellipse, hollow side out, from the bead up to the nose.
            const cove = arc.map(a => [
                bead + 0.0008 + (o - r * 0.9 - bead - 0.0008) * (1 - Math.cos(a)) * 0.55 + (o - r * 0.9 - bead - 0.0008) * 0.45 * a / (Math.PI / 2),
                beadTop + 0.0004 + (noseLow - beadTop - 0.0004) * (Math.sin(a) * 0.35 + 0.65 * a / (Math.PI / 2)),
            ])
            const round = [-75, -50, -25, 0, 25, 50, 75, 90].map(d => d * Math.PI / 180)
                .map(a => [o - r + r * Math.cos(a), noseLow + r + r * Math.sin(a)])
            return [[bead, 0], [bead + 0.0008, 0.0006], [bead + 0.0008, beadTop - 0.0002], ...cove, ...round]
    shape:
        expression: |
            const h = params.half_body, back = params.back, front = params.front, t = params.thickness
            const out = assets.outline.map(([x, y]) => [x, y])
            const side = assets.prism({
                points: [...out.map(([x, y]) => [h + x, y]), ...out.slice().reverse().map(([x, y]) => [-h - x, y])],
                length: 2, along: "z",
            })
            const nose = assets.prism({
                points: [[back, 0], ...out.map(([x, y]) => [front + x, y]), [back, t]], length: 3, along: "x",
            })
            return Intersection([side, nose])
        produces: MESHES
render:
    use:
        import: ./wood.moon
    with:
        part:
            asset: shape
        grain: [1, 0, 0]
        side: [0, 1, 0]
        seed:
            param: seed
