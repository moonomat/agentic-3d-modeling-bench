// Browser job: build the chair and export it with GLTFExporter.
import { GLTFExporter } from 'three/addons/exporters/GLTFExporter.js';
import { params } from './params.js';
import { makeMaterials, solveAndBuild } from './chair.js';
export async function run(post) {
  // ?pose=photo exports the low-lift pose of the studio photos for overlay checks
  const photo = new URLSearchParams(location.search).get('pose') === 'photo';
  if (photo) Object.assign(params, { overall: null, lift: 0, seatOffsetZ: 0, armOuterX: 28.7 });
  if (photo) params.base.rotation = 3.4;
  const { root, box, size } = solveAndBuild(params, makeMaterials(params));
  const glb = await new GLTFExporter().parseAsync(root, { binary: true, onlyVisible: true });
  let tris = 0; root.traverse((o) => { if (o.isMesh) tris += o.geometry.index.count / 3; });
  await post('__log', JSON.stringify({ size_cm: size.toArray().map((v) => +v.toFixed(3)), min: box.min.toArray(), max: box.max.toArray(), tris, solved: { lift: params.lift, seatOffsetZ: params.seatOffsetZ, armOuterX: params.armOuterX } }));
  await post(photo ? 'photo_pose.glb' : 'result.glb', glb);
}
