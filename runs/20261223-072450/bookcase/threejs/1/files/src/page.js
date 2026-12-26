import * as THREE from 'three';
import { GLTFExporter } from 'three/addons/exporters/GLTFExporter.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { P } from './params.js';
import { buildBookcase } from './bookcase.js';
const post = (p, b) => fetch(p, { method: 'POST', body: b });
try {
  const q = new URLSearchParams(location.search);
  if (!q.has('viewonly')) {
    const glb = await new GLTFExporter().parseAsync(buildBookcase(P), { binary: true });
    await post('/save?name=result.glb', glb);
  }
  if (q.has('nopreview')) throw 0;
  // previews are rendered from the saved file, not from the in-memory model
  const { scene: model } = await new GLTFLoader().loadAsync('/result.glb');
  const bb = new THREE.Box3().setFromObject(model); let tris = 0, meshes = 0;
  model.traverse(o => { if (o.isMesh) { meshes++; tris += (o.geometry.index?.count ?? o.geometry.attributes.position.count) / 3; o.castShadow = o.receiveShadow = true; o.material.shadowSide = THREE.FrontSide; } });
  await post('/log', JSON.stringify({ min: bb.min, max: bb.max, tris, meshes }));
  const R = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  R.shadowMap.enabled = true; R.toneMapping = THREE.NoToneMapping;
  const S = new THREE.Scene(); S.background = new THREE.Color(0xffffff); S.add(model);
  S.environment = new THREE.PMREMGenerator(R).fromScene(new RoomEnvironment(), 0.04).texture; S.environmentIntensity = 0.45;
  const key = new THREE.DirectionalLight(0xffffff, 1.25); S.add(key, key.target); key.target.position.set(0, 0.95, 0);
  key.castShadow = true; key.shadow.mapSize.set(4096, 4096); key.shadow.radius = 3; key.shadow.normalBias = 0.004; key.shadow.bias = -0.0003;
  Object.assign(key.shadow.camera, { left: -1.3, right: 1.3, top: 1.3, bottom: -1.3, near: 0.1, far: 10 });
  for (const v of await (await fetch('/src/views.json')).json()) {
    if (q.get('only') && !q.get('only').split(',').includes(v.name)) continue;
    R.setSize(v.w, v.h); const c = new THREE.PerspectiveCamera(v.fov, v.w / v.h, 0.02, 30);
    c.position.set(...v.pos); c.lookAt(...v.at); key.position.set(...(v.light || [1.2, 3, 4]));
    R.render(S, c); const blob = await new Promise(r => R.domElement.toBlob(r)); await post('/save?name=previews/' + v.name + '.png', blob);
  }
} catch (e) { if (e) await post('/log', 'ERROR ' + e.stack); }
await post('/done');
