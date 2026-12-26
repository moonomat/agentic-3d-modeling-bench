moon: "1.0"
doc: |
    The rear body of the backrest: a closed outline seen from behind, a bulged rear panel,
    side gussets running to the front pads, stitched edges and a zipper round the bottom.
params:
    outline:
        default: [[0, 0.4395], [0.10, 0.444], [0.18, 0.4545], [0.222, 0.466], [0.241, 0.487], [0.248, 0.52], [0.252, 0.578], [0.256, 0.655], [0.259, 0.756], [0.259, 0.83], [0.256, 0.88], [0.252, 0.925], [0.248, 0.946], [0.232, 0.957], [0.17, 0.963], [0.09, 0.9665], [0, 0.968]]
        doc: Right half of the outline from bottom center to top center, [x, y] in meters.
    rear:
        default: [[0.43, -0.224], [0.469, -0.232], [0.582, -0.243], [0.699, -0.262], [0.787, -0.284], [0.883, -0.309], [0.955, -0.329], [0.98, -0.335]]
        doc: Rear panel at the center line, [y, z] in meters.
    front:
        default: [[0.43, -0.195], [0.46, -0.178], [0.52, -0.165], [0.60, -0.168], [0.70, -0.185], [0.788, -0.216], [0.863, -0.232], [0.95, -0.262], [0.98, -0.275]]
        doc: Front edge of the gusset, [y, z] in meters.
    rear_bulge:
        default: 0.009
        doc: How far the rear panel stands out at its center.
        unit: m
    corner:
        default: 0.009
        doc: Radius of the rear edge.
        unit: m
    zip_top:
        default: 0.59
        doc: Height at which the zipper starts on both sides.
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
    nylon:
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
    half:
        expression: |
            assets.curve({ knots: params.outline, per: 7, chord: 2 })
    zr:
        expression: |
            assets.curve({ knots: params.rear, per: 6, chord: 1 })
    zf:
        expression: |
            assets.curve({ knots: params.front, per: 6, chord: 1 })
    shape:
        expression: |
            const H = assets.half.map(p => [...p])
            const loop = [...H, ...H.slice(1, -1).reverse().map(p => [-p[0], p[1]])]
            const n = loop.length
            const look = t => {
                const T = t.map(r => [...r])
                return y => {
                    let i = 0
                    while (i < T.length - 2 && T[i + 1][0] < y) i++
                    return T[i][1] + (T[i + 1][1] - T[i][1]) * (y - T[i][0]) / (T[i + 1][0] - T[i][0])
                }
            }
            const zr = look(assets.zr), zf = look(assets.zf)
            const nor = loop.map((_, i) => {
                const a = loop[(i + n - 1) % n], b = loop[(i + 1) % n]
                const dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy)
                return [dy / l, -dx / l]
            })
            const rc = params.corner, cy = 0.70, B = params.rear_bulge
            const rings = [], uvs = []
            const put = (f, g) => { rings.push(loop.map(f)); uvs.push(loop.map(g)) }
            const inner = i => [loop[i][0] - nor[i][0] * rc, loop[i][1] - nor[i][1] * rc]
            for (const r of [0.1, 0.25, 0.4, 0.55, 0.7, 0.8, 0.88, 0.94, 0.975]) {
                const q = i => { const p = inner(i); return [p[0] * r, cy + (p[1] - cy) * r] }
                put((_, i) => { const p = q(i); return [p[0], p[1], zr(p[1]) + B * r ** 5] }, (_, i) => q(i))
            }
            const side = (i, out, t, dz) => {
                const p = loop[i], m = nor[i], x = p[0] + m[0] * out, y = p[1] + m[1] * out
                const a = zr(p[1]) + B, b = zf(p[1])
                return [x, y, a + (b - a) * t + dz]
            }
            for (const a of [0, 25, 50, 70, 90]) {
                const s = Math.sin(a * Math.PI / 180), c = Math.cos(a * Math.PI / 180)
                put((_, i) => side(i, -rc * (1 - s), 0, rc * (1 - c)),
                    (_, i) => { const d = -rc + rc * a * Math.PI / 180; return loop[i].map((v, k) => v + nor[i][k] * d) })
            }
            const wall = (i, t) => {
                const lift = 0.0045 * Math.sin(Math.PI * t) + 0.0003 * Math.sin(loop[i][1] * 210) * Math.sin(Math.PI * t)
                return side(i, lift, t, rc * (1 - t))
            }
            for (const t of [0.12, 0.28, 0.45, 0.62, 0.78, 0.9, 1])
                put((_, i) => wall(i, t), (_, i) => { const d = rc * 0.6 + 0.07 * t; return loop[i].map((v, k) => v + nor[i][k] * d) })
            put((_, i) => side(i, -0.006, 1, 0.004), (_, i) => loop[i].map((v, k) => v + nor[i][k] * 0.09))
            put((_, i) => { const p = loop[i]; return [p[0] * 0.8, cy + (p[1] - cy) * 0.8, zf(p[1]) - 0.004] }, (_, i) => loop[i])
            // trim lines
            const hem = loop.map((_, i) => { const p = inner(i); const y = cy + (p[1] - cy) * 0.982; return [p[0] * 0.982, y, zr(y) + B * 0.93 - 0.0004] })
            const gus = loop.map((_, i) => { const p = wall(i, 0.93); return [p[0] + nor[i][0] * 0.0004, p[1] + nor[i][1] * 0.0004, p[2]] })
            const low = loop.map((p, i) => i).filter(i => loop[i][1] < params.zip_top)
            const start = low.findIndex((v, k) => k > 0 && v - low[k - 1] > 1)
            const order = [...low.slice(start), ...low.slice(0, start)]
            const zip = order.map(i => {
                const k = Math.abs(nor[i][0]) ** 2
                return side(i, -rc * 0.22 * (1 - k) + 0.0022 * k, 0.16 * k, rc * (0.36 + 0.6 * k))
            })
            const upper = loop.map((p, i) => i).filter(i => loop[i][1] >= params.zip_top)
            return { rings, uvs, hem: upper.map(i => hem[i]), gr: gus.slice(4, H.length - 6), gl: gus.slice(H.length + 5, n - 3), zip }
    body:
        expression: |
            assets.skin({ rings: assets.shape.rings, uvs: assets.shape.uvs, tile: params.tile })
        produces: MESHES
    seams:
        expression: |
            Group([assets.shape.hem, assets.shape.gr, assets.shape.gl].map(path => assets.stitches({ path })))
        produces: MESHES
    zipper:
        expression: |
            const path = assets.shape.zip
            const mid = [...path[Math.floor(path.length / 2)]]
            const tab = RoundedBox({ size: [0.013, 0.006, 0.005], radius: 0.0018, resolution: 3 })
            const pull = RoundedBox({ size: [0.016, 0.0035, 0.002], radius: 0.0008, resolution: 2 })
            return Group([
                Sweep({ input: Circle({ radius: 0.0021, resolution: 8 }), path }),
                assets.stitches({ path, pitch: 0.0029, fill: 0.85, radius: 0.0031 }),
                ...[-0.012, 0.012].map(x => Transform({ input: tab, translate: [mid[0] + x, mid[1], mid[2] - 0.003] })),
                ...[-0.012, 0.012].map(x => Transform({ input: pull, rotate: [0, 0, x > 0 ? -12 : 10], translate: [mid[0] + x * 1.5, mid[1] - 0.001, mid[2] - 0.0065] })),
            ])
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
                param: nylon
        input:
            asset: zipper
