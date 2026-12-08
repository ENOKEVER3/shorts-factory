// Original procedural greenhouse build. No external models, textures or AI inference.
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
// Footings, joists, deck boards: visible sequential assembly, not a still-image pan.
for (const x of [-1.85,1.85]) for (const z of [-1.45,1.45]) {
  box([0.55,0.18,0.55], [x,0.05,z], mat(0xa2b0ad), 0.2);
  box([0.23,0.65,0.23], [x,0.4,z], white, 0.55);
}
for(let i=0;i<17;i++) box([0.25,0.13,3.7],[-2+i*0.25,0.8,0],wood,1.0+i*0.075);
for(let i=0;i<4;i++) box([1.25,0.18,0.34],[0,0.12+i*0.18,2.65-i*0.32],wood,2.45+i*0.18);
for(const x of [-1.9,1.9]) for(const z of [-1.45,1.45]) box([0.1,2.5,0.1],[x,2.1,z],white,3.2);
for(const z of [-1.45,1.45]) {
  box([3.9,0.11,0.11],[0,3.35,z],white,3.65);
  beam([-1.9,3.35,z],[0,4.35,z],0.11,white,4.0);
  beam([0,4.35,z],[1.9,3.35,z],0.11,white,4.2);
}
box([0.11,0.11,3.05],[0,4.35,0],white,4.45);
for(const x of [-1.9,1.9]) for(let j=0;j<4;j++) {
  box([0.07,2.5,0.07],[x,2.1,-1.45+j*0.97],white,4.6+j*0.1);
  if(j<3) box([0.018,2.42,0.91],[x,2.1,-0.965+j*0.97],glass,5.2+j*0.15);
}
for(const z of [-1.45,1.45]) {
  for(const x of [-1.25,1.25]) {
    box([1.05,2.42,0.02],[x,2.1,z],glass,5.85);
    box([0.065,2.5,0.07],[x+(x>0?-0.55:0.55),2.1,z],white,5.6);
  }
  if(z<0) box([1.2,2.42,0.02],[0,2.1,z],glass,6.1);
}
// Hinged door and roof glazing.
const door = new THREE.Group();
door.position.set(-0.65,0.86,1.5); scene.add(door);
const doorPanel = new THREE.Mesh(new THREE.BoxGeometry(1.25,2.42,0.045),glass);
doorPanel.position.set(0.625,1.21,0); door.add(doorPanel);
for(const x of [0,1.25]) {
  const frame = new THREE.Mesh(new THREE.BoxGeometry(0.065,2.48,0.07),white);
  frame.position.set(x,1.21,0); door.add(frame);
}
for(const y of [0,2.42]) {
  const frame = new THREE.Mesh(new THREE.BoxGeometry(1.25,0.065,0.07),white);
  frame.position.set(0.625,y,0); door.add(frame);
}
parts.push({obj:door,at:6.3,position:door.position.clone()});
for(const side of [-1,1]) {
  const roof = box([2.16,0.025,3.06],[side*0.95,3.86,0],glass,6.7);
  roof.rotation.z = -side*Math.atan(1/1.9);
  for(const z of [-0.7,0.7]) beam([side*1.9,3.35,z],[0,4.35,z],0.065,white,7.0);
}
for(const side of [-1,1]) {
  box([0.65,0.55,2.5],[side*1.2,1.15,0],wood,7.35);
  box([0.56,0.05,2.35],[side*1.2,1.45,0],mat(palette.soil),7.7);
  for(let i=0;i<6;i++) {
    const obj = mesh(new THREE.IcosahedronGeometry(0.27,0),mat(palette.plants,{flatShading:true}),[side*1.2,1.66,-0.95+i*0.38],8.0+i*0.12);
    obj.scale.y = 1;
  }
}
// Solar awning, benches, watering can and warm interior lights.
for(let i=0;i<3;i++) {
  const solar=box([0.58,0.06,0.95],[-1.05+i*0.64,3.95,-0.85],mat(palette.solar,{metalness:0.45,roughness:0.22}),9+i*0.22);
  solar.rotation.z=Math.atan(1/1.9);
}
box([0.7,0.1,0.45],[2.6,0.65,0.6],wood,10);
for(const x of [2.4,2.8]) box([0.08,0.6,0.08],[x,0.32,0.6],white,10);
mesh(new THREE.CylinderGeometry(0.16,0.18,0.28,12),mat(palette.metal),[2.6,0.86,0.6],10.3);
const lights=[];
for(const z of [-0.85,0.85]) {
  mesh(new THREE.SphereGeometry(0.11,12,8),mat(palette.lamp,{emissive:palette.lamp,emissiveIntensity:1}),[0,3.7,z],10.8);
  const light=new THREE.PointLight(palette.lamp,0,5,2);light.position.set(0,3,z);scene.add(light);lights.push(light);
}
const smooth=t=>{t=THREE.MathUtils.clamp(t,0,1);return t*t*(3-2*t);};
window.renderFrame = (seconds, fixedCamera=false) => {
  for(const {obj,at,position} of parts) {
    const p=smooth((seconds-at)/0.55);
    obj.visible=p>0;
    obj.scale.setScalar(Math.max(p,0.001));
    obj.position.copy(position);obj.position.y += (1-p)*0.65;
  }
  door.rotation.y = -smooth((seconds-11)/1.2)*0.65;
  const night=smooth((seconds-11.7)/2.8);
  scene.background.copy(new THREE.Color(palette.sky).lerp(new THREE.Color(0x304650),night*0.8));
  ambient.intensity=2.5-night*1.5;sun.intensity=4-night*3.4;
  for(const light of lights) light.intensity=night*5;
  const angle=fixedCamera ? 0.65 : 0.65+seconds*0.024;
  camera.position.set(Math.sin(angle)*18.5,11.5,Math.cos(angle)*18.5);
  camera.lookAt(0,1.8,0);
  renderer.render(scene,camera);
};
window.renderFrame(0);
window.sceneReady=true;