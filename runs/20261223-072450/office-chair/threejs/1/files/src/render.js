// Browser job: load result.glb and render check views.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
export async function run(post) {
  const q = new URLSearchParams(location.search), g = (await new GLTFLoader().loadAsync((q.get('glb') ? '/ext/' : '/') + (q.get('glb') || 'result.glb'))).scene;
  const r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = +(q.get('exp') || 1.5);
  const s = new THREE.Scene(); s.background = new THREE.Color(0xffffff); s.environment = new THREE.PMREMGenerator(r).fromScene(new RoomEnvironment(), .03).texture; s.add(g);
  const k = new THREE.DirectionalLight(0xffffff, 2.2); k.position.set(2, 3, 3); s.add(k); const k2 = new THREE.DirectionalLight(0xffffff, 1.6); k2.position.set(-3, 2, -2); s.add(k2);
  const V = { // azimuth, elevation, distance, fov, target
    front: [0, 3, 4, 16], left: [90, 3, 4, 16], back: [180, 3, 4, 16], right: [-90, 3, 4, 16], v02: [42, 9, 4, 16], v01: [-46, 9, 4, 16], top: [20, 60, 4, 16], under: [35, -30, 4, 16],
    zhead: [38, 12, 1.8, 14, [.05, .85, -.15]], zseat: [40, 15, 2, 15, [0, .54, .05]], zseatR: [-45, 15, 2, 15, [0, .54, .05]], zmech: [60, -5, 1.6, 14, [0, .42, 0]], zbase: [30, 18, 1.8, 20, [0, .08, 0]], zarm: [75, 8, 1.6, 16, [.25, .62, 0]], zrear: [150, 10, 1.8, 15, [0, .6, -.2]], zcast: [55, 10, .8, 14, [.0, .05, .3]], zmechb: [200, 0, 1.6, 14, [0, .42, 0]],
    ph04: 1, ph03: 1 };
  for (const n of (q.get('views') || 'front,left,back,right').split(',')) {
    if (n.startsWith('ph')) { // calibrated studio camera (off-axis pinhole)
      const v3 = n === 'ph03', W = v3 ? 1663 : 1708, H = 2560, f = 10271, cx = v3 ? 852 : 860, cy = v3 ? 1078 : 1079; r.setSize(W / 2, H / 2);
      const c = new THREE.PerspectiveCamera(); const N = 1, F = 10; c.near = N; c.far = F; c.projectionMatrix.makePerspective(-cx / f * N, (W - cx) / f * N, cy / f * N, -(H - cy) / f * N, N, F); c.projectionMatrixInverse.copy(c.projectionMatrix).invert();
      const az = v3 ? Math.PI : Math.PI / 2 - 3.6 * Math.PI / 180, d = 3.935; c.position.set(Math.sin(az) * d, .701, Math.cos(az) * d); c.rotation.set(0, az, 0, 'YXZ'); c.rotation.x = -.05; r.render(s, c);
    } else { const [a, e, d, fov, t] = V[n], T = new THREE.Vector3(...(t || [0, .5, 0])), W = t ? 1100 : 800, H = t ? 1000 : 1150; r.setSize(W, H); const c = new THREE.PerspectiveCamera(fov, W / H, .05, 20), A = a * Math.PI / 180, E = e * Math.PI / 180; c.position.set(Math.sin(A) * Math.cos(E), Math.sin(E), Math.cos(A) * Math.cos(E)).multiplyScalar(d).add(T); c.lookAt(T); r.render(s, c); }
    await post(n + '.png', await new Promise((o) => r.domElement.toBlob(o)));
  }
}
