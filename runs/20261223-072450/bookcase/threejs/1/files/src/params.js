// All dimensions in centimetres. Heights ("...Y") are measured DOWN from the top of the
// bookcase, depths ("...D") are measured FORWARD from the back plane
// (the overall depth includes the slightly proud heads of the back screws).
export const P = {
  width: 80.5, height: 190.5, depth: 33.5,

  top: {
    thickness: 1.95, sideOverhang: 2.05, frontOverhang: 2.2,
    // crown profile, [inset from outer edge, distance below top]
    edgeRadius: 0.24, bandHeight: 0.58, coveEnd: [1.5, 1.58], coveSag: 0.16, filletRadius: 0.14,
  },

  post: { width: 4.0, depth: 3.7, radius: 0.24 },
  foot: {
    grooveY: 184.95, grooveHeight: 0.4, grooveDepth: 0.16,
    taperX: 0.34, taperZ: 0.32,          // fraction of post removed on the inner faces at the floor
    curve: [[0.10, 0], [0.22, 0.02], [0.34, 0.075], [0.46, 0.17], [0.58, 0.31], [0.70, 0.49], [0.82, 0.69], [0.92, 0.87], [0.97, 0.96]],
    bottomChamfer: 0.15,
  },

  shelves: {
    firstTopY: 36.8, pitch: 35.9, count: 5,
    boardThickness: 1.6, lipHeight: 3.2, lipDepth: 2.0, lipRecess: 0.3, lipRadius: 0.28,
    clearance: 0.05,
  },

  topRail: { frontHeight: 2.3, rearHeight: 2.4, thickness: 2.0, sideHeight: 3.1 },
  sideRail: { thickness: 2.2, recess: 0.3, height: 4.4, aboveShelf: 0.8, radius: 0.16,
              atShelves: [1, 2, 4] },     // which shelves (0 = highest) carry a side rail
  brace: { cutWidth: 1.96, radius: 0.12, bays: [['top', 1], [2, 4]] }, // X between rail pairs

  cleat: { height: 1.85, thickness: 2.0, screwInset: 2.0, screwRadius: 0.36 },

  back: {
    thickness: 0.5, setback: 0, screwProud: 0.045, inset: 2.5, seamGap: 0.05, seamBelowShelfTop: 0.1,
    screwRadius: 0.32, screwEdge: 0.6,
    sideScrews: [0.135, 0.46, 0.83],      // along each panel height
    topScrews: [0.075, 0.5, 0.93], bottomScrews: [0.045, 0.5, 0.95],
  },

  materials: {
    frame: { color: 0xffffff, roughness: 0.48 },
    shelf: { color: 0x866d5b, roughness: 0.42 },   // multiplies the shared wood texture
    ply:   { color: 0xffffff, roughness: 0.52 },
    edgeGlaze: 0.62,                               // darker stain on eased edges
  },
};
