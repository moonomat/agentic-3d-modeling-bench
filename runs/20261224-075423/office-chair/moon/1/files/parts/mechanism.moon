moon: "1.0"
doc: |
    The tilt mechanism under the seat: a pressed steel housing with side flanges, the socket
    for the gas lift, the ribbed tilt-tension knob and the height lever on the -X side.
params:
    flange:
        default: [[0.110, 0.4175], [0.103, 0.412], [0.094, 0.4085], [0.084, 0.403], [0.071, 0.390], [0.061, 0.3805], [0.050, 0.3772], [-0.028, 0.3735], [-0.0365, 0.377], [-0.041, 0.387], [-0.048, 0.394], [-0.060, 0.3985], [-0.0735, 0.400], [-0.079, 0.4175]]
        doc: Side flange outline, [z, y] in meters.
    flange_x:
        default: 0.050
        doc: Distance of the flanges from the center line.
        unit: m
    knob_tilt:
        default: 8
        doc: Lean of the tension knob toward the front.
        unit: deg
    knob_radius:
        default: 0.0305
        doc: Grip radius of the tension knob.
        unit: m
    knob_ribs:
        default: 44
        doc: Number of grip ribs.
        step: 1
    rod_radius:
        default: 0.0034
        doc: Radius of the lever rod.
        unit: m
    paddle:
        default: [[0.3435, -0.2405, -0.0305, 0.0062, 0.005], [0.341, -0.2405, -0.031, 0.0082, 0.0064], [0.334, -0.2405, -0.0325, 0.0076, 0.006], [0.3265, -0.24, -0.035, 0.0084, 0.006], [0.316, -0.2405, -0.041, 0.012, 0.0055], [0.3055, -0.2414, -0.0470, 0.0130, 0.0050], [0.295, -0.2368, -0.0528, 0.0132, 0.0050], [0.286, -0.2378, -0.0565, 0.0150, 0.0052], [0.278, -0.2417, -0.0585, 0.0162, 0.0055], [0.27, -0.243, -0.0585, 0.0145, 0.0055], [0.2645, -0.244, -0.0575, 0.0085, 0.004], [0.2625, -0.2445, -0.057, 0.003, 0.0018]]
        doc: "Lever handle from top to bottom: y, center x, center z, half width, half thickness. Meters."
    steel:
        default:
            op: Material
            with:
                color: [0.012, 0.012, 0.012, 1]
                roughness: 0.35
    plastic:
        default:
            op: Material
            with:
                color: [0.02, 0.02, 0.02, 1]
    bolt_steel:
        default:
            op: Material
            with:
                color: [0.05, 0.05, 0.05, 1]
                metallic: 1
assets:
    curve:
        import: ./curve.moon
    skin:
        import: ./skin.moon
    flange_plate:
        pipe:
          - op: Polygon
            with:
                points:
                    param: flange
          - op: Extrude
            with:
                height: 0.003
          - op: Chamfer
            with:
                distance: 0.0007
          - op: Transform
            with:
                rotate: [-90, -90, 0]
    housing:
        expression: |
            const x = params.flange_x
            const box = RoundedBox({ size: [2 * x - 0.004, 0.046, 0.108], radius: 0.009, resolution: 5 })
            const plate = RoundedBox({ size: [0.150, 0.004, 0.196], radius: 0.0018, resolution: 2 })
            const screw = Cylinder({ radiusLow: 0.0065, height: 0.007, resolution: 6 })
            return Group([
                Transform({ input: box, translate: [0, 0.3955, 0.010] }),
                Transform({ input: plate, translate: [0, 0.4135, 0.012] }),
                Transform({ input: assets.flange_plate, translate: [x, 0, 0] }),
                Transform({ input: assets.flange_plate, translate: [-x - 0.003, 0, 0] }),
                ...[[-1, 0.102], [1, 0.102], [-1, -0.077], [1, -0.077]].map(([s, z]) =>
                    Transform({ input: screw, translate: [s * 0.066, 0.4095, z] })),
            ])
        produces: MESHES
    socket:
        pipe:
          - op: Polygon
            with:
                points: [[0, 0.380], [0.034, 0.380], [0.033, 0.374], [0.027, 0.370], [0.0215, 0.364], [0.0205, 0.358], [0.0195, 0.3565], [0.0175, 0.3555], [0.0172, 0.3515], [0.0182, 0.3505], [0.0180, 0.3425], [0.0170, 0.3415], [0, 0.3415]]
          - op: Revolve
            with:
                resolution: 48
    flange_bolts:
        expression: |
            const ring = Revolve({ input: Polygon({ points: [[0.0032, 0], [0.0062, 0], [0.0062, 0.002], [0.0052, 0.0032], [0.0036, 0.0032], [0.0032, 0.0012], [0, 0.0012], [0, 0]] }), resolution: 24 })
            const x = params.flange_x + 0.0028
            return Group([[0.024, 0.3925], [-0.018, 0.3905]].flatMap(([z, y]) => [
                Transform({ input: ring, rotate: [0, 0, -90], translate: [x, y, z] }),
                Transform({ input: ring, rotate: [0, 0, 90], translate: [-x, y, z] }),
            ]))
        produces: MESHES
    knob:
        expression: |
            const R = params.knob_radius, n = Math.round(params.knob_ribs), N = n * 6
            // height, radius, rib depth from the lower face up
            const rows = [[0, R * 0.55, 0], [0, R * 0.86, 0], [0.0012, R * 0.93, 0], [0.004, R * 0.965, 0.2], [0.009, R * 0.975, 1], [0.043, R * 0.995, 1], [0.047, R, 0.2], [0.0485, R * 1.005, 0], [0.051, R * 1.005, 0], [0.0522, R * 0.98, 0], [0.0522, R * 0.8, 0]]
            const rings = rows.map(([y, r, d]) => Array.from({ length: N }, (_, k) => {
                const a = -2 * Math.PI * k / N, q = r - d * 0.0011 * (k % 6 === 0 || k % 6 === 1 ? 1 : 0)
                return [q * Math.cos(a), y, q * Math.sin(a)]
            }))
            const shaft = Cylinder({ radiusLow: R * 0.84, radiusHigh: R * 0.80, height: 0.080, anchor: [0.5, 0, 0.5], resolution: 48 })
            return Transform({
                input: Group([assets.skin({ rings, flip: true }), Transform({ input: shaft, translate: [0, 0.040, 0] })]),
                rotate: [-params.knob_tilt, 0, 0], translate: [0.003, 0.3035, 0.096],
            })
        produces: MESHES
    lever_rod:
        op: Sweep
        with:
            path: [[-0.040, 0.3865, -0.026], [-0.10, 0.3868, -0.0265], [-0.18, 0.3872, -0.0275], [-0.222, 0.3873, -0.028], [-0.231, 0.3855, -0.028], [-0.2358, 0.378, -0.0285], [-0.2385, 0.362, -0.0295], [-0.2405, 0.338, -0.031]]
            resolution: 4
        input:
            op: Circle
            with:
                radius:
                    param: rod_radius
                resolution: 14
    lever_handle:
        expression: |
            const T = assets.curve({ knots: params.paddle, per: 5, chord: 3 })
            const N = 24
            const rings = T.map(q => {
                const [y, x, z, w, t] = [...q]
                return Array.from({ length: N }, (_, k) => {
                    const a = 2 * Math.PI * k / N, c = Math.cos(a), s = Math.sin(a)
                    return [x + Math.sign(c) * Math.abs(c) ** 0.8 * w, y, z + Math.sign(s) * Math.abs(s) ** 0.8 * t]
                })
            })
            return assets.skin({ rings, flip: true })
        produces: MESHES
render:
    group:
      - op: ApplyMaterial
        with:
            material:
                param: steel
        input:
            group:
              - asset: housing
              - asset: socket
              - asset: lever_rod
      - op: ApplyMaterial
        with:
            material:
                param: bolt_steel
        input:
            asset: flange_bolts
      - pipe:
          - group:
              - asset: knob
              - asset: lever_handle
          - op: ApplyMaterial
            with:
                material:
                    param: plastic
          - op: TileMaterial
