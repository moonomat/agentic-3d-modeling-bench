moon: "1.0"
doc: |
    Cast hub shell with brake drum. The section (mm, [radius, height along +Y]) is
    revolved, then the pockets, bolt seats and spoke holes are cut and the ribs added.
params:
    outer:
        default:
          - [9.3, 42.9]
          - [66.3, 42.9]
          - [68.3, 42.3]
          - [69.5, 40.6]
          - [69.7, 30]
          - [70.3, 14.8]
          - [71.4, 11]
          - [73.8, 7.2]
          - [77.5, 4.2]
          - [82, 2.3]
          - [86.5, 1.8]
          - [91.5, 0.6]
          - [105.4, -2.7]
          - [107, -4.2]
          - [107.6, -6]
          - [107, -8]
          - [105.5, -9]
          - [89, -9.3]
          - [86.4, -10.6]
          - [84.9, -13.5]
          - [85.6, -16.6]
          - [88, -18.6]
          - [91.6, -19.7]
          - [93.3, -20.6]
          - [91.6, -21.9]
          - [89.2, -23.7]
          - [88.7, -26]
          - [89.3, -28.2]
          - [91.6, -29.6]
          - [93.3, -30.7]
          - [91.6, -31.9]
          - [89.2, -33.8]
          - [88.6, -36]
          - [89.2, -38]
          - [91.6, -39.7]
          - [93.4, -41]
          - [92, -42.6]
          - [89.2, -44.6]
          - [88.7, -48]
          - [89.3, -50.6]
          - [91.2, -52]
          - [105.5, -52.3]
          - [107, -53.6]
          - [107.6, -55.6]
          - [107, -57.4]
          - [105.4, -58.6]
          - [90.4, -61.9]
          - [89, -63]
          - [88.7, -67]
          - [88.3, -71.6]
          - [87.5, -73]
          - [85.1, -73.1]
          - [84.7, -72]
          - [85.9, -70.2]
          - [85.9, -67.9]
          - [84.2, -67.1]
          - [83.8, -62.9]
          - [83.2, -62.25]
          - [81.5, -62.25]
    inner:
        default:
          - [81.5, -29]
          - [80.2, -27.5]
          - [78.9, -26.2]
          - [78.3, -14]
          - [77.5, -2]
          - [76.4, 0]
          - [73.8, 2.1]
          - [70.5, 6]
          - [68.6, 9.2]
          - [67.5, 10.1]
          - [33.9, 10.1]
          - [33.4, 0]
          - [32.6, -30]
          - [31.9, -61.5]
          - [30.7, -64]
          - [30.5, -69.8]
          - [9.3, -69.8]
        doc: Inside of the drum, from the liner to the bearing housing.
    arms:
        default: 4
        doc: Number of ribs, bolt bosses and pockets around the hub.
    rib_angle:
        default: 57
        doc: Angle of the first rib.
        unit: deg
    rib_half_width: 0.0021
    rib_arch:
        default:
          - [30, -60.5]
          - [34.6, -59.5]
          - [35.2, -50]
          - [36, -41]
          - [37.8, -33.5]
          - [41, -28]
          - [46, -23]
          - [52, -20]
          - [58, -18.7]
          - [64, -18.7]
          - [70, -20.2]
          - [75, -23]
          - [78.3, -26]
          - [80, -26]
        doc: Lower edge of the inner ribs as [radius, height] in mm.
    outer_rib_radius: 0.0928
    outer_rib_width: 0.0031
    pocket:
        default:
          - [0, 66.7]
          - [9, 66.7]
          - [18, 66.7]
          - [26.3, 66.5]
          - [28.7, 65.6]
          - [29.4, 64]
          - [28.1, 61.5]
          - [25.5, 57.8]
          - [23.2, 54.6]
          - [22.6, 52]
          - [23.6, 49]
          - [24.5, 46.6]
          - [26, 43.8]
          - [28.3, 40.8]
          - [30.3, 38.6]
          - [31, 36.8]
          - [30, 35.2]
          - [27, 34.4]
          - [18, 34.2]
          - [9, 34.2]
          - [0, 34.2]
        doc: Half outline of a pocket as [angle from its centre in deg, radius in mm].
    pocket_top: 0.039
    pocket_edge:
        default: 0.003
        doc: Rounding at the closed end of the pockets.
        unit: m
    pocket_turn: 1
    divider: [0.0507, 0.0548]
    divider_bottom: 0.0275
    bolt_circle: 0.0532
    spoke_holes: 18
    spoke_circle: 0.095
    spoke_hole_radius: 0.0034
    hole_angle_front: 1.9
    hole_angle_back: 11.8
    casting:
        default:
            op: Material
            with:
                color: [0.6, 0.58, 0.55, 1]
        doc: Material of the outside of the hub.
    dusty:
        default:
            op: Material
            with:
                color: [0.3, 0.27, 0.22, 1]
        doc: Material of the drum interior and the recesses, darkened by brake dust.
assets:
    shell:
        pipe:
          - op: Polygon
            with:
                points:
                    expression: |
                        const last = params.inner[params.inner.length - 1]
                        return [...params.outer, [params.outer[params.outer.length - 1][0], last[1]], last].map(p => [p[0] / 1000, p[1] / 1000])
          - op: Revolve
            with:
                resolution: 180
          - op: ApplyMaterial
            with:
                material:
                    param: casting
    # the drum interior: everything between the liner, the web and the bearing housing
    cavity:
        pipe:
          - op: Polygon
            with:
                points:
                    expression: |
                        const i = params.inner.slice(0, -1).map(p => [p[0] / 1000, p[1] / 1000])
                        return [[i[0][0], -0.09], ...i, [i[i.length - 1][0], -0.09]]
          - op: Revolve
            with:
                resolution: 180
          - op: ApplyMaterial
            with:
                material:
                    param: dusty
    ribs:
        expression: |
            const w = params.rib_half_width, step = 360 / params.arms
            // plan outline with flared ends, side outline with the arched lower edge
            const plan = [[29.5, 4.6], [32.2, 3.9], [33.4, 2.9], [34.6, w * 1000], [72, w * 1000], [75, 2.6], [77, 3.6], [79.5, 5.6]]
            const planPoly = Polygon({ points: [...plan.map(p => [p[0] / 1000, p[1] / 1000]), ...[...plan].reverse().map(p => [p[0] / 1000, -p[1] / 1000])] })
            const top = Transform({ input: Extrude({ input: planPoly, height: 0.08 }), translate: [0, -0.065, 0] })
            const edge = [...params.rib_arch]
            const sidePoly = Polygon({ points: [...edge.map(p => [p[0] / 1000, p[1] / 1000]), [0.08, 0], [0.069, 0.011], [0.03, 0.011]] })
            // Extrude along +Y, then lay the side outline into the radial plane
            const side = Transform({ input: Extrude({ input: sidePoly, height: 0.04 }), rotate: [-90, 0, 0], translate: [0, 0, 0.02] })
            const rib = Intersection([top, side])
            return Union(Range({ count: params.arms }).map(k => Transform({ input: rib, rotate: [0, params.rib_angle + k * step, 0] })))
        produces: MESHES
    fins:
        expression: |
            const o = params.outer_rib_radius, step = 360 / params.arms
            const fin = Transform({ input: Box({ size: [o - 0.0835, 0.0425, params.outer_rib_width], anchor: [0, 1, 0.5] }), translate: [0.0835, -0.0092, 0] })
            return Union(Range({ count: params.arms }).map(k => Transform({ input: fin, rotate: [0, params.rib_angle + k * step, 0] })))
        produces: MESHES
    pocket_cutter:
        expression: |
            const at = (d, r) => [r / 1000 * Math.cos(d * Math.PI / 180), -r / 1000 * Math.sin(d * Math.PI / 180)]
            const h = [...params.pocket], pts = [...h.map(p => at(p[0], p[1])), ...h.slice(1, -1).reverse().map(p => at(-p[0], p[1]))]
            const top = params.pocket_top, n = pts.length
            // inset outline: every point moves along its inward normal, so all outlines match for the loft
            const inset = d => Polygon({ points: pts.map((p, i) => {
                const a = pts[(i + n - 1) % n], b = pts[(i + 1) % n], tx = b[0] - a[0], ty = b[1] - a[1], l = Math.hypot(tx, ty)
                return [p[0] + ty / l * d * params.pocket_turn, p[1] - tx / l * d * params.pocket_turn]
            }) })
            const e = params.pocket_edge, round = [0, 0.25, 0.5, 0.75, 1].map(k => k * Math.PI / 2)
            const body = Loft({ input: [inset(0), ...round.map(a => inset(e * 0.6 * (1 - Math.cos(a))))],
                heights: [0.002, ...round.map(a => top - e + e * Math.sin(a))] })
            const wall = Revolve({ resolution: 128, input: Polygon({ points: [
                [params.divider[0], params.divider_bottom + 0.0015], [params.divider[0] + 0.0012, params.divider_bottom], [params.divider[1] - 0.0012, params.divider_bottom],
                [params.divider[1], params.divider_bottom + 0.0015], [params.divider[1] + 0.0004, top - 0.003], [params.divider[1] + 0.003, top + 0.001],
                [params.divider[0] - 0.003, top + 0.001], [params.divider[0] - 0.0004, top - 0.003]] }) })
            return Difference([body, wall])
        produces: MESHES
    cutters:
        expression: |
            const step = 360 / params.arms, out = [], place = (m, a) => out.push(Transform({ input: m, rotate: [0, a, 0] }))
            const cyl = (r, y0, y1, res = 40) => Transform({ input: Cylinder({ radiusLow: r, height: y1 - y0, anchor: [0.5, 0, 0.5], resolution: res }), translate: [params.bolt_circle, y0, 0] })
            const seat = Union([Difference([cyl(0.0117, 0.008, 0.0135), cyl(0.0075, 0.007, 0.02)]), cyl(0.0077, 0.008, 0.0115)])
            for (let k = 0; k < params.arms; k++) {
                place(seat, params.rib_angle + k * step)
                place(assets.pocket_cutter, params.rib_angle + (k + 0.5) * step)
            }
            const hole = Cylinder({ radiusLow: params.spoke_hole_radius, height: 0.01, anchor: [0.5, 0, 0.5], resolution: 24 })
            for (let k = 0; k < params.spoke_holes; k++) {
                const a = k * 360 / params.spoke_holes
                place(Transform({ input: hole, translate: [params.spoke_circle, -0.0038, 0] }), params.hole_angle_front + a)
                place(Transform({ input: hole, translate: [params.spoke_circle, -0.0677, 0] }), params.hole_angle_back + a)
            }
            return Union(out)
        produces: MESHES
render:
    expression: |
        // ribs join the shell after the bolt seats are cut, so they cross them
        const dusty = m => ApplyMaterial({ input: m, material: params.dusty })
        // the outer fins are cast metal, the inner ribs carry brake dust
        return Union([Difference([assets.shell, assets.cavity, dusty(assets.cutters)]), ApplyMaterial({ input: assets.fins, material: params.casting }), dusty(assets.ribs)])
    produces: MESHES
