moon: "1.0"
doc: |
    Rear sprocket: toothed plate with lightening holes, revolved bevel on both faces.
    Heights along +Y in hub coordinates.
params:
    teeth: 38
    first_tooth:
        default: -173.07
        doc: Angle of the first tooth tip.
        unit: deg
    tooth:
        default:
          - [0, 99.8]
          - [0.36, 99.7]
          - [0.72, 99.2]
          - [1.1, 98.0]
          - [1.45, 96.1]
          - [1.8, 94.7]
          - [2.2, 93.65]
          - [2.65, 92.9]
          - [3.3, 92.2]
          - [4.0, 91.85]
          - [4.7, 91.7]
        doc: Half tooth outline from tip to root as [angle in deg, radius in mm], for 38 teeth; the angles scale with the count.
    front: 0.0562
    back:
        default: 0.0464
        doc: Height of the rear face; front minus back is the plate thickness.
        unit: m
    tip_thickness: 0.0058
    bevel_start: 0.0895
    hole_radius: 0.0158
    hole_circle: 0.065
    hole_pairs: 4
    hole_pair_angle: 101.5
    hole_pair_half_spread: 17.95
render:
    expression: |
        const at = (r, a) => [r * Math.cos(a * Math.PI / 180), -r * Math.sin(a * Math.PI / 180)]
        const n = params.teeth, pts = [], half = params.tooth.map(h => [h[0] * 38 / n, h[1]])
        for (let k = 0; k < n; k++) {
            const c = params.first_tooth + k * 360 / n
            for (let i = half.length - 1; i > 0; i--) pts.push(at(half[i][1] / 1000, c - half[i][0]))
            for (const h of half) pts.push(at(h[1] / 1000, c + h[0]))
        }
        const holes = []
        for (let k = 0; k < params.hole_pairs; k++) for (const s of [-1, 1]) {
            const p = at(params.hole_circle, params.hole_pair_angle + k * 360 / params.hole_pairs + s * params.hole_pair_half_spread)
            holes.push(Transform({ input: Cylinder({ radiusLow: params.hole_radius, height: 0.03, resolution: 64 }), translate: [p[0], params.front, p[1]] }))
        }
        const h = params.front - params.back, mid = (params.front + params.back) / 2, t = params.tip_thickness / 2, b = params.bevel_start
        const plate = Transform({ input: Extrude({ input: Polygon({ points: pts }), height: h }), translate: [0, params.back, 0] })
        // both faces round off toward the tooth tips, following a parabola
        const drop = h / 2 - t, out = 0.1003, curve = [0, 1, 2, 3, 4, 5, 6].map(i => i / 6).map(k => [b + (out - b) * k, drop * k * k])
        const lens = Revolve({ resolution: 152, input: Polygon({ points: [
            [0.03, params.back], ...curve.map(p => [p[0], params.back + p[1]]), ...curve.slice().reverse().map(p => [p[0], params.front - p[1]]), [0.03, params.front]] }) })
        return Difference([Intersection([plate, lens]), ...holes])
    produces: MESHES
