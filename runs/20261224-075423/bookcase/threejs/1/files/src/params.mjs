// All dimensions in millimetres. Change values here and run `node build.mjs`.
export const P = {
  width: 805, height: 1905, depth: 335,          // overall envelope (cornice included)

  cornice: {
    height: 21, overhang: 22,                    // overhang on front and both sides; flush at the rear
    // [offset outwards from the post face, distance below the top]; offsets scale with `overhang`
    profile: [
      [19.0, 0], [20.6, 0.5], [21.6, 1.6], [22, 3.2], [21.8, 5.0], [21.0, 6.6], [19.6, 7.9],
      [17.2, 9.3], [14.6, 10.8], [12.2, 12.4], [10.0, 14.2], [8.2, 16.0],
      [7.4, 17.3], [6.6, 18.0], [4.2, 18.3], [4.0, 21],
    ],
  },

  post: { w: 40, d: 37, edgeR: 1.8 },
  foot: {
    height: 53, grooveH: 4, grooveDepth: 1.9,
    // [fraction of foot height from floor, fraction of the inward taper left]
    taper: [[0, 1], [0.12, 0.87], [0.27, 0.65], [0.42, 0.42], [0.56, 0.23], [0.68, 0.10], [0.80, 0.025], [0.90, 0]],
    taperW: 13, taperD: 12,                      // reduction of the inner faces at floor level
  },

  shelf: {
    count: 5, firstBottom: 64, pitch: 359,       // underside of the front lips
    lipH: 33, lipDepth: 24, lipR: 2.2,           // solid front edge
    board: 15,                                   // panel thickness, flush with the lip top
    seam: 0.6,                                   // visible joint between lip and board
    railed: [0, 2, 3],                           // shelves which carry a side rail
    gap: 0.6,
  },
  recess: 6,                                     // rails and lips sit behind the post faces

  sideRail: { h: 45, t: 18, r: 1.2 },
  topRail: { frontH: 26, sideH: 31, frontT: 24, rearH: 20, rearT: 16 },
  cleat: { h: 20 },                              // screwed cleats inside the top side rails

  cross: {                                       // X braces in the sides, half-lapped in one plane
    lathCut: 20,                                 // width measured along the horizontal end cut
    t: 14, setback: 2,                           // thickness, setback from the rail face
    bays: [[0, 2], [3, 'top']],                  // from railed shelf ... to underside of next rail
  },

  back: { t: 5, rabbetW: 15, recess: 0.2, bottom: 80, gap: 0.1, sideGap: 0.1, joint: 1.0, seamDrop: 2 },

  screws: {
    head: 5.6, proud: 0.2, edge: 5,                          // black screws in the back panels
    sideHeights: [                               // per panel, bottom to top
      [139, 266, 395], [503, 640, 762], [865, 986, 1124], [1224, 1348, 1483], [1584, 1718, 1836],
    ],
    topInset: 52, bottomInset: 32, topDrop: 5.5,
    brassHead: 7, brassInset: 20,                // brass screws in the cleats
  },

  materials: {                                   // sRGB factors applied to the procedural textures
    wood:  { tint: '#ffffff', roughness: 0.50 },
    crown: { tint: '#dfd3c9', roughness: 0.42 },
    ply:   { tint: '#ffffff', roughness: 0.52 },
    shelf: { tint: '#a1948c', roughness: 0.36 },
    black: { color: '#17130f', roughness: 0.45, metalness: 0.6 },
    brass: { color: '#c79a45', roughness: 0.28, metalness: 1.0 },
  },
  texture: { woodL: 1000, woodW: 250, woodPx: [2048, 512], plyPx: [1024, 2560], seed: 7 },
};
