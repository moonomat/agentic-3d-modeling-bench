moon: "1.0"
doc: |
    The gas lift with its two telescoping cover tubes, standing in the base.
params:
    lift:
        default: 0
        doc: Extra extension of the gas lift.
        unit: m
    lower:
        default: [0.0375, 0.0352, 0.122, 0.2310]
        doc: "Lower tube: bottom radius, top radius, bottom height, top height. Meters."
    upper:
        default: [0.0292, 0.0272, 0.180, 0.3255]
        doc: "Upper tube: bottom radius, top radius, bottom height, top height. Meters."
    rod_radius:
        default: 0.0146
        doc: Radius of the steel piston.
        unit: m
    plastic:
        default:
            op: Material
            with:
                color: [0.02, 0.02, 0.02, 1]
    chrome:
        default:
            op: Material
            with:
                color: [0.6, 0.6, 0.6, 1]
                metallic: 1
                roughness: 0.2
assets:
    tubes:
        expression: |
            const tube = ([r0, r1, y0, y1], wall, deep) => Revolve({ input: Polygon({ points: [
                [0, y0], [r0, y0], [r1, y1 - 0.0012], [r1 - 0.0008, y1], [r1 - wall + 0.0005, y1], [r1 - wall, y1 - 0.0006], [r1 - wall, y1 - deep], [0, y1 - deep],
            ] }), resolution: 72 })
            const [a, b, c, d] = params.upper
            return Group([tube(params.lower, 0.0030, 0.012), tube([a, b, c, d + params.lift * 0.8], b - params.rod_radius - 0.0012, 0.010)])
        produces: MESHES
    piston:
        expression: |
            Cylinder({ radiusLow: params.rod_radius, height: 0.045 + params.lift, anchor: [0.5, 1, 0.5], resolution: 48 })
        produces: MESHES
render:
    group:
      - pipe:
          - asset: tubes
          - op: ApplyMaterial
            with:
                material:
                    param: plastic
          - op: TileMaterial
      - pipe:
          - asset: piston
          - op: Transform
            with:
                translate:
                    expression: |
                        [0, 0.345 + params.lift, 0]
          - op: ApplyMaterial
            with:
                material:
                    param: chrome
