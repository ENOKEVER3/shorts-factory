// Original procedural house-fire smoke explainer build. No external models, textures or AI inference.
import * as THREE from './node_modules/three/build/three.module.js';

const palette = {sky: 0xc7e3ee, ground: 0x729580, deck: 0xb77747, frame: 0xe9e9dc,
  glass: 0x91d4dc, leaf: 0x3d735b, trunk: 0x785844, metal: 0x344c56, solar: 0x273f68,
  lamp: 0xffd78c, plants: 0x7eb77b, soil: 0x503d35};
const scene = new THREE.Scene();
scene.background = new THREE.Color(palette.sky);
const camera = new THREE.PerspectiveCamera(34, innerWidth / innerHeight, 0.1, 100);
const renderer = new THREE.WebGLRenderer({antialias: true, preserveDrawingBuffer: true});
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(1);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
document.body.style.margin = '0';
document.body.appendChild(renderer.domElement);
const ambient = new THREE.HemisphereLight(palette.sky, palette.ground, 2.5);
scene.add(ambient);
const sun = new THREE.DirectionalLight(0xffffff, 4);
sun.position.set(6, 12, 5);
sun.castShadow = true;
sun.shadow.mapSize.set(1024, 1024);
Object.assign(sun.shadow.camera, {left: -8, right: 8, top: 8, bottom: -8, near: 1, far: 35});
sun.shadow.bias = -0.0004;
scene.add(sun);
const parts = [];
const mat = (color, extra = {}) => new THREE.MeshStandardMaterial({color, roughness: 0.65, ...extra});
const wood = mat(palette.deck);
const white = mat(palette.frame);
const glass = mat(palette.glass, {transparent: true, opacity: 0.22, roughness: 0.08, metalness: 0.2, side: THREE.DoubleSide, depthWrite: false});
function mesh(geometry, material, position, at = -1) {
  const obj = new THREE.Mesh(geometry, material);
  obj.position.set(...position);
  obj.castShadow = material !== glass;
  obj.receiveShadow = true;
  scene.add(obj);
  if (at >= 0) parts.push({obj, at, position: obj.position.clone()});
  return obj;
}
function box(size, position, material, at) {return mesh(new THREE.BoxGeometry(...size), material, position, at);}
function beam(a, b, thickness, material, at) {
  const start = new THREE.Vector3(...a), end = new THREE.Vector3(...b);
  const delta = end.clone().sub(start);
  const obj = mesh(new THREE.BoxGeometry(thickness, delta.length(), thickness), material, start.clone().add(end).multiplyScalar(0.5).toArray(), at);
  obj.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), delta.normalize());
  return obj;
}
const ground = box([10.4, 0.38, 9], [0, -0.25, 0], mat(palette.ground));
// Finite beveled-looking island, stone path and lush polygonal vegetation.
for (let i = 0; i < 7; i++) {
  const stone = mesh(new THREE.CylinderGeometry(0.27, 0.31, 0.055, 6), mat(0xc3c9bd), [0.12 * Math.sin(i), 0, 3.9 - i * 0.4]);
  stone.rotation.y = i;
}
for (const [x,z,s] of [[-3.6,-2.7,1], [3.8,-2.5,0.8], [-3.6,2.4,0.65], [3.9,1.9,0.6]]) {
  mesh(new THREE.CylinderGeometry(0.12*s, 0.22*s, 2.8*s, 7), mat(palette.trunk), [x,1.4*s,z]);
  for (let i = 0; i < 3; i++) {
    const crown = mesh(new THREE.IcosahedronGeometry((1.1-i*0.15)*s, 1), mat(palette.leaf, {flatShading:true}), [x+0.18*i, (2.3+i*0.4)*s,z]);
    crown.rotation.y = i;
  }
}

// Footings, floor, cutaway walls (front and right open so the room stays visible).
for (const x of [-1.85,1.85]) for (const z of [-1.45,1.45]) box([0.55,0.3,0.55],[x,0.1,z],mat(0xa2b0ad),0.2+0.1*(x>0)+0.1*(z>0));
for(let i=0;i<16;i++) box([0.25,0.12,3.3],[-1.87+i*0.25,0.3,0],wood,0.9+i*0.06);
const wall=mat(0xf1e6d2), roofM=mat(0x9a4b3c,{flatShading:true});
for(let i=0;i<6;i++) box([4.0,0.42,0.14],[0,0.57+i*0.42,-1.6],wall,2.0+i*0.22);
for(let i=0;i<6;i++) box([0.14,0.42,3.3],[-1.95,0.57+i*0.42,0],wall,2.2+i*0.22);
box([0.6,0.12,0.6],[-1.2,0.37,1.3],mat(0xa2b0ad),3.4);
for(const side of [-1,1]) { const r=box([2.4,0.1,3.6],[side*1.02,3.55,0],roofM,4.1+(side>0?0.25:0)); r.rotation.z=-side*0.5; }
box([4.0,0.06,3.3],[0,3.02,0],mat(0xe6dccb),3.8); // ceiling slab seen from below edge
// Furniture, rug, smoke alarm.
box([2.0,0.03,1.4],[0.3,0.38,0.1],mat(0x5a7fa8),4.8);
box([1.7,0.4,0.7],[0.2,0.6,-1.15],mat(0x8c5a3c),5.2);
box([1.7,0.5,0.18],[0.2,0.9,-1.45],mat(0x8c5a3c),5.35);
box([0.6,0.45,0.6],[1.4,0.6,0.6],mat(0x6b4a33),5.6);
const alarm=mesh(new THREE.CylinderGeometry(0.16,0.16,0.07,16),mat(0xffffff,{emissive:0xff2a2a,emissiveIntensity:0}),[0.9,2.95,0.2],5.9);
// Flame on the sofa.
const flames=[];
for(let i=0;i<4;i++){const f=mesh(new THREE.IcosahedronGeometry(0.16+0.05*i,0),mat(0xff7a1a,{emissive:0xff5a00,emissiveIntensity:1.4,flatShading:true}),[-0.3+i*0.15,0.95,-1.1]);f.visible=false;flames.push(f);}
const fireLight=new THREE.PointLight(0xff7a2a,0,4,2);fireLight.position.set(0,1.3,-0.9);scene.add(fireLight);
// Smoke layer that fills the room from the ceiling down.
const smokeM=new THREE.MeshStandardMaterial({color:0x3b3b3e,transparent:true,opacity:0,roughness:1,depthWrite:false});
const smoke=new THREE.Mesh(new THREE.BoxGeometry(3.8,1,3.15),smokeM);smoke.visible=false;scene.add(smoke);
const puffs=[];
for(let i=0;i<14;i++){const p=new THREE.Mesh(new THREE.IcosahedronGeometry(0.35+0.15*(i%3),1),smokeM);p.position.set(-1.6+(i%5)*0.8,2.7,-1.2+Math.floor(i/5)*1.1);p.visible=false;scene.add(p);puffs.push(p);}
// Simple crawling figure.
const person=new THREE.Group();scene.add(person);
const skin=mat(0xd9a27a), shirt=mat(0x2f8f6b);
const torso=new THREE.Mesh(new THREE.BoxGeometry(0.6,0.22,0.26),shirt);torso.position.y=0.42;person.add(torso);
const head2=new THREE.Mesh(new THREE.SphereGeometry(0.13,12,10),skin);head2.position.set(0.4,0.48,0);person.add(head2);
const limbs=[];for(const [x,z] of [[0.22,0.1],[0.22,-0.1],[-0.22,0.1],[-0.22,-0.1]]){const l=new THREE.Mesh(new THREE.BoxGeometry(0.08,0.3,0.08),x>0?skin:mat(0x2c3e66));l.position.set(x,0.22,z);person.add(l);limbs.push(l);}
for(const o of person.children){o.castShadow=true;}
person.visible=false;
const smooth=t=>{t=THREE.MathUtils.clamp(t,0,1);return t*t*(3-2*t);};
window.renderFrame = (seconds, fixedCamera=false) => {
  for(const {obj,at,position} of parts){const p=smooth((seconds-at)/0.5);obj.visible=p>0;obj.scale.setScalar(Math.max(p,0.001));obj.position.copy(position);obj.position.y+=(1-p)*0.65;}
  const fire=smooth((seconds-6.4)/0.8);
  flames.forEach((f,i)=>{f.visible=fire>0;const s=fire*(1+0.25*Math.sin(seconds*17+i*2));f.scale.setScalar(Math.max(s,0.001));f.position.y=0.95+0.12*Math.sin(seconds*11+i);});
  fireLight.intensity=fire*(4+1.5*Math.sin(seconds*23));
  const fill=smooth((seconds-7.5)/6.0); // ceiling (3.0) down to 0.75
  const bottom=3.0-fill*2.25;smoke.visible=fill>0;smoke.scale.y=Math.max(3.0-bottom,0.001);smoke.position.set(0.05,(3.0+bottom)/2,0.02);
  smokeM.opacity=Math.min(0.78,fill*1.3);
  puffs.forEach((p,i)=>{p.visible=fill>0;p.position.y=bottom+0.1+0.08*Math.sin(seconds*1.7+i);p.position.x=-1.6+(i%5)*0.8+0.15*Math.sin(seconds*0.9+i);});
  alarm.material.emissiveIntensity=seconds>8.2&&Math.floor(seconds*3)%2===0?2.5:0;
  const crawl=smooth((seconds-12.2)/5.2);
  person.visible=seconds>11.6;person.position.set(-0.9+crawl*2.6,0.32,0.9+crawl*0.9);person.rotation.y=-0.33;
  limbs.forEach((l,i)=>{l.rotation.z=0.5*Math.sin(seconds*9+(i%2?Math.PI:0)+(i>1?Math.PI/2:0));});
  const angle=fixedCamera?0.65:0.65+seconds*0.02;
  camera.position.set(Math.sin(angle)*17,10.5,Math.cos(angle)*17);
  camera.lookAt(0,1.5,0);
  renderer.render(scene,camera);
};
window.renderFrame(0);
window.sceneReady=true;
