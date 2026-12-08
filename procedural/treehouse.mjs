// Original procedural treehouse-penthouse build for Channel 3 Reels. No external models, textures or AI inference.
import * as THREE from './node_modules/three/build/three.module.js';

const scene = new THREE.Scene();
const daySky = new THREE.Color(0xbfe0ec), duskSky = new THREE.Color(0x2c3557);
scene.background = daySky.clone();
const camera = new THREE.PerspectiveCamera(40, innerWidth / innerHeight, 0.1, 200);
const renderer = new THREE.WebGLRenderer({antialias: true, preserveDrawingBuffer: true});
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(1);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
document.body.style.margin = '0';
document.body.appendChild(renderer.domElement);
const hemi = new THREE.HemisphereLight(0xcfe8f2, 0x5d7a52, 2.4); scene.add(hemi);
const sun = new THREE.DirectionalLight(0xfff2dd, 4);
sun.position.set(8, 16, 6); sun.castShadow = true; sun.shadow.mapSize.set(1024, 1024);
Object.assign(sun.shadow.camera, {left: -10, right: 10, top: 14, bottom: -4, near: 1, far: 50});
sun.shadow.bias = -0.0004; scene.add(sun);

const parts = [];
const mat = (color, extra = {}) => new THREE.MeshStandardMaterial({color, roughness: 0.7, ...extra});
const bark = mat(0x6e4b33, {flatShading: true}), wood = mat(0xb9804c), darkWood = mat(0x7d5233);
const steel = mat(0x5b6870, {metalness: 0.6, roughness: 0.35}), white = mat(0xefe9dc);
const glass = mat(0x9fd8e2, {transparent: true, opacity: 0.28, roughness: 0.05, metalness: 0.2, side: THREE.DoubleSide, depthWrite: false});
const warm = mat(0xffd48a, {emissive: 0xffb24a, emissiveIntensity: 0});
const leafs = [0x3f7a4f, 0x4f8d57, 0x346b46].map(c => mat(c, {flatShading: true}));
function add(obj, at = -1, drop = 0.8) {
  obj.castShadow = obj.material !== glass; obj.receiveShadow = true; scene.add(obj);
  if (at >= 0) parts.push({obj, at, drop, position: obj.position.clone()});
  return obj;
}
function mesh(g, m, p, at, drop) { const o = new THREE.Mesh(g, m); o.position.set(...p); return add(o, at, drop); }
const box = (s, p, m, at, drop) => mesh(new THREE.BoxGeometry(...s), m, p, at, drop);

// Forest floor island and background trees.
mesh(new THREE.CylinderGeometry(9, 9.4, 0.6, 9), mat(0x6f9468, {flatShading: true}), [0, -0.3, 0]);
for (let i = 0; i < 9; i++) {
  const a = i / 9 * Math.PI * 2 + 0.3, r = 6.6 + (i % 3) * 0.6, s = 0.6 + (i % 4) * 0.12;
  mesh(new THREE.CylinderGeometry(0.12, 0.2, 2.6 * s, 6), bark, [Math.cos(a) * r, 1.3 * s, Math.sin(a) * r]);
  mesh(new THREE.ConeGeometry(1.1 * s, 3 * s, 7), leafs[i % 3], [Math.cos(a) * r, 3.4 * s, Math.sin(a) * r]);
}
// Ancient oak: trunk grows, roots spread, crown at the top.
const trunk = mesh(new THREE.CylinderGeometry(0.75, 1.15, 10, 10), bark, [0, 5, 0]);
const roots = [];
for (let i = 0; i < 6; i++) {
  const a = i / 6 * Math.PI * 2; const r = mesh(new THREE.CylinderGeometry(0.12, 0.32, 2.2, 6), bark, [Math.cos(a) * 1.3, 0.25, Math.sin(a) * 1.3]);
  r.rotation.set(Math.sin(a) * 1.25, 0, -Math.cos(a) * 1.25); roots.push(r);
}
const crown = [];
for (const [x, y, z, s] of [[0, 10.6, -0.6, 2.2], [-2.3, 10.0, 0.2, 1.7], [2.2, 10.2, -0.7, 1.8], [0.6, 9.9, 1.4, 1.4], [-0.6, 10.2, -2.3, 1.6], [1.4, 11.2, 0.4, 1.3]]) {
  crown.push(mesh(new THREE.IcosahedronGeometry(s, 1), leafs[crown.length % 3], [x, y, z]));
}
// Steel collar rings (no nails in the tree).
for (const [y, at] of [[4, 4.8], [6.5, 5.3], [8.5, 5.8]]) {
  const ring = mesh(new THREE.TorusGeometry(0.95, 0.12, 8, 24), steel, [0, y, 0], at, 1.2); ring.rotation.x = Math.PI / 2;
}
// Spiral staircase around the bark.
for (let i = 0; i < 28; i++) {
  const a = i * 0.42, y = 0.25 + i * 0.135;
  const step = box([0.95, 0.08, 0.38], [Math.cos(a) * 1.55, y, Math.sin(a) * 1.55], wood, 8.8 + i * 0.055, 0.5);
  step.rotation.y = -a;
  if (i % 3 === 0) mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.8, 5), darkWood, [Math.cos(a) * 2.0, y + 0.4, Math.sin(a) * 2.0], 8.85 + i * 0.055, 0.5);
}
// Radial cantilever beams at the main floor.
for (let i = 0; i < 8; i++) {
  const a = i / 8 * Math.PI * 2, b = box([3.6, 0.22, 0.26], [Math.cos(a) * 2.5, 3.85, Math.sin(a) * 2.5], darkWood, 10.9 + i * 0.12, 0.6);
  b.rotation.y = -a;
}
// Main platform deck.
for (let i = 0; i < 12; i++) box([8.2, 0.1, 0.62], [0, 4.05, -3.4 + i * 0.62], wood, 12.0 + i * 0.05, 0.4);
// Pod builder: glass box with frame and a warm lamp.
const lamps = [];
function pod([x, y, z], [w, h, d], at, roof = white) {
  box([w, 0.12, d], [x, y, z], white, at);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) box([0.1, h, 0.1], [x + sx * w / 2, y + h / 2, z + sz * d / 2], white, at + 0.15);
  box([w, h, 0.02], [x, y + h / 2, z + d / 2], glass, at + 0.3); box([0.02, h, d], [x + w / 2, y + h / 2, z], glass, at + 0.35);
  box([w, h, 0.05], [x, y + h / 2, z - d / 2], white, at + 0.3); box([0.05, h, d], [x - w / 2, y + h / 2, z], glass, at + 0.35);
  box([w + 0.3, 0.14, d + 0.3], [x, y + h + 0.07, z], roof, at + 0.5);
  const l = mesh(new THREE.SphereGeometry(0.16, 10, 8), warm, [x, y + h - 0.25, z], at + 0.55, 0.2); lamps.push(l);
  return y + h + 0.14;
}
// Kitchen pod with counter.
const k = pod([2.4, 4.1, 1.5], [2.6, 1.8, 2.0], 13.3);
box([2.0, 0.6, 0.5], [2.4, 4.45, 0.75], darkWood, 14.0, 0.4);
// Bedroom cabin with bed.
const bTop = pod([-2.5, 4.1, -1.2], [2.6, 1.9, 2.4], 14.6, darkWood);
box([1.6, 0.35, 1.2], [-2.6, 4.35, -1.3], mat(0x5b7fa6), 15.2, 0.4);
// Upper living deck with railing and sofa.
for (let i = 0; i < 8; i++) box([5, 0.1, 0.62], [0, 6.6, -2.2 + i * 0.62], wood, 15.9 + i * 0.05, 0.4);
for (let i = 0; i < 10; i++) { const a = i / 10 * Math.PI; mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.7, 5), darkWood, [Math.cos(a) * 2.4, 7.0, 2.3 - Math.sin(a) * 0.1], 16.5 + i * 0.03, 0.3); }
box([5, 0.06, 0.06], [0, 7.35, 2.3], darkWood, 16.85, 0.3);
box([1.8, 0.4, 0.7], [0.8, 6.85, 1.2], mat(0xc45c3c), 17.1, 0.4);
// Solar panels on the pod roofs.
for (const [x, y, z, at] of [[2.4, k + 0.08, 1.5, 18.4], [-2.5, bTop + 0.08, -1.2, 18.8]]) {
  const p = box([2.2, 0.06, 1.6], [x, y, z], mat(0x1f3866, {metalness: 0.5, roughness: 0.25}), at, 0.6); p.rotation.x = -0.18;
}
// Rainwater tank and pipe at the base.
mesh(new THREE.CylinderGeometry(0.7, 0.7, 1.4, 14), mat(0x7f9aa3, {metalness: 0.3}), [3.2, 0.7, -2.6], 19.9, 0.8);
mesh(new THREE.CylinderGeometry(0.06, 0.06, 3.4, 6), steel, [3.2, 2.4, -2.6], 20.2, 0.5);
// Stargazing deck above the canopy line.
mesh(new THREE.CylinderGeometry(1.9, 1.9, 0.12, 16), wood, [0, 12.4, 0], 21.0, 0.8);
const fair = [];
for (let i = 0; i < 14; i++) { const a = i / 14 * Math.PI * 2; fair.push(mesh(new THREE.SphereGeometry(0.06, 6, 5), warm, [Math.cos(a) * 1.9, 12.85, Math.sin(a) * 1.9], 21.3 + i * 0.02, 0.2)); }
// Stars appear at dusk.
const starM = new THREE.PointsMaterial({color: 0xffffff, size: 0.18, transparent: true, opacity: 0});
const sg = new THREE.BufferGeometry(), sp = [];
for (let i = 0; i < 300; i++) { const a = Math.random() * Math.PI * 2, e = 0.15 + Math.random() * 1.2, r = 70; sp.push(Math.cos(a) * Math.cos(e) * r, Math.sin(e) * r, Math.sin(a) * Math.cos(e) * r); }
sg.setAttribute('position', new THREE.Float32BufferAttribute(sp, 3)); scene.add(new THREE.Points(sg, starM));

const smooth = t => { t = THREE.MathUtils.clamp(t, 0, 1); return t * t * (3 - 2 * t); };
const back = t => { t = THREE.MathUtils.clamp(t, 0, 1); const c = 1.6; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); };
window.renderFrame = (s, fixedCamera = false) => {
  const g = smooth((s - 0.2) / 2.3);
  trunk.scale.set(1, Math.max(g, 0.001), 1); trunk.position.y = 5 * g;
  roots.forEach((r, i) => r.scale.setScalar(Math.max(smooth((s - 0.8 - i * 0.1) / 1.2), 0.001)));
  crown.forEach((c, i) => c.scale.setScalar(Math.max(back((s - 2.0 - i * 0.15) / 0.8), 0.001)));
  for (const {obj, at, drop, position} of parts) {
    const p = back((s - at) / 0.45); obj.visible = s > at;
    obj.scale.setScalar(Math.max(Math.min(p, 1.08), 0.001)); obj.position.copy(position); obj.position.y += (1 - smooth((s - at) / 0.45)) * drop;
  }
  const dusk = smooth((s - 19.5) / 3.5);
  scene.background.copy(daySky).lerp(duskSky, dusk);
  hemi.intensity = 2.4 - 1.6 * dusk; sun.intensity = 4 - 3.2 * dusk; sun.color.setHSL(0.09, 0.8, 0.75 - 0.15 * dusk);
  warm.emissiveIntensity = 0.3 + 6 * dusk; starM.opacity = dusk;
  const angle = fixedCamera ? 0.55 : 0.55 + s * 0.035;
  const dist = 33 - 4 * smooth(s / 6) + 4 * smooth((s - 18) / 4);
  camera.position.set(Math.sin(angle) * dist, 9 + 3 * smooth((s - 18) / 5), Math.cos(angle) * dist);
  camera.lookAt(0, 6 + 1.2 * smooth((s - 18) / 5), 0);
  renderer.render(scene, camera);
};
window.renderFrame(0);
window.sceneReady = true;
