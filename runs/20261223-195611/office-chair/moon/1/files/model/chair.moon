moon: "1.0"
doc: |
    A mid-back office chair in black bonded leather with looped nylon arms, a gas lift
    and a five-star base on twin-wheel casters. Meters, Y up, the front faces +Z.
    The upholstery and arms are drawn at the size measured in the photos and then fitted
    to the overall width, height and depth. The lift and the base keep round shapes and
    are sized from the same three dimensions.
params:
    width:
        default: 0.576
        doc: Overall width, over the arm pads.
        unit: m
        category: Size
        min: 0.5
        max: 0.75
        step: 0.001
    height:
        default: 0.998
        doc: Overall height, floor to the top of the headrest. The gas lift takes up the change.
        unit: m
        category: Size
        min: 0.95
        max: 1.08
        step: 0.001
    depth:
        default: 0.641
        doc: Overall depth, seat front to the top of the back.
        unit: m
        category: Size
        min: 0.55
        max: 0.75
        step: 0.001
    base_yaw:
        default: 0
        doc: Turn of the star base on the floor.
        unit: deg
        category: Base
        min: -36
        max: 36
        step: 1
    caster_yaw:
        default: 0
        doc: Direction the casters trail, 0 is straight back.
        unit: deg
        category: Base
        min: -180
        max: 180
        step: 5
    base_arms:
        default: 5
        doc: Number of legs of the base.
        category: Base
        min: 4
        max: 6
        step: 1
    wheel_radius:
        default: 0.027
        unit: m
        category: Base
        min: 0.02
        max: 0.028
        step: 0.001
    seam_depth:
        default: 0.0045
        doc: Depth of the seams that divide the cushions.
        unit: m
        category: Upholstery
        min: 0
        max: 0.008
        step: 0.0005
    stitching:
        default: true
        doc: Shows the sewing stitches.
        category: Upholstery
    leather_color:
        default: [0.021, 0.021, 0.023]
        doc: Leather color, linear RGB.
        kind: color
        category: Finish
    plastic_color:
        default: [0.017, 0.017, 0.0175]
        doc: Color of the nylon and plastic parts, linear RGB.
        kind: color
        category: Finish
assets:
    pillow:
        import: ./pillow.moon
    slab:
        import: ./slab.moon
    limb:
        import: ./limb.moon
    skin:
        import: ./skin.moon
    thread:
        import: ./thread.moon
    grain:
        import: ./grain.moon

    # Fit of the drawn body (upholstery and arms) to the overall size, and the base radius.
    dims:
        expression: |
            const drawn = { width: 0.6361, top: 0.99850, front: 0.30536, back: -0.33915 }
            const lift = params.height - drawn.top, sz = params.depth / (drawn.front - drawn.back)
            const casterHalf = 0.0236
            const n = params.base_arms, reach = n === 5 ? Math.sin(Math.PI * 0.4) : 1
            return {
                sx: params.width / drawn.width,
                sz,
                lift,
                stem: Math.min((params.width / 2 - casterHalf - 0.002) / reach, drawn.front * sz - 0.0215),
            }

    # ── MATERIALS ──
    leather_grain:
        use:
            asset: grain
        with:
            cells: 38
            depth: 0.6
            crease: 0.3
            shade: 0.22
    nylon_grain:
        use:
            asset: grain
        with:
            size: 256
            cells: 26
            depth: 0.45
            crease: 0.6
            shade: 0.12
            seed: 23
    leather:
        op: Material
        with:
            color:
                expression: |
                    assets.leather_grain.tint
                produces: IMAGE
            normal:
                expression: |
                    assets.leather_grain.normal
                produces: IMAGE
            roughness:
                expression: |
                    assets.leather_grain.rough
                produces: IMAGE
            colorFactor:
                expression: |
                    [...params.leather_color].slice(0, 3).concat([1])
            roughnessFactor: 0.6
            textureSizeInMeters: 0.06
    nylon:
        op: Material
        with:
            color:
                expression: |
                    assets.nylon_grain.tint
                produces: IMAGE
            normal:
                expression: |
                    assets.nylon_grain.normal
                produces: IMAGE
            roughness:
                expression: |
                    assets.nylon_grain.rough
                produces: IMAGE
            colorFactor:
                expression: |
                    [...params.plastic_color].slice(0, 3).concat([1])
            roughnessFactor: 0.72
            textureSizeInMeters: 0.03
    smooth_plastic:
        op: Material
        with:
            color:
                param: plastic_color
            roughness: 0.6
    caster_plastic:
        op: Material
        with:
            color: [0.028, 0.028, 0.030]
            roughness: 0.55
    thread_black:
        op: Material
        with:
            color: [0.010, 0.010, 0.011]
            roughness: 0.6
    zipper_black:
        op: Material
        with:
            color: [0.015, 0.015, 0.016]
            roughness: 0.7
    painted_steel:
        op: Material
        with:
            color: [0.012, 0.012, 0.012]
            roughness: 0.4
            metallic: 0.2
    chrome:
        op: Material
        with:
            color: [0.78, 0.78, 0.8]
            roughness: 0.14
            metallic: 1
    base_cloth:
        op: Material
        with:
            color: [0.012, 0.012, 0.012]
            roughness: 0.95

    # ── BACK ──
    # y, rear face, front face, half width
    back_core_form:
        use:
            asset: slab
        with:
            rows:
              - [0.452, -0.227, -0.170, 0.250]
              - [0.500, -0.230, -0.158, 0.251]
              - [0.598, -0.240, -0.164, 0.254]
              - [0.654, -0.250, -0.172, 0.257]
              - [0.715, -0.262, -0.192, 0.262]
              - [0.760, -0.271, -0.209, 0.264]
              - [0.806, -0.282, -0.226, 0.265]
              - [0.851, -0.294, -0.235, 0.265]
              - [0.892, -0.304, -0.240, 0.263]
              - [0.927, -0.313, -0.249, 0.260]
              - [0.953, -0.319, -0.262, 0.257]
            bulge: 0.019
            corner: 5
            start_radius: 0.016
            end_radius: 0.012
            start_corner: 0.05
            sag: 0.018
    back_core:
        use:
            asset: skin
        with:
            grid:
                expression: |
                    assets.back_core_form.grid
    # y and z at the middle, y and z at the edge, half width, seam, thickness middle, edge
    headrest_form:
        use:
            asset: pillow
        with:
            rows:
              - [0.944, -0.333, 0.946, -0.319, 0.248, 0.191, 0.014, 0.008]
              - [0.968, -0.334, 0.960, -0.316, 0.249, 0.191, 0.030, 0.012]
              - [0.988, -0.315, 0.969, -0.300, 0.250, 0.190, 0.045, 0.014]
              - [0.9945, -0.287, 0.970, -0.276, 0.252, 0.188, 0.055, 0.014]
              - [0.989, -0.259, 0.960, -0.251, 0.255, 0.184, 0.065, 0.014]
              - [0.972, -0.232, 0.937, -0.232, 0.259, 0.178, 0.072, 0.014]
              - [0.940, -0.203, 0.910, -0.217, 0.262, 0.170, 0.075, 0.014]
              - [0.900, -0.182, 0.882, -0.208, 0.264, 0.161, 0.075, 0.014]
              - [0.850, -0.172, 0.851, -0.205, 0.264, 0.150, 0.075, 0.014]
              - [0.815, -0.176, 0.826, -0.209, 0.263, 0.143, 0.060, 0.014]
              - [0.790, -0.191, 0.808, -0.219, 0.262, 0.138, 0.040, 0.012]
              - [0.782, -0.208, 0.804, -0.232, 0.261, 0.136, 0.018, 0.008]
            outward: 1
            blend: 4
            seam_depth:
                param: seam_depth
            stitch_offsets: [0.012]
    headrest:
        use:
            asset: skin
        with:
            grid:
                expression: |
                    assets.headrest_form.grid
    lumbar_form:
        use:
            asset: pillow
        with:
            rows:
              - [0.816, -0.214, 0.814, -0.234, 0.258, 0.172, 0.014, 0.010]
              - [0.800, -0.190, 0.803, -0.213, 0.260, 0.169, 0.035, 0.018]
              - [0.774, -0.168, 0.784, -0.194, 0.262, 0.165, 0.055, 0.024]
              - [0.745, -0.151, 0.760, -0.178, 0.262, 0.161, 0.065, 0.026]
              - [0.716, -0.136, 0.733, -0.164, 0.262, 0.156, 0.068, 0.028]
              - [0.683, -0.122, 0.699, -0.152, 0.261, 0.151, 0.070, 0.028]
              - [0.641, -0.112, 0.656, -0.143, 0.259, 0.146, 0.070, 0.028]
              - [0.597, -0.109, 0.612, -0.137, 0.257, 0.141, 0.066, 0.028]
              - [0.560, -0.113, 0.575, -0.139, 0.254, 0.137, 0.060, 0.026]
              - [0.530, -0.123, 0.545, -0.148, 0.251, 0.133, 0.050, 0.020]
              - [0.505, -0.140, 0.520, -0.162, 0.249, 0.130, 0.020, 0.010]
            outward: 1
            blend: 4
            edge_radius: 0.011
            seam_depth:
                param: seam_depth
            stitch_offsets: [0.007, 0.0125]
    lumbar:
        use:
            asset: skin
        with:
            grid:
                expression: |
                    assets.lumbar_form.grid

    # ── SEAT ──
    # z, lower face, upper face, half width
    seat_core_form:
        use:
            asset: slab
        with:
            rows:
              - [-0.187, 0.436, 0.500, 0.250]
              - [-0.100, 0.436, 0.508, 0.254]
              - [0.050, 0.437, 0.512, 0.255]
              - [0.160, 0.439, 0.514, 0.255]
              - [0.215, 0.442, 0.514, 0.255]
              - [0.252, 0.446, 0.508, 0.254]
            upright: false
            bulge: 0.020
            corner: 8
            start_radius: 0.012
            start_corner: 0.03
            end_radius: 0.032
    seat_core:
        use:
            asset: skin
        with:
            grid:
                expression: |
                    assets.seat_core_form.grid
    seat_cloth_form:
        use:
            asset: slab
        with:
            rows:
              - [-0.174, 0.429, 0.442, 0.247]
              - [0.050, 0.431, 0.446, 0.251]
              - [0.236, 0.435, 0.450, 0.249]
            upright: false
            bulge: 0.020
            corner: 10
            start_radius: 0.002
            end_radius: 0.002
            start_corner: 0.02
    seat_cloth:
        use:
            asset: skin
        with:
            grid:
                expression: |
                    assets.seat_cloth_form.grid
    seat_cushion_form:
        use:
            asset: pillow
        with:
            rows:
              - [0.512, 0.150, 0.512, 0.118, 0.249, 0.157, 0.020, 0.016]
              - [0.530, 0.132, 0.528, 0.105, 0.252, 0.156, 0.028, 0.030]
              - [0.541, 0.100, 0.540, 0.082, 0.254, 0.154, 0.034, 0.052]
              - [0.543, 0.050, 0.547, 0.040, 0.255, 0.151, 0.036, 0.052]
              - [0.540, -0.005, 0.550, -0.009, 0.255, 0.146, 0.036, 0.054]
              - [0.537, -0.055, 0.549, -0.058, 0.254, 0.141, 0.034, 0.052]
              - [0.534, -0.100, 0.543, -0.098, 0.253, 0.136, 0.030, 0.047]
              - [0.530, -0.140, 0.531, -0.136, 0.250, 0.132, 0.024, 0.036]
              - [0.522, -0.175, 0.516, -0.160, 0.246, 0.130, 0.016, 0.018]
            outward: -1
            blend: 3
            puff_middle: 0.003
            puff_side: 0.008
            edge_radius: 0.008
            seam_depth:
                param: seam_depth
            stitch_offsets: [0.0045, 0.0105]
    seat_cushion:
        use:
            asset: skin
        with:
            grid:
                expression: |
                    assets.seat_cushion_form.grid
    seat_front_form:
        use:
            asset: pillow
        with:
            rows:
              - [0.518, 0.128, 0.520, 0.098, 0.252, 0.157, 0.012, 0.010]
              - [0.536, 0.142, 0.538, 0.116, 0.256, 0.164, 0.030, 0.013]
              - [0.548, 0.168, 0.550, 0.148, 0.259, 0.176, 0.040, 0.014]
              - [0.551, 0.204, 0.552, 0.190, 0.262, 0.189, 0.046, 0.014]
              - [0.5435, 0.238, 0.544, 0.226, 0.263, 0.194, 0.050, 0.014]
              - [0.524, 0.268, 0.527, 0.250, 0.263, 0.193, 0.052, 0.014]
              - [0.500, 0.290, 0.506, 0.264, 0.263, 0.191, 0.054, 0.014]
              - [0.471, 0.301, 0.480, 0.270, 0.262, 0.191, 0.055, 0.014]
              - [0.443, 0.297, 0.457, 0.263, 0.260, 0.193, 0.052, 0.014]
              - [0.424, 0.279, 0.441, 0.248, 0.257, 0.195, 0.036, 0.013]
              - [0.416, 0.252, 0.434, 0.230, 0.254, 0.196, 0.014, 0.010]
            outward: 1
            blend: 2.6
            puff_middle: 0.004
            seam_depth:
                param: seam_depth
            stitch_offsets: [0.012]
    seat_front:
        use:
            asset: skin
        with:
            grid:
                expression: |
                    assets.seat_front_form.grid

    # The lower welt that closes the side of the seat cushion.
    cushion_welt:
        pipe:
          - op: Sweep
            with:
                resolution: 6
                path:
                  - [0.2505, 0.512, 0.108]
                  - [0.2545, 0.505, 0.080]
                  - [0.2560, 0.501, 0.030]
                  - [0.2560, 0.4985, -0.030]
                  - [0.2550, 0.4985, -0.100]
                  - [0.2520, 0.503, -0.140]
                  - [0.2470, 0.510, -0.160]
            input:
                op: Circle
                with:
                    radius: 0.0034
                    resolution: 14
          - op: ApplyMaterial
            with:
                material:
                    asset: leather
          - op: TileMaterial
    cushion_welts:
        group:
          - asset: cushion_welt
          - op: Mirror
            with:
                normal: [1, 0, 0]
            input:
                asset: cushion_welt

    # ── SEWING ── stitches along the pillow edges and the core seams, and the zipper
    # around the lower rear edge of the back.
    core_lines:
        expression: |
            const out = (p, c, d) => { const v = [p[0] - c[0], p[1] - c[1], p[2] - c[2]], l = Math.hypot(...v); return p.map((x, k) => x + v[k] / l * d) }
            const G = [...assets.back_core_form.grid].map(r => [...r].map(p => [...p])), S = G[0].length
            const mid = r => [0, 1, 2].map(k => r.reduce((s, p) => s + p[k], 0) / S)
            // columns count from the front middle around the left side to the rear and back
            const col = (g, j, a, b) => g.filter(r => r[j][1] > a && r[j][1] < b).map(r => out(r[j], [r[j][0] * 0.9, r[j][1], mid(r)[2]], 0.0002))
            const fr = Math.round(S * 0.137), re = Math.round(S * 0.366)
            const stitches = [col(G, fr, 0.55, 0.945), col(G, S - fr, 0.55, 0.945), col(G, re, 0.592, 0.945), col(G, S - re, 0.592, 0.945)]
            const top = G[G.length - 9].slice(re, S - re + 1).map(p => [p[0], p[1], p[2] - 0.0003])
            stitches.push(top)
            const H = [...assets.seat_core_form.grid].map(r => [...r].map(p => [...p]))
            const hc = Math.round(S * 0.132)
            for (const j of [hc, S - hc]) stitches.push(H.filter(r => r[j][2] > 0.08).map(r => out(r[j], [r[j][0] * 0.9, 0.47, Math.min(r[j][2], 0.2)], 0.0004)))
            // the zipper runs in grid steps: down a column, round the corner, along a row
            const k = 5, za = S * 0.335, top0 = G.findIndex(r => r[Math.round(za)][1] > 0.587), bend = 11, turn = 7
            const on = (i, j) => {
                const a = Math.floor(i), b = Math.floor(j), t = i - a, u = j - b, m = q => q % S
                const p = [0, 1, 2].map(c => (1 - t) * ((1 - u) * G[a][m(b)][c] + u * G[a][m(b + 1)][c]) + t * ((1 - u) * G[a + 1][m(b)][c] + u * G[a + 1][m(b + 1)][c]))
                return out(p, [p[0] * 0.8, p[1] + 0.004, -0.2], 0.0003)
            }
            const half = []
            for (let i = top0; i > k + bend; i -= 0.5) half.push(on(i, za))
            for (let i = 0; i <= 16; i++) { const t = i / 16; half.push(on(k + bend * (1 - t) * (1 - t), za + turn * t * t)) }
            for (let j = za + turn + 0.5; j < S / 2; j += 0.5) half.push(on(k, j))
            return { stitches, zipper: [half.concat([on(k, S / 2)], half.map(p => [-p[0], p[1], p[2]]).reverse())] }
    stitches:
        pipe:
          - use:
                asset: thread
            with:
                lines:
                    expression: |
                        [assets.headrest_form, assets.lumbar_form, assets.seat_cushion_form, assets.seat_front_form]
                            .flatMap(f => [...f.lines]).concat([...assets.core_lines.stitches])
          - op: ApplyMaterial
            with:
                material:
                    asset: thread_black
    zipper_teeth:
        pipe:
          - use:
                asset: thread
            with:
                lines:
                    expression: |
                        assets.core_lines.zipper
                pitch: 0.0021
                length: 0.0011
                width: 0.0022
          - op: ApplyMaterial
            with:
                material:
                    asset: zipper_black
    zipper_pull:
        pipe:
          - op: RoundedBox
            with:
                size: [0.020, 0.009, 0.005]
                radius: 0.0022
                resolution: 12
          - op: Transform
            with:
                translate:
                    expression: |
                        const z = [...assets.core_lines.zipper[0]], p = [...z[z.length >> 1]]
                        return [0.012, p[1], p[2] - 0.001]
          - op: ApplyMaterial
            with:
                material:
                    asset: zipper_black
    leather_parts:
        op: ApplyMaterial
        with:
            material:
                asset: leather
        input:
            group:
              - part: back_core
                input:
                    asset: back_core
              - part: headrest
                input:
                    asset: headrest
              - part: lumbar_cushion
                input:
                    asset: lumbar
              - part: seat_core
                input:
                    asset: seat_core
              - part: seat_cushion
                input:
                    asset: seat_cushion
              - part: seat_front
                input:
                    asset: seat_front
    upholstery:
        group:
          - asset: leather_parts
          - asset: cushion_welts
          - part: seat_underside
            input:
                op: ApplyMaterial
                with:
                    material:
                        asset: base_cloth
                input:
                    asset: seat_cloth
          - toggle: stitching
            input:
                asset: stitches
          - asset: zipper_teeth
          - asset: zipper_pull

    # ── ARMS ── built for the +X side: a loop from the rear tail over the top and down
    # the front, a bolted L-shaped bracket, and a leather pad.
    # y, z, middle x, half width, half thickness
    arm_loop:
        pipe:
          - use:
                asset: skin
            with:
                grid:
                    expression: |
                        assets.limb({
                            rows: [
                                [0.6500, -0.2335, 0.2840, 0.0275, 0.0095, 2.2], [0.6740, -0.2025, 0.2850, 0.0285, 0.0100, 2.6],
                                [0.6940, -0.1740, 0.2865, 0.0290, 0.0095, 4], [0.7030, -0.1480, 0.2870, 0.0290, 0.0088, 5],
                                [0.7065, -0.0890, 0.2870, 0.0290, 0.0080, 5], [0.7050, -0.0080, 0.2870, 0.0290, 0.0076, 5],
                                [0.7025, 0.0600, 0.2870, 0.0290, 0.0077, 5], [0.6995, 0.1100, 0.2870, 0.0290, 0.0085, 5],
                                [0.6920, 0.1470, 0.2870, 0.0290, 0.0095, 5], [0.6770, 0.1690, 0.2870, 0.0290, 0.0102, 5],
                                [0.6550, 0.1820, 0.2870, 0.0288, 0.0104, 5], [0.6320, 0.1820, 0.2870, 0.0285, 0.0108, 5],
                                [0.6030, 0.1680, 0.2870, 0.0280, 0.0118, 5], [0.5590, 0.1390, 0.2865, 0.0268, 0.0128, 5],
                                [0.5130, 0.1090, 0.2855, 0.0250, 0.0128, 5], [0.4690, 0.0800, 0.2840, 0.0225, 0.0112, 5],
                            ],
                            corner: 5, start_radius: 0.004, start_sweep: 0.044, end_radius: 0.007, segments: 56,
                        }).grid
                tile: 0.03
          - op: ApplyMaterial
            with:
                material:
                    asset: nylon
    bracket_profile:
        doc: |
            Outline of the bracket as smooth curves through z, y points.
        params:
            curves:
                default: [[[0, 0], [1, 0], [0, 1]]]
        render:
            op: Polygon
            with:
                points:
                    expression: |
                        const out = []
                        for (const c of params.curves) {
                            const P = [...c].map(p => [...p]), n = P.length
                            for (let i = 0; i < n - 1; i++) for (let k = 0; k < 6; k++) {
                                const t = k / 6, q = j => P[Math.max(0, Math.min(n - 1, j))], [a, b, d, e] = [q(i - 1), q(i), q(i + 1), q(i + 2)]
                                out.push([0, 1].map(m => 0.5 * (2 * b[m] + (d[m] - a[m]) * t + (2 * a[m] - 5 * b[m] + 4 * d[m] - e[m]) * t * t + (3 * b[m] - a[m] - 3 * d[m] + e[m]) * t * t * t)))
                            }
                            out.push(P[n - 1])
                        }
                        return out
    arm_bracket:
        pipe:
          - use:
                asset: bracket_profile
            with:
                curves:
                    value:
                      - [[-0.166, 0.694], [-0.1755, 0.681], [-0.1785, 0.655], [-0.174, 0.615], [-0.166, 0.559], [-0.159, 0.524], [-0.148, 0.507], [-0.130, 0.499], [-0.080, 0.4975], [-0.029, 0.4985], [0.042, 0.504], [0.080, 0.510], [0.100, 0.518]]
                      - [[0.092, 0.480], [0.070, 0.467], [0.022, 0.461], [-0.060, 0.4575], [-0.131, 0.457], [-0.166, 0.462], [-0.189, 0.478], [-0.2015, 0.507], [-0.2075, 0.545], [-0.212, 0.575], [-0.219, 0.644]]
          - op: Extrude
            with:
                height: 0.020
          - op: Chamfer
            with:
                distance: 0.0022
          - op: Smooth
            with:
                subdivisions: 0
                minSharpAngle: 50
          - op: Transform
            with:
                rotate: [-90, -90, 0]
                translate: [0.2535, 0, 0]
          - op: ApplyMaterial
            with:
                material:
                    asset: nylon
          - op: TileMaterial
    bolt_cap:
        op: Transform
        with:
            rotate: [0, 0, -90]
        input:
            op: Revolve
            with:
                resolution: 40
            input:
                op: Polygon
                with:
                    points:
                      - [0, -0.004]
                      - [0.0118, -0.004]
                      - [0.0118, 0.0006]
                      - [0.0108, 0.0012]
                      - [0.0098, 0.0004]
                      - [0.0094, 0.0022]
                      - [0.0084, 0.0030]
                      - [0, 0.0034]
    arm_bolts:
        pipe:
          - op: Place
            with:
                positions:
                  - [0.2735, 0.643, -0.1985]
                  - [0.2735, 0.560, -0.1885]
                  - [0.2735, 0.479, -0.1130]
                  - [0.2735, 0.485, 0.0435]
            input:
                asset: bolt_cap
          - op: ApplyMaterial
            with:
                material:
                    asset: smooth_plastic
    arm_pad:
        pipe:
          - use:
                asset: skin
            with:
                grid:
                    expression: |
                        assets.limb({
                            rows: [
                                [0.6830, 0.1970, 0.287, 0.0280, 0.0115, 7], [0.6920, 0.1925, 0.287, 0.0292, 0.0122, 7],
                                [0.7060, 0.1740, 0.287, 0.0300, 0.0128, 7], [0.7170, 0.1430, 0.287, 0.0306, 0.0134, 7],
                                [0.7215, 0.0920, 0.287, 0.0310, 0.0134, 7], [0.7245, 0.0170, 0.287, 0.0310, 0.0130, 7],
                                [0.7250, -0.0590, 0.287, 0.0310, 0.0125, 7], [0.7225, -0.1300, 0.287, 0.0303, 0.0115, 7],
                                [0.7160, -0.1640, 0.287, 0.0285, 0.0100, 7], [0.7055, -0.1850, 0.287, 0.0265, 0.0085, 7],
                            ],
                            corner: 2.7, start_radius: 0.018, end_radius: 0.014, segments: 56,
                        }).grid
          - op: ApplyMaterial
            with:
                material:
                    asset: leather
    arm:
        group:
          - part: arm_frame
            input:
                group:
                  - asset: arm_loop
                  - asset: arm_bracket
                  - asset: arm_bolts
          - part: arm_pad
            input:
                asset: arm_pad
    arms:
        group:
          - asset: arm
          - op: Mirror
            with:
                normal: [1, 0, 0]
            input:
                asset: arm
    body:
        op: Transform
        with:
            scale:
                expression: |
                    [assets.dims.sx, 1, assets.dims.sz]
            translate:
                expression: |
                    [0, assets.dims.lift, 0]
        input:
            group:
              - asset: upholstery
              - asset: arms

    # ── MECHANISM ── tilt housing, side flanges, screws, tension knob and height lever.
    housing_side:
        doc: |
            A plate cut to the side outline of the housing, centered on X.
        params:
            points:
                default: [[0, 0], [1, 0], [0, 1]]
            thickness: 0.08
            bevel: 0.003
        render:
            pipe:
              - op: Polygon
                with:
                    points:
                        param: points
              - op: Extrude
                with:
                    height:
                        param: thickness
              - op: Chamfer
                with:
                    distance:
                        param: bevel
              - op: Smooth
                with:
                    subdivisions: 0
                    minSharpAngle: 50
              - op: Transform
                with:
                    rotate: [-90, -90, 0]
                    translate:
                        expression: |
                            [-params.thickness / 2, 0, 0]
    housing:
        group:
          - use:
                asset: housing_side
            with:
                points: [[0.100, 0.422], [0.094, 0.406], [0.078, 0.403], [0.068, 0.397], [0.061, 0.386], [0.054, 0.379], [0.042, 0.3755], [-0.022, 0.3735], [-0.033, 0.378], [-0.038, 0.388], [-0.050, 0.396], [-0.066, 0.400], [-0.078, 0.408], [-0.082, 0.422]]
                thickness: 0.082
                bevel: 0.005
          - op: Transform
            with:
                translate: [0, 0.4125, 0.010]
            input:
                op: RoundedBox
                with:
                    size: [0.104, 0.007, 0.215]
                    radius: 0.0025
                    resolution: 12
          - op: Place
            with:
                positions: [[-0.0475, 0, 0], [0.0475, 0, 0]]
            input:
                use:
                    asset: housing_side
                with:
                    points: [[0.085, 0.415], [0.070, 0.400], [0.050, 0.392], [0.030, 0.386], [-0.010, 0.3815], [-0.030, 0.383], [-0.045, 0.394], [-0.065, 0.401], [-0.075, 0.415]]
                    thickness: 0.004
                    bevel: 0.001
    housing_boss:
        op: Revolve
        with:
            resolution: 64
        input:
            op: Polygon
            with:
                points: [[0, 0.380], [0.034, 0.380], [0.034, 0.3735], [0.0265, 0.3700], [0.0215, 0.3630], [0.0185, 0.3560], [0.0165, 0.3525], [0.0155, 0.3505], [0.0155, 0.3435], [0.0140, 0.3425], [0, 0.3425]]
    screw:
        op: Revolve
        with:
            resolution: 24
        input:
            op: Polygon
            with:
                points: [[0, -0.004], [0.0062, -0.004], [0.0062, 0.0012], [0.0052, 0.0024], [0.0036, 0.0024], [0.0032, 0.0008], [0, 0.0008]]
    screws:
        group:
          - op: Place
            with:
                positions: [[0.0495, 0.390, 0.024], [0.0495, 0.388, -0.018]]
            input:
                op: Transform
                with:
                    rotate: [0, 0, -90]
                input:
                    asset: screw
          - op: Place
            with:
                positions: [[-0.0495, 0.390, 0.024], [-0.0495, 0.388, -0.018]]
            input:
                op: Transform
                with:
                    rotate: [0, 0, 90]
                input:
                    asset: screw
          - op: Place
            with:
                positions: [[0.042, 0.4100, 0.110], [-0.042, 0.4100, 0.110], [0.042, 0.4100, -0.090], [-0.042, 0.4100, -0.090]]
            input:
                op: Transform
                with:
                    rotate: [180, 0, 0]
                input:
                    asset: screw
    lever_rod:
        op: Sweep
        with:
            path:
                expression: |
                    // from the housing sideways, one bend, then down into the handle
                    const x = -0.2235 * assets.dims.sx, r = 0.010, p = [[-0.03, 0.389, -0.018]]
                    for (let i = 0; i <= 8; i++) { const a = i / 8 * 1.38; p.push([x + r - r - r * Math.sin(a), 0.389 - r * (1 - Math.cos(a)), -0.018 - 0.0004 * i]) }
                    p.push([x - 0.0155, 0.336, -0.026])
                    return p
        input:
            op: Circle
            with:
                radius: 0.0034
                resolution: 20
    lever_handle:
        use:
            asset: skin
        with:
            grid:
                expression: |
                    // y, middle x, half width, middle z, half thickness: a flat thumb paddle
                    const x0 = -0.2235 * assets.dims.sx + 0.2235
                    const T = [[0.3435, -0.238, 0.0050, -0.024, 0.0045], [0.3425, -0.238, 0.0080, -0.024, 0.0070], [0.3380, -0.238, 0.0084, -0.0245, 0.0075], [0.3300, -0.2385, 0.0072, -0.026, 0.0078],
                        [0.3210, -0.2395, 0.0085, -0.029, 0.0090], [0.3110, -0.2400, 0.0126, -0.033, 0.0088], [0.3000, -0.2385, 0.0148, -0.0375, 0.0074], [0.2900, -0.2370, 0.0156, -0.0410, 0.0064],
                        [0.2810, -0.2385, 0.0166, -0.0430, 0.0056], [0.2720, -0.2405, 0.0150, -0.0440, 0.0052], [0.2665, -0.2415, 0.0105, -0.0440, 0.0044], [0.2645, -0.2420, 0.0040, -0.0440, 0.0025]]
                    const cr = (a, b, c, d, t) => 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t)
                    const K = T.length, q = j => T[Math.max(0, Math.min(K - 1, j))], out = []
                    for (let i = 0; i <= (K - 1) * 4; i++) {
                        const k = Math.min(K - 2, i >> 2), t = i / 4 - k, r = T[0].map((_, c) => cr(q(k - 1)[c], q(k)[c], q(k + 1)[c], q(k + 2)[c], t)), e = 2.6
                        out.push(Array.from({ length: 32 }, (_, j) => {
                            const f = 2 * Math.PI * j / 32, c = Math.cos(f), s = Math.sin(f), g = Math.pow(Math.pow(Math.abs(c), e) + Math.pow(Math.abs(s), e), -1 / e)
                            return [x0 + r[1] + r[2] * c * g, r[0], r[3] + r[4] * s * g]
                        }))
                    }
                    return out
    knob:
        op: Transform
        with:
            rotate: [-10, 0, 0]
            translate: [0, 0.306, 0.0965]
        input:
            group:
              - op: Cylinder
                with:
                    radiusLow: 0.0232
                    radiusHigh: 0.0222
                    height: 0.110
                    anchor: [0.5, 0, 0.5]
                    resolution: 64
              - op: Chamfer
                with:
                    distance: 0.0012
                    minSharpAngle: 80
                input:
                    op: Extrude
                    with:
                        height: 0.0475
                    input:
                        op: Polygon
                        with:
                            points:
                                expression: |
                                    // raised ribs around the grip
                                    const ribs = 52, out = []
                                    for (let i = 0; i < ribs; i++) for (const [f, r] of [[0, 0.0272], [0.3, 0.0272], [0.42, 0.0282], [0.88, 0.0282]]) {
                                        const a = (i + f) / ribs * 2 * Math.PI
                                        out.push([r * Math.cos(a), r * Math.sin(a)])
                                    }
                                    return out
              - op: Cylinder
                with:
                    radiusLow: 0.0250
                    radiusHigh: 0.0262
                    height: 0.0020
                    anchor: [0.5, 1, 0.5]
                    resolution: 64
    mechanism:
        op: Transform
        with:
            translate:
                expression: |
                    [0, assets.dims.lift, 0]
        input:
            group:
              - part: tilt_mechanism
                input:
                    op: ApplyMaterial
                    with:
                        material:
                            asset: painted_steel
                    input:
                        group:
                          - asset: housing
                          - asset: housing_boss
                          - asset: screws
                          - asset: lever_rod
              - part: lever_handle
                input:
                    op: ApplyMaterial
                    with:
                        material:
                            asset: smooth_plastic
                    input:
                        asset: lever_handle
              - part: tension_knob
                input:
                    op: ApplyMaterial
                    with:
                        material:
                            asset: smooth_plastic
                    input:
                        asset: knob

    # ── LIFT ── chrome piston and a two-stage telescopic cover, radius and height pairs.
    piston:
        pipe:
          - op: Cylinder
            with:
                radiusLow: 0.0140
                height:
                    expression: |
                        0.050 + assets.dims.lift
                anchor: [0.5, 0, 0.5]
                resolution: 64
          - op: Transform
            with:
                translate: [0, 0.297, 0]
          - op: ApplyMaterial
            with:
                material:
                    asset: chrome
    lift_cover:
        pipe:
          - op: Revolve
            with:
                resolution: 96
            input:
                op: Polygon
                with:
                    points: [[0, 0.110], [0.0366, 0.110], [0.0366, 0.1275], [0.0352, 0.2300], [0.0345, 0.2312], [0.0332, 0.2312], [0.0326, 0.2285], [0.0310, 0.2285], [0.0306, 0.2330], [0.0282, 0.2335], [0.0268, 0.3235], [0.0260, 0.3245], [0.0165, 0.3245], [0.0160, 0.3180], [0, 0.3180]]
          - op: Smooth
            with:
                subdivisions: 0
                minSharpAngle: 30
          - op: ApplyMaterial
            with:
                material:
                    asset: smooth_plastic

    # ── BASE ── tapered legs with a rounded top edge around a flared hub.
    base_leg:
        use:
            asset: skin
        with:
            grid:
                expression: |
                    // top and lower edge of the leg against its distance from the lift
                    const R = assets.dims.stem, tip = R + 0.0205
                    const rows = [[0.012, 0.1180, 0.0560, 0.0225], [0.045, 0.1165, 0.0570, 0.0225], [0.35, 0.1095, 0.0585, 0.0212], [0.65, 0.1025, 0.0590, 0.0200], [0.92, 0.0955, 0.0590, 0.0190], [1, 0.0930, 0.0590, 0.0188]]
                        .map(([t, a, b, w], i) => [(a + b) / 2, i < 2 ? t : 0.045 + (tip - 0.045) * (t - 0) , 0, w, (a - b) / 2])
                    return assets.limb({ rows, corner: 4, taper: 0.30, start_radius: 0.001, end_radius: 0.016, flat_base: true, segments: 56, steps: 8 }).grid
            tile: 0.03
    base_hub:
        op: Revolve
        with:
            resolution: 96
        input:
            op: Polygon
            with:
                points: [[0, 0.1285], [0.0372, 0.1285], [0.0382, 0.1270], [0.0400, 0.1225], [0.0430, 0.1180], [0.0462, 0.1140], [0.0480, 0.1080], [0.0486, 0.1000], [0.0480, 0.0640], [0.0460, 0.0585], [0.0420, 0.0565], [0.0200, 0.0565], [0.0195, 0.0465], [0.0180, 0.0455], [0, 0.0455]]
    base:
        pipe:
          - group:
              - expression: |
                    return Group(Array.from({ length: params.base_arms }, (_, i) =>
                        Transform({ input: assets.base_leg, rotate: [0, params.base_yaw + 360 * i / params.base_arms, 0] })))
                produces: MESHES
              - op: TileMaterial
                input:
                    op: ApplyMaterial
                    with:
                        material:
                            asset: nylon
                    input:
                        op: Smooth
                        with:
                            subdivisions: 0
                            minSharpAngle: 40
                        input:
                            asset: base_hub
          - op: ApplyMaterial
            with:
                material:
                    asset: nylon

    # ── CASTERS ── a stem socket and fender around two domed wheels that trail toward -Z.
    wheel:
        op: Transform
        with:
            rotate: [0, 0, -90]
        input:
            op: Revolve
            with:
                resolution: 64
            input:
                op: Polygon
                with:
                    points:
                        expression: |
                            // radius against distance from the middle of the caster
                            const r = params.wheel_radius
                            return [[0, 0.0045], [r - 0.002, 0.0045], [r, 0.0062], [r, 0.0160], [r - 0.0012, 0.0180], [r - 0.004, 0.0200], [r * 0.62, 0.0222], [r * 0.3, 0.0232], [0, 0.0235]]
    fender:
        op: TrimByPlane
        with:
            normal: [0, 0.94, -0.34]
            originOffset: 0.024
        input:
            op: Transform
            with:
                rotate: [0, 0, -90]
                translate:
                    expression: |
                        [0, params.wheel_radius, -0.021]
            input:
                op: Cylinder
                with:
                    radiusLow:
                        expression: |
                            params.wheel_radius + 0.0014
                    height: 0.0345
                    resolution: 64
    caster:
        op: ApplyMaterial
        with:
            material:
                asset: caster_plastic
        input:
            op: Smooth
            with:
                subdivisions: 0
                minSharpAngle: 35
            input:
                group:
                  - op: Place
                    with:
                        positions:
                            expression: |
                                [[0, params.wheel_radius, -0.021]]
                    input:
                        group:
                          - asset: wheel
                          - op: Mirror
                            with:
                                normal: [1, 0, 0]
                            input:
                                asset: wheel
                          - op: Transform
                            with:
                                rotate: [0, 0, 90]
                            input:
                                op: Cylinder
                                with:
                                    radiusLow: 0.006
                                    height: 0.016
                                    resolution: 24
                  - asset: fender
                  - op: Revolve
                    with:
                        resolution: 64
                    input:
                        op: Polygon
                        with:
                            points: [[0, 0.0130], [0.0110, 0.0130], [0.0150, 0.0160], [0.0176, 0.0215], [0.0184, 0.0280], [0.0186, 0.0530], [0.0180, 0.0545], [0.0150, 0.0550], [0.0110, 0.0550], [0.0110, 0.0600], [0, 0.0600]]
    casters:
        op: Place
        with:
            positions:
                expression: |
                    Array.from({ length: params.base_arms }, (_, i) => {
                        const a = (params.base_yaw + 360 * i / params.base_arms) * Math.PI / 180
                        return [assets.dims.stem * Math.sin(a), 0, assets.dims.stem * Math.cos(a)]
                    })
        input:
            part: caster
            input:
                op: Transform
                with:
                    rotate:
                        expression: |
                            [0, params.caster_yaw, 0]
                input:
                    asset: caster
render:
    group:
      - asset: body
      - asset: mechanism
      - part: gas_lift
        input:
            group:
              - asset: piston
              - asset: lift_cover
      - part: star_base
        input:
            asset: base
      - asset: casters
