// Parametric dimensions of the alternator end housing.  Millimetres / degrees.
// Nominal frame: axis of the bearing = origin, x = right, v = towards the mounting ear, h = up (rear face).
export const P = {
  tol: 0.006,                                   // chord tolerance of all arcs
  place: { yaw: -1.15, x: -0.45, v: -21.7 },    // pose of the part in the scan's coordinate system
  coreTilt: { deg: 0.6, pivotH: 44 },           // inner mould half (cavity, rim face) leans relative to the outer half

  body: { R: 65.0, draft: 0.55, top: 43.45, topRound: 2.8, bottom: -1.0, center: [0, -0.3] },
  skirt: { center: [-0.15, -0.6], R: 68.75, Rtop: 65.6, shoulderLow: -3.6, shoulderHigh: 0.0, shoulderRound: 1.6, rimH: -14.9, rimRound: 0.7 },
  backWall: { center: [0, 0.58], Rtop: 69.25, hTop: 33, Rbot: 68.8, hBot: -10, halfWTop: 50.1, halfWBot: 52.7, underFillet: 1.2, gussetDraft: 1.2 },

  cavity: { R: 61.25, Rlow: 62.15, top: 39.45, round: 0.8, shoulderH: 0, registerR: 66.65, registerH: -4.7 },
  backCavity: { center: [0, 0], R: 64.1, halfW: 45.6, draft: 0.55, corner: 1.2, coneH: -2, registerH: -4.2, coneGrow: 2.17 },
  pads: { faceH: -14.35, R: 62.25, top: 1.5, ledge: 0.6, ledgeH: -4.5, list: [{ a0: 126, a1: 162.8 }, { a0: 16.2, a1: 54 }, { a0: -104.3, a1: -75.7 }], round: 1.6 },

  ear: { r: 85.0, R: 14.2, cornerX: 52.1, skew: 0.25, cornerV: 39.75, cornerR: 2.6, under: 34.65,
         boss: { R: 13.75, h: 48.0, round: 0.45 }, groove: { r: 7.5, w: 0.75, d: 0.45 }, hole: 5.0, chamfer: 0.35,
         spot: { R: 7.6, h: 35.95 }, tiltSpot: { R: 14, h0: 35.72, deg: 2.1 },
         gate: { t0: 0.1, t1: 0.80, out: 0.95, h0: 35.9, h1: 43.4 } },
  earPocket: { floor: 43.42, pts: [[-13.6, 80.6, 2.1], [-24.6, 67.2, 3.1], [-8.5, 70.7, 1.2]], pitch: 28.2 },

  ribs: { h: 47.4, topRound: 1.75, corner: 1.8, foot: 2.2, draft: 4, refH: 46, bandR: 63.0, bandCorner: 3, web: 2.3,
          hubR: 21.7, blend: 2.6,
          spoke: { angles: [30, 150], w: 4.7, r0: 61.25, r1: 64.4, r2: 64.9 },
          vertical: { x: 0.0, w0: 5.7, w1: 5.9 },
          diagA: { from: [-19.2, -11.0], to: [-54.3, -29.95], w: 4.3 },
          diagB: { from: [13.6, -13.5], to: [44.1, -42.9], w: 4.5 } },
  sideRib: { h: 45.35, w: 5.2, r1: 66.0 },

  bosses: { r: 45.2,
    big: { angles: [30, 150], R: 9.05, hole: 6.28, under: { R: 8.75, h: 38.5 } },
    top: { angle: 90, R: 5.95, hole: 2.0, cs: 3.0, csDepth: 1.6, under: { R: 7.3, h: 35.6 } },
    bplus: { r: 51.0, angle: 0, R: 8.95, hole: 4.2, cs: 5.1, csDepth: 0.7, under: { R: 7.45, h: 35.66 } } },

  windows: { lip: 0.8, list: [
    { r0: 31.2, r1: 57.05, a0: 99.5, a1: 134.7, corner: 4.0, under: 39.9 },
    { r0: 31.2, r1: 57.05, a0: 45.1, a1: 80.5, corner: 4.0, under: 39.9 },
    { r0: 31.2, r1: 56.9, a0: -37.7, a1: -11.6, corner: 4.0, under: 39.3 },
    { r0: 45.3, r1: 57.0, a0: -147.0, a1: -120.1, corner: 4.6, under: 39.1 }] },

  hub: { R: 21.85, draft: 1.0, top: 58.33, topRound: 1.7, foot: 2.0,
         bore: { R: 16.05, top: 52.07, mouth: 1.0 }, recess: { R: 10.1, top: 53.36 }, hole: 1.75,
         pins: { r: 12.55, angles: [30, 150, 270], R: 2.45, r2: 1.35, floor: 55.95 },
         notches: [{ r: 21.65, a: -152.2, floor: 45.9, from: 47.4, under: 41.85 }, { r: 22.0, a: -90, floor: 48.5, from: 50.3, under: 28.1 }],
         notchR: 2.25, notchHole: 1.65 },
  snapRing: { h: 45.8, wire: 1.15, R: 16.42, shift: 0.72, dir: -49, gapAt: -111, gap: 44, grooveR: 17.35, grooveH: 2.5 },

  low: { floor: 30.38, edgeRound: 1.1, foot: 1.6, wallDraft: 4.2, exitRound: 2.0, wallFillet: 1.5, refH: 38, lip: 0.8, under: 26.45, underRound: 0.9,
    pocketA: [[-12.2, -40.1, 2.0], [-19.6, -41.4, 3.2], [-32.5, -66, 1], [-12.2, -75, 1]],
    pocketB: [[-3.2, -23.6, 1.0], [-7.7, -26.0, 2.5], [-8.6, -34.5, 3], [-10.7, -39.2, 1.5], [-8.9, -42.0, 1], [-5, -80, 1], [60, -80, 1], [59.2, -66.3, 1], [15.3, -21.7, 3], [1.5, -21.7, 1.0]],
    block: [[-11.6, -18.4, 2.0], [16.4, -18.4, 4.5], [64, -67.8, 1], [40, -95, 1], [-51.3, -95, 1], [-20.3, -37.0, 1.0], [-11.6, -33.5, 0.5]],
    step: { h: 34.3, pts: [[-10.9, -35.7, 0.9], [-6.9, -35.7, 0.9], [-6.9, -44, 0.9], [-10.9, -44, 0.9]] },
    padLinks: [[[8, -40.6], [22.4, -38.8], [18.6, -51.7], [8, -58]], [[22.4, -38.8], [33, -41.5], [38, -38], [26, -25], [20.2, -27.5]]],
    padH: 34.25, padBig: { r: 44.85, a: -60, R: 9.0, hole: 6.32 }, padSmall: { r: 55.0, a: -70.2, R: 5.85 },
    thread: { minor: 2.1, major: 2.42, pitch: 0.8, cs: 2.9 } },

  sockets: { r: 52.6, side: 23.9, corner: 4.5, inner: 17.55, innerCorner: 1.6, top: 50.35, topRound: 1.0, floor: 37.05,
    spot: { R: 8.6, h: 35.5 }, hole: 5.05, exit: 2.4, draft: 1.4,
    left: { angle: 180, foot: 1.6, bumpR: 4.2, bumpAt: 41.1, under: 26.5, underW: 21.5, underX: -42.6, underCorner: 2.6 },
    bottom: { angle: 270, ribW: 3.3, blend: 3.6, ribDraft: 4.2 } },

  df: { r: 35.9, a: -120.3, R: 9.05, well: 6.05, wellFloor: 42.5, stub: { r0: 4.3, r1: 3.3, h: 45.9, bore: 2.75 }, hole: 2.25,
    pad: { h: 35.0, R: 7.6, lobe: [-27.6, -30.6], lobeR: 2.6, web: [-13.6, -22.9], webR: 2 }, cup: { R: 7.15, h: 28.05, hexAF: 7.95, slot: 4.9 } },

  clips: { r: 28.8, spacing: 19.75, w: 3.3, len: 20, mid: 10.3, crossW: 4.8, crossTo: 4.1, crossOff: -0.6, ends: 3.75, mids: 6.3,
    at: [{ a: -90, x0: -0.2, base: 26.45 }, { a: -151.3, x0: 0.0, base: 39.3, dr: 0.7 }], seg: 0.45 },

  ejectorMarks: { depth: 0.3, big: 4.1, small: 3.3, list: [[-50.2, -18.2, 1], [-25.4, 13.9, 1], [19.9, 15.8, 1], [34.7, -0.1, 1], [-6.5, 55.9, 0], [6.1, 55.9, 0], [-26.3, -14.3, 0]],
    low: [[-0.2, -29.2, 0]], ear: [[-19.6, 74.4], [20.0, 74.8]] },

  lugs: { r: 69.55, angles: [30, 150, 270], shiftV: 0.35, Rtop: 7.45, Rbot: 8.0, top: 5.35, topRound: 1.3, blend: 2.6,
    hole: 2.55, topDepth: 7.5, bottomHole: 2.75, bottomDepth: 3.2, cs: 0.7 },

  materials: {
    cast:     { color: 0xb3b4b2, metalness: 0.85, roughness: 1.0, tile: 22 },   // roughness is carried by the texture
    machined: { color: 0xcfd1d2, metalness: 0.95, roughness: 1.0, tile: 7 },
    steel:    { color: 0x74767a, metalness: 1.0, roughness: 0.38 },
  },
};
