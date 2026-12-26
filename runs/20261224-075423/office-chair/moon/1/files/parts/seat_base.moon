moon: "1.0"
doc: |
    The upholstered seat box: a side profile carried across the seat, with rounded and
    stitched side edges, a bottom that sags to the middle and a black dust cover below.
params:
    profile:
        default: [[0.225, 0.4385], [0.252, 0.4445], [0.2665, 0.46], [0.268, 0.484], [0.26, 0.511], [0.236, 0.526], [0.19, 0.5265], [0.13, 0.521], [0.09, 0.517], [-0.05, 0.516], [-0.155, 0.51], [-0.178, 0.499], [-0.186, 0.472], [-0.183, 0.445], [-0.168, 0.4335], [-0.05, 0.4345], [0.1, 0.4365]]
        doc: Side profile, counter-clockwise from the front bottom, [z, y] in meters.
    half_width:
        default: 0.252
        doc: Half the width of the box.
        unit: m
    sag:
        default: 0.018
        doc: How much lower the bottom is in the middle.
        unit: m
    corner:
        default: 0.012
        doc: Radius of the side edges.
        unit: m
    tile:
        default: 0.06
        unit: m
    leather:
        default:
            op: Material
            with:
                color: [0.03, 0.03, 0.03, 1]
    yarn:
        default:
            op: Material
            with:
                color: [0.01, 0.01, 0.01, 1]
    fabric:
        default:
            op: Material
            with:
                color: [0.01, 0.01, 0.01, 1]
assets:
    curve:
        import: ./curve.moon
    skin:
        import: ./skin.moon
    stitches:
        import: ./stitches.moon
    loop:
        expression: |
            assets.curve({ knots: params.profile, per: 5, closed: true })
    shape:
        expression: |
            const L = assets.loop.map(p => [...p]), n = L.length, W = params.half_width, rc = params.corner
            const nor = L.map((_, i) => {
                const a = L[(i + n - 1) % n], b = L[(i + 1) % n]
                const dz = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dz, dy)
                return [dy / l, -dz / l]
            })
            const c = [0.04, 0.47]
            const drop = (x, y) => params.sag * (1 - Math.min(1, (x / W) ** 2)) * Math.max(0, Math.min(1, (0.485 - y) / 0.045))
            const half = []
            // from the middle of the side face, over the edge, to the center line
            for (const r of [0.2, 0.5, 0.75, 0.9]) half.push([(p, m) => [c[0] + (p[0] - m[0] * rc - c[0]) * r, c[1] + (p[1] - m[1] * rc - c[1]) * r], W + 0.004 * (1 - r ** 4), null])
            for (const a of [0, 30, 60, 90]) {
                const s = Math.sin(a * Math.PI / 180), k = Math.cos(a * Math.PI / 180)
                half.push([(p, m) => p.map((v, j) => v - m[j] * rc * (1 - s)), W - rc * (1 - k), -rc + rc * a * Math.PI / 180])
            }
            for (const x of [0.92, 0.8, 0.65, 0.5, 0.35, 0.18, 0]) half.push([p => p, W * x, W * (1 - x)])
            const rings = [], uvs = []
            const put = ([f, x, d], sg) => {
                rings.push(L.map((p, i) => { const q = f(p, nor[i]); return [sg * x, q[1] - drop(x, q[1]), q[0]] }))
                uvs.push(L.map((p, i) => d === null ? f(p, nor[i]) : p.map((v, j) => v + nor[i][j] * d)))
            }
            half.forEach(h => put(h, 1))
            half.slice(0, -1).reverse().forEach(h => put(h, -1))
            const line = sg => L.map((p, i) => [sg * (W + 0.0002), p[1] - nor[i][1] * (rc * 0.95), p[0] - nor[i][0] * (rc * 0.95)]).slice(6, 63)
            return { rings, uvs, lines: [line(1), line(-1)] }
    body:
        expression: |
            assets.skin({ rings: assets.shape.rings, uvs: assets.shape.uvs, tile: params.tile })
        produces: MESHES
    seams:
        expression: |
            Group(assets.shape.lines.map(path => assets.stitches({ path })))
        produces: MESHES
    dust_cover:
        expression: |
            const W = params.half_width - 0.007, rings = []
            for (let i = 0; i <= 40; i++) {
                const z = -0.164 + 0.392 * i / 40, top = [], bot = []
                for (let k = 0; k <= 20; k++) {
                    const s = k / 10 - 1, x = s * W
                    const wave = 0.0016 * Math.sin(z * 95 + s) * s ** 6 + 0.0012 * Math.sin(x * 120) * (i < 3 || i > 37 ? 1 : 0)
                    const y = 0.4312 + (z + 0.17) * 0.014 - params.sag * (1 - s * s) + wave - 0.0012
                    bot.push([x, y - 0.0018, z]); top.push([x, y + 0.002, z])
                }
                rings.push([...bot, ...top.reverse()])
            }
            return Smooth({ input: assets.skin({ rings, flip: true }), subdivisions: 0, minSharpAngle: 50 })
        produces: MESHES
render:
    group:
      - op: ApplyMaterial
        with:
            material:
                param: leather
        input:
            asset: body
      - op: ApplyMaterial
        with:
            material:
                param: yarn
        input:
            asset: seams
      - op: ApplyMaterial
        with:
            material:
                param: fabric
        input:
            asset: dust_cover
