moon: "1.0"
doc: |
    A twin-wheel caster: swivel stem, fork with a hood, two wheels with domed caps.
    The stem stands on the origin axis and the wheels trail towards -Z.
params:
    wheel_diameter:
        default: 0.052
        unit: m
    track:
        default: 0.054
        doc: Width over both wheel caps.
        unit: m
    trail:
        default: 0.021
        doc: Distance from the stem axis to the wheel axle.
        unit: m
    height:
        default: 0.0605
        doc: Top of the fork above the floor.
        unit: m
    fork_material:
        doc: Plastic of the fork.
        default:
            op: Material
            with:
                color: [0.02, 0.02, 0.02, 1]
    wheel_material:
        doc: Plastic of the wheels.
        default:
            op: Material
            with:
                color: [0.02, 0.02, 0.02, 1]
assets:
    # half of a wheel section: 2D X = radius, 2D Y = along the axle
    wheel:
        pipe:
          - op: Polygon
            with:
                points:
                    expression: |
                        const R = params.wheel_diameter / 2, w = params.track / 2, i = 0.006
                        const p = [[0, i], [R - 0.002, i], [R, i + 0.002], [R, w - 0.0085]]
                        for (let k = 1; k <= 6; k++) { const a = k / 6 * Math.PI / 2; p.push([R - 0.004 + 0.004 * Math.cos(a), w - 0.0085 + 0.004 * Math.sin(a)]) }
                        p.push([R - 0.0048, w - 0.0050], [R - 0.0052, w - 0.0040])
                        for (let k = 1; k <= 8; k++) { const r = (R - 0.0052) * (1 - k / 8); p.push([r, w - 0.004 * (r / (R - 0.0052)) ** 2.6]) }
                        return p
          - op: Revolve
            with:
                resolution: 56
          - op: Transform
            with:
                rotate: [0, 0, -90]
                translate:
                    expression: |
                        [0, params.wheel_diameter / 2, -params.trail]
    wheels:
        pipe:
          - group:
              - asset: wheel
              - op: Mirror
                with:
                    normal: [1, 0, 0]
                input:
                    asset: wheel
          - op: ApplyMaterial
            with:
                material:
                    param: wheel_material
    # fork: a round post that runs into a hood over the back of the wheels
    fork:
        pipe:
          - expression: |
                const R = params.wheel_diameter / 2, top = params.height - 0.002, t = params.trail
                const post = Transform({ input: Cylinder({ radiusLow: 0.0155, radiusHigh: 0.0165, height: top - 0.016, resolution: 40, anchor: [0.5, 0, 0.5] }), translate: [0, 0.016, 0] })
                const web = Transform({ input: Cylinder({ radiusLow: R - 0.004, height: 0.0130, resolution: 48 }), rotate: [0, 0, 90], translate: [0, R, -t] })
                const outer = Transform({ input: Cylinder({ radiusLow: R + 0.0032, height: 0.033, resolution: 64 }), rotate: [0, 0, 90], translate: [0, R, -t] })
                const inner = Transform({ input: Cylinder({ radiusLow: R + 0.0008, height: 0.05, resolution: 64 }), rotate: [0, 0, 90], translate: [0, R, -t] })
                const keep = Transform({ input: Box({ size: [0.06, 0.05, 0.07], anchor: [0.5, 0, 0.5] }), translate: [0, R + 0.002, -t] })
                const hood = Intersection([Difference([outer, inner]), keep])
                const wells = [-1, 1].map(s => Transform({ input: Cylinder({ radiusLow: R + 0.0008, height: 0.03, resolution: 64 }), rotate: [0, 0, 90], translate: [s * 0.0205, R, -t] }))
                const stem = Transform({ input: Cylinder({ radiusLow: 0.0055, height: 0.020, resolution: 28, anchor: [0.5, 0, 0.5] }), translate: [0, top - 0.008, 0] })
                return Union([Difference([post, ...wells]), web, hood, stem])
            produces: MESHES
          - op: Smooth
            with:
                subdivisions: 0
                minSharpAngle: 35
          - op: ApplyMaterial
            with:
                material:
                    param: fork_material
          - op: TileMaterial
render:
    group:
      - asset: wheels
      - asset: fork
