moon: "1.0"
doc: |
    Wheel rim with pressed nipple seats. Profile in mm as [radius, axial position],
    revolved around +Y; the seats are domes raised toward the hub.
params:
    profile:
        default:
          - [246, 0]
          - [244, 1.0]
          - [243.1, 2.8]
          - [241.4, 4.6]
          - [239, 5.3]
          - [234.5, 5.7]
          - [231.8, 5.3]
          - [229.6, 4.0]
          - [228.5, 2.2]
          - [227.9, -1]
          - [227.2, -8]
          - [226.5, -12]
          - [225.3, -15]
          - [223.1, -18.5]
          - [220.9, -22]
          - [219.6, -26]
          - [219.2, -30]
          - [219.7, -34.5]
          - [221.4, -38.5]
          - [224, -42.7]
          - [225.7, -46]
          - [226.7, -51]
          - [227.7, -57]
          - [228.5, -61.3]
          - [229.6, -63.8]
          - [232, -65.3]
          - [235, -65.7]
          - [239.5, -65.2]
          - [241.8, -64]
          - [243.2, -61.8]
          - [244, -60.5]
          - [246, -60]
    seats:
        default:
          - [12.3, -33.6]
        doc: Nipple seats as [angle in deg, axial position in mm].
    seat_radius: 0.0078
    seat_top:
        default: 0.2164
        doc: Radius from the wheel axis to the top of a seat.
        unit: m
    resolution: 256
render:
    expression: |
        const body = Revolve({ input: Polygon({ points: params.profile.map(p => [p[0] / 1000, p[1] / 1000]) }), resolution: params.resolution })
        const dome = Sphere({ radius: params.seat_radius, resolution: 24 })
        const r = params.seat_top + params.seat_radius
        return Union([body, ...params.seats.map(s => {
            const a = s[0] * Math.PI / 180
            return Transform({ input: dome, translate: [r * Math.cos(a), s[1] / 1000, -r * Math.sin(a)] })
        })])
    produces: MESHES
