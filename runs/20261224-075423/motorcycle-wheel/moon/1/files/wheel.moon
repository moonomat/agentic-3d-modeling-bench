moon: "1.0"
doc: |
    Motorcycle rear wheel: block-tread tyre on a steel rim, 36 crossed spokes, a cast hub
    with an open drum brake, and a sprocket held by four bolts with lock plates.
    Every part is built around +Y (the +Y side carries the sprocket) in metres; the
    placement params then turn the axis to +Z and set the pose of the scanned wheel.
params:
    tread_pitches:
        default: 46
        doc: Number of tread pattern repeats around the tyre.
        category: Tyre
        min: 20
        max: 70
        step: 1
    groove_depth:
        default: 1
        doc: Depth of the tread grooves relative to the worn original.
        category: Tyre
        min: 0.3
        max: 1.4
        step: 0.05
    sprocket_teeth:
        default: 38
        doc: Number of sprocket teeth.
        category: Drive
        min: 30
        max: 50
        step: 1
    sprocket_front:
        default: 0.0562
        doc: Height of the sprocket's outer face along the axis.
        unit: m
        category: Drive
    sprocket_thickness:
        default: 0.0098
        doc: Thickness of the sprocket plate.
        unit: m
        category: Drive
    spokes_per_family:
        default: 9
        doc: Spokes in each of the four families.
        category: Wheel
    wire_diameter:
        default: 0.00376
        doc: Diameter of the spokes.
        unit: m
        category: Wheel
    axle_bore:
        default: 0.0166
        doc: Diameter of the axle bore.
        unit: m
        category: Hub
    dirt:
        default: 1
        doc: Amount of dirt and rust, 0 for a clean wheel.
        category: Finish
        min: 0
        max: 1.5
        step: 0.1
    # Pose of the scan: axis tilt about X and Y (deg) and offset (m). The tyre, rim and
    # hub run slightly out of true with each other, as on the real wheel.
    tyre_tilt: [-1.911, -0.782]
    tyre_offset: [0.004588, -0.000698, 0]
    rim_tilt: [-1.833, -0.885]
    rim_offset: [0.004682, -0.000448, 0]
    hub_tilt: [-1.657, -0.953]
    hub_offset: [0.004334, -0.000296, 0]
assets:
    # ── MATERIALS ── procedural: a base colour, dirt or rust patches and fine grain
    rubber:
        use:
            import: ./parts/surface.moon
        with:
            base: [0.215, 0.207, 0.19]
            dirt: [0.31, 0.275, 0.23]
            amount:
                expression: |
                    0.42 * params.dirt
            softness: 0.35
            grain: 0.045
            roughness: [0.48, 0.72]
            metallic: [0, 0]
            patches: 5
            seed: 3
            tile: 0.35
    rim_steel:
        use:
            import: ./parts/surface.moon
        with:
            base: [0.53, 0.53, 0.5]
            dirt: [0.45, 0.415, 0.36]
            amount:
                expression: |
                    0.38 * params.dirt
            softness: 0.35
            grain: 0.045
            roughness: [0.42, 0.56]
            metallic: [0.62, 0.45]
            patches: 5
            seed: 11
            tile: 0.35
    cast_aluminium:
        use:
            import: ./parts/surface.moon
        with:
            base: [0.475, 0.445, 0.4]
            dirt: [0.4, 0.345, 0.285]
            amount:
                expression: |
                    0.45 * params.dirt
            softness: 0.35
            grain: 0.045
            roughness: [0.5, 0.66]
            metallic: [0.5, 0.35]
            patches: 4
            seed: 23
            tile: 0.16
    brake_dust:
        use:
            import: ./parts/surface.moon
        with:
            base: [0.325, 0.3, 0.25]
            dirt: [0.255, 0.215, 0.165]
            amount:
                expression: |
                    0.5 * params.dirt
            softness: 0.35
            grain: 0.045
            roughness: [0.36, 0.56]
            metallic: [0.45, 0.3]
            patches: 4
            seed: 29
            tile: 0.16
    drum_iron:
        use:
            import: ./parts/surface.moon
        with:
            base: [0.4, 0.365, 0.305]
            dirt: [0.3, 0.24, 0.17]
            amount:
                expression: |
                    0.5 * params.dirt
            softness: 0.35
            grain: 0.045
            roughness: [0.32, 0.5]
            metallic: [0.65, 0.4]
            patches: 4
            seed: 31
            tile: 0.16
    spoke_steel:
        use:
            import: ./parts/surface.moon
        with:
            base: [0.36, 0.325, 0.27]
            dirt: [0.32, 0.235, 0.17]
            amount:
                expression: |
                    0.5 * params.dirt
            softness: 0.4
            grain: 0.045
            roughness: [0.42, 0.65]
            metallic: [0.45, 0.25]
            patches: 5
            seed: 41
            tile: 0.15
    nipple_steel:
        use:
            import: ./parts/surface.moon
        with:
            base: [0.42, 0.395, 0.34]
            dirt: [0.36, 0.31, 0.24]
            amount:
                expression: |
                    0.4 * params.dirt
            softness: 0.4
            grain: 0.045
            roughness: [0.38, 0.55]
            metallic: [0.6, 0.4]
            patches: 6
            seed: 43
            tile: 0.15
    sprocket_steel:
        use:
            import: ./parts/surface.moon
        with:
            base: [0.31, 0.283, 0.243]
            dirt: [0.26, 0.213, 0.163]
            amount:
                expression: |
                    0.5 * params.dirt
            softness: 0.35
            grain: 0.045
            roughness: [0.4, 0.55]
            metallic: [0.45, 0.3]
            patches: 4
            seed: 53
            tile: 0.16
    greasy_steel:
        use:
            import: ./parts/surface.moon
        with:
            base: [0.2, 0.175, 0.137]
            dirt: [0.15, 0.12, 0.088]
            amount:
                expression: |
                    0.55 * params.dirt
            softness: 0.35
            grain: 0.045
            roughness: [0.32, 0.45]
            metallic: [0.35, 0.2]
            patches: 6
            seed: 61
            tile: 0.16
    bearing_steel:
        use:
            import: ./parts/surface.moon
        with:
            base: [0.42, 0.365, 0.29]
            dirt: [0.33, 0.265, 0.18]
            amount:
                expression: |
                    0.45 * params.dirt
            softness: 0.35
            grain: 0.045
            roughness: [0.42, 0.62]
            metallic: [0.5, 0.35]
            patches: 8
            seed: 71
            tile: 0.16
    seal_rubber:
        op: Material
        with:
            color: [0.028, 0.028, 0.03, 1]
            roughness: 0.55

    # ── PARTS ── parts of one assembly are fused, so no hidden faces remain inside; the
    # materials stay with the faces they were given to
    spoke_families:
        # [hole angle, start height mm, straight height at the hole mm, rim angle, rim height mm]
        value:
          - [51.8, -52.8, -49.8, 12.3, -33.6]
          - [62.2, -4, 1.0, 22.4, -26.0]
          - [-8.2, -57.5, -62.4, 31.35, -33.3]
          - [1.9, -8.6, -11.5, 41.57, -26.4]
    # the tyre is modelled on its own axis and moved into the rim's frame
    tyre:
        op: ApplyMaterial
        with:
            material:
                asset: rubber
        input:
            use:
                import: ./parts/tire.moon
            with:
                pitches:
                    param: tread_pitches
                groove_depth_scale:
                    param: groove_depth
    rim:
        op: ApplyMaterial
        with:
            material:
                asset: rim_steel
        input:
            use:
                import: ./parts/rim.moon
            with:
                seats:
                    expression: |
                        const n = params.spokes_per_family
                        return assets.spoke_families.flatMap(f => [...Array(n).keys()].map(k => [f[3] + k * 360 / n, f[4]]))
    tyre_and_rim:
        part: tyre_and_rim
        input:
            use:
                import: ./parts/finish.moon
            with:
                tile: 0.35
                torus: [0.265, -0.029]
                crease: 50
                input:
                    expression: |
                        const dx = params.tyre_tilt[0] - params.rim_tilt[0], dy = params.tyre_tilt[1] - params.rim_tilt[1]
                        // small tilts about the horizontal axes, as rotations in the upright frame
                        const seated = Transform({ input: assets.tyre, rotate: [dx, 0, -dy],
                            translate: [params.tyre_offset[0] - params.rim_offset[0], 0, params.rim_offset[1] - params.tyre_offset[1]] })
                        return Union([seated, assets.rim])
                    produces: MESHES
    spokes:
        part: spokes
        input:
            use:
                import: ./parts/finish.moon
            with:
                tile: 0.15
                crease: 60
                input:
                    op: ApplyMaterial
                    with:
                        material:
                            asset: spoke_steel
                    input:
                        use:
                            import: ./parts/spokes.moon
                        with:
                            what: wire
                            per_family:
                                param: spokes_per_family
                            families:
                                asset: spoke_families
                            wire_radius:
                                expression: |
                                    params.wire_diameter / 2
    nipples:
        part: nipples
        input:
            use:
                import: ./parts/finish.moon
            with:
                tile: 0.15
                crease: 60
                input:
                    op: ApplyMaterial
                    with:
                        material:
                            asset: nipple_steel
                    input:
                        use:
                            import: ./parts/spokes.moon
                        with:
                            what: nipple
                            per_family:
                                param: spokes_per_family
                            families:
                                asset: spoke_families
                            wire_radius:
                                expression: |
                                    params.wire_diameter / 2
    fitting:
        doc: |
            One of the small parts of the hub or the tyre valve.
        params:
            what: liner
            bore: 0.0083
        render:
            use:
                import: ./parts/fittings.moon
            with:
                what:
                    param: what
                bore:
                    param: bore
    valve:
        part: valve
        input:
            use:
                import: ./parts/finish.moon
            with:
                tile: 0.15
                input:
                    expression: |
                        ApplyMaterial({ input: assets.fitting({ what: "valve" }), material: assets.nipple_steel })
                    produces: MESHES
    hub_shell:
        use:
            import: ./parts/hub.moon
        with:
            casting:
                asset: cast_aluminium
            dusty:
                asset: brake_dust
            # two families of spokes per flange
            spoke_holes:
                expression: |
                    params.spokes_per_family * 2
    sprocket:
        op: ApplyMaterial
        with:
            material:
                asset: sprocket_steel
        input:
            use:
                import: ./parts/sprocket.moon
            with:
                teeth:
                    param: sprocket_teeth
                front:
                    param: sprocket_front
                back:
                    expression: |
                        params.sprocket_front - params.sprocket_thickness
    hub:
        part: hub_and_sprocket
        input:
            use:
                import: ./parts/finish.moon
            with:
                tile: 0.16
                axial: -0.5
                crease: 58
                input:
                    expression: |
                        const bore = params.axle_bore / 2
                        const f = (what, material) => ApplyMaterial({ input: assets.fitting({ what, bore }), material })
                        return Union([
                            assets.hub_shell, assets.sprocket,
                            f("liner", assets.drum_iron), f("bearing", assets.bearing_steel), f("race", assets.bearing_steel), f("seal", assets.seal_rubber),
                            f("seat", assets.cast_aluminium), f("cap", assets.greasy_steel), f("circlip", assets.greasy_steel), f("sleeve", assets.greasy_steel),
                            f("nuts", assets.sprocket_steel), f("plates", assets.sprocket_steel),
                        ])
                    produces: MESHES

    # ── PLACEMENT ──
    placed:
        expression: |
            // turning +Y onto +Z, then the small tilt of each assembly's axis
            const set = (parts, tilt, offset) => Transform({ input: Group(parts), rotate: [90 + tilt[0], tilt[1], 0], translate: offset })
            return Group([
                set([assets.tyre_and_rim, assets.spokes, assets.nipples, assets.valve], params.rim_tilt, params.rim_offset),
                set([assets.hub], params.hub_tilt, params.hub_offset),
            ])
        produces: MESHES
render:
    asset: placed
