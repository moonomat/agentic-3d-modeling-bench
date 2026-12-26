// All dimensions in millimetres / degrees. Edit here, then `node build.mjs`.
// Local frames: +Z = wheel axis pointing to the sprocket side, X = scan X.
export const PARAMS = {
  // Placement in the scan's coordinate system (hub and rim have the small measured run-out).
  placement: {
    hub: { axis: [-0.016713, 0.028884, 0.999443], origin: [4.346, -0.305, 0] },
    rim: { axis: [-0.015530, 0.032018, 0.999367], origin: [4.678, -0.465, 0] },
  },
  datum: 56.9, // angle of ribs / studs / drum fins (4-fold)

  tyre: {
    pitches: 46, centreZ: -29.7, centreR: 275, slotCentre: 0.385, // slot phase, fraction of a pitch (+Z side)
    // meridian: psi (rad from crown) -> radius, half width of the un-grooved envelope
    meridian: [[0, 314.7, 0], [0.1, 314.7, 4], [0.2, 314.6, 8], [0.3, 314.1, 12.1], [0.4, 313.6, 16.4], [0.5, 312.7, 20.6], [0.6, 311.6, 25], [0.7, 310.2, 29.6], [0.8, 308.2, 34], [0.9, 305.3, 38], [1, 301.7, 41.5], [1.1, 297.9, 44.9], [1.2, 293.8, 48.2], [1.3, 289.4, 51.3], [1.4, 283.6, 49.4], [1.5, 278.4, 48.5], [1.6, 273.6, 47.6], [1.7, 269, 46.4], [1.8, 264.5, 44.8], [1.9, 260.2, 43], [2, 256.2, 41]],
    bead: [[252, 39.5], [249, 37.8], [247, 36.0], [245.4, 33.4], [244.2, 30.8], [243.6, 28.5]],
    shoulderPsi: 1.3,
    centreGroove: { halfWidth: 2.0, depth: 1.1 },
    zigzag: { outerPsi: .625, innerPsi: .405, flatOuter: .285, flatInner: .40, topHalf: 1.75, floorHalf: .75, depth: 2.7, chamfer: .5, cornerR: 3 },
    shoulderGroove: { innerPsi: [1.075, .90], outerPsi: [1.165, 1.015], wall: 1.5, depth: 6.1, chamfer: .55 },
    slot: { floorHalf: .105, topHalf: .137, chamfer: .011, depth: [[1, 6.1], [1.1, 6.1], [1.2, 6.5], [1.3, 6.9], [1.36, 5.2], [1.42, 3.6], [1.5, 1.8], [1.6, .4], [1.68, 0]] },
  },

  rim: {
    centreZ: -30.05, segments: 360, dimpleSegments: 720,
    // half profile: |z - centre| , radius (hollow well -> flange -> bead lip)
    half: [[0, 218.7], [4, 219.1], [7.5, 220.4], [11, 222.4], [15, 224.9], [18.5, 226.1], [23, 226.9], [29, 227.7], [32.4, 228.4], [34.2, 229.8], [35.2, 232], [35.6, 235], [35.3, 238.5], [34.6, 240.8], [33, 242.4], [31, 243.6], [29.2, 244.6], [27.5, 245.2]],
    dimple: { height: 3.6, radiusTangential: 9.5, radiusAxial: 8.5 },
  },

  lacing: {
    groups: 9, step: 40, nippleR: 211, holeR: 95,
    spokeD: 4.1, elbowBend: 4.2, headD: 6.6, headInset: 2.4,
    // nip/hole angle, z at nipple radius, z of the elbow corner, dimple centre
    sets: [
      { name: 'front_inner', nip: 1.2, nipZ: -26.0, hole: -38.3, cornerZ: -11.9, dimple: [2.9, -27.5], headZ: -0.1, dir: 1 },
      { name: 'back_inner', nip: 12.9, nipZ: -33.6, hole: 52.1, cornerZ: -49.8, dimple: [11.1, -32.6], headZ: -61.1, dir: -1 },
      { name: 'front_outer', nip: 22.9, nipZ: -25.1, hole: 61.8, cornerZ: 0.7, dimple: [21.2, -27.5], headZ: -9.6, dir: -1 },
      { name: 'back_outer', nip: 31.0, nipZ: -34.7, hole: -7.9, cornerZ: -62.0, dimple: [32.7, -32.2], headZ: -52.0, dir: 1 },
    ],
    // profile along the spoke measured from r=215 (minus = towards hub)
    nipple: [[5, 3.5], [-7.9, 3.5], [-9, 3.2], [-10.8, 2.5], [-11.4, 2.05]],
  },
  balanceWeight: { set: 'front_outer', group: -3, offset: 0, profile: [[-.6, 0], [-.6, 4.6], [-1.6, 6.2], [-4, 6.65], [-8, 6.6], [-12, 6.05], [-16, 5.3], [-18.6, 4.75], [-20, 3.6], [-20.3, 0]] },
  valve: { angle: -153.04, z: -29.3, stemR: 3.6, tipR: 199, nutAF: 10.9, nutR: [213.4, 220], washerR: 6.6 },

  hub: {
    segments: 144,
    flangeHoleR: 3.4, holesPerFlange: 18, holePhase: { front: 1.7, back: 12.1 },
    patch: [91, 100], // radial band of the flange that carries the spoke holes
    faces: { frontOuter: [.55, -1.75], frontInner: [-9.75, -9.45], backOuter: [-62.15, -59.75], backInner: [-51.9, -52.2] }, // z at patch radii
    backRim: [[-73.2, 85.0], [-73.2, 88.0, 1.2], [-63.2, 88.8, 1.4], [-62.15, 91]],
    backTip: [[-59.75, 100], [-58.2, 105.6, 2.5], [-55.6, 107.5, 3], [-52.4, 106.8, 2.4], [-52.2, 100]],
    finCrest: 93.1, finValley: 88.6, finZ: [-40.9, -30.8, -20.6],
    relief: [[-18.6, 88.2], [-17.4, 86.1], [-15, 84.7], [-12.4, 85.2], [-10.5, 87.4], [-9.75, 91]],
    frontTip: [[-9.45, 100], [-9.2, 106.8, 2.4], [-6, 107.5, 3], [-3.3, 105.8, 2.5], [-1.75, 100]],
    nose: [[.55, 91], [1.45, 87.7], [1.9, 84], [2.9, 80], [4.7, 76.2], [7.5, 73.1], [11, 71.2], [15, 70.3], [42.7, 69.4, 3.2], [42.7, 40]],
    fins: { half: 1.5, base: 3.0, topR: 92.7 }, // axial ribs across the drum
    cavity: [[-62.3, 29], [-62.3, 31.9, .6], [39, 34.9, 3.2], [39, 66.5, 3.5], [13.5, 67.2], [9, 68.4], [3, 72], [0, 75], [-2.5, 77], [-6, 77.9], [-26, 78.8, .5], [-27.6, 80.2, .6], [-62.4, 80.4, .4], [-62.4, 83.7, .8], [-67.4, 84, .3], [-67.6, 86, .5], [-71, 85.8, .8], [-73.2, 85.0]],
    web: { padZ: 10, floorZ: 39.2, innerR: 33, outerR: 69.2, bevel: 1.2,
      pocket: [[34, 30, 1], [38.5, 28, 1.5], [50.5, 22.6, 2.5], [55, 22.9, 2.5], [60, 26.6, 3], [65.5, 28.6, 2.5], [67.6, 27.4, 1]] }, // r, half angle, corner fillet
    ridge: { profile: [[39.5, 49.8], [36, 50.5, 1], [28, 51.4, 1], [27.2, 52.7, .8], [28, 54, 1], [36, 54.9, 1], [39.5, 55.6]], halfAngle: 24 },
    rib: { half: 1.65, round: .9, flare: 5, edge: [[31, -63], [33, -61.8], [35, -59], [35.5, -50], [36.6, -40], [39, -30], [43, -25.8], [49, -21.2], [55, -18.8], [60, -18.2], [65, -18.8], [70, -20.4], [75, -23.6], [80.4, -28]], root: [[31, 14], [67, 14], [68.6, 9.5], [72.2, 3.6], [75.3, .6], [77.4, -2], [78.2, -6], [79.1, -25], [80.5, -26.5]] },
    counterbore: { r: 11.2, floorZ: 13.4, headR: 8.2, headZ: 11.2, dimpleR: 4, dimpleZ: 12.3 },
  },

  studs: { r: 52.8, nutAF: 18.2, nutZ: [57.1, 62.7], studR: 4.45, studZ: 64.7,
    nutPhase: [-10.6, -15.4, -24.6, -14], tabDir: [14, 197, 199, 6], tab: { width: 8.5, thick: 2.2, height: 5, dist: 11.4 }, padR: 12 },

  sprocket: { teeth: 38, phase: -2.5, rootR: 91.7, seatR: 5.0, seatAngle: 62, tipR: 99.8, tipFillet: 1.1, z: [47.6, 56.05], boreR: 40,
    taperFrom: 92.6, taper: .34, chamfer: .6, holes: { r: 65, d: 31.6, offset: 26.85 } },

  bearing: {
    collar: [[42.6, 47], [47.7, 47]],
    lockPlate: [[56, 52.7], [57.1, 52.7, .4], [57.1, 40]],
    carrier: [[57, 43.8], [58.3, 43.2, .5], [58.3, 34]],
    circlip: { profile: [[58.2, 39.4], [59.9, 39.2, .5], [60.3, 37.8, .4], [60.3, 35.2]], gap: [-9, 10] },
    seal: [[58, 35.5], [65, 35.5, 1], [65, 28.2, 1.2], [62.8, 26, 1.2], [62.8, 14]],
    spacer: { profile: [[62.5, 15.7], [78.7, 15.7, .5], [78.7, 8.5, .4], [56, 8.5]] },
    axleBore: [[56, 8.5], [-63.5, 8.5]],
    backSpacer: [[-63.5, 8.5], [-71.2, 8.8, .5], [-71.2, 14.2, .3]],
    backSeal: [[-71.2, 14.2], [-70.7, 15, .3], [-70.7, 21.6, .3], [-71.2, 22.2]],
    backRing: [[-71.2, 22.2, .3], [-71.4, 30.4, 1.1], [-64, 30.7, .8], [-62, 32]],
  },
};
