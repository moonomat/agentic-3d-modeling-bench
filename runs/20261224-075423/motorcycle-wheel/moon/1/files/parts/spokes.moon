moon: "1.0"
doc: |
    Spokes and nipples. Each family is a set of equal spokes: it leaves a flange hole,
    bends over the flange face and runs straight to a nipple in the rim.
params:
    per_family: 9
    families:
        default:
          - [51.8, -52.8, -49.8, 12.3, -33.6]
          - [62.2, -4, 1.0, 22.4, -26.0]
          - [-8.2, -57, -62.4, 31.35, -33.3]
          - [1.9, -8.6, -11.5, 41.57, -26.4]
        doc: |
            [hole angle deg, start height mm, height of the straight part at the hole mm,
            rim angle deg, height at the rim mm]
    hole_circle:
        default: 0.095
        doc: Radius of the spoke hole circle on the hub flanges.
        unit: m
    rim_radius:
        default: 0.215
        doc: Radius at which the rim angle and height are given.
        unit: m
    wire_radius: 0.00188
    nipple_radius: 0.00322
    nipple_length: 0.0075
    bend: 0.007
    heads:
        default:
          - [51.8, -57.9, -1]
          - [1.9, -3.6, 1]
        doc: Spoke heads seated in the outer flange faces as [angle deg, height mm, side].
    head_radius: 0.0029
    what:
        default: wire
        choices: [wire, nipple]
assets:
    one:
        doc: |
            One spoke or its nipple.
        params:
            f: [0, 0, 0, 0, 0]
            hole_circle: 0.095
            rim_radius: 0.215
            wire_radius: 0.0019
            nipple_radius: 0.0032
            nipple_length: 0.0075
            bend: 0.007
            what: wire
        render:
            expression: |
                const P = (r, a, h) => [r * Math.cos(a * Math.PI / 180), h / 1000, -r * Math.sin(a * Math.PI / 180)]
                const f = params.f, hole = params.hole_circle
                const A = P(hole, f[0], f[1]), K = P(hole, f[0], f[2]), E = P(params.rim_radius, f[3], f[4])
                const d = K.map((k, i) => E[i] - k), L = Math.hypot(...d), u = d.map(x => x / L)
                const on = s => K.map((k, i) => k + u[i] * s)
                if (params.what === "wire") {
                    const B = on(params.bend), S = K.slice(), m = Math.min(params.bend, Math.abs(f[2] - f[1]) / 1000)
                    S[1] = K[1] - Math.sign(f[2] - f[1]) * m
                    const arc = [0, 1, 2, 3, 4, 5, 6, 7, 8].map(i => { const t = i / 8
                        return K.map((k, j) => (1 - t) ** 2 * S[j] + 2 * t * (1 - t) * k + t * t * B[j]) })
                    const start = m < Math.abs(f[2] - f[1]) / 1000 - 1e-5 ? [A] : []
                    return Sweep({ input: Circle({ radius: params.wire_radius, resolution: 16 }), path: [...start, ...arc, on(L - params.nipple_length - 0.0025)] })
                }
                // nipple: a short tube with a tapered neck, turned from +Y onto the spoke
                const n = params.nipple_radius, w = params.wire_radius, l = params.nipple_length
                const body = Revolve({ resolution: 20, input: Polygon({ points: [
                    [0, 0.0025], [n * 1.03, 0.0025], [n, -l * 0.75], [n * 0.93, -l], [w * 1.25, -l - 0.0022], [w * 0.98, -l - 0.0035], [0, -l - 0.0035]] }) })
                const tilt = Math.acos(u[1]) * 180 / Math.PI, yaw = Math.atan2(u[0], u[2]) * 180 / Math.PI
                return Transform({ input: body, rotate: [tilt, yaw, 0], translate: E })
            produces: MESHES
render:
    expression: |
        const step = 360 / params.per_family, out = []
        for (const f of params.families) {
            const one = assets.one({ f, hole_circle: params.hole_circle, rim_radius: params.rim_radius, wire_radius: params.wire_radius,
                nipple_radius: params.nipple_radius, nipple_length: params.nipple_length, bend: params.bend, what: params.what })
            for (let k = 0; k < params.per_family; k++) out.push(Transform({ input: one, rotate: [0, step * k, 0] }))
        }
        if (params.what === "wire") for (const h of params.heads) {
            const w = params.head_radius, head = Revolve({ resolution: 24, input: Polygon({ points: [[0, -0.0005], [w, -0.0005], [w, 0.0001], [w * 0.93, 0.0005], [w * 0.75, 0.0009], [w * 0.4, 0.0012], [0, 0.0013]] }) })
            const seat = Transform({ input: head, rotate: [h[2] > 0 ? 0 : 180, 0, 0], translate: [params.hole_circle, h[1] / 1000, 0] })
            for (let k = 0; k < params.per_family; k++) out.push(Transform({ input: seat, rotate: [0, h[0] + step * k, 0] }))
        }
        return Group(out)
    produces: MESHES
