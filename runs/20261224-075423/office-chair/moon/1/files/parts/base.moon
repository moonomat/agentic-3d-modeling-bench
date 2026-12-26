moon: "1.0"
doc: |
    The five-star base: tapered molded legs flaring into a hub, with a twin-wheel caster
    under each tip.
params:
    legs:
        default: 5
        doc: Number of legs.
        step: 1
    tip_radius:
        default: 0.286
        doc: Distance from the column axis to the end of a leg.
        unit: m
    heading:
        default: 0
        doc: Direction of the first leg from the front, toward +X.
        unit: deg
    caster_heading:
        default: 180
        doc: Direction in which the wheels trail, from the front toward +X.
        unit: deg
    wheel_radius:
        default: 0.0262
        doc: Radius of the caster wheels.
        unit: m
    trail:
        default: 0.022
        doc: Distance from the caster stem to the wheel axle.
        unit: m
    plastic:
        default:
            op: Material
            with:
                color: [0.02, 0.02, 0.02, 1]
    wheel_plastic:
        default:
            op: Material
            with:
                color: [0.025, 0.025, 0.027, 1]
assets:
    curve:
        import: ./curve.moon
    skin:
        import: ./skin.moon
    leg:
        expression: |
            const R = params.tip_radius
            // r, bottom y, top y, half width at the bottom, half width at the top
            const knots = [[0.010, 0.0600, 0.1200, 0.034, 0.028], [0.036, 0.0600, 0.1200, 0.032, 0.0255], [0.046, 0.0600, 0.1190, 0.0275, 0.0205], [0.060, 0.0602, 0.1172, 0.0240, 0.0165], [0.085, 0.0604, 0.1145, 0.0226, 0.0150], [R * 0.6, 0.0608, 0.1060, 0.0208, 0.0140], [R - 0.020, 0.0612, 0.0962, 0.0190, 0.0130]]
            // the tip: a quarter round of radius c, seen from the side and from above
            const c = 0.0145
            for (const a of [12, 25, 38, 52, 66, 80, 90]) {
                const s = Math.sin(a * Math.PI / 180), k = 1 - Math.cos(a * Math.PI / 180)
                knots.push([R - 0.0165 + c * s + 0.002 * (a / 90), 0.0612, 0.0957 - c * k, 0.0189 - 0.0062 * k, 0.0129 - 0.0045 * k])
            }
            const T = assets.curve({ knots, per: 3, chord: 3 })
            const rings = T.map(q => {
                const [r, yb, yt, wb, wt] = [...q], h = yt - yb, e = Math.min(0.0125, wt * 0.92, h * 0.4)
                const right = [[wb - 0.0015, yb], [wb, yb + 0.0015]]
                for (const t of [0.25, 0.5, 0.75]) right.push([wb + (wt + 0.0015 - wb) * t, yb + (h - e) * t])
                for (const a of [0, 22, 45, 68, 90]) {
                    const s = Math.sin(a * Math.PI / 180), c = Math.cos(a * Math.PI / 180)
                    right.push([wt - e + e * c + 0.0015 * (1 - s), yt - e + e * s])
                }
                return [...right, ...right.map(p => [-p[0], p[1]]).reverse()].map(p => [p[0], p[1], r])
            })
            return assets.skin({ rings })
        produces: MESHES
    hub:
        pipe:
          - op: Polygon
            with:
                points: [[0, 0.0465], [0.0165, 0.0465], [0.0172, 0.0475], [0.0172, 0.058], [0.040, 0.0585], [0.0455, 0.063], [0.0458, 0.080], [0.0448, 0.098], [0.0430, 0.112], [0.0412, 0.1195], [0.0395, 0.1235], [0.0385, 0.1245], [0, 0.1245]]
          - op: Revolve
            with:
                resolution: 80
    wheel:
        pipe:
          - expression: |
                const r = params.wheel_radius
                return Polygon({ points: [[0, 0], [r - 0.003, 0], [r - 0.0006, 0.0012], [r, 0.0035], [r, 0.0110], [r - 0.0008, 0.0132], [r - 0.0028, 0.0148], [r - 0.0060, 0.0159], [r * 0.6, 0.0172], [r * 0.3, 0.0180], [0, 0.0183]] })
            produces: POLYGONS
          - op: Revolve
            with:
                resolution: 48
          - op: Smooth
            with:
                subdivisions: 0
                minSharpAngle: 40
          - op: Transform
            with:
                rotate: [0, 0, -90]
                translate: [0.0052, 0, 0]
    hood:
        expression: |
            const r = params.wheel_radius, t = params.trail
            const post = Revolve({ input: Polygon({ points: [[0, 0.016], [0.0125, 0.016], [0.0165, 0.018], [0.0188, 0.0225], [0.0190, 0.030], [0.0190, 0.0570], [0.0184, 0.0587], [0.0168, 0.0594], [0, 0.0594]] }), resolution: 48 })
            const web = Transform({ input: Cylinder({ radiusLow: r * 0.96, height: 0.0092, resolution: 48 }), rotate: [0, 0, 90], translate: [0, r, t] })
            const cut = Cylinder({ radiusLow: r + 0.0012, height: 0.03, anchor: [0.5, 0, 0.5], resolution: 48 })
            return Difference([Union([post, web]),
                Transform({ input: cut, rotate: [0, 0, -90], translate: [0.0046, r, t] }),
                Transform({ input: cut, rotate: [0, 0, 90], translate: [-0.0046, r, t] })])
        produces: MESHES
    caster:
        expression: |
            const wheels = Transform({ input: Group([assets.wheel, Mirror({ input: assets.wheel, normal: [1, 0, 0] })]), translate: [0, params.wheel_radius, params.trail] })
            const stem = Cylinder({ radiusLow: 0.0112, height: 0.010, anchor: [0.5, 0, 0.5], resolution: 32 })
            const axle = Transform({ input: Cylinder({ radiusLow: 0.004, height: 0.022, resolution: 20 }), rotate: [0, 0, 90], translate: [0, params.wheel_radius, params.trail] })
            return ApplyMaterial({ input: Group([assets.hood, wheels, axle, Transform({ input: stem, translate: [0, 0.0545, 0] })]), material: params.wheel_plastic })
        produces: MESHES
    star:
        expression: |
            const n = Math.round(params.legs)
            const all = Array.from({ length: n }, (_, i) => params.heading + 360 * i / n)
            return ApplyMaterial({ input: Group([assets.hub, ...all.map(a => Transform({ input: assets.leg, rotate: [0, a, 0] }))]), material: params.plastic })
        produces: MESHES
    casters:
        expression: |
            const n = Math.round(params.legs), R = params.tip_radius - 0.0195
            return Group(Array.from({ length: n }, (_, i) => {
                const a = (params.heading + 360 * i / n) * Math.PI / 180
                return Transform({ input: assets.caster, rotate: [0, params.caster_heading, 0], translate: [R * Math.sin(a), 0, R * Math.cos(a)] })
            }))
        produces: MESHES
render:
    pipe:
      - group:
          - asset: star
          - asset: casters
      - op: TileMaterial
