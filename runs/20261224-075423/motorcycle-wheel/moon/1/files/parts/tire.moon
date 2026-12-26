moon: "1.0"
doc: |
    Motorcycle tyre. A crown and sidewall profile is revolved around +Y, then the
    tread is cut: a deep zigzag groove with open shoulder slots and a shallow
    stepped groove on each side. The profile is given in polar form around the
    centre of the tyre's cross-section: angle (deg, 0 = tread centre, + = +Y side)
    and radius (mm).
params:
    section_radius:
        default: 0.265
        doc: Distance from the wheel axis to the centre of the cross-section.
        unit: m
    section_height:
        default: -0.029
        doc: Axial position of the centre of the cross-section.
        unit: m
    pitches:
        default: 46
        doc: Number of tread pattern repeats around the tyre.
    segments_per_pitch: 8
    groove_depth_scale:
        default: 1
        doc: Scales the depth of all tread grooves.
    profile:
        default:
          - [122, 37.7]
          - [118.3, 38.95]
          - [114.9, 39.85]
          - [108, 40.7]
          - [101.1, 42.05]
          - [94.3, 43.7]
          - [87.4, 45.45]
          - [80.5, 47.5]
          - [77.1, 48.55]
          - [73.6, 49.8]
          - [70.2, 51.5]
          - [66.7, 53.8]
          - [64.8, 55.4]
          - [63.6, 55.9]
          - [62.3, 56.0]
          - [59.9, 55.8]
          - [56.4, 55.4]
          - [53, 55.15]
          - [48, 55.15]
          - [42.7, 55.0]
          - [39.2, 54.75]
          - [35.8, 54.2]
          - [32.4, 53.4]
          - [28.9, 52.65]
          - [25.5, 52.0]
          - [22.1, 51.55]
          - [18.6, 51.0]
          - [15.2, 50.55]
          - [11.7, 50.2]
          - [8.3, 49.93]
          - [4.9, 49.75]
          - [3.0, 49.5]
          - [0.9, 48.6]
          - [-0.9, 48.6]
          - [-3.0, 49.5]
          - [-5.4, 49.85]
          - [-8.9, 50.15]
          - [-12.3, 50.5]
          - [-15.8, 50.9]
          - [-19.2, 51.35]
          - [-22.6, 52.0]
          - [-26.1, 52.65]
          - [-29.5, 53.35]
          - [-32.9, 54.15]
          - [-36.4, 55.0]
          - [-39.8, 55.65]
          - [-43.3, 55.95]
          - [-50, 56.0]
          - [-57, 56.2]
          - [-60.4, 56.5]
          - [-62.3, 56.65]
          - [-63.6, 56.5]
          - [-65, 55.8]
          - [-67.3, 54.3]
          - [-70.8, 51.9]
          - [-74.2, 50.15]
          - [-77.6, 48.95]
          - [-81.1, 47.85]
          - [-87.9, 45.65]
          - [-94.8, 43.9]
          - [-101.7, 42.3]
          - [-108.6, 41.05]
          - [-115.5, 40.3]
          - [-118.9, 39.35]
          - [-122.3, 38.3]
        doc: Outer surface as [angle in deg, radius in mm] around the section centre.
    # Grooves: centre line as [position in the pitch 0..1, angle in deg]
    zigzag_front:
        default:
          - [0.39, 53.0]
          - [0.89, 44.6]
    zigzag_back:
        default:
          - [0.4, -45.4]
          - [0.9, -53.6]
    step_front:
        default:
          - [0.02, 17.6]
          - [0.125, 27.7]
          - [0.695, 27.7]
          - [0.8, 17.6]
    step_back:
        default:
          - [0.14, -28.9]
          - [0.25, -18.7]
          - [0.54, -18.7]
          - [0.64, -28.9]
    zigzag_half_width:
        default: [3.7, 2.0]
        doc: Half width of the deep groove below the lip and at the floor, in deg.
    step_half_width:
        default: [2.1, 1.1]
        doc: Half width of the shallow groove below the lip and at the floor, in deg.
    slot_half_width:
        default: [0.16, 0.125]
        doc: Half width of a shoulder slot at the surface and floor, in pitches.
assets:
    carcass:
        pipe:
          - op: Polygon
            with:
                points:
                    expression: |
                        const R = params.section_radius, H = params.section_height
                        const pt = (a, d) => [R + d / 1000 * Math.cos(a * Math.PI / 180), H + d / 1000 * Math.sin(a * Math.PI / 180)]
                        const outer = params.profile.map(p => pt(p[0], p[1]))
                        // closed straight from bead to bead; the rim covers that face
                        return outer
          - op: Revolve
            with:
                resolution:
                    expression: |
                        params.pitches * params.segments_per_pitch
    # a closed ring cutter that follows a centre line repeated once per pitch
    ring_groove:
        doc: |
            Ring-shaped groove cutter with a trapezoid section; `lip` is the share of the depth that is rounded off.
        params:
            line: [[0.25, 0], [0.75, 0]]
            half: [3.8, 1.9]
            floors: [50, 50]
            surface: [55, 55]
            range: [0, 1]
            lip: 0.22
            pitches: 46
            sub: 4
            R: 0.265
            H: 0
        render:
            expression: |
                const n = params.line.length, sub = params.sub
                const pos = (u, a, d) => {
                    const t = u * 2 * Math.PI / params.pitches, f = a * Math.PI / 180
                    const r = params.R + d / 1000 * Math.cos(f)
                    return [r * Math.cos(t), params.H + d / 1000 * Math.sin(f), -r * Math.sin(t)]
                }
                const [a0, a1] = params.range
                const v = []
                for (let k = 0; k < params.pitches; k++) for (let i = 0; i < n; i++) {
                    const p = params.line[i], q = params.line[(i + 1) % n]
                    const du = q[0] - p[0] + (i + 1 == n ? 1 : 0)
                    for (let s = 0; s < sub; s++) {
                        const u = k + p[0] + du * s / sub, a = p[1] + (q[1] - p[1]) * s / sub
                        const fl = params.floors[0] + (params.floors[1] - params.floors[0]) * (a - a0) / (a1 - a0)
                        const sf = params.surface[0] + (params.surface[1] - params.surface[0]) * (a - a0) / (a1 - a0)
                        // section: floor, steep wall, then a softened lip that runs out past the surface
                        const [w, h] = params.half, lip = sf - (sf - fl) * params.lip, end = sf + 1.5
                        const run = (d) => w + (d - lip) * 1.4 / sf * 180 / Math.PI
                        v.push(pos(u, a + run(end), end), pos(u, a + w, lip), pos(u, a + h, fl), pos(u, a - h, fl), pos(u, a - w, lip), pos(u, a - run(end), end))
                    }
                }
                const rows = v.length / 6, t = []
                for (let i = 0; i < rows; i++) for (let j = 0; j < 6; j++) {
                    const A = i * 6 + j, B = ((i + 1) % rows) * 6 + j, C = ((i + 1) % rows) * 6 + (j + 1) % 6, D = i * 6 + (j + 1) % 6
                    t.push([A, B, C], [A, C, D])
                }
                return Mesh({ vertices: v, triangles: t })
            produces: MESHES
    # shoulder slots: one block per pitch, floor radius per angle station
    slots:
        doc: |
            Open slots from the zigzag groove across the shoulder.
        params:
            centre: 0.39
            half: [0.16, 0.125]
            floor: [[52, 50], [80, 50]]
            top: 60
            pitches: 46
            R: 0.265
            H: 0
        render:
            expression: |
                const pos = (u, a, d) => {
                    const t = u * 2 * Math.PI / params.pitches, f = a * Math.PI / 180
                    const r = params.R + d / 1000 * Math.cos(f)
                    return [r * Math.cos(t), params.H + d / 1000 * Math.sin(f), -r * Math.sin(t)]
                }
                const v = [], t = [], rows = params.floor.length
                const w0 = params.half[0] + (params.half[0] - params.half[1]) * 0.8, w1 = params.half[1]
                for (let k = 0; k < params.pitches; k++) {
                    const b = v.length, c = k + params.centre
                    for (const s of params.floor)
                        v.push(pos(c - w0, s[0], params.top), pos(c - w1, s[0], s[1]), pos(c + w1, s[0], s[1]), pos(c + w0, s[0], params.top))
                    for (let i = 0; i + 1 < rows; i++) for (let j = 0; j < 4; j++) {
                        const A = b + i * 4 + j, B = A + 4, D = b + i * 4 + (j + 1) % 4, C = D + 4
                        t.push([A, B, C], [A, C, D])
                    }
                    const e = b + (rows - 1) * 4
                    t.push([b, b + 1, b + 2], [b, b + 2, b + 3], [e, e + 2, e + 1], [e, e + 3, e + 2])
                }
                return Mesh({ vertices: v, triangles: t })
            produces: MESHES
render:
    expression: |
        const c = { pitches: params.pitches, R: params.section_radius, H: params.section_height }
        const g = params.groove_depth_scale, f = (top, floor) => top - (top - floor) * g
        // surface and floor radius are given at the two ends of the angle range
        const ring = (line, half, range, surface, floors) => assets.ring_groove({ line, half, range, surface,
            floors: floors.map((d, i) => f(surface[i], d)), ...c })
        return Difference([
            assets.carcass,
            ring(params.zigzag_front, params.zigzag_half_width, [44, 53], [55, 55.2], [49.6, 50.0]),
            ring(params.zigzag_back, params.zigzag_half_width, [-54, -45], [56, 56], [50.8, 50.4]),
            ring(params.step_front, params.step_half_width, [17, 28], [50.9, 52.4], [49.2, 49.6]),
            ring(params.step_back, params.step_half_width, [-29, -18], [53.2, 51.3], [50.3, 50.0]),
            assets.slots({ centre: params.zigzag_front[0][0], half: params.slot_half_width, ...c,
                floor: [[52.5, f(55, 50.1)], [60, f(55.8, 50.3)], [66, f(54.2, 50.35)], [70, f(51.5, 50.0)], [74, f(49.6, 49.1)], [79, 48.2]] }),
            assets.slots({ centre: params.zigzag_back[1][0], half: params.slot_half_width, ...c,
                floor: [[-79.5, 48.6], [-75, f(49.9, 49.5)], [-70, f(52.4, 50.6)], [-66, f(55.2, 51.0)], [-60, f(56.5, 51.2)], [-53.5, f(56, 50.8)]] }),
        ])
    produces: MESHES
