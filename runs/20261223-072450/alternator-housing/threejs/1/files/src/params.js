// Alternator rear housing – all driving dimensions, millimetres.
// x / z as in the scan, y up. "tilt" is the small lean of the parting / inner side
// relative to the outer casting (y shifts by tilt.slope * z on everything seen from below).
export const P = {
  seg: { big: 256, arc: 40, fillet: 5 },
  tilt: { slope: -0.0103 },

  barrel: {
    c: [-0.43, 22.05], top: 43.45, topRound: 3.1, cFlange: [-0.72, 22.05],
    rTop: 65.05, rLow: 65.3, stepTop: -0.1, stepLow: -3.2,
    rFlange: 68.45, rRim: 68.6, rim: -14.6, rimRound: 0.7,
  },
  ear: {
    tip: [1.3, -63.7], rTip: 13.75,
    cornerR: [52.8, -16.8], cornerL: [-51.8, -19.2], rCorner: 2.25,
    bottom: 34.8, bottomRound: 0.6, fillet: 1.5,
    backR: 69.95, backC: [-0.33, 22.05], flankDraft: 1.0, facetDraftTop: 0.9, facetDraftLow: 2.3,
    bossR: 13.1, bossC: [1.4, -63.6], bossTop: 48.02,
    hole: [1.2, -63.7], rHole: 5.0, spotR: 7.7, spotGroove: 0.45, spotTop: 48.1, spotBottom: 35.95,
    underCut: { r: 14.5, c: [0.3, -64], y: 35.72, tiltDeg: 2.2 },
    pockets: [
      [[-13.3, -58.7], [-19.9, -51.1], [-17.5, -47.9], [-8.2, -49.5], [-10.7, -55.7]],
      [[15.2, -57.9], [9.8, -52.0], [10.2, -49.5], [19.1, -47.0], [20.6, -49.6], [18.2, -53.9]],
    ],
    pocketCorner: 2.2,
    plate: { from: [-49, -25.7], to: [-14, -66.8], out: 1.35, y0: 35.3, y1: 42.9 }, // raised label pad
  },
  lugs: { draft: 0.25, top: 5.35, round: 1.6, neck: 2.4,
    list: [{ c: [-1.88, 91.25], r: 7.63, hole: [-1.9, 91.0], dir: 90 }, { c: [-59.95, -14.8], r: 7.5, hole: [-60.3, -15.2], dir: 212 }, { c: [60.32, -12.15], r: 7.67, hole: [60.5, -12.7], dir: -31 }],
    thread: { rMinor: 2.5, rMajor: 3.0, pitch: 1.0, csk: 3.7 } },

  cavity: {
    c: [-0.57, 21.45], cBack: [-0.6, 21.85],
    ceiling: 39.63, ceilRound: 1.6,
    front: { rTop: 61.35, rLow: 61.88 }, back: { rTop: 64.25, rLow: 65.55, coneTop: -2.0, coneLow: -4.1 },
    backFrom: 224.3, backTo: 317.8, blend: 2.6,
    coneTop: 0.1, coneLow: -4.7,
    spigotR: 66.25, spigotBackR: 68.15, spigotBackC: [-0.6, 22.55], rimEdge: 0.5,
    padR: 62.65, padFace: -14.05, padFaceR: 66.3,
    pads: [[78.0, 105.0], [199.2, 224.5], [317.6, 344.2]], padBlend: 4.5,
  },

  // raised web on top: bosses, spokes, ring, 47.35 level
  web: {
    top: 47.38, flare: 1.4, round: 1.6, draft: 5, pocketCorner: 3.2, ringR: 63.2,
    hubC: [-0.38, 21.67],
    ends: [[[-51.9, -19], [-53.0, -10.6]], [[52.9, -16.8], [54.0, -8.6]]], endW: 4.0,
    diode: [{ c: [-39.1, -1.9] }, { c: [39.08, -0.1] }], diodeR: 8.95, spokeW: 5.0,
    diodeHole: 6.2, diodeUnderR: 8.9, diodeUnder: 38.78,
    topSpoke: { x: 0.35, w: 6.3 }, front: { c: [0.45, -23.5], r: 5.95, hole: 2.1, underR: 7.35, under: 35.78 },
    right: { c: [50.55, 22.5], r: 9.1, hole: 4.1, underR: 7.4, under: 35.85, ribTop: 45.35, ribZ: 22.3, ribW: 4.6 },
    diagR: { from: [15.5, 37.9], to: [43.2, 65.9], w: 4.5 },
    diagL: { from: [-20.2, 32.2], to: [-54.8, 50.3], w: 4.4 },
    nutRing: { c: [-19.1, 52.3], r: 9.05, bore: 6.15, boreFloor: 42.4 },
  },
  hub: { r: 21.72, top: 58.35, round: 1.2, flare: 1.7,
    notches: [{ c: [-20.2, 31.4], r: 2.7 }, { c: [-1.15, 43.9], r: 2.5 }],
    dimples: [[-11.1, 15.1], [10.6, 15.6], [-0.7, 34.2]], dimple: { r0: 2.25, r1: 1.3, y: 56.0 },
    centre: { c: [-0.6, 21.7], r: 1.6 },
    bore: { c: [-0.42, 21.97], r: 16.0, floor: 52.1, mouth: 0.7, r2: 10.02, floor2: 53.35,
      groove: { r: 18.6, y0: 44.4, y1: 47.6 } },
    oring: { c: [-0.05, 22.75], r: 17.15, tube: 1.42, y: 46.0 },
    pins: [{ c: [-19.75, 31.45] }, { c: [-1.1, 43.6] }], pinR: 1.55, pinBossR: 4.0 },

  // square terminal sockets with counterbored hole
  socketL: { x: [-65.1, -40.8], z: [8.55, 32.5], corner: 4.2, top: 50.35, round: 1.3, flare: 1.6, rot: 1.2,
    inX: [-61.55, -44.3], inZ: [11.85, 29.15], inCorner: 1.8, bump: { c: [-41.6, 21.0], r: 4.2 },
    seat: 36.8, spot: 35.55, spotR: 8.25, hole: [-53.2, 20.55], holeR: 4.93, chamfer: [6.25, 29.0, 26.4],
    under: { x: [-75, -43.2], z: [9.8, 31.0], y: 26.63 } },
  socketB: { x: [-13.55, 10.35], z: [62.1, 86.5], corner: 4.2, top: 50.38, round: 1.3, flare: 1.2, rot: 1.2,
    inX: [-10.1, 7.2], inZ: [65.45, 82.8], inCorner: 1.8,
    seat: 36.8, spot: 35.55, spotR: 8.25, hole: [-1.5, 74.2], holeR: 4.95, chamfer: [6.4, 29.0, 26.1],
    rib: { x: -1.1, w: 4.3, z0: 40, z1: 66, blend: 3.5, draft: 4 } },

  // sunken floor behind socket B
  low: { floor: 30.62, floorTilt: -0.0045, round: 1.4, edge: 0.9, draft: 2.5, corner: 2.4,
    right: [[-1, 43.0], [15.4, 43.7], [40.6, 71.6], [62, 95], [-1, 105]],
    left: [[-1, 61.6], [-13.4, 61.7], [-20.6, 62.6], [-41, 102.2], [-1, 105]],
    slot: [[-2.0, 45.6], [-6.4, 45.8], [-8.8, 50.0], [-9.2, 56.5], [-7.8, 61.0], [-2.0, 61.0]],
    under: { y: 26.68, poly: [[-12.6, 40.1], [16.0, 40.5], [40.0, 66.7], [68.5, 98], [-42, 98], [-22.4, 59.2], [-21.5, 58.2], [-15.5, 58.2], [-13.2, 55.5], [-13.2, 48.5], [-12.6, 46.5]] },
    platform: { top: 34.33, big: [21.1, 61.0], rBig: 9.2, small: [17.1, 73.9], rSmall: 5.9, box: [5, 62.5, 17, 79.6] },
    holeBig: 6.22, holeSmall: 2.05 },

  nut: { c: [-19.4, 52.5], boreTop: 2.55, boreLow: 2.1, collarR: 3.95, collarTop: 45.9,
    bossR: 7.0, bossY: 28.5, hexAF: 7.8, hexRot: 0, hexTop: 35.4,
    pad: [[-30.5, 49.2], [-30.5, 53.2], [-21.5, 59.4], [-12, 59.4], [-12, 41.0], [-15.5, 41.0], [-24, 46.0]], padY: 35.0, openX: -24.0 },

  // staked clip posts on the underside: bar + raised block + side tab
  clips: [
    { c: [-11.0, 50.8], rot: 90, tab: -1, bar: [20.4, 3.0], block: [10.4, 3.9], tabW: 5.0, tabTo: 5.9, y: 22.95, yb: 19.9, root: 28 },
    { c: [8.5, 51.0], rot: 90, tab: 1, bar: [20.4, 3.0], block: [10.2, 3.6], tabW: 5.2, tabTo: 5.9, y: 22.95, yb: 19.75, root: 28 },
    { c: [-31.0, 26.6], rot: -27.5, tab: 1, bar: [20.2, 3.1], block: [10.0, 4.0], tabW: 4.6, tabTo: 6.0, y: 35.85, yb: 32.75, root: 41 },
    { c: [-21.9, 43.4], rot: -27.5, tab: -1, bar: [19.6, 3.1], block: [9.4, 4.0], tabW: 4.6, tabTo: 6.0, y: 35.95, yb: 33.2, root: 41 },
  ],
  ejectors: { depth: 0.25, list: [[-5.8, -34.6, 3], [7, -34.4, 3], [-26.1, 6.8, 3.8], [19.9, 6.0, 3.8], [34.4, 22.2, 3.8], [-26.7, 35.0, 2.9], [-51, 38.7, 3.9]],
    low: [[-1.4, 51, 3.0]], ear: [[-19, -53, 3.9], [21, -52.3, 3.0]] },

  // windows: annulus sector between rIn/rOut clipped by a polygon, corners rounded
  vents: {
    c: [-0.4, 22.0], corner: 4.6, edge: 1.3, list: [
      { rIn: 31.7, rOut: 57.5, poly: [[-9.95, -38], [-3.17, 0], [-18, 3.35], [-50, -29.77], [-50, -60], [-9.95, -60]] },
      { rIn: 31.7, rOut: 57.5, poly: [[10.75, -38], [3.1, 0], [18, 4.1], [50, -27.6], [50, -60], [10.75, -60]] },
      { rIn: 0, rOut: 56.6, poly: [[30.4, 28.9], [75, 38.4], [75, 82.6], [24.2, 41.4]] },
      { rIn: 0, rOut: 56.6, poly: [[-39.6, 45.9], [-23.9, 62.2], [-34, 75.6], [-60, 75], [-60, 60.8]] },
    ] },
};
