// All dimensions in FEET, taken from the drawing sheets.
// Drawing axes:  x = east of the west house wall,  y = height above street level,  z = south of the south house wall (north is negative)
export const FT = 0.3048;

export const P = {
  origin: { x: 34.95, z: -10.7 },          // drawing point placed at x=0,z=0 of the GLB (centre of ground floor); y=0 is street level

  level: {
    basement: -(8 + 10 / 12),              // notes.txt: -8'10"
    patioDrop: 0.5 / 12,                   // patio is 1/2" below basement floor
    street: 0,
    stairBase: 2.0,                        // bottom of the stair glazing
    ground: 3, upperGround: 5, first: 16, roof: 27, top: 34.25,
    terraceDrop: 0.5 / 12,                 // terraces 1/2" below the floors
  },
  slab: { first: 0.92, roof: 1.0, floor: 0.92, patio: 0.67 },
  wall: 4 / 3,                             // 1'-4" outside walls
  thinWall: 0.34,

  // plan lines, x
  X: {
    west: 0, step1: 15.98, step2: 36.65, stairW: 36.64, stairE: 50.2, kitchenE: 51.36, base: 51.37, notchE: 52.11,
    east: 69.9, basementE: 75.37,
    upperW: 7.28, midW: 34.63, neW: 50.04, slabW: -5.03, slabStairE: 51.05, roofW: 2.53, roofStep1: 34.47, roofStep2: 49.35,
    floorStep: 22.81,                      // interior change from +3 to +5
  },
  // plan lines, z
  Z: {
    south: 0, officeN: -20.43, kitchenN: -25.43, livingN: -21.98, livingS: -4.34, garageS: -5.33, basementN: -29.47,
    upperS: 2.33, masterN: -20.45, midN: -25.43, neN: -29.94, slabMidN: -20.59, roofN1: -21.2, roofN2: -26.2,
    stairGlass: -1.14, beam: -0.34,
  },

  fin:     { x0: 15.92, x1: 17.2, z0: -25.5, z1: -20.41, top: 20.5 },
  chimney: { x0: 44.93, x1: 50.06, z0: -30.15, z1: -28.85, top: 27 },

  window: { frame: 0.1, sash: 0.13, sashDepth: 0.125, depthOuter: 0.15, depthInner: 0.29, liningDepth: 0.6, glass: 0.04 },
  louvre: { pitch: 0.232, height: 0.10, depth: 0.10 },

  // o = pane in the outer track, i = inner track (listed west->east or north->south)
  // face: wall face position; dir: outward normal
  windows: [
    // ground floor
    { name: 'office_N',        dir: '-z', face: -20.43, u: [7.94, 14.03],  y: [5, 11.05],  panes: 'io', on: 'ground' },
    { name: 'kitchen_N',       dir: '-z', face: -25.43, u: [26.67, 48.64], y: [5, 15.08],  panes: 'oiio', on: 'ground' },
    { name: 'living_N',        dir: '-z', face: -21.98, u: [56.27, 64.27], y: [5, 15.08],  panes: 'io', on: 'ground' },
    { name: 'living_S',        dir: '+z', face: -4.34,  u: [56.27, 64.27], y: [8, 15.08],  panes: 'oi', on: 'ground' },
    { name: 'hall_ribbon_S',   dir: '+z', face: 0,      u: [9.74, 33.81],  y: [5, 11.05],  panes: 'oiio', transom: 8.5, louvre: 'below', on: 'ground' },
    { name: 'office_W',        dir: '-x', face: 0,      u: [-19.12, -6.07], y: [3, 15.08], panes: 'oiio', transom: 11.06, louvre: 'above', on: 'ground' },
    { name: 'entry_door_W',    dir: '-x', face: 0,      u: [-5.43, -1.31], y: [3, 15.08],  panes: 'o', transom: 11.06, louvre: 'above', on: 'ground' },
    // upper floor
    { name: 'bath2_S',         dir: '+z', face: -4.34,  u: [56.27, 64.27], y: [18, 24.02], panes: 'oi', on: 'upper' },
    { name: 'bedroom_NE_N',    dir: '-z', face: -29.94, u: [56.27, 64.27], y: [18, 24.02], panes: 'io', on: 'upper' },
    { name: 'bedroom_mid_N',   dir: '-z', face: -25.43, u: [39.33, 47.26], y: [16, 26.08], panes: 'io', on: 'upper' },
    { name: 'bathroom_N',      dir: '-z', face: -20.45, u: [24.12, 32.1],  y: [16, 26.08], panes: 'io', on: 'upper' },
    // master bedroom corner glazing: both openings run to the corner, no corner post
    { name: 'master_N',        dir: '-z', face: -20.45, u: [7.28, 15.6],   y: [16, 26.08], panes: 'io', corner: 'lo', on: 'upper' },
    { name: 'master_W',        dir: '-x', face: 7.28,   u: [-20.45, -9.98], y: [16, 26.08], panes: 'oi', corner: 'lo', on: 'upper' },
    // basement
    { name: 'garage_door_N',   dir: '-z', face: -29.47, u: [58.29, 62.24], y: [-5.16, 0.87], panes: 'o', on: 'basement' },
  ],
  // plain door leaves
  doors: [
    { name: 'bedroom_NE_terrace', dir: '-x', face: 50.04, u: [-28.55, -25.47], y: [16, 23.04], depth: 0.42, on: 'upper' },
    { name: 'bedroom_mid_terrace', dir: '-x', face: 34.63, u: [-23.81, -20.75], y: [16, 23.04], depth: 0.42, on: 'upper' },
    { name: 'garage_door_S', dir: '+z', face: -5.33, u: [52.1, 70.15], y: [-8.8333, -0.88], depth: 0.13, on: 'basement' },
    { name: 'basement_stair_door', dir: '+x', face: 51.37, u: [-4.5, -1.47], y: [-8.8333, -1.8333], depth: 0.13, on: 'basement' },
  ],
  door: { frame: 0.12, leaf: 0.2 },

  // glazed stair tower: posts on a regular grid
  stair: { bays: 6, sideBaysRoof: 3, post: 0.18, rail: 0.17, x0: 36.73, x1: 50.11, zFront: -1.24, zRoofBack: -7.47, sideMid: -3.3,
           upperSill: 0.22, beamBottom: 26.1 },

  // louvred sun screens in front of the stair tower
  screen: { width: 6.03, depth: 0.33, z0: 0.01, stile: 0.11, pitch: 0.197, slatH: 0.085, slatD: 0.2,
            x: { ground: 38.36, first: 39.62, roof: 41.8 }, topRoof: 34.15 },

  rail: { height: 3.0, tube: 0.165, rodPitch: 0.166, rods: 12, rodD: 0.09, firstRod: 0.46,
          post: 0.05, postSpacing: 6 },    // slim posts are not drawn; set post: 0 to leave them out

  patio: { x1: 79.71, z1: 15.49 },
  ramp:  { x0: 50.72, z0: 5.49, slope: 0.1396, lotX: -14.85, drain: 0.33 }, // slope label "14%"; 13.96% meets the street level at x=-12.9
  retaining: { t: 0.66, top: 0.34, topNE: 1.35 },
};
