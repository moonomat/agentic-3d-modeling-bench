moon: "1.0"
doc: |
    Small parts on the hub axis: drum liner, bearing, sprocket seat, end cap, circlip,
    spacer sleeve, bolts with lock plates. `what` selects the part. Heights along +Y.
params:
    what:
        default: liner
        choices: [liner, bearing, seal, race, seat, cap, circlip, sleeve, nuts, plates, valve]
    bore: 0.0083
    bolt_circle: 0.0532
    bolt_angles:
        default: [57, 146.6, 236.7, 327.2]
        doc: Bolt positions in degrees.
    nut_turns: [18, 18, 5, 14]
    tab_angles: [5, 205, 200, 20]
    nut_flat:
        default: 0.0178
        doc: Width across flats of the nuts.
        unit: m
    valve_angle: 206.9
    valve_height: -0.0297
    valve_tip:
        default: 0.199
        doc: Radius of the valve tip from the wheel axis.
        unit: m
assets:
    ring:
        doc: |
            A revolved section given in mm as [radius, height].
        params:
            points: [[1, 0], [2, 0], [2, 1]]
        render:
            expression: |
                Revolve({ resolution: 128, input: Polygon({ points: params.points.map(p => [p[0] / 1000, p[1] / 1000]) }) })
            produces: MESHES
render:
    expression: |
        const b = params.bore * 1000, P = (r, a, h) => [r * Math.cos(a * Math.PI / 180), h, -r * Math.sin(a * Math.PI / 180)]
        const hex = (flat, h) => Extrude({ input: Polygon({ points: [0, 1, 2, 3, 4, 5].map(i => [flat / Math.sqrt(3) * Math.cos(i * Math.PI / 3), flat / Math.sqrt(3) * Math.sin(i * Math.PI / 3)]) }), height: h })
        const sector = (r, a0, a1) => { const p = [[0, 0]]; for (let i = 0; i <= 12; i++) { const q = P(r, a0 + (a1 - a0) * i / 12, 0); p.push([q[0], q[2]]) }
            return Polygon({ points: p }) }
        const arms = params.bolt_angles
        switch (params.what) {
            case "liner": return assets.ring({ points: [[80.4, -62.25], [81.8, -62.25], [81.8, -28.7], [80.4, -28.7]] })
            case "bearing": return assets.ring({ points: [[19.2, -69], [30.3, -69], [30.2, -70.2], [29.4, -70.9], [19.8, -70.9], [19.2, -70.5]] })
            case "seal": return assets.ring({ points: [[11, -69], [19.6, -69], [19.6, -70.6], [15, -70.75], [11, -70.6]] })
            case "race": return assets.ring({ points: [[b, -69], [11.4, -69], [11.4, -70.7], [11, -71], [9, -71], [b, -70.3]] })
            case "seat": {
                // boss behind the sprocket and a pad under each bolt
                const boss = assets.ring({ points: [[b + 1, 42], [48, 42], [48, 46.4], [47, 46.8], [b + 1, 46.8]] })
                const pad = Cylinder({ radiusLow: 0.0135, height: 0.0045, anchor: [0.5, 0, 0.5], resolution: 48 })
                return Union([boss, ...arms.map(a => Transform({ input: pad, translate: P(params.bolt_circle, a, 0.0422) }))])
            }
            case "cap": return assets.ring({ points: [[b + 1, 46], [46, 46], [46, 56.0], [43.3, 56.3], [42.6, 57.8], [41.8, 58.3], [35.4, 58.4], [35.4, 64.4],
                [34.6, 65.3], [28.6, 65.3], [27.4, 64.6], [26.2, 63.3], [25.4, 63.1], [b + 1, 63.1]] })
            case "circlip": {
                const full = assets.ring({ points: [[34.5, 58.3], [40.1, 58.3], [40.1, 59.9], [39.6, 60.4], [34.5, 60.5]] })
                const gap = Transform({ input: Extrude({ input: sector(0.06, -5, 10), height: 0.02 }), translate: [0, 0.05, 0] })
                return Difference([full, gap])
            }
            // spacer tube through the whole hub, with a thick collar at the sprocket end
            case "sleeve": return assets.ring({ points: [[b, -69.5], [b + 1.6, -69.5], [b + 1.6, 62], [15.35, 62], [15.35, 78.1], [14.6, 78.9], [b + 0.6, 78.9], [b, 78.3]] })
            case "nuts": return Group(arms.flatMap((a, i) => {
                const f = params.nut_flat
                const crown = Revolve({ resolution: 48, input: Polygon({ points: [[0, 0], [f * 0.6, 0], [f * 0.6, 0.0054], [f * 0.49, 0.0068], [0, 0.0068]] }) })
                const nut = Transform({ input: Intersection([hex(f, 0.0068), crown]), rotate: [0, params.nut_turns[i], 0], translate: P(params.bolt_circle, a, 0.0564) })
                const stud = Revolve({ resolution: 32, input: Polygon({ points: [[0, 0], [0.0049, 0], [0.0049, 0.0083], [0.004, 0.009], [0, 0.009]] }) })
                return [nut, Transform({ input: stud, translate: P(params.bolt_circle, a, 0.056) })]
            }))
            case "plates": {
                // two lock plates, each joining two bolts, with a tab bent up at every nut
                const band = assets.ring({ points: [[43.6, 55.9], [53.6, 55.9], [53.6, 56.8], [53.1, 57.25], [44.1, 57.25], [43.6, 56.8]] })
                const disc = Cylinder({ radiusLow: 0.0108, height: 0.0012, anchor: [0.5, 0, 0.5], resolution: 40 })
                const pair = (i, j) => Intersection([band, Transform({ input: Extrude({ input: sector(0.07, arms[i], arms[j]), height: 0.01 }), translate: [0, 0.05, 0] })])
                const feet = arms.map(a => Transform({ input: disc, translate: P(params.bolt_circle, a, 0.0559) }))
                const tabs = arms.map((a, i) => { const c = P(params.bolt_circle, a, 0.0559), t = P(params.nut_flat / 2 + 0.0008, params.tab_angles[i], 0)
                    return Transform({ input: Box({ size: [0.0016, 0.0048, 0.0085], anchor: [0.5, 0, 0.5] }), rotate: [0, params.tab_angles[i], 0], translate: [c[0] + t[0], c[1], c[2] + t[2]] }) })
                return Union([pair(0, 1), pair(2, 3), ...feet, ...tabs])
            }
            default: {
                // tyre valve: stem with a tapered tip, open core and a hexagonal nut on the rim
                const stem = Revolve({ resolution: 32, input: Polygon({ points: [[0, 0.004], [0.0021, 0.004], [0.0021, 0], [0.0029, 0], [0.0031, 0.0015], [0.0036, 0.0028],
                    [0.0036, 0.025], [0, 0.025]] }) })
                const nut = Transform({ input: hex(0.0118, 0.0048), translate: [0, 0.0158, 0] })
                const radial = Transform({ input: Group([stem, nut]), rotate: [0, 0, -90], translate: [params.valve_tip, params.valve_height, 0] })
                return Transform({ input: radial, rotate: [0, params.valve_angle, 0] })
            }
        }
    produces: MESHES
