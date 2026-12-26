// All dimensions in FEET, read from the drawing sheets (ft(f,i) = feet + inches).
// Axes: x = east from the ground-floor west face, z = south from the ground-floor
// south face (so north is negative), y = height above street level (+0'0").
export const ft = (f, i = 0) => f + i / 12;

export const P = {
  // placed so the building is roughly centred on the origin; y=0 stays at street level
  origin: { x: 37.69, z: -12.0 },

  levels: {
    basement: -ft(8, 10),          // notes.txt: -8'10", not the printed -10'6"
    street: 0,
    ground: ft(3),
    upperGround: ft(5),
    first: ft(16),
    roof: ft(27),
    roofTop: ft(28),
    top: ft(34, 3),
    deckDrop: ft(0, 0.5),          // outdoor levels are 1/2" below indoor ones
  },
  slab: ft(0, 11),                 // floor slab edge
  wall: ft(1, 4),                  // outer wall thickness
  thinWall: ft(0, 4),

  ground: {
    west: 0, south: 0, north1: -20.43,        // office / hall wing
    x2: 16.0, north2: -25.43,                 // kitchen wing
    x3: 51.38, north3: -21.98, east: 69.89,   // living wing
    livingSouth: -4.33, livingWest: 52.15,
    southEnd: 36.65,                          // end of south wall, start of glass tower
    stepX: 24.8,                              // indoor step from +3' to +5'
  },
  basement: { north3: -29.47, x3: 36.65, east: 75.38, patioFace: -5.33, towerEast: 51.38, plinthTop: 2.0 },
  first: {
    west: 7.29, south: 2.31, north1: -20.44,
    x2: 34.65, north2: -25.43,
    x3: 50.04, north3: -29.94, east: 69.89, southEnd: 36.65,
  },
  firstSlab: { west: -5.0, south: 2.31, north1: -20.6, x2: 15.95, north2: -29.94, east: 69.89, stepX: 51.05, eastSouth: -4.33 },
  roofPlate: { west: 2.54, south: 2.31, north1: -21.2, x2: 34.42, north2: -26.2, x3: 49.31, north3: -29.94, east: 69.89, stepX: 52.15, eastSouth: -4.33 },
  soffit: { south: -0.33, east: 51.05 },      // roof floor plate over the tower glass

  chimney: { x0: 44.97, x1: 50.04, z0: -30.15, z1: -28.85, top: 27 },
  wingWall: { x0: 15.92, x1: 17.21, z0: -25.51, z1: -20.44, y0: 2.0, top: 20.5 },

  // window/door construction
  win: { casing: 0.1, sash: 0.1, sashDepth: 0.14, recess: 0.16, glass: 0.03,
         louvrePitch: 0.231, louvreH: 0.08, louvreD: 0.09 },

  // openings: face = compass side, at = plane of wall face, a0..a1 along the wall (x or z)
  // tracks: sliding track per panel (0 = outer), rows: [bottom, top, fill, height of first louvre slat]
  openings: {
    ground: [
      { name: 'S_ribbon', face: 'S', at: 0, a: [9.78, 33.80], y: [5.0, 11.0], tracks: [0, 1, 1, 0], rows: [[5.0, 8.5, 'louvre', 5.37], [8.5, 11.0, 'glass']] },
      { name: 'S_living', face: 'S', at: -4.33, a: [56.29, 64.29], y: [8.0, 15.08], tracks: [0, 1] },
      { name: 'W_office', face: 'W', at: 0, a: [-19.10, -6.10], y: [3.0, 15.08], tracks: [0, 1, 1, 0], rows: [[3.0, 11.0, 'glass'], [11.0, 15.08, 'louvre', 11.31]] },
      { name: 'W_entrance', face: 'W', at: 0, a: [-5.42, -1.34], y: [3.0, 15.08], tracks: [0], rows: [[3.0, 11.0, 'glass'], [11.0, 15.08, 'louvre', 11.31]] },
      { name: 'N_office', face: 'N', at: -20.43, a: [7.97, 13.98], y: [5.0, 11.0], tracks: [1, 0] },
      { name: 'N_kitchen', face: 'N', at: -25.43, a: [26.69, 48.69], y: [5.0, 15.08], tracks: [0, 1, 1, 0] },
      { name: 'N_living', face: 'N', at: -21.98, a: [56.29, 64.29], y: [5.0, 15.08], tracks: [1, 0] },
    ],
    first: [
      { name: 'S_bath', face: 'S', at: -4.33, a: [56.29, 64.29], y: [18.0, 24.0], tracks: [0, 1] },
      { name: 'N_bedroom3', face: 'N', at: -29.94, a: [56.29, 64.29], y: [18.0, 24.0], tracks: [1, 0] },
      { name: 'N_bedroom2', face: 'N', at: -25.43, a: [39.29, 47.29], y: [16.0, 26.08], tracks: [1, 0] },
      { name: 'N_bath', face: 'N', at: -20.44, a: [24.13, 32.13], y: [16.0, 26.08], tracks: [1, 0] },
      // glazed corner of the master bedroom: no casing on the shared corner
      { name: 'N_master', face: 'N', at: -20.44, a: [7.29, 15.63], y: [16.0, 26.08], tracks: [1, 0], open0: 0.31 },
      { name: 'W_master', face: 'W', at: 7.29, a: [-20.44, -10.02], y: [16.0, 26.08], tracks: [0, 1], open0: 0.17, split: [-15.03] },
      { name: 'W_door_bedroom2', face: 'W', at: 34.65, a: [-23.77, -20.77], y: [16.0, 23.0], door: true, leaf: [0.46, 0.59], casingD: [0.34, 1.02] },
      { name: 'W_door_bedroom3', face: 'W', at: 50.04, a: [-28.51, -25.51], y: [16.0, 23.0], door: true, leaf: [0.46, 0.59], casingD: [0.34, 1.02] },
    ],
    basement: [
      { name: 'S_garage', face: 'S', at: -5.33, a: [52.12, 70.12], y: [-ft(8, 10), -0.85], door: true, noSill: true, leaf: [0.13, 0.33] },
      // height is not drawn anywhere: taken as 7', like the other doors
      { name: 'E_stair_door', face: 'E', at: 51.38, a: [-4.52, -1.50], y: [-ft(8, 10), -ft(8, 10) + 7], door: true, noSill: true, leaf: [0.13, 0.33] },
      { name: 'N_garage_door', face: 'N', at: -29.47, a: [58.24, 62.24], y: [-5.17, 0.83], tracks: [0] },
    ],
  },
  garageRoom: { x0: 46.0, x1: 74.04, z0: -28.14, z1: -6.67, top: 4.0 },

  tower: {
    post: 0.16, outerSouth: -1.17, outerEast: 50.21, west: 36.65,
    bayX: 2.2475, bays: 6, lowerBayZ: 2.05, lowerBaysZ: 2, roofBayZ: 2.06, roofBaysZ: 3,
    ground: [2.0, 15.08], first: [16.25, 26.08], roof: [28.0, 34.09],
    rails: { ground: [0.10, 0.16], first: [0.16, 0.08], roof: [0, 0.16] },   // [bottom, top] rail heights
    kerb: 0.25, capInset: 0.08,
  },
  screens: {                      // sliding louvre screens in front of the tower
    z: [0, 0.33], frame: 0.1, pitch: 0.197, slatH: 0.08, slatD: 0.16,
    list: [
      { name: 'ground', x: [38.40, 44.40], y: [1.98, 15.02], first: 2.20 },
      { name: 'first', x: [39.65, 45.65], y: [16.0, 27.0], first: 16.19 },
      { name: 'roof', x: [41.86, 47.86], y: [28.0, 34.0], first: 28.25 },
    ],
  },
  railing: {
    tubes: 12, pitch: 1 / 6, tubeR: 0.0417, first: 0.50, handrail: 3.0, handrailR: 0.083, sides: 12,
    runs: [                       // [level, polyline in plan, lowest visible height]
      { name: 'terrace_NW', level: 5, pts: [[36.99, -25.43], [36.99, -29.14], [44.97, -29.14]] },
      { name: 'terrace_NE', level: 5, pts: [[50.04, -29.14], [75.04, -29.14], [75.04, -5.66], [69.89, -5.66]] },
      { name: 'first_W', level: 16, pts: [[7.29, 2.31], [-5.0, 2.31], [-5.0, -20.59], [15.92, -20.59]] },
      { name: 'first_N', level: 16, pts: [[16.0, -25.51], [16.0, -29.60], [44.97, -29.60]] },
      { name: 'roof', level: 27, min: 28, pts: [[36.57, -1.13], [22.34, -1.13], [22.34, -19.53], [50.23, -19.53], [50.23, -7.51]] },
    ],
  },
  site: {
    slab: ft(0, 8), wallT: 0.67,
    rampZ: [5.48, 15.48], lotX: -14.84, headX: -12.91, footX: 50.71, drain: 0.34,
    patioEast: 79.71, wallTop: 0.33, northStubTop: 1.33,
  },
};
