// All dimensions in millimetres / degrees, measured from the scan.
// Local frame: sprocket axis = +Z, back face at z = 0. build.mjs maps it to Y-up metres.
export const params = {
  axis: { x: 0.0, y: 0.495 },          // axis position in the scan frame

  chain: { pitch: 15.875, teeth: 13 }, // 520-type chain, 13T
  plate: { thickness: 5.83 },

  tooth: {
    crestPhase: 7.65,                  // direction of the first tooth
    rootBelowPitch: 5.015,             // root circle  = pitch radius - this
    tipAbovePitch: 2.648,              // tip circle   = pitch radius + this
    seatRadius: 5.50,                  // concave roller seat
    seatAngle: 60.65,                  // half opening of the seat arc
    flankLength: 2.795,                // straight flank between seat and tip arc
    flankTipRadius: 6.30,              // convex upper flank
    cornerRadius: 0.30,                // tip corner
  },
  bevel: {                             // side relief of the teeth (both faces)
    belowTip: 6.0,                     // starts at tip radius - this
    radius: 15.875,
    entryAngle: 3.6,                   // slope at the start
  },
  pocket: {                            // ball-nose mud reliefs in every tooth gap (both faces)
    enabled: true,
    centreBelowPitch: 4.14,
    ballRadius: 5.49,
    ballCentreAboveFace: 4.345,
  },
  holes: {                             // lightening holes
    count: 8, radius: 2.50, circleRadius: 21.04, phase: -12.48,
    offset: { x: 0.228, y: -0.017 },   // bolt circle runs slightly off the bore axis
    chamferRadius: 3.02, chamferSlope: 0.41,
  },
  boss: { radius: 17.0, height: 8.80, edgeRadius: 0.28, filletRadius: 0.92 },
  spline: {
    count: 15, groovePhase: 1.975,
    grooveRadius: 12.528, landRadius: 11.03,
    flankAngle: 29.6, flankOffset: 0.7295, // flank: half width at the groove radius and its slope
    landCornerRadius: 0.7, grooveCornerRadius: 0.2,
    countersinkTop:    { radius: 13.14, slope: 0.40 },
    countersinkBottom: { radius: 13.11, slope: 0.35 },
  },
  mesh: { maxAngle: 6, maxStep: 0.35, holeSegments: 72, bossSegments: 240, toothColumns: 12, pocketRows: 10, filletRows: 8 },
  finish: { // satin, finely blasted alloy steel, bare grey
    color: [0.33, 0.335, 0.345], metalness: 1.0, roughness: 0.40, roughnessVariation: 0.07, colorVariation: 0.04,
    grain: 0.16, tileSize: 10, textureSize: 512, seed: 1901,
  },
};
