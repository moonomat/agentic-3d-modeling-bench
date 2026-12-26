// All dimensions in FEET as on the drawing sheets. Change values here, then run: node src/build.js
// Axes: x = east from the outer face of the ground-floor west wall,
//       z = south from the outer face of the ground-floor south wall (north is negative),
//       y = up from street level (+0'0").
export const ft = (f, i = 0) => Math.sign(f || 1) * (Math.abs(f) + i / 12);
const WALL = ft(1, 4);              // 1'-4" exterior walls

export const P = {
  unit: 0.3048,                     // feet -> metres
  origin: { x: 37.7, z: -12.7 },    // plan point put at the glTF origin (middle of the house)
  wall: WALL,

  level: {
    street: 0, stairBase: 2, ground: 3, upperGround: 5,
    firstSlabBottom: ft(15, 1), first: 16,
    roofSlabBottom: 27, roof: 28, top: ft(34, 3),
    basement: ft(-8, 10),           // notes.txt: overrides printed -10'6"
    base: ft(-9, 6),                // underside of basement / patio slabs (14'-6" below +5')
  },

  // ---- outer wall outlines, clockwise seen from above (interior on the right) ----
  basementOutline: [[0,0],[0,-20.46],[15.93,-20.46],[15.93,-25.46],[36.67,-25.46],[36.67,-29.5],
                    [75.4,-29.5],[75.4,-5.35],[51.39,-5.35],[51.39,0]],
  plinthChain:     [[36.67,0],[0,0],[0,-20.46],[15.93,-20.46],[15.93,-25.46],[36.67,-25.46],[36.67,-29.5],
                    [75.4,-29.5],[75.4,-5.35],[50.06,-5.35]],
  groundChain:     [[36.67,0],[0,0],[0,-20.46],[15.93,-20.46],[15.93,-25.46],[51.4,-25.46],[51.4,-22.02],
                    [69.92,-22.02],[69.92,-4.36],[52.14,-4.36],[52.14,-5.36],[50.06,-5.36]],
  upperChain:      [[36.66,-1.2],[36.66,2.3],[7.3,2.3],[7.3,-20.46],[34.66,-20.46],[34.66,-25.46],[50.05,-25.46],
                    [50.05,-29.97],[69.92,-29.97],[69.92,-4.36],[52.14,-4.36],[52.14,-5.36],[50.06,-5.36]],

  // ---- slabs ----
  firstSlab: [[-5,2.3],[51.05,2.3],[51.05,-4.36],[69.92,-4.36],[69.92,-29.97],[15.97,-29.97],[15.97,-20.64],[-5,-20.64]],
  roofSlab:  [[2.55,2.3],[52.14,2.3],[52.14,-4.36],[69.92,-4.36],[69.92,-29.97],[49.31,-29.97],[49.31,-26.2],
              [34.42,-26.2],[34.42,-21.2],[2.55,-21.2]],
  stairVoid: { x0: 38.75, x1: 50.0, z0: -7.38, z1: -1.38 },
  soffitBeam: { x0: 36.66, x1: 51.05, z1: -0.31, bottom: 26.1 },     // dropped beam over the stair glazing
  slabCorner: { x0: 50.23, x1: 51.05, z0: -1.18, z1: -0.31, y0: 4.1, y1: 5 },
  recessPanel: { x0: 50.23, x1: 52.14, z0: -5.35, z1: -5.27 },

  fin:     { x0: 15.91, x1: 17.22, z0: -25.54, z1: -20.46, top: 20.53 },
  chimney: { x0: 44.98, x1: 50.06, z0: -30.19, z1: -28.86, top: 27 },

  // ---- windows & doors: side = direction faced, at = wall plane, a/b = extent along the wall,
  // cols = joints between panels, tracks = depth of each sliding panel, louver = slatted panels
  frame: { width: 0.1, sash: 0.11, inset: 0.03, depth: 0.45, glass: 0.04 },
  track: { front: 0.19, back: 0.32, depth: 0.12 },
  windows: [
    { name: 'N_living_slider',  ring: 'ground', side: 'N', at: -22.02, a: 56.3, b: 64.33, y0: 5, y1: ft(15, 1), joints: [60.31], tracks: ['back','front'] },
    { name: 'N_kitchen_slider', ring: 'ground', side: 'N', at: -25.46, a: 26.7, b: 48.72, y0: 5, y1: ft(15, 1), joints: [32.26,37.7,43.15], tracks: ['front','back','back','front'] },
    { name: 'N_office',         ring: 'ground', side: 'N', at: -20.46, a: 7.96, b: 14.02, y0: 5, y1: 11.05, joints: [10.97], tracks: ['back','front'] },
    { name: 'N_garage',         ring: 'basement', side: 'N', at: -29.5, a: 58.23, b: 62.28, y0: -5.2, y1: 0.88, joints: [], tracks: ['front'] },
    { name: 'N_bedroom_east',   ring: 'upper', side: 'N', at: -29.97, a: 56.3, b: 64.33, y0: 18, y1: 24.05, joints: [60.31], tracks: ['back','front'] },
    { name: 'N_bedroom_mid',    ring: 'upper', side: 'N', at: -25.46, a: 39.29, b: 47.27, y0: 16, y1: 26.13, joints: [43.28], tracks: ['back','front'] },
    { name: 'N_bathroom',       ring: 'upper', side: 'N', at: -20.46, a: 24.1, b: 32.15, y0: 16, y1: 26.13, joints: [28.14], tracks: ['back','front'] },
    { name: 'NW_corner_north',  ring: 'upper', side: 'N', at: -20.46, a: 7.3, b: 15.66, y0: 16, y1: 26.13, joints: [11.54], tracks: ['back','front'], openA: true },
    { name: 'NW_corner_west',   ring: 'upper', side: 'W', at: 7.3, a: -20.46, b: -9.98, y0: 16, y1: 26.13, joints: [-15.04], tracks: ['front','back'], openA: true },
    { name: 'S_hall_lower',     ring: 'ground', side: 'S', at: 0, a: 9.78, b: 33.84, y0: 5, y1: 8.51, joints: [15.85,21.8,27.75], tracks: ['front','back','back','front'], louver: true },
    { name: 'S_hall_upper',     ring: 'ground', side: 'S', at: 0, a: 9.78, b: 33.84, y0: 8.51, y1: 11.05, joints: [15.85,21.8,27.75], tracks: ['front','back','back','front'] },
    { name: 'S_living',         ring: 'ground', side: 'S', at: -4.36, a: 56.3, b: 64.33, y0: 7.98, y1: ft(15, 1), joints: [60.31], tracks: ['front','back'] },
    { name: 'S_bathroom',       ring: 'upper', side: 'S', at: -4.36, a: 56.3, b: 64.33, y0: 18, y1: 24.05, joints: [60.31], tracks: ['front','back'] },
    { name: 'W_office_lower',   ring: 'ground', side: 'W', at: 0, a: -19.13, b: -6.11, y0: 3, y1: 11.04, joints: [-15.78,-12.63,-9.44], tracks: ['front','back','back','front'] },
    { name: 'W_office_upper',   ring: 'ground', side: 'W', at: 0, a: -19.13, b: -6.11, y0: 11.04, y1: ft(15, 1), joints: [-15.78,-12.63,-9.44], tracks: ['front','back','back','front'], louver: true },
    { name: 'W_entrance_door',  ring: 'ground', side: 'W', at: 0, a: -5.44, b: -1.35, y0: 3, y1: 11.04, joints: [], tracks: ['front'], solid: true },
    { name: 'W_entrance_upper', ring: 'ground', side: 'W', at: 0, a: -5.44, b: -1.35, y0: 11.04, y1: ft(15, 1), joints: [], tracks: ['front'], louver: true },
    { name: 'W_bedroom_mid_door',  ring: 'upper', side: 'W', at: 34.66, a: -23.8, b: -20.78, y0: 16, y1: 23.06, joints: [], tracks: ['back'], solid: true },
    { name: 'W_bedroom_east_door', ring: 'upper', side: 'W', at: 50.05, a: -28.54, b: -25.56, y0: 16, y1: 23.06, joints: [], tracks: ['back'], solid: true },
    { name: 'S_garage_door',    ring: 'basement', side: 'S', at: -5.35, a: 52.14, b: 70.16, y0: ft(-8,10), y1: -0.88, joints: [], tracks: ['front'], solid: true },
    // height of this door is not drawn anywhere: 7'-0" assumed
    { name: 'E_basement_door',  ring: 'basement', side: 'E', at: 51.39, a: -4.5, b: -1.52, y0: ft(-8,10), y1: ft(-1,10), joints: [], tracks: ['back'], solid: true },
  ],
  windowLouver: { pitch: 0.231, height: 0.125, depth: 0.08 },

  // ---- glazed stair tower ----
  tower: {
    post: 0.17, xFirst: 36.67, xLast: 50.14, xBays: 6, zFront: -1.28, zBack: -7.47, zBays: 3,
    ground: { y0: 2, y1: ft(15, 1) }, first: { y0: 16.27, y1: 26.1 }, roof: { y0: 28, y1: 34.1 },
    rail: 0.16, capThickness: 0.17,
  },
  screens: { z0: 0, z1: 0.31, frame: 0.12, pitch: 0.2, slatHeight: 0.12, slatDepth: 0.16, items: [
    { name: 'ground', x0: 38.36, x1: 44.45, y0: 2, y1: 15.04 },
    { name: 'first',  x0: 39.63, x1: 45.69, y0: 16, y1: 27 },
    { name: 'roof',   x0: 41.8,  x1: 47.86, y0: 28, y1: 34.06 } ] },
  stair: { going: 0.918, slab: 0.5, xStart: 38.77, xLanding: 47.03, xEnd: 50.0, zN: -7.36, zMid: -4.36, zS: -1.4,
    flights: [ { from: 5, to: 16, n1: 9, n2: 8 }, { from: 16, to: 28, n1: 8, n2: 8 } ] },

  // ---- railings: handrail + horizontal bars, no posts are drawn ----
  railing: { handrailDia: 0.17, barDia: 0.085, pitch: 0.1675, sides: 8 },
  railings: [
    { name: 'ground_terrace', base: 5, hand: 3, firstBar: 0.467, bars: 12, paths: [
      [[37,-25.46],[37,-29.17],[44.98,-29.17]], [[50.06,-29.17],[75.06,-29.17],[75.06,-5.69],[69.92,-5.69]] ] },
    { name: 'first_terrace', base: 16, hand: 3, firstBar: 0.467, bars: 12, paths: [
      [[7.3,2.3],[-5.01,2.3],[-5.01,-20.62],[15.91,-20.62]], [[16,-25.54],[16,-29.63],[44.98,-29.63]] ] },
    { name: 'roof_terrace', base: 28, hand: 2, firstBar: 0.13, bars: 8, paths: [
      [[36.58,-1.13],[22.34,-1.13],[22.34,-19.53],[50.19,-19.53],[50.19,-7.56]] ] },
  ],

  // ---- ramp (14%), patio and retaining walls ----
  ramp:  { xWest: -14.95, xTop: -12.93, xBottom: 50.73, z0: 5.46, z1: 15.46, thickness: ft(0, 8), drain: 0.33 },
  patio: { level: ft(-8, 10.5), outline: [[50.73,5.46],[50.73,15.46],[79.74,15.46],[79.74,-5.35],[51.39,-5.35],[51.39,5.46]] },
  retaining: { thickness: 0.67, top: 0.33, north: { x0: 75.4, x1: 80.41, z0: -6.03, z1: -5.35, top: 1.33 },
               xEast: 79.74, zSouth: 15.46, zNorth: 5.46, xHouse: 51.39 },

  color: { wall: 0xf2f1ed, slab: 0xe2e1dc, plinth: 0xd8d6d0, concrete: 0xb9b7b1, paving: 0x9fa596, frame: 0x3a3d40,
           louver: 0x6f6a62, rail: 0x55595d, door: 0x7d7f80, floor: 0xc9c3b8, glass: 0x9fc4d2 },
};

