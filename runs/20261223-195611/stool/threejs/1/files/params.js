// All dimensions in METRES. Origin: centre of the footprint on the floor, +Y up, +Z front.
// Everything in the model is derived from these numbers.
export const PARAMS = {
  overall: { width: 0.50, height: 0.65, depth: 0.50 }, // feet define width/depth, lip defines height

  seat: {
    width: 0.381,
    frontZ: 0.1905,        // front edge
    rearZ: -0.2247,        // rear-most point of the raised lip
    topY: 0.596,           // height of the flat sitting surface
    thickness: 0.0155,     // moulded plywood
    bendRadius: 0.058,     // inside radius of the bend into the raised edge
    bendAngle: 80,         // degrees; 90 = lip exactly vertical
    frontCornerR: 0.034,
    lipCornerR: 0.026,
    edgeRound: 0.0012,     // eased edge of the plywood
    segments: { bend: 28, corner: 12, across: 20, flat: 8 },
  },

  leg: {
    // X = across the stool, Z = front/back. Distances from the centre planes.
    topOuterX: 0.150, topInnerX: 0.105,
    topOuterZ: 0.156, topInnerZ: 0.1155,
    footX: 0.0268, footZ: 0.0250,     // foot section
    kneeYX: 0.514, kneeYZ: 0.508,     // where the straight inner top turns into the taper
    kneeBlend: 0.024,                 // half-length over which the knee is softened
    edgeRound: 0.0025, footRound: 0.0015,
    sinkIntoSeat: 0.001,
  },

  apron: { bottomY: 0.5305, thickness: 0.020, recessFront: 0.0084, recessSide: 0.0080, edgeRound: 0.0015, embed: 0.010 },

  // stretchers: front/back pair sits lower than the side pair
  stretcher: {
    height: 0.029, thickness: 0.020, edgeRound: 0.0018, embed: 0.005,
    frontBackY: 0.1938, sideY: 0.2352,             // centre heights
    recessFrontBack: 0.008, recessSide: 0.008,     // set back from the outer leg faces
  },

  material: {
    woodRoughness: 0.50, seatRoughness: 0.40, edgeRoughness: 0.55, normalScale: 0.35,
    legTint: 0xffffff, railTint: 0xe9ebd8,
    texSize: 2048, woodTile: 0.70,                // metres covered by one solid-wood tile
  },
};
