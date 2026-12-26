// All dimensions in millimetres / degrees, in the wheel frame:
//   Z = wheel axle (+Z = sprocket side), X/Y = wheel plane, angles counted from +X towards +Y.
// Profiles are lists of [z, r, filletRadius?]; walking along a profile the outside is on the left.
export const PARAMS = {
  // Pose of the wheel frame inside the scan's world frame (metres, Y up).
  pose: { origin: [0.00469185, -0.00046963, -0.00005585], axis: [-0.01564483, 0.03218662, 0.99935943] },

  tyre: {
    z: -29.25, offset: [-0.2, -0.3], pitches: 46,
    phase: 0.885, otherSidePhase: 0.51,          // lug centre as a fraction of one pitch; second side is staggered
    sectionR: 262,                               // section centre; angles below are measured around it, 0 = crown
    // half section of the untouched tread/sidewall surface: [axial distance from centre, radius]
    land: [[0,314.4],[5,314.5],[10.5,314.2],[16,313.5],[20.2,313],[25,311.9],[30,310.3],[33.4,308.7],[36,307],[38.5,305],
      [41,302.7],[42.5,300.9],[44.6,298.3],[46.5,295.9],[48.4,293.5],[50.5,291.2],[50.8,288.9],[50,285.6],[49,282],[48.4,279],[47.8,275.2],
      [46.7,269.4],[45,264.4],[43.1,259.7],[40.8,255.4],[38.5,251.5],[36.3,247.9],[34.7,246.5],[32.8,245.3],[31.3,244],[29,241.5]],
    // floor of the shoulder grooves, runs out into the sidewall
    floor: [[33.6,302.4],[35.2,301.2],[37.5,299.6],[41.6,295.7],[42.1,292.7],[43.7,290.4],[45.1,288],[46.2,285.5],[47.1,283],[47.5,280.2],[47.55,277.5],[47.6,275.2]],
    centreGroove: { halfTop: 1.9, halfFloor: 0.5, depth: 1.0 },             // degrees, degrees, mm
    // stepped groove: angles of the 4 edges (crown-side top, floor, floor, shoulder-side top) at the tab and between tabs
    step: { tab: [12.8,16.6,17.4,19.7], out: [22.9,26,27.6,29.8], uTab: [.155,.13,.115,.085], uOut: [.25,.225,.2,.17], depthTab: 1.7, depthOut: 3.1 },
    // zigzag groove: same 4 edges at the lug apex and at the lateral groove
    zigzag: { apex: [37.6,41.9,45.3,48], valley: [46.9,49.8,53,54.7] },
    lateral: { topHalf: .15, floorHalf: .109, topHalfOuter: .166 },        // fraction of a pitch
    lugRows: [58,62.3,63.6,66.5,70,74,77.5], sidewallRows: [81,86,91,96,101,106,111,114.5,117,119.5,122,124.6],
  },

  rim: {
    z: -30.2, segments: 720,
    half: [[0,218.8],[3.2,219.1],[6.2,220.1],[9.2,221.7],[12.2,223.5],[15.2,225.1],[17.2,225.8],[20.2,226.4],[25.2,227.2],[30.2,228],
      [32.7,228.6],[34.4,229.7],[35.4,231.4],[35.7,233.6],[35.5,236.3],[35,240.1],[34.2,241.8],[32.7,242.9],[31.3,243.7],[30,243.9],[28.6,243]],
    dimple: { height: 4.4, radius: 9.5 },
  },

  spokes: {
    groups: 9, radius: 1.87, rimR: 218, hubR: 104, phase: 1.9,
    // one group of four, 10 deg apart at the rim: rim z, swing to the hub point, hub z, hole angle, flange
    set: [
      { rimZ: -26.6, swing: -31.9, hubZ: -11.5, hole: -38.4, dir: +1, side: 'front' },
      { rimZ: -33.1, swing: +31.7, hubZ: -49.8, hole: 52,    dir: -1, side: 'back'  },
      { rimZ: -26.5, swing: +32.2, hubZ: -0.75, hole: 61.6,  dir: -1, side: 'front' },
      { rimZ: -32.8, swing: -32.2, hubZ: -60.4, hole: -8,    dir: +1, side: 'back'  },
    ],
    nipple: [[-3,3.6],[0,3.45],[2,3.3],[5,3.25],[9,3.15],[10,2.95],[11,2.6],[12,2.2],[13,1.95],[13.6,1.8]],
    headR: 3.3, headSunk: 2.2,
  },

  hub: {
    offset: [-0.35, 0.25], tilt: [0.02, 0.16],   // small eccentricity / run-out of the hub in the rim (mm, deg)
    segments: 180,
    holes: { count: 18, r: 94.9, radius: 3.45, front: 1.6, back: 12, band: [91.1, 102.5] },
    face: { frontOuter: [.55,-2.2], frontInner: [-9.6,-9.2], backOuter: [-61.95,-59.35], backInner: [-52,-52.2] }, // z at band start / end
    // brake drum bore, sealing lip and rear flange foot
    drum: [[39,30],[39,66.3,4],[14,67.3,4],[7,69,3],[3,72],[.6,75.2],[-1.8,77.2,2],[-26,78.6,.4],[-27.2,79.9,.6],[-29,80.25],[-62.2,80.2,.3],[-62.4,83.9,.8],
      [-67.2,84.1,.4],[-67.6,85.9,.4],[-70,85.9,.8],[-71.6,84.8,.5],[-73.05,84.9]],
    lip: [[-73.05,84.9],[-73.05,88.1,1],[-62.9,89.1,.8],[-61.95,91.1]],
    rearTip: [[-59.35,102.5],[-58.2,107.4,2.6],[-52.25,107.4,2.4],[-52.2,102.5]],
    fins: [[-52,91.1],[-51.4,88.7,1.8],[-45.2,88.55,1],[-41.9,93.3,1.2],[-40.2,93.3,1],[-37.8,88.5,1.4],[-34.6,88.5,1.6],[-31.6,93.3,1],[-30,93.3,1],[-27.8,88.5,1.4],
      [-24.6,88.5,1.6],[-21.4,93.3,1],[-19.8,93.3,.9],[-16,84.8,2],[-11.8,84.8,2.4],[-9.9,87.4,1],[-9.6,91.1]],
    frontTip: [[-9.2,102.5],[-8.9,107.4,2.2],[-3.6,107.4,2.4],[-2.2,102.5]],
    front: [[.55,91.1],[1.6,85.2],[2.1,81.5],[3.2,78.2],[5,75.2],[7.4,73],[10.5,71.4],[14,70.6],[18,70.2],[42.75,69.4,2.6],[42.75,43,.8],[47.5,43]],
    crossRibs: { angle: 56.8, width: 3.4, top: 93.3, z: [-52,-9.4] },
    boltAngle: 57.2, boltR: 52.8,
    boss: { radius: 10.4, z: [42,47.4] },
    core: [[40,34.6],[-60,32.1,1],[-62.5,30.9,1],[-69.9,30.5,.8],[-71,29.6,.3],[-71,23.2]],
    webRib: { width: 4.6, bevel: 1, // [r, z]; the foot follows the inside of the drum wall
      foot: [[33,12],[69.4,12],[71.8,7],[74,4],[77.5,1],[80,-3]],
      top: [[79.5,-27.2],[78,-26.8],[76,-25],[73,-22.2],[70,-20.3],[65,-19],[60,-18.7],[55,-19.2],[50,-21],[45,-24.3],[41.5,-28.2],[38.8,-33.5],[36.6,-41],[35.6,-49],[35,-57],[33,-60.5]] },
    pad: { z: 10.25, bevel: .9, outerR: 67.6, half: [[30,6.8],[34.5,7.2],[37,9],[41.5,14.6],[45,17.6],[48.9,19.7],[53,19.8],[57,18.9],[61,17.9],[64.6,18.8]],
      bore: 12.5, boreZ: 13.7, headR: 7.2, headZ: 11.5 },
    ringRib: [[40,50.6],[28.4,51.9,1.1],[28.4,54.3,1.1],[40,55.6]],
  },

  bearing: { // rear end face, seen from the brake side
    collar: [[-71,23.2],[-70.4,22.8],[-70.4,21.6]],
    washer: [[-70.4,21.8],[-70.75,21.4],[-70.75,20.2],[-70.3,19.9]],
    seal: [[-70.3,20],[-70.5,17],[-70.1,15.6],[-70.5,14.2],[-70.4,12.4]],
    spacer: [[-70.4,12.5],[-71.05,12.2,.3],[-71.05,8.4,.4],[-60,8.35]],
    boreR: 8.35,
  },

  sprocket: { // 530 chain, 38 teeth
    teeth: 38, chainPitch: 15.875, rollerR: 5.15, tipR: 100.3, tipHalf: 1.0, phase: 7.1,
    z: [47, 56.1], innerR: 43, plateR: 90.2, taperR: 92.2, tipZ: [49.3, 53.9],
    holes: { r: 65, radius: 15.8, bevel: .5, angles: [-6.4,29.8] , repeat: 4 },
    offset: [-0.15, 0.2],
  },

  fasteners: {
    nut: { acrossFlats: 18.4, z: [56.1,63.1], turn: [-11,-14.6,-23.8,-15.5], bevel: 1.1 },
    stud: { radius: 4.9, top: 64.95 },
    lockPlate: [[56,43.4],[56,54.4],[57.1,54.2,.5],[57.1,43.9,.4],[56,43.4]],
    lockTab: { directions: [32,192,205,2], width: 6.5, thickness: 1.5, reach: 9.7, top: 61.6 },
  },

  cap: {
    register: [[55,43.4],[57.4,43,.5],[58.3,40.9,.4],[58.3,35]],
    circlip: { inner: 35.6, outer: 39.9, z: [58.2,60.2], gap: [14.5,-8.5], lug: { width: 5, outer: 40.9, top: 60.9 } },
    cover: [[58,35.6],[64.6,35.4,.8],[65.2,34.4,.4],[65.2,27.9,.8],[63.1,26.2,.8],[63.1,15.4]],
    spannerHoles: { r: 20.4, angles: [238,326], radius: 1.7, depth: .05 },
    axle: [[62,15.55],[78.65,15.55,.6],[78.65,8.4,.5],[-60,8.35]],
  },

  valve: { angle: 206.9, z: -29.65, stem: [[219,3.75],[202,3.7],[198.6,3.45],[196.9,2.9,.8],[196.6,0]], nut: { acrossFlats: 10.6, r: [211.6,217.4] }, washer: { radius: 6.6, r: [216.6,219.5] } },

  balanceWeight: { group: 6, spoke: 2, profile: [[4,0],[4,6.1,.8],[6,6.9,1.5],[13,6.85],[23.4,4.8,.9],[24.1,3.4,.5],[24.2,0]] },

  // sRGB base colour, metalness, roughness, procedural texture
  materials: {
    rubber:    { color: '#3c3934', metalness: 0,   roughness: .66, tex: 'rubber' },
    chrome:    { color: '#adaca7', metalness: 1,   roughness: .3,  tex: 'chrome' },
    aluminium: { color: '#8a8275', metalness: .55, roughness: .52, tex: 'cast' },
    drum:      { color: '#69635a', metalness: .65, roughness: .46, tex: 'cast' },
    machined:  { color: '#7f776b', metalness: .8,  roughness: .4,  tex: 'cast' },
    sprocket:  { color: '#564f46', metalness: .55, roughness: .58, tex: 'steel' },
    fastener:  { color: '#4d4841', metalness: .65, roughness: .48, tex: 'steel' },
    spoke:     { color: '#6f6153', metalness: .6,  roughness: .5,  tex: 'steel' },
    nipple:    { color: '#827869', metalness: .7,  roughness: .45, tex: 'steel' },
    darkSteel: { color: '#38342e', metalness: .55, roughness: .45, tex: 'steel' },
    seal:      { color: '#23211f', metalness: 0,   roughness: .7,  tex: null },
    lead:      { color: '#76736d', metalness: .6,  roughness: .55, tex: 'cast' },
    brass:     { color: '#6d6352', metalness: .7,  roughness: .45, tex: 'steel' },
  },
};
