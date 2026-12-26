moon: "1.0"
doc: |
    Drive-side housing of a car alternator, a single aluminium casting: a drum with a stepped open
    end, an end wall with ribs, cooling windows and ring bosses, a bearing hub, two square terminal
    sockets, a sunken terminal pocket, a mounting ear and three flange lugs.
    All dimensions are in millimetres, the last step scales the part to meters. Y is up.
params:
    center_x:
        default: -0.5
        doc: X of the housing axis.
        unit: mm
        category: Placement
    center_z:
        default: 21.7
        doc: Z of the housing axis.
        unit: mm
        category: Placement
    wall_radius:
        default: 65.3
        doc: Outer radius of the drum wall at mid height.
        unit: mm
        category: Drum
        min: 63.5
        max: 66.5
        step: 0.05
    flange_radius:
        default: 68.8
        doc: Outer radius of the lower flange.
        unit: mm
        category: Drum
        min: 67.5
        max: 70
        step: 0.05
    rear_radius:
        default: 69.6
        doc: Outer radius of the thick wall under the mounting ear.
        unit: mm
        category: Drum
        min: 68
        max: 71
        step: 0.05
    bore_radius:
        default: 61.6
        doc: Inner radius of the drum at mid height.
        unit: mm
        category: Drum
        min: 59
        max: 62.5
        step: 0.05
    rear_bore_radius:
        default: 64.7
        doc: Inner radius under the mounting ear.
        unit: mm
        category: Drum
        min: 63
        max: 66
        step: 0.05
    register_radius:
        default: 66.4
        doc: Radius of the machined register at the open end.
        unit: mm
        category: Drum
        min: 65
        max: 67
        step: 0.05
    rear_register_radius:
        default: 67.2
        doc: Radius of the register under the ear.
        unit: mm
        category: Drum
        min: 66
        max: 68
        step: 0.05
    rim_y:
        default: -14.73
        doc: Height of the open rim at Z = 0.
        unit: mm
        category: Drum
        min: -20
        max: -9
        step: 0.05
    rim_tilt:
        default: 0.54
        doc: Tilt of the rim plane about X, as measured on the part.
        unit: deg
        category: Drum
        min: -1
        max: 1
        step: 0.05
    floor_y:
        default: 43.5
        doc: Top of the end wall.
        unit: mm
        category: End wall
        min: 42.5
        max: 44.5
        step: 0.05
    ceiling_y:
        default: 39.5
        doc: Underside of the end wall.
        unit: mm
        category: End wall
        min: 37.5
        max: 41
        step: 0.05
    rib_y:
        default: 47.4
        doc: Top of the ribs, ring bosses and ear.
        unit: mm
        category: End wall
        min: 46.8
        max: 49
        step: 0.05
    pocket_y:
        default: 30.4
        doc: Floor of the terminal pocket.
        unit: mm
        category: End wall
        min: 28.5
        max: 33
        step: 0.05
    pocket_under_y:
        default: 26.1
        doc: Underside of the terminal pocket.
        unit: mm
        category: End wall
        min: 24
        max: 27.5
        step: 0.05
    hub_radius:
        default: 21.6
        doc: Radius of the bearing hub.
        unit: mm
        category: Hub
        min: 20
        max: 22.5
        step: 0.05
    hub_y:
        default: 58.3
        doc: Top of the bearing hub.
        unit: mm
        category: Hub
        min: 56
        max: 62
        step: 0.05
    bearing_radius:
        default: 15.5
        doc: Radius of the bearing seat.
        unit: mm
        category: Hub
        min: 13
        max: 17
        step: 0.05
    socket_y:
        default: 50.4
        doc: Top of the square terminal sockets.
        unit: mm
        category: Sockets
        min: 48
        max: 55
        step: 0.05
    ear_under_y:
        default: 35.4
        doc: Underside of the mounting ear.
        unit: mm
        category: Ear
        min: 33
        max: 38
        step: 0.05
    ear_hole_radius:
        default: 5.0
        doc: Radius of the mounting hole.
        unit: mm
        category: Ear
        min: 3.5
        max: 6.5
        step: 0.05
    lug_y:
        default: 5.3
        doc: Top of the three flange lugs.
        unit: mm
        category: Lugs
        min: 2
        max: 8
        step: 0.05
    lug_hole_radius:
        default: 2.6
        doc: Radius of the lug screw holes.
        unit: mm
        category: Lugs
        min: 1.5
        max: 3.5
        step: 0.05
    cast_color:
        default: [0.60, 0.605, 0.61]
        doc: Linear colour of the raw cast aluminium.
        kind: color
        category: Finish
    texture_size:
        default: 0.05
        doc: Edge length of the repeating cast-skin texture.
        unit: m
        category: Finish
        min: 0.02
        max: 0.2
    crease_angle:
        default: 32
        doc: Edges sharper than this stay sharp in the shading.
        unit: deg
        category: Quality
        min: 10
        max: 80
    segments:
        default: 72
        doc: Segments per full circle on small features. The drum uses three times as many.
        category: Quality
        min: 24
        max: 128
        step: 8
assets:

    # ── MATERIALS: textures are computed here, a tileable sum of plane waves with random phases ──
    skin:
        doc: |
            Tileable relief of the cast skin as [height, slope x, slope z], unit variance.
        params:
            size: 384
            waves: 90
            low: 14
            high: 75
            seed: 11
        assets:
            random:
                op: RandomNormal
                with:
                    shape: [270, 3]
                    seed:
                        param: seed
        render:
            expression: |
                const [v, u] = Coords({ shape: [params.size, params.size] })
                const step = 2 * Math.PI / params.size
                let h = Zeros({ shape: [params.size, params.size] })
                let hx = h, hy = h
                for (let i = 0; i < params.waves; i++) {
                    const r = assets.random[i]
                    const angle = r[0] * 2.5
                    const f = params.low + (params.high - params.low) * ((i + 0.5) / params.waves) ** 1.5
                    const kx = Math.round(f * Math.cos(angle)), ky = Math.round(f * Math.sin(angle))
                    const phase = (u * kx + v * ky) * step + r[1] * 3
                    const amp = Math.sqrt(2 / params.waves)
                    h = h + Sin(phase) * amp
                    const c = Cos(phase) * amp
                    hx = hx + c * (kx / params.high)
                    hy = hy + c * (ky / params.high)
                }
                return { h, hx, hy }
    skin_field:
        use:
            asset: skin
    cast_color_map:
        expression: |
            const shade = Clamp({ input: assets.skin_field.h * 0.03 + 1, min: 0.8, max: 1.15 })
            const c = params.cast_color
            return Image({ input: StackAxis({ input: [shade * c[0], shade * c[1], shade * c[2]], axis: 2 }), transfer: "srgb" })
        produces: IMAGE
    cast_roughness_map:
        expression: |
            return Image(Clamp({ input: assets.skin_field.h * -0.04 + 0.56, min: 0.4, max: 0.75 }))
        produces: IMAGE
    cast_metallic_map:
        expression: |
            return Image(Fill({ value: 0.9, shape: [assets.skin_field.h.shape[0], assets.skin_field.h.shape[1]] }))
        produces: IMAGE
    cast_normal_map:
        expression: |
            const x = assets.skin_field.hx * -0.07, y = assets.skin_field.hy * 0.07
            const l = Sqrt(x * x + y * y + 1)
            return Image(StackAxis({ input: [x / l * 0.5 + 0.5, y / l * 0.5 + 0.5, 0.5 / l + 0.5], axis: 2 }))
        produces: IMAGE
    cast:
        op: Material
        with:
            name: Cast aluminium
            color:
                asset: cast_color_map
            roughness:
                asset: cast_roughness_map
            metallic:
                asset: cast_metallic_map
            normal:
                asset: cast_normal_map
            textureSizeInMeters:
                param: texture_size
            density: 2700
    machined:
        op: Material
        with:
            name: Machined aluminium
            color: [0.74, 0.745, 0.75]
            roughness: 0.3
            metallic: 1
            density: 2700

    # ── DRUM: outer solid, thick wall under the ear, inner cavity ──
    drum:
        pipe:
          - op: Polygon
            with:
                points:
                    expression: |
                        const R = params.wall_radius, F = params.flange_radius, y = params.floor_y, r = 3.5
                        const arc = [0, 15, 30, 45, 60, 75, 90].map(a => a * Math.PI / 180)
                            .map(a => [R - 0.25 - r + r * Math.cos(a), y - r + r * Math.sin(a)])
                        return [[0, -20], [F, -20], [F, -3.6], [R + 0.25, 0], ...arc, [0, y]]
          - op: Revolve
            with:
                resolution:
                    expression: |
                        params.segments * 3
          - op: Transform
            with:
                translate:
                    expression: |
                        [params.center_x, 0, params.center_z]
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    rear_drum:
        pipe:
          - op: Polygon
            with:
                points:
                    expression: |
                        const R = params.rear_radius
                        return [[0, -20], [R - 0.2, -20], [R + 0.2, params.ear_under_y + 0.2], [0, params.ear_under_y + 0.2]]
          - op: Revolve
            with:
                resolution:
                    expression: |
                        params.segments * 3
          - op: Transform
            with:
                translate:
                    expression: |
                        [params.center_x, 0, params.center_z]
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    rear_sector:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [55.9, -18, 1.5]
                  - [53.5, -9, 0]
                  - [-53.5, -9, 0]
                  - [-55.4, -19.2, 1.5]
                  - [-51, -26.1, 0]
                  - [-80, -50, 0]
                  - [0, -95, 0]
                  - [80, -50, 0]
                  - [51.7, -24.3, 0]
                y0: -20
                y1: 45
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    rear_wall:
        op: Intersection
        input:
            items:
              - asset: rear_drum
              - asset: rear_sector
    bore:
        pipe:
          - op: Polygon
            with:
                points:
                    expression: |
                        const R = params.bore_radius, y = params.ceiling_y
                        return [[0, -25], [R + 1, -25], [R + 1, -4.7], [R + 0.2, -4.7], [R - 0.25, y - 1], [R - 1.25, y], [0, y]]
          - op: Revolve
            with:
                resolution:
                    expression: |
                        params.segments * 3
          - op: Transform
            with:
                translate:
                    expression: |
                        [params.center_x, 0, params.center_z]
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    rear_bore_full:
        pipe:
          - op: Polygon
            with:
                points:
                    expression: |
                        const R = params.rear_bore_radius, y = params.ceiling_y
                        return [[0, -25], [R + 0.5, -25], [R - 0.55, y - 1], [R - 1.55, y], [0, y]]
          - op: Revolve
            with:
                resolution:
                    expression: |
                        params.segments * 3
          - op: Transform
            with:
                translate:
                    expression: |
                        [params.center_x, 0, params.center_z]
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    rear_bore_sector:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [46.8, -15, 0]
                  - [46.8, -90, 0]
                  - [-46.1, -90, 0]
                  - [-46.1, -15, 0]
                y0: -30
                y1: 60
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    rear_bore:
        op: Intersection
        input:
            items:
              - asset: rear_bore_full
              - asset: rear_bore_sector
    register_full:
        pipe:
          - op: Polygon
            with:
                points:
                    expression: |
                        const R = params.register_radius
                        return [[0, -25], [R, -25], [R, -4.6], [params.bore_radius + 0.15, 0], [0, 0]]
          - op: Revolve
            with:
                resolution:
                    expression: |
                        params.segments * 3
          - op: Transform
            with:
                translate:
                    expression: |
                        [params.center_x, 0, params.center_z]
          - op: ApplyMaterial
            with:
                material:
                    asset: machined
    register_sectors:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                    expression: |
                        const [cx, cz] = [params.center_x, params.center_z]
                        const at = a => [cx + 90 * Math.cos(a * Math.PI / 180), cz + 90 * Math.sin(a * Math.PI / 180), 0]
                        return [[cx, cz, 0], at(-16.3), at(20), at(77.8), [cx, cz + 1, 0], at(104.8), at(150), at(198.6)]
                y0: -30
                y1: 5
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: machined
    # The register is interrupted at the three lugs, which leaves locating tabs.
    register:
        op: Intersection
        input:
            items:
              - asset: register_full
              - asset: register_sectors
    rear_register_full:
        pipe:
          - op: Polygon
            with:
                points:
                    expression: |
                        const R = params.rear_register_radius
                        return [[0, -25], [R + 0.1, -25], [R - 0.1, -3.9], [params.rear_bore_radius + 0.4, -2.2], [0, -2.2]]
          - op: Revolve
            with:
                resolution:
                    expression: |
                        params.segments * 3
          - op: Transform
            with:
                translate:
                    expression: |
                        [params.center_x, 0, params.center_z]
          - op: ApplyMaterial
            with:
                material:
                    asset: machined
    rear_register_sector:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [48, -10, 0]
                  - [48, -90, 0]
                  - [-47.4, -90, 0]
                  - [-47.4, -10, 0]
                y0: -30
                y1: 5
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: machined
    rear_register:
        op: Intersection
        input:
            items:
              - asset: rear_register_full
              - asset: rear_register_sector

    # ── MOUNTING EAR: plate with diagonal and centre ribs, left standing by two recesses ──
    ear_plate:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [1.64, -84.86, 13.7]
                  - [49.1, -25.6, 2]
                  - [54.9, -18.6, 1.5]
                  - [54.6, -14.6, 1.2]
                  - [57, -8.8, 1.2]
                  - [48.7, -2.9, 3]
                  - [20.9, 12.2, 0]
                  - [-21, 12.2, 0]
                  - [-48.4, -5.4, 3]
                  - [-56.6, -11, 1.2]
                  - [-54.2, -15.6, 1.2]
                  - [-54.6, -19.6, 2]
                y0:
                    expression: |
                        params.ear_under_y
                y1:
                    param: rib_y
                bottom_round: -0.6
                top_round: -0.8
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    ear_recess_right:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                    expression: |
                        const [cx, cz] = [params.center_x, params.center_z]
                        const at = a => [cx + 62.8 * Math.cos(a * Math.PI / 180), cz + 62.8 * Math.sin(a * Math.PI / 180), 0]
                        const arc = [-82, -78, -74, -70, -66, -62, -58, -54, -50, -46, -42, -38].map(at)
                        return [[3.6, 4, 0], [3.6, -41, 2.4], ...arc, [52.2, -10.5, 2.4], [46, -7, 0], [30.1, 2.1, 0], [15, 10, 0]]
                y0:
                    expression: |
                        params.floor_y - 0.02
                y1:
                    param: rib_y
                above: 5
                bottom_round: -1.6
                top_round: 1.2
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    ear_recess_left:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                    expression: |
                        const [cx, cz] = [params.center_x, params.center_z]
                        const at = a => [cx + 62.9 * Math.cos(a * Math.PI / 180), cz + 62.9 * Math.sin(a * Math.PI / 180), 0]
                        const arc = [-98, -102, -106, -110, -114, -118, -122, -126, -130, -134, -138, -142].map(at)
                        return [[-2.6, 4, 0], [-2.6, -41, 2.4], ...arc, [-51.8, -10.8, 2.4], [-45.1, -7.6, 0], [-29.4, 1.6, 0], [-15, 10, 0]]
                y0:
                    expression: |
                        params.floor_y - 0.02
                y1:
                    param: rib_y
                above: 5
                bottom_round: -1.6
                top_round: 1.2
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    ear_boss:
        pipe:
          - use:
                import: ./prism.moon
            with:
                circle: [1.3, -63.6, 12.7]
                y0:
                    expression: |
                        params.rib_y
                y1:
                    expression: |
                        params.rib_y + 0.6
                below: 1
                bottom_round: 0.3
                top_round: -0.2
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    ear_pit_right:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [14.6, -58.8, 2.6]
                  - [8.6, -49.4, 2.2]
                  - [21.4, -46.2, 2.2]
                  - [19.6, -54, 4]
                y0:
                    expression: |
                        params.floor_y - 0.1
                y1:
                    param: rib_y
                above: 5
                bottom_round: -1.2
                top_round: 0.8
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    ear_pit_left:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [-12.6, -59.2, 2.6]
                  - [-19.8, -52.2, 3]
                  - [-17.9, -47.2, 2.2]
                  - [-7.7, -48.9, 2]
                  - [-9.4, -55, 3]
                y0:
                    expression: |
                        params.floor_y - 0.1
                y1:
                    param: rib_y
                above: 5
                bottom_round: -1.2
                top_round: 0.8
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    ear_face_top:
        pipe:
          - use:
                import: ./prism.moon
            with:
                circle: [1.3, -63.6, 7.6]
                y0:
                    expression: |
                        params.rib_y + 0.5
                y1: 70
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: machined
    ear_face_under:
        pipe:
          - use:
                import: ./prism.moon
            with:
                circle: [1.3, -63.6, 7.6]
                y0: 20
                y1:
                    expression: |
                        params.ear_under_y + 0.4
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: machined
    ear_hole:
        pipe:
          - use:
                import: ./prism.moon
            with:
                circle:
                    expression: |
                        [1.3, -63.6, params.ear_hole_radius]
                y0: 20
                y1: 70
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: machined

    # ── UNDERSIDE: terminal pocket floor, socket box, bosses, brush-lead clips and nut trap ──
    pocket_floor:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [-12.7, 39.7, 2]
                  - [16.2, 40, 4]
                  - [41, 67.6, 1]
                  - [62, 92, 0]
                  - [-46, 104, 0]
                  - [-31.6, 76.8, 1]
                  - [-23.2, 59.7, 2]
                  - [-13, 57, 0]
                y0:
                    param: pocket_under_y
                y1:
                    expression: |
                        params.floor_y - 1
                bottom_round: -0.9
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    socket_box:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [-72, 9.6, 0]
                  - [-43.2, 9.8, 2.4]
                  - [-43.4, 30.8, 2.4]
                  - [-72, 30.8, 0]
                y0:
                    expression: |
                        params.pocket_under_y + 0.2
                y1:
                    expression: |
                        params.floor_y - 1
                bottom_round: -0.9
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    drum_core:
        pipe:
          - op: Polygon
            with:
                points:
                    expression: |
                        return [[0, -20], [params.wall_radius - 2, -20], [params.wall_radius - 2, 60], [0, 60]]
          - op: Revolve
            with:
                resolution:
                    expression: |
                        params.segments * 3
          - op: Transform
            with:
                translate:
                    expression: |
                        [params.center_x, 0, params.center_z]
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    under_pads:
        op: Union
        input:
            items:
              - asset: pocket_floor
              - asset: socket_box
    under_blocks:
        op: Intersection
        input:
            items:
              - asset: under_pads
              - asset: drum_core
    pad_left:
        pipe:
          - use:
                import: ./prism.moon
            with:
                circle: [-39.1, -2, 9]
                y0: 38.8
                y1:
                    expression: |
                        params.floor_y - 1
                bottom_round: -0.6
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    pad_right:
        pipe:
          - use:
                import: ./prism.moon
            with:
                circle: [38.7, -0.2, 9]
                y0: 38.8
                y1:
                    expression: |
                        params.floor_y - 1
                bottom_round: -0.6
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    pad_top:
        pipe:
          - use:
                import: ./prism.moon
            with:
                circle: [0.4, -23.6, 7.4]
                y0: 36
                y1:
                    expression: |
                        params.floor_y - 1
                bottom_round: -1.2
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    pad_side:
        pipe:
          - use:
                import: ./prism.moon
            with:
                circle: [50.2, 22.3, 7.5]
                y0: 35.8
                y1:
                    expression: |
                        params.floor_y - 1
                bottom_round: -1.2
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    nut_plate:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [-12.5, 38.3, 1]
                  - [-20.4, 40.8, 1]
                  - [-23, 37.6, 1]
                  - [-26.9, 39.4, 1]
                  - [-25.4, 43.2, 1]
                  - [-31.4, 46.2, 1]
                  - [-30.7, 53.4, 1]
                  - [-22.6, 58.8, 1]
                  - [-12.5, 58.8, 0]
                y0: 35.5
                y1:
                    expression: |
                        params.floor_y - 1
                bottom_round: -0.5
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    nut_pad:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [-17.5, 42.8, 0.8]
                  - [-12.5, 42.6, 0]
                  - [-12.5, 57, 0]
                  - [-22.6, 58.5, 1]
                  - [-30.6, 53.4, 1]
                  - [-30.6, 49.8, 1]
                  - [-25, 49.3, 0]
                y0: 34.4
                y1:
                    expression: |
                        params.floor_y - 1
                bottom_round: -0.4
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    nut_step:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [-26.7, 44, 0.8]
                  - [-19.4, 40.3, 0.8]
                  - [-17.3, 43, 0.8]
                  - [-19.5, 44.6, 0]
                  - [-21.5, 46.4, 0]
                  - [-25.3, 47.6, 0.8]
                y0: 32.3
                y1:
                    expression: |
                        params.floor_y - 1
                bottom_round: -0.4
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    nut_ring:
        pipe:
          - use:
                import: ./prism.moon
            with:
                circle: [-19.4, 52, 7]
                y0: 28.1
                y1:
                    expression: |
                        params.floor_y - 1
                bottom_round: -0.6
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    nut_ring_gap:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [-30, 49.3, 0]
                  - [-22.6, 49.3, 0]
                  - [-23.4, 54.2, 0]
                  - [-30, 54.2, 0]
                y0: 20
                y1: 34.5
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    nut_boss:
        op: Difference
        input:
            items:
              - asset: nut_ring
              - asset: nut_ring_gap
    nut_trap:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                    expression: |
                        return [0, 1, 2, 3, 4, 5].map(i => [-19.4 + 4.8 * Math.cos(i * Math.PI / 3), 52 + 4.8 * Math.sin(i * Math.PI / 3), 0.4])
                y0: 15
                y1: 35.1
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: machined
    clip_left:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [-12.9, 40.5, 1]
                  - [-9.2, 40.5, 1]
                  - [-9.2, 60.6, 1]
                  - [-12.9, 60.6, 1]
                y0: 22.5
                y1:
                    expression: |
                        params.pocket_under_y + 1
                bottom_round: -0.5
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    clip_left_step:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [-12.8, 45, 0.8]
                  - [-9.3, 45, 0.8]
                  - [-9.3, 56, 0.8]
                  - [-12.8, 56, 0.8]
                y0: 19.7
                y1:
                    expression: |
                        params.pocket_under_y + 1
                bottom_round: -0.4
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    clip_left_tab:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [-10, 48, 0.8]
                  - [-5, 48, 0.8]
                  - [-5, 53.2, 0.8]
                  - [-10, 53.2, 0.8]
                y0: 22.4
                y1:
                    expression: |
                        params.pocket_under_y + 1
                bottom_round: -0.5
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    clip_right:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [6.7, 40.5, 1]
                  - [10.2, 40.5, 1]
                  - [10.2, 61.2, 1]
                  - [6.7, 61.2, 1]
                y0: 22.6
                y1:
                    expression: |
                        params.pocket_under_y + 1
                bottom_round: -0.5
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    clip_right_step:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [6.8, 45.4, 0.8]
                  - [10.1, 45.4, 0.8]
                  - [10.1, 56, 0.8]
                  - [6.8, 56, 0.8]
                y0: 19.1
                y1:
                    expression: |
                        params.pocket_under_y + 1
                bottom_round: -0.4
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    clip_right_tab:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [2.4, 48.3, 0.8]
                  - [7.5, 48.3, 0.8]
                  - [7.5, 53.4, 0.8]
                  - [2.4, 53.4, 0.8]
                y0: 22.3
                y1:
                    expression: |
                        params.pocket_under_y + 1
                bottom_round: -0.5
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    clip_slant:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [-40.6, 30.2, 1]
                  - [-23.6, 20.7, 1.2]
                  - [-21.8, 23.3, 1.2]
                  - [-38.9, 32.4, 1]
                y0: 35.5
                y1:
                    expression: |
                        params.ceiling_y + 1
                bottom_round: -0.4
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    clip_slant_step:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [-35.6, 27.7, 0.7]
                  - [-27, 23.1, 0.7]
                  - [-25.6, 25.4, 0.7]
                  - [-34.3, 30, 0.7]
                y0: 32.3
                y1:
                    expression: |
                        params.ceiling_y + 1
                bottom_round: -0.4
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    clip_slant_tab:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [-33.5, 28.5, 0.7]
                  - [-28.4, 25.9, 0.7]
                  - [-26.2, 30.3, 0.8]
                  - [-31, 32.9, 0.8]
                y0: 35.5
                y1:
                    expression: |
                        params.ceiling_y + 1
                bottom_round: -0.4
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast

    # ── TERMINAL POCKET: sunken floor cut from above, beside the hub ──
    pocket:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [-0.8, 43.1, 0]
                  - [15.3, 43.3, 3.5]
                  - [41.6, 72.3, 1.5]
                  - [60, 86, 0]
                  - [20, 100, 0]
                  - [-41, 102, 0]
                  - [-29.8, 79, 1.5]
                  - [-21, 62.1, 4]
                  - [-13.2, 61.1, 2]
                  - [-13.2, 70, 0]
                  - [-0.8, 70, 0]
                y0:
                    param: pocket_y
                y1:
                    param: floor_y
                above: 1
                bottom_round: -1
                top_round: 0.6
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    hub_side_cut:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [-9, 43.2, 0]
                  - [20, 43.3, 0]
                  - [20, 60, 0]
                  - [-9, 60, 0]
                y0:
                    expression: |
                        params.pocket_y - 1
                y1:
                    expression: |
                        params.socket_y - 0.4
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    pocket_small:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [-4.3, 45.2, 2]
                  - [-3, 46, 1]
                  - [-3, 61.9, 3]
                  - [-8.5, 62.3, 2.5]
                  - [-11.9, 60.4, 2]
                  - [-9.2, 54.5, 4]
                  - [-8.6, 47.4, 3]
                y0:
                    param: pocket_y
                y1:
                    param: floor_y
                above: 1
                bottom_round: -0.9
                top_round: 0.6
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    pocket_pad:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [6, 62.2, 0]
                  - [11.4, 61.8, 2]
                  - [13.9, 54, 6]
                  - [20.4, 50.2, 3]
                  - [27.5, 50.2, 0]
                  - [39, 63, 0]
                  - [31.2, 63.3, 2]
                  - [27.5, 69.2, 4]
                  - [23.6, 70.2, 2]
                  - [23, 79.7, 5.6]
                  - [12.2, 79.2, 1.5]
                  - [10, 80.6, 0]
                  - [6, 80.6, 0]
                y0:
                    param: pocket_y
                y1:
                    expression: |
                        params.pocket_y + 4
                below: 2
                bottom_round: 0.6
                top_round: -0.9
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    pocket_pad_limit:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [-5, 43.2, 0]
                  - [15.3, 43.2, 3.5]
                  - [41.8, 72.4, 0]
                  - [20, 90, 0]
                  - [-5, 90, 0]
                y0: 20
                y1: 60
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    pocket_step:
        op: Intersection
        input:
            items:
              - asset: pocket_pad
              - asset: pocket_pad_limit

    # ── SOCKETS, RIBS AND RING BOSSES on top of the end wall ──
    socket_left:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [-65.4, 8.5, 4.6]
                  - [-40.9, 8.7, 4.4]
                  - [-41, 16, 1.5]
                  - [-37.5, 17, 3.2]
                  - [-37.5, 24.8, 3.2]
                  - [-41.1, 26, 1.5]
                  - [-41.2, 32.5, 4.4]
                  - [-65.4, 32.6, 4.6]
                y0:
                    param: floor_y
                y1:
                    param: socket_y
                below: 3.4
                top_round: -0.9
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    socket_left_root:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [-65.4, 8.5, 4.6]
                  - [-40.9, 8.7, 4.4]
                  - [-41, 16, 1.5]
                  - [-37.5, 17, 3.2]
                  - [-37.5, 24.8, 3.2]
                  - [-41.1, 26, 1.5]
                  - [-41.2, 32.5, 4.4]
                  - [-65.4, 32.6, 4.6]
                y0:
                    param: floor_y
                y1:
                    expression: |
                        params.floor_y + 3
                below: 3.5
                bottom_round: 1.4
                top_round: 0
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    socket_front:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [-13.3, 61.9, 4.8]
                  - [10.4, 61.9, 4.8]
                  - [10.3, 86.4, 4.8]
                  - [-13.5, 86.4, 4.8]
                y0:
                    param: pocket_y
                y1:
                    param: socket_y
                below: 2
                bottom_round: 0.8
                top_round: -0.9
                draft: 0.01
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    socket_rib:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [-6, 42.9, 0]
                  - [-2.9, 46.5, 3]
                  - [-2.9, 59.3, 3]
                  - [-8, 63, 0]
                  - [5.5, 63, 0]
                  - [0.6, 59.3, 3]
                  - [0.6, 46.5, 3]
                  - [3.6, 42.9, 0]
                y0:
                    param: pocket_y
                y1:
                    expression: |
                        params.socket_y - 0.1
                below: 2
                bottom_round: 0.9
                top_round: -1.2
                draft: 0.065
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    rib_front_right:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [14.7, 33.6, 0]
                  - [45.9, 65.3, 2.38]
                  - [42.5, 68.7, 2.38]
                  - [11.3, 37, 0]
                y0:
                    param: floor_y
                y1:
                    param: rib_y
                below: 3.4
                top_round: -1.9
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    rib_front_right_root:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [14.7, 33.6, 0]
                  - [44.2, 63.6, 2.38]
                  - [40.8, 67, 2.38]
                  - [11.3, 37, 0]
                y0:
                    param: floor_y
                y1:
                    expression: |
                        params.floor_y + 3
                below: 1
                bottom_round: 1.8
                top_round: 0
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    rib_front_left:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [-17, 27.8, 0]
                  - [-58.1, 49.4, 2.1]
                  - [-56.1, 53.2, 2.1]
                  - [-15, 31.7, 0]
                y0:
                    param: floor_y
                y1:
                    param: rib_y
                below: 3.4
                top_round: -1.8
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    rib_front_left_root:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [-17, 27.8, 0]
                  - [-55.4, 48, 2.1]
                  - [-53.4, 51.8, 2.1]
                  - [-15, 31.7, 0]
                y0:
                    param: floor_y
                y1:
                    expression: |
                        params.floor_y + 3
                below: 1
                bottom_round: 1.8
                top_round: 0
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    rib_side:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [16, 20, 0]
                  - [63.9, 20, 1.6]
                  - [63.9, 25.1, 1.6]
                  - [16, 25.1, 0]
                y0:
                    param: floor_y
                y1:
                    expression: |
                        params.floor_y + 1.9
                below: 3.4
                bottom_round: 0.9
                top_round: -1
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    ring_left:
        pipe:
          - use:
                import: ./prism.moon
            with:
                circle: [-39.1, -2, 9.05]
                y0:
                    param: floor_y
                y1:
                    param: rib_y
                below: 1
                bottom_round: 1.5
                top_round: -0.9
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    ring_right:
        pipe:
          - use:
                import: ./prism.moon
            with:
                circle: [38.8, -0.1, 9.05]
                y0:
                    param: floor_y
                y1:
                    param: rib_y
                below: 1
                bottom_round: 1.5
                top_round: -0.9
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    ring_side:
        pipe:
          - use:
                import: ./prism.moon
            with:
                circle: [50.3, 22.3, 9]
                y0:
                    param: floor_y
                y1:
                    param: rib_y
                below: 1
                bottom_round: 1.5
                top_round: -0.9
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    ring_front:
        pipe:
          - use:
                import: ./prism.moon
            with:
                circle: [-19, 52.1, 9]
                y0:
                    param: floor_y
                y1:
                    param: rib_y
                below: 1
                bottom_round: 1.5
                top_round: -0.9
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    ring_top:
        pipe:
          - use:
                import: ./prism.moon
            with:
                circle: [0.4, -23.6, 5.9]
                y0:
                    param: floor_y
                y1:
                    param: rib_y
                below: 1
                bottom_round: 1.5
                top_round: -0.9
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    rib_right_root:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [57, -8.7, 0]
                  - [48.7, -2.9, 3]
                  - [20.9, 12.2, 0]
                  - [19, 8, 0]
                  - [46, -6, 0]
                  - [56, -12, 0]
                y0:
                    param: floor_y
                y1:
                    expression: |
                        params.floor_y + 3
                below: 1
                bottom_round: 1.6
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    rib_left_root:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [-56.6, -10.8, 0]
                  - [-48.4, -5.4, 3]
                  - [-21, 12.2, 0]
                  - [-19, 8, 0]
                  - [-45, -8, 0]
                  - [-56, -13, 0]
                y0:
                    param: floor_y
                y1:
                    expression: |
                        params.floor_y + 3
                below: 1
                bottom_round: 1.6
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    roots_limit:
        pipe:
          - op: Polygon
            with:
                points:
                    expression: |
                        const R = params.wall_radius - 2.6
                        return [[0, 0], [R, 0], [R, 70], [0, 70]]
          - op: Revolve
            with:
                resolution:
                    expression: |
                        params.segments * 3
          - op: Transform
            with:
                translate:
                    expression: |
                        [params.center_x, 0, params.center_z]
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    roots_union:
        op: Union
        input:
            items:
              - asset: socket_left_root
              - asset: rib_front_right_root
              - asset: rib_front_left_root
              - asset: rib_right_root
              - asset: rib_left_root
    # Root fillets stop where the drum edge starts to round over.
    roots:
        op: Intersection
        input:
            items:
              - asset: roots_union
              - asset: roots_limit
    drum_limit:
        pipe:
          - op: Polygon
            with:
                points:
                    expression: |
                        // 0.05 inside the drafted drum wall, so the two never share a face.
                        const R = params.wall_radius
                        return [[0, 0], [R + 0.2, 0], [R - 0.3, 40], [R - 0.3, 70], [0, 70]]
          - op: Revolve
            with:
                resolution:
                    expression: |
                        params.segments * 3
          - op: Transform
            with:
                translate:
                    expression: |
                        [params.center_x, 0, params.center_z]
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    top_union:
        op: Union
        input:
            items:
              - asset: socket_left
              - asset: socket_front
              - asset: socket_rib
              - asset: rib_front_right
              - asset: rib_front_left
              - asset: rib_side
              - asset: ring_left
              - asset: ring_right
              - asset: ring_side
              - asset: ring_front
              - asset: ring_top
              - asset: pocket_step
    # Everything on top ends flush with the drum wall.
    top_features:
        op: Intersection
        input:
            items:
              - asset: top_union
              - asset: drum_limit
    pocket_dimple:
        pipe:
          - use:
                import: ./prism.moon
            with:
                circle: [-1.2, 43.8, 1.4]
                y0: 10
                y1: 28
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: machined

    # ── BEARING HUB ──
    hub_solid:
        pipe:
          - use:
                import: ./prism.moon
            with:
                circle:
                    expression: |
                        [-0.4, 21.7, params.hub_radius]
                y0:
                    param: floor_y
                y1:
                    param: hub_y
                below: 1
                bottom_round: 3
                top_round: -1.8
                draft: 0.028
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    hub:
        op: Difference
        input:
            items:
              - asset: hub_solid
              - asset: hub_side_cut
    bearing_seat:
        pipe:
          - op: Polygon
            with:
                points:
                    expression: |
                        const r = params.bearing_radius, y = params.hub_y
                        return [[0, 0], [r + 0.5, 0], [r + 0.5, 44], [r, 44.6], [r, y - 6.3], [10.1, y - 6.3], [10.1, y - 5], [0, y - 5]]
          - op: Revolve
            with:
                resolution:
                    expression: |
                        params.segments * 3
          - op: Transform
            with:
                translate:
                    expression: |
                        [-0.4, 0, 21.8]
          - op: ApplyMaterial
            with:
                material:
                    asset: machined
    hub_center_hole:
        pipe:
          - use:
                import: ./prism.moon
            with:
                circle: [-0.6, 21.5, 1.5]
                y0: 30
                y1: 70
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: machined
    hub_dimple_1:
        pipe:
          - use:
                import: ./prism.moon
            with:
                circle: [-11.2, 15, 2.2]
                y0:
                    expression: |
                        params.hub_y - 2.3
                y1:
                    param: hub_y
                above: 1
                draft: -0.27
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: machined
    hub_dimple_2:
        pipe:
          - use:
                import: ./prism.moon
            with:
                circle: [10.4, 15.4, 2.2]
                y0:
                    expression: |
                        params.hub_y - 2.3
                y1:
                    param: hub_y
                above: 1
                draft: -0.27
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: machined
    hub_dimple_3:
        pipe:
          - use:
                import: ./prism.moon
            with:
                circle: [-1, 33.8, 2.2]
                y0:
                    expression: |
                        params.hub_y - 2.3
                y1:
                    param: hub_y
                above: 1
                draft: -0.27
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: machined
    hub_notch_front:
        pipe:
          - use:
                import: ./prism.moon
            with:
                circle: [-1, 43.5, 1.75]
                y0: 48.2
                y1: 70
                bottom_round: -0.5
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    hub_notch_left:
        pipe:
          - use:
                import: ./prism.moon
            with:
                circle: [-19.7, 31.2, 1.8]
                y0: 45.3
                y1: 70
                bottom_round: -0.5
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    hub_notch_under:
        pipe:
          - use:
                import: ./prism.moon
            with:
                circle: [-20.2, 31.3, 1.2]
                y0: 20
                y1: 42.2
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast

    # ── FLANGE LUGS ──
    lug_left:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                    expression: |
                        // A half circle round the screw, with straight sides running into the drum.
                        const [x, z, r] = [-60.4, -15.2, 7.4]
                        const a = Math.atan2(z - params.center_z, x - params.center_x)
                        const at = t => [x + r * Math.cos(a + t * Math.PI / 180), z + r * Math.sin(a + t * Math.PI / 180), 0]
                        const inner = p => [p[0] - 8 * Math.cos(a), p[1] - 8 * Math.sin(a), 0]
                        const arc = [-90, -75, -60, -45, -30, -15, 0, 15, 30, 45, 60, 75, 90].map(at)
                        return [inner(at(-90)), ...arc, inner(at(90))]
                y0: -20
                y1:
                    param: lug_y
                top_round: -1.2
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    lug_hole_left:
        pipe:
          - use:
                import: ./prism.moon
            with:
                circle:
                    expression: |
                        [-60.4, -15.2, params.lug_hole_radius]
                y0:
                    expression: |
                        params.rim_y - -15.2 * Math.tan(params.rim_tilt * Math.PI / 180)
                y1:
                    param: lug_y
                below: 10
                above: 1
                bottom_round: 0.6
                top_round: 0.3
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: machined
    lug_right:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                    expression: |
                        // A half circle round the screw, with straight sides running into the drum.
                        const [x, z, r] = [60.3, -12.4, 7.8]
                        const a = Math.atan2(z - params.center_z, x - params.center_x)
                        const at = t => [x + r * Math.cos(a + t * Math.PI / 180), z + r * Math.sin(a + t * Math.PI / 180), 0]
                        const inner = p => [p[0] - 8 * Math.cos(a), p[1] - 8 * Math.sin(a), 0]
                        const arc = [-90, -75, -60, -45, -30, -15, 0, 15, 30, 45, 60, 75, 90].map(at)
                        return [inner(at(-90)), ...arc, inner(at(90))]
                y0: -20
                y1:
                    param: lug_y
                top_round: -1.2
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    lug_hole_right:
        pipe:
          - use:
                import: ./prism.moon
            with:
                circle:
                    expression: |
                        [60.3, -12.4, params.lug_hole_radius]
                y0:
                    expression: |
                        params.rim_y - -12.4 * Math.tan(params.rim_tilt * Math.PI / 180)
                y1:
                    param: lug_y
                below: 10
                above: 1
                bottom_round: 0.6
                top_round: 0.3
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: machined
    lug_front:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                    expression: |
                        // A half circle round the screw, with straight sides running into the drum.
                        const [x, z, r] = [-1.9, 91.1, 7.8]
                        const a = Math.atan2(z - params.center_z, x - params.center_x)
                        const at = t => [x + r * Math.cos(a + t * Math.PI / 180), z + r * Math.sin(a + t * Math.PI / 180), 0]
                        const inner = p => [p[0] - 8 * Math.cos(a), p[1] - 8 * Math.sin(a), 0]
                        const arc = [-90, -75, -60, -45, -30, -15, 0, 15, 30, 45, 60, 75, 90].map(at)
                        return [inner(at(-90)), ...arc, inner(at(90))]
                y0: -20
                y1:
                    param: lug_y
                top_round: -1.2
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    lug_hole_front:
        pipe:
          - use:
                import: ./prism.moon
            with:
                circle:
                    expression: |
                        [-1.9, 91.1, params.lug_hole_radius]
                y0:
                    expression: |
                        params.rim_y - 91.1 * Math.tan(params.rim_tilt * Math.PI / 180)
                y1:
                    param: lug_y
                below: 10
                above: 1
                bottom_round: 0.6
                top_round: 0.3
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: machined
    # Lugs stop at the drum's inside: only the part outside the bore radius is kept.
    lugs:
        op: Union
        input:
            items:
              - asset: lug_left
              - asset: lug_right
              - asset: lug_front

    # ── OPENINGS: cooling windows, terminal and screw holes, socket cavities ──
    window_rear_right:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [9.6, -36, 4.6]
                  - [25.5, -30.3, 25]
                  - [41.2, -18.5, 4.6]
                  - [23, 0.2, 4.6]
                  - [15, -5.6, 12]
                  - [4.9, -9.6, 4]
                y0:
                    expression: |
                        params.ceiling_y - 0.05
                y1:
                    expression: |
                        params.floor_y + 0.05
                below: 4
                above: 4
                bottom_round: 0.5
                top_round: 0.5
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    window_rear_left:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [-9.9, -36.4, 4.6]
                  - [-4.4, -9.4, 4]
                  - [-15, -5.8, 12]
                  - [-22.6, -0.9, 4.2]
                  - [-40.7, -19.3, 4.6]
                  - [-25, -30.2, 25]
                y0:
                    expression: |
                        params.ceiling_y - 0.05
                y1:
                    expression: |
                        params.floor_y + 0.05
                below: 4
                above: 4
                bottom_round: 0.5
                top_round: 0.5
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    window_side:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [30.5, 28, 4.2]
                  - [55.4, 34.2, 4.6]
                  - [51.8, 45.5, 25]
                  - [44.8, 58, 4.6]
                  - [23.7, 40.9, 4.2]
                y0:
                    expression: |
                        params.ceiling_y - 0.05
                y1:
                    expression: |
                        params.floor_y + 0.05
                below: 4
                above: 4
                bottom_round: 0.5
                top_round: 0.5
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    window_front_left:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [-39.2, 45.9, 4.6]
                  - [-48.7, 49.4, 4.6]
                  - [-47.4, 55, 4]
                  - [-31.6, 70.4, 4.8]
                  - [-24.3, 61, 4.6]
                y0:
                    expression: |
                        params.ceiling_y - 0.05
                y1:
                    expression: |
                        params.floor_y + 0.05
                below: 4
                above: 4
                bottom_round: 0.5
                top_round: 0.5
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    hole_left:
        pipe:
          - use:
                import: ./prism.moon
            with:
                circle: [-39.1, -2, 6.25]
                y0: 20
                y1: 70
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: machined
    hole_right:
        pipe:
          - use:
                import: ./prism.moon
            with:
                circle: [38.8, -0.1, 6.25]
                y0: 20
                y1: 70
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: machined
    hole_side:
        pipe:
          - use:
                import: ./prism.moon
            with:
                circle: [50.3, 22.4, 4.1]
                y0: 20
                y1: 70
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: machined
    hole_pocket:
        pipe:
          - use:
                import: ./prism.moon
            with:
                circle: [21.2, 60.9, 6.2]
                y0: 20
                y1: 70
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: machined
    hole_top:
        pipe:
          - use:
                import: ./prism.moon
            with:
                circle: [0.5, -23.6, 1.9]
                y0: 20
                y1:
                    param: rib_y
                above: 2
                top_round: 1
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: machined
    hole_front:
        pipe:
          - use:
                import: ./prism.moon
            with:
                circle: [-19.2, 52.1, 2.4]
                y0: 20
                y1: 70
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: machined
    hole_pocket_small:
        pipe:
          - use:
                import: ./prism.moon
            with:
                circle: [17.1, 73.8, 2.1]
                y0:
                    expression: |
                        params.pocket_under_y
                y1: 70
                below: 5
                bottom_round: 1
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: machined
    front_ring_cup:
        pipe:
          - use:
                import: ./prism.moon
            with:
                circle: [-19, 52.1, 6.1]
                y0: 42.7
                y1:
                    param: rib_y
                above: 2
                bottom_round: -0.4
                top_round: 0.3
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    front_ring_sleeve:
        pipe:
          - use:
                import: ./prism.moon
            with:
                circle: [-19.2, 52.1, 3.7]
                y0: 42
                y1: 45.7
                top_round: -0.5
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: machined
    cavity_left:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [-61.6, 11.6, 1.6]
                  - [-44.3, 11.9, 1.6]
                  - [-44.3, 29.2, 1.6]
                  - [-61.6, 28.9, 1.6]
                y0: 37
                y1:
                    param: socket_y
                above: 2
                top_round: 0.4
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    counterbore_left:
        pipe:
          - use:
                import: ./prism.moon
            with:
                circle: [-53, 20.4, 8.2]
                y0: 35.5
                y1: 38
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: machined
    terminal_hole_left:
        pipe:
          - use:
                import: ./prism.moon
            with:
                circle: [-53, 20.4, 4.95]
                y0:
                    expression: |
                        params.pocket_under_y + 0.1
                y1: 40
                below: 5
                bottom_round: 1.7
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: machined
    cavity_front:
        pipe:
          - use:
                import: ./prism.moon
            with:
                outline:
                  - [-10.2, 65.3, 1.6]
                  - [7.2, 65.5, 1.6]
                  - [7.1, 82.8, 1.6]
                  - [-10.2, 82.6, 1.6]
                y0: 37
                y1:
                    param: socket_y
                above: 2
                top_round: 0.4
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: cast
    counterbore_front:
        pipe:
          - use:
                import: ./prism.moon
            with:
                circle: [-1.5, 74, 8.2]
                y0: 35.5
                y1: 38
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: machined
    terminal_hole_front:
        pipe:
          - use:
                import: ./prism.moon
            with:
                circle: [-1.5, 74, 4.95]
                y0:
                    expression: |
                        params.pocket_under_y + 0.1
                y1: 40
                below: 5
                bottom_round: 1.7
                segments:
                    param: segments
          - op: ApplyMaterial
            with:
                material:
                    asset: machined
    rim_cut:
        pipe:
          - op: Box
            with:
                size: [300, 30, 300]
                anchor: [0.5, 1, 0.5]
          - op: Transform
            with:
                rotate:
                    expression: |
                        [params.rim_tilt, 0, 0]
                translate:
                    expression: |
                        [0, params.rim_y, 0]
          - op: ApplyMaterial
            with:
                material:
                    asset: machined

    # ── ASSEMBLY ──
    outer:
        op: Union
        input:
            items:
              - asset: drum
              - asset: rear_wall
              - asset: ear_plate
              - asset: ear_boss
              - asset: lugs
    # Drum and ear, hollowed.
    shell:
        op: Difference
        input:
            items:
              - asset: outer
              - asset: ear_recess_right
              - asset: ear_recess_left
              - asset: ear_pit_right
              - asset: ear_pit_left
              - asset: bore
              - asset: rear_bore
              - asset: register
              - asset: rear_register
    shell_and_pads:
        op: Union
        input:
            items:
              - asset: shell
              - asset: under_blocks
              - asset: pad_left
              - asset: pad_right
              - asset: pad_top
              - asset: pad_side
              - asset: nut_plate
              - asset: nut_pad
              - asset: nut_step
              - asset: nut_boss
              - asset: clip_left
              - asset: clip_left_step
              - asset: clip_left_tab
              - asset: clip_right
              - asset: clip_right_step
              - asset: clip_right_tab
              - asset: clip_slant
              - asset: clip_slant_step
              - asset: clip_slant_tab
    sunk:
        op: Difference
        input:
            items:
              - asset: shell_and_pads
              - asset: pocket
              - asset: pocket_small
    solid:
        op: Union
        input:
            items:
              - asset: sunk
              - asset: top_features
              - asset: roots
              - asset: hub
    cup_cut:
        op: Difference
        input:
            items:
              - asset: solid
              - asset: front_ring_cup
    with_sleeve:
        op: Union
        input:
            items:
              - asset: cup_cut
              - asset: front_ring_sleeve
    housing:
        op: Difference
        input:
            items:
              - asset: with_sleeve
              - asset: bearing_seat
              - asset: hub_center_hole
              - asset: hub_dimple_1
              - asset: hub_dimple_2
              - asset: hub_dimple_3
              - asset: hub_notch_front
              - asset: hub_notch_left
              - asset: hub_notch_under
              - asset: pocket_dimple
              - asset: ear_face_top
              - asset: ear_face_under
              - asset: ear_hole
              - asset: lug_hole_left
              - asset: lug_hole_right
              - asset: lug_hole_front
              - asset: window_rear_right
              - asset: window_rear_left
              - asset: window_side
              - asset: window_front_left
              - asset: hole_left
              - asset: hole_right
              - asset: hole_side
              - asset: hole_pocket
              - asset: hole_top
              - asset: hole_front
              - asset: hole_pocket_small
              - asset: nut_trap
              - asset: cavity_left
              - asset: cavity_front
              - asset: counterbore_left
              - asset: counterbore_front
              - asset: terminal_hole_left
              - asset: terminal_hole_front
              - asset: rim_cut

    # Booleans average normals across a fillet's edge, which tilts the shading of flat faces.
    # Here every corner gets the area-weighted normal of the faces that meet it within crease_angle.
    shaded:
        expression: |
            const crease = Math.cos(params.crease_angle * Math.PI / 180)
            return Group(assets.housing.meshes.map(m => {
                const V = JSON.parse(JSON.stringify(m.vertices)), T = JSON.parse(JSON.stringify(m.triangles))
                const ids = new Map(), weld = V.map(p => {
                    const k = p.map(c => Math.round(c * 2000)).join(",")
                    if (!ids.has(k)) ids.set(k, ids.size)
                    return ids.get(k)
                })
                const at = []
                // Snapped to the weld grid, so faces of different materials keep identical edges.
                weld.forEach((w, i) => { at[w] = V[i].map(c => Math.round(c * 2000) / 2000) })
                const faces = [], around = Array.from({ length: ids.size }, () => [])
                for (const t of T) {
                    const w = t.map(i => weld[i])
                    if (w[0] === w[1] || w[1] === w[2] || w[2] === w[0]) continue
                    const [a, b, c] = w.map(i => at[i])
                    const u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], v = [c[0] - a[0], c[1] - a[1], c[2] - a[2]]
                    const n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
                    const l = Math.hypot(n[0], n[1], n[2])
                    const flat = l < 1e-9
                    const f = { p: [a, b, c], w, n, u: flat ? null : [n[0] / l, n[1] / l, n[2] / l] }
                    if (!flat) for (const i of w) around[i].push(f)
                    faces.push(f)
                }
                const vertices = [], normals = [], triangles = [], seen = new Map()
                for (const f of faces) {
                    // A zero-area sliver only keeps the surface closed; it borrows a neighbour's normal.
                    const u = f.u || (around[f.w[0]][0] || around[f.w[1]][0] || around[f.w[2]][0] || { u: [0, 1, 0] }).u
                    triangles.push(f.w.map((w, i) => {
                        let x = 0, y = 0, z = 0
                        for (const g of around[w]) {
                            if (u[0] * g.u[0] + u[1] * g.u[1] + u[2] * g.u[2] < crease) continue
                            x += g.n[0]; y += g.n[1]; z += g.n[2]
                        }
                        const l = Math.hypot(x, y, z), n = l > 0 ? [x / l, y / l, z / l] : u
                        const k = w + ":" + n.map(c => Math.round(c * 500)).join(",")
                        if (!seen.has(k)) { seen.set(k, vertices.length); vertices.push(f.p[i]); normals.push(n) }
                        return seen.get(k)
                    }))
                }
                return Mesh({ vertices, triangles, normals, material: m.material })
            }))
        produces: MESHES
render:
    pipe:
      - asset: shaded
      - op: Transform
        with:
            scale: [0.001, 0.001, 0.001]
      - op: TileMaterial
      - part: alternator_housing
      - op: RigidBody
