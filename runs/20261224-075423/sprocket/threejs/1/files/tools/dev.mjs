// node dev.mjs s2m|m2s : sampled surface distance in mm (scan->model or model->scan)
import fs from 'node:fs'; import * as THREE from '../node_modules/three/build/three.module.js';
function load(f){const b=fs.readFileSync(f),l=b.readUInt32LE(12),j=JSON.parse(b.subarray(20,20+l)),o=28+l,out=[];
 const acc=(i,n)=>{const a=j.accessors[i],v=j.bufferViews[a.bufferView],s=b.byteOffset+o+(v.byteOffset||0)+(a.byteOffset||0),T=a.componentType==5126?Float32Array:a.componentType==5125?Uint32Array:Uint16Array;return new T(b.buffer.slice(s,s+a.count*n*T.BYTES_PER_ELEMENT));};
 const walk=(n,m)=>{const N=j.nodes[n],L=new THREE.Matrix4();if(N.matrix)L.fromArray(N.matrix);const W=m.clone().multiply(L);if(N.mesh!=null)for(const p of j.meshes[N.mesh].primitives){const P=acc(p.attributes.POSITION,3),I=acc(p.indices,1),v=new THREE.Vector3();for(let i=0;i<P.length;i+=3){v.fromArray(P,i).applyMatrix4(W).multiplyScalar(1000);v.toArray(P,i);}out.push({name:N.name,P,I});}(N.children||[]).forEach(c=>walk(c,W));};
 j.scenes[0].nodes.forEach(n=>walk(n,new THREE.Matrix4()));return out;}
const scan=load('/work/input/scan.glb'),mod=load('/work/result.glb'),[src,dst]=process.argv[2]=='s2m'?[scan,mod]:[mod,scan];
const C=.4,key=(x,y,z)=>(x+200)*160000+(y+200)*400+(z+200),grid=new Map();let T=[];
for(const {P,I,name} of dst)for(let t=0;t<I.length;t+=3){const v=[0,1,2].map(k=>new THREE.Vector3().fromArray(P,3*I[t+k])),id=T.length;T.push(v);v.name=name;const lo=k=>Math.floor(Math.min(v[0][k],v[1][k],v[2][k])/C),hi=k=>Math.floor(Math.max(v[0][k],v[1][k],v[2][k])/C);
 const pl=new THREE.Plane().setFromCoplanarPoints(...v),big=(hi('x')-lo('x'))*(hi('z')-lo('z'))>30,ctr=new THREE.Vector3();
 for(let x=lo('x');x<=hi('x');x++)for(let y=lo('y');y<=hi('y');y++)for(let z=lo('z');z<=hi('z');z++){if(big){ctr.set((x+.5)*C,(y+.5)*C,(z+.5)*C);if(Math.abs(pl.distanceToPoint(ctr))>C*.87)continue;}const k=key(x,y,z);let g=grid.get(k);if(!g)grid.set(k,g=[]);g.push(id);}}
let s=1;const rnd=()=>{s=(s*1103515245+12345)&0x7fffffff;return s/0x7fffffff};
const tri=new THREE.Triangle(),q=new THREE.Vector3(),p=new THREE.Vector3(),W=[];let A=0;const cum=[];
for(const m of src)for(let t=0;t<m.I.length;t+=3){const v=[0,1,2].map(k=>new THREE.Vector3().fromArray(m.P,3*m.I[t+k]));tri.set(...v);A+=tri.getArea();cum.push(A);W.push([v,m.name]);}
const R={},all=[],worst=[],n=+(process.argv[3]||25000);
for(let i=0;i<n;i++){const a=rnd()*A;let lo=0,hi=cum.length-1;while(lo<hi){const m=lo+hi>>1;if(cum[m]<a)lo=m+1;else hi=m;}const [v,name]=W[lo];let u=rnd(),w=rnd();if(u+w>1){u=1-u;w=1-w;}p.copy(v[0]).multiplyScalar(1-u-w).addScaledVector(v[1],u).addScaledVector(v[2],w);
 let d=1.2,nm='far';const c=['x','y','z'].map(k=>Math.floor(p[k]/C));for(let r=0;r<=3&&d>(r-1)*C;r++)for(let x=-r;x<=r;x++)for(let y=-r;y<=r;y++)for(let z=-r;z<=r;z++){if(Math.max(Math.abs(x),Math.abs(y),Math.abs(z))!=r)continue;for(const id of grid.get(key(c[0]+x,c[1]+y,c[2]+z))||[]){tri.set(...T[id]);tri.closestPointToPoint(p,q);const e=q.distanceTo(p);if(e<d){d=e;nm=T[id].name;}}}
 const N=process.argv[2]=='s2m'?nm:name;(R[N]??=[]).push(d);all.push(d);if(d>.35)worst.push([d,...p.toArray()].map(x=>+x.toFixed(2)));}
const st=a=>{a.sort((x,y)=>x-y);return `n=${a.length} mean=${(a.reduce((x,y)=>x+y,0)/a.length).toFixed(3)} p50=${a[a.length>>1].toFixed(3)} p95=${a[a.length*.95|0].toFixed(3)} max=${a.at(-1).toFixed(3)}`};
console.log(process.argv[2],'ALL',st(all));for(const k in R)console.log(' ',k,st(R[k]));console.log('worst',JSON.stringify(worst.sort((a,b)=>b[0]-a[0]).slice(0,10)));
