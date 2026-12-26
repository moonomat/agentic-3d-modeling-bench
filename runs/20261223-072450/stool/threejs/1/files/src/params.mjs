// All dimensions in centimetres. X = width, Y = up, Z = depth (front = +Z).
// Everything in stool.mjs is derived from these numbers; edit and re-run `node build.mjs`.
export const PARAMS = {
  overall: { width: 50, height: 65, depth: 50 },   // bounding box (feet W x D, lip top H)

  seat: {
    width: 38.15,
    thickness: 1.55,
    undersideY: 58.0,        // = top of legs and aprons
    frontZ: 18.95,           // front edge
    backZ: -22.35,           // rearmost point of the raised lip
    bendRadius: 5.55,        // inner radius of the bend
    bendAngle: 85,           // degrees, 90 = vertical lip
    cornerRadiusFront: 3.4,  // plan radius of front corners
    cornerRadiusBack: 2.8,   // radius of the lip's upper corners
    edgeRound: 0.12,         // eased plywood edge
    plies: 7,
  },

  leg: {
    topHalfWidth: 14.97,     // outer face, measured at undersideY
    topHalfDepth: 15.6,
    topThickX: 4.46, topThickZ: 4.15,   // section at the top
    footThickX: 2.67, footThickZ: 2.5,  // section at the floor
    kneeY: 52,               // above: inner faces vertical, below: tapered to the foot
    kneeBlend: 2.6,          // half length of the smooth transition
    edgeRadius: 0.28,
    footBevel: 0.12,
  },

  apron: { height: 5, thickness: 2, recess: 0.8, edgeRadius: 0.18 },

  stretcher: {
    height: 2.9, thickness: 1.7, recess: 0.7, edgeRadius: 0.22,
    frontBackY: 17.95,       // underside of the front and rear stretchers
    sideY: 22.1,             // underside of the left and right stretchers
  },

  joint: { embed: 0.05 },    // how far rails run into the leg faces

  finish: {
    seatRoughness: 0.42, solidRoughness: 0.5, edgeRoughness: 0.56,
    normalStrength: 0.5,
    texelsPerCm: { veneer: 32, solid: 50, edge: 24 },
    seed: 7,
  },

  detail: { cornerSegs: 5, planSegs: 14, bendSegs: 28, kneeSegs: 12, seatCols: 12 },
};
