// All dimensions of the alternator end housing, in millimetres / degrees.
// Axes = scan.glb world axes: +Y up (hub side), the mounting ear points to -Z.
// 2D points are [x, z]; polygon vertices are [x, z, cornerRadius].
export const P = {
  mesh: { cell: 0.4, simplifyError: 0.03, normalWeight: 0.08, creaseAngle: 28 },   // resolution of the generated mesh

  // ---- cylindrical skirt ----------------------------------------------------
  skirt: {
    center: [-0.45, 21.8], radius: 65.35, draft: 0.008,        // outer radius at y=0, mm of taper per mm
    innerCenter: [-0.5, 21.45], innerRadius: 61.75, innerDraft: 0.011,
    deckTop: 43.42, deckEdgeRadius: 2.8,
    ceiling: 39.46, ceilingTilt: -0.6, ceilingFillet: 1.0,     // underside of the deck (tilt about X, at z=20)
  },
  flare: {                                                     // widened register at the open end
    center: [-0.5, 22.3], outerRadius: 68.2, outerDraft: 0.018, topY: -0.6, fillet: 0.8,
    innerCenter: [-0.55, 21.45], innerRadius: 66.2, innerDraft: 0.012, innerTopY: -0.15,
    rearOval: { amount: 0.8, fromZ: 27, toZ: 6 },              // the register widens slightly towards the ear
    rimY: -14.95, rimTilt: -0.479, rimEdge: 0.5,
  },
  registerPads: { center: [-0.45, 21.36], halfLength: 15.2, innerRadius: 62.77, topY: -4.7, recess: 0.6, endRadius: 2 }, // one behind each lug
  rearWall: { radius: 69.35, taper: 0.013, zLimit: -26.3, zLimitSlope: 0.085, innerRadius: 65.25, innerDraft: 0.028, innerHalfWidth: 46, registerTopY: 1.6 },
  lugs: {
    radius: 7.95, draft: 0.02, topY: 5.4, edge: 1.8, fillet: 1.6, hole: 2.45, spot: 0.5,
    centers: [[-1.88, 91.3], [-60.0, -14.85], [60.32, -12.15]],
  },

  // ---- triangular mounting ear ----------------------------------------------
  ear: {
    outline: [[1.65, -84.85, 13.55], [55.6, -17.6, 1.6], [54.5, -12.8, 0], [30, 15, 0], [-30, 15, 0], [-53.8, -13.8, 0], [-55.1, -18.5, 1.6]],
    bottomY: 35.3, draft: 0.055, bottomEdge: 0.8, rootFillet: 1.2, cheekZ: -28,
    boss: { center: [1.35, -63.6], radius: 13.5, topY: 48.02, hole: 5.0, spotRadius: 7.3, spotY: 35.95, skewCut: { center: [-1, -65.4], radius: 13.6, y: 35.35, x0: 1, slope: 0.055 } },
    pockets: [
      [[-13.1, -58.3, 1.2], [-23.6, -46.4, 3], [-6.2, -49.4, 2.6]],
      [[15.2, -58.8, 2.2], [23.0, -45.9, 3], [7.6, -49.0, 2.6]],
    ],
    pocketFloor: 43.42, pocketDraft: 0.18,
    sidePad: { from: [-14.9, -66.0], to: [-47.5, -27.7], y0: 35.4, y1: 42.4, protrude: 1.0 },
  },

  // ---- raised ribs and bosses on the deck (all share one top face) ------------
  ribs: {
    topY: 47.36, draft: 0.12, edge: 1.3, fillet: 1.6, planFillet: 2.6,
    arcRadius: 63.25, arcEndZ: [-10.5, -8.5], outerClip: 63.9,
    bars: [                                                   // [from, to, half width]
      [[0.1, 8], [0.75, -44], 2.95],
      [[-8, 16.9], [-54.6, -11.2], 2.4],
      [[8, 17.0], [56.5, -10.1], 2.4],
      [[-19.7, 31.8], [-55.3, 50.3], 2.35],
      [[12, 34.4], [42.9, 65.8], 2.3],
    ],
    lowBar: { from: [15, 21.9], to: [64, 23.1], half: 2.4, topY: 45.45 },
    bosses: [
      { center: [0.45, -23.5], r: 5.75 },
      { center: [-39.04, -1.86], r: 8.95 },
      { center: [39.08, -0.05], r: 8.95 },
      { center: [50.45, 22.55], r: 8.95 },
      { center: [-19.03, 52.27], r: 9.0 },
    ],
  },

  // ---- bearing hub ------------------------------------------------------------
  hub: {
    center: [-0.42, 21.5], radius: 21.85, topY: 58.38, draft: 0.02, edge: 2.0, fillet: 1.0,
    dimples: { points: [[-11.1, 15.1], [10.5, 15.5], [-0.8, 34.2]], radius: 2.4, tipRadius: 1.3, depth: 2.5 },
    centreHole: { center: [-0.6, 21.5], radius: 1.5 },
    bites: [{ center: [-19.7, 31.5], r: 2.2, y: 47.36 }, { center: [-1.1, 43.4], r: 2.2, y: 50.35 }],
    drillTop: [{ center: [-19.7, 31.5], r: 1.4, y: 45.3 }, { center: [-1.1, 43.5], r: 1.4, y: 47.5 }],
    drillBottom: [{ center: [-20.1, 31.6], r: 1.55, y: 42.3 }, { center: [-1.35, 43.9], r: 1.55, y: 28.6 }],
    bore: { center: [-0.42, 21.94], radius: 16.0, topY: 52.0, innerRadius: 10.1, innerTopY: 53.35, edge: 0.6 },
  },

  // ---- air vents through the deck ----------------------------------------------
  vents: {
    draft: 0.02, edge: 0.6, outerRadius: 57.4,
    sectors: [                                                 // cut from an annulus between hub and rim
      { inner: 31.2, corners: [[9.9, -37, 0], [5.6, -7.2, 0], [22.0, 0.1, 0], [45, -22.4, 0], [30, -50, 0]], r: 3.8 },
      { inner: 31.3, corners: [[-9.4, -37, 0], [-4.9, -7.0, 0], [-22.6, -1.2, 0], [-44, -23.7, 0], [-30, -50, 0]], r: 3.8 },
      { inner: 0, outer: 57.0, corners: [[31.0, 28.1, 0], [23.9, 41.8, 0], [45, 58.7, 0], [70, 60, 0], [70, 38.4, 0]], r: 4.6 },
      { inner: 0, outer: 56.8, corners: [[-39.9, 46.0, 0], [-24.2, 60.6, 0], [-31.5, 73.5, 0], [-55, 60, 0], [-52.0, 52.3, 0]], r: 5.6 },
    ],
  },

  // ---- terminal corner: recessed pocket with raised pad ---------------------------
  recess: {
    floor: 30.3, tilt: -0.27, draft: 0.05, fillet: 1.6, edge: 1.2,
    areas: [
      [[-37.6, 95, 0], [-20.7, 62.7, 2.5], [-14.0, 61.9, 1.2], [-12.2, 66, 0], [0, 66, 0], [0, 95, 0]],
      [[-1, 43.5, 0], [15.3, 43.5, 2.5], [61, 94.4, 0], [-1, 95, 0]],
    ],
    slot: { outline: [[-9.2, 45.7, 2.4], [0, 45.7, 0], [0, 62.0, 0], [-9.7, 62.0, 1.6], [-10.6, 54, 0]], bossCenter: [-19.03, 52.27], bossClear: 10.2, draft: 0 },
    block: { outline: [[-39, 90, 0], [-22.9, 60.0, 2], [-17, 58.9, 0], [-13.3, 55.6, 0], [-12.7, 47, 0], [-12.7, 40.0, 1.6], [15.4, 40.2, 3.5], [59, 88, 0]], bottomY: 26.1, tilt: -0.44, fillet: 1.0 },
    pad: { topY: 34.32, circles: [[21.17, 60.95, 9.3], [17.1, 73.8, 5.9]], web: [[4, 62.4, 0], [16, 60, 0], [18, 78.6, 0], [4, 78.6, 0]], blend: 3 },
  },

  // ---- square blade-terminal housings ----------------------------------------------
  terminals: {
    topY: 50.38, edge: 1.35, draft: 0.02, fillet: 1.2, socketFloor: 36.95, seatY: 35.55, seatRadius: 8.3, hole: 5.02,
    side: { x: [-75, -41.3], z: [8.55, 32.55], corner: 4.2, socket: { x: [-61.45, -44.25], z: [11.9, 29.3], corner: 1.4 }, seat: [-52.95, 20.55],
      bump: { center: [-42.1, 20.7], r: 4.6, blend: 2 },
      block: { outline: [[-70, 9.7, 0], [-43.0, 9.9, 2], [-43.4, 31.0, 2], [-70, 31.0, 0]], bottomY: 26.45 } },
    front: { x: [-13.5, 10.45], z: [62.2, 97], corner: 4.0, socket: { x: [-10.15, 7.2], z: [65.55, 82.85], corner: 1.4 }, seat: [-1.46, 74.13],
      rib: { from: [-1.15, 43.4], to: [-1.15, 66], half: 1.6, draft: 0.066, blend: 3.2, endBoss: 2.7 } },
    wallDraft: 0.045, wallDraftY: 36, holeFlare: 1.2, holeFlareY: 29.5,
  },

  // ---- through holes: top/bottom radius -------------------------------------------
  holes: [
    { center: [-39.04, -1.86], r: 6.3 }, { center: [39.08, -0.05], r: 6.3 }, { center: [21.17, 60.95], r: 6.32 },
    { center: [17.12, 73.75], r: 2.16, edge: 0.7 }, { center: [50.55, 22.5], r: 4.15 }, { center: [0.45, -23.5], r: 1.95, edge: 0.9 },
    { center: [-19.35, 52.35], r: 2.6 },
  ],
  bossGroove: { center: [-19.03, 52.27], outer: 6.04, inner: 3.9, floor: 42.5, pinTop: 45.75 },

  // ---- underside bosses and brush-holder seats ------------------------------------
  under: {
    bosses: [{ center: [50.45, 22.65], r: 7.45, y: 35.7 }, { center: [0.5, -23.55], r: 7.3, y: 36.0 },
             { center: [-39.04, -1.86], r: 8.6, y: 38.95 }, { center: [39.08, -0.05], r: 8.6, y: 38.75 }],
    nutBoss: { center: [-19.4, 52.3], r: 6.95, y: 27.8, floor: 34.9,
      socket: [[-27.5, 48.4, 0], [-24.9, 49.3, 0], [-21.8, 47.75, 1], [-17.6, 47.75, 1.2], [-14.9, 52.2, 1.2], [-17.2, 56.3, 1.2], [-21.6, 56.3, 1], [-25.2, 53.9, 0], [-27.5, 54.5, 0]],
      tongue: { y: 34.6, outline: [[-30.8, 49.8, 1], [-17, 42.0, 1.5], [-12, 44, 0], [-12, 56, 0], [-22, 59.4, 1], [-30.8, 54.2, 1]] } },
    clampSeat: { length: 20.4, width: 3.4, height: 3.6, midLength: 10.6, midHeight: 6.6, legWidth: 5.0, legReach: 5.9, legHeight: 3.8, edge: 0.45 },
    clampSeats: [ // angle = direction of the bar; side = which side of the bar the leg is on
      { center: [8.5, 50.8], angle: 90, side: 1, base: 26.1 }, { center: [-10.9, 50.5], angle: 90, side: -1, base: 26.1 },
      { center: [-31.25, 26.55], angle: -27.6, side: 1, base: 39.25 }, { center: [-22.4, 43.25], angle: -27.6, side: -1, base: 39.2 },
    ],
  },
};
