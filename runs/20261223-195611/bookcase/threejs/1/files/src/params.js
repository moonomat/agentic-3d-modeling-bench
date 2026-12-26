// All dimensions in millimetres. Origin: floor centre; +Y up, +Z front, +X right.
// Change any value here and re-run `node src/build.mjs`.
export const P = {
  overall: { width: 805, height: 1905, depth: 335 },

  crown: {
    height: 19,
    overhang: 19,            // front and both sides; the back is flush
    // [overhang fraction, height fraction from the top] : nose, cove, bottom fillet
    nose: 0.30,              // height share of the rounded nose
    cove: 0.47,              // height share of the concave cove
    fillet: 0.17,            // overhang share left at the bottom fillet
    segments: 8,
  },

  leg: {
    size: 38, edge: 1.6,
    groove: { y: 57, height: 2.6, depth: 1.3 },
    foot: { bottom: 26, edge: 2.5, steps: 8 }, // width at floor; only the two inner faces curve in
  },

  rail: {                    // side rails, flush with the X braces
    recess: 4, thickness: 18, height: 44, lip: 9, // lip = rise above the shelf surface
    topHeight: 28, edge: 1.4,
  },

  brace: { width: 19.5, edge: 1.2, cornerCut: 3.4 }, // thickness/recess follow the rail

  shelf: {
    tops: [1535, 1175.5, 815, 454, 100], // upper surfaces, top to bottom
    withRails: [false, true, true, false, true],
    board: 18, boardEdge: 0.5,
    nosing: { height: 33, depth: 18, recess: 8, edge: 1.5 },
  },

  apron: { height: 25, depth: 18, recess: 2, edge: 1.2 },
  backRail: { height: 22, depth: 18, edge: 1 },
  cleat: { height: 20, thickness: 20, edge: 0.8, screwInset: 20 },

  back: {
    thickness: 5, inset: 0.6, legRebate: 12, seamDrop: 1, gap: 0.7, edge: 0.5,
    bottomBelowShelf: 17,    // lower edge relative to the lowest shelf surface
  },

  screws: {
    back: { diameter: 7, sideInset: 6.5, rows: [0.143, 0.5, 0.857], topInset: 6, cornerInset: 53, bottomCornerInset: 33 },
    cleat: { diameter: 9 },
  },

  // sRGB finish colours, 0-255
  finish: {
    solid: [141, 102, 77],
    plyFront: [137, 104, 83],
    plyBack: [145, 111, 90],
    shelf: [86, 58, 42],
    roughness: { solid: 0.55, ply: 0.6, shelf: 0.45 },
  },
  texture: {
    solid: { lengthMm: 1024, widthMm: 512, pxPerMm: 2 },
    ply: { pxPerMm: 1.45 },
  },
};
