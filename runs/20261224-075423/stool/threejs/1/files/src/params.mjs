// All dimensions in millimetres / degrees. Everything in the model derives from these.
// Axes: X = width, Y = up, Z = depth (front = +Z). Origin: floor, centre of footprint.
export const PARAMS = {
  overall: { width: 500, height: 650, depth: 500 },

  seat: {
    width: 383,            // side to side
    thickness: 15,         // moulded plywood
    undersideHeight: 580.5,// floor -> underside of the flat part
    frontZ: 192,           // front edge of the seat
    bendInnerRadius: 50,   // radius of the top (concave) face
    bendAngle: 88,         // 90 = lip exactly vertical
    frontCornerRadius: 27,
    lipCornerRadius: 25,
    edgeEase: 1.2,         // rounding of the plywood arrises
    plies: 9,
  },

  legs: {
    // outer faces run straight from the footprint edge to these half-distances under the seat
    topOuterX: 151, topOuterZ: 156,
    // inner faces: vertical above the knee, tapering to the foot below it
    topInnerX: 106, topInnerZ: 115,
    footWidth: 26.5, footDepth: 25,
    kneeHeight: 510,
    kneeBlend: 13,         // +/- length over which the knee is softened
    edgeRadius: 2,
  },

  apron: { bottomHeight: 531, thickness: 18, setbackX: 6, setbackZ: 6.5, edgeRadius: 1 },

  stretchers: {
    height: 29, thickness: 16, setback: 7.5, edgeRadius: 1.8,
    frontBottom: 180, rearBottom: 180, sideBottom: 221,
  },

  detail: { arcSegments: 28, cornerSegments: 12, edgeSegments: 4, kneeSegments: 8 },

  // sRGB colours + finish
  material: {
    solid:  { dark: '#52300a', mid: '#89551e', light: '#b07734', roughness: 0.52, normalScale: 0.3 },
    veneer: { dark: '#64380d', mid: '#9a601d', light: '#cc8f41', roughness: 0.45, normalScale: 0.2 },
    edge:   { dark: '#80521a', light: '#ca9150', roughness: 0.6 },
    seed: 7,
    textureSize: 2048,
  },
};
