// Realistic-material pass of the original treehouse-penthouse build (Channel 3 Reels).
// All textures are generated in code here: no downloaded models, photos or AI inference.
import * as THREE from './node_modules/three/build/three.module.js';

let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(38, innerWidth / innerHeight, 0.1, 300);
const renderer = new THREE.WebGLRenderer({antialias: true, preserveDrawingBuffer: true});
renderer.setSize(innerWidth, innerHeight); renderer.setPixelRatio(1);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
document.body.style.margin = '0'; document.body.appendChild(renderer.domElement);

// ---------- procedural textures ----------
function canvasTex(w, h, draw, repeat = [1, 1], color = true) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repeat);
  if (color) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
const barkDraw = (dark) => (g, w, h) => {
  g.fillStyle = dark ? '#2a2119' : '#4a3a2c'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 900; i++) {
    const x = rnd() * w, y = rnd() * h, len = 20 + rnd() * 120, v = Math.floor(rnd() * 60);
    g.strokeStyle = dark ? `rgba(${10+v/3},${8+v/3},${6+v/4},0.8)` : `rgba(${60+v},${48+v*0.8},${36+v*0.6},0.7)`;
    g.lineWidth = 1 + rnd() * 5; g.beginPath(); g.moveTo(x, y);
    g.bezierCurveTo(x + rnd()*8-4, y + len/3, x + rnd()*8-4, y + 2*len/3, x + rnd()*6-3, y + len); g.stroke();
  }
  for (let i = 0; i < 70; i++) { // moss / lichen
    g.fillStyle = `rgba(${70+rnd()*40},${95+rnd()*40},${45+rnd()*20},${dark?0:0.35})`;
    g.beginPath(); g.ellipse(rnd()*w, rnd()*h, 4+rnd()*16, 6+rnd()*30, 0, 0, 7); g.fill();
  }
};
const barkMap = canvasTex(512, 512, barkDraw(false), [3, 2]);
const barkBump = canvasTex(512, 512, barkDraw(true), [3, 2], false);
function planks(base, lines, knots) {
  return (g, w, h) => {
    g.fillStyle = base; g.fillRect(0, 0, w, h);
    for (let p = 0; p < 8; p++) {
      const y0 = p * h / 8, tint = rnd() * 30 - 15;
      g.fillStyle = `rgba(${tint>0?255:0},${tint>0?220:0},${tint>0?180:0},${Math.abs(tint)/200})`; g.fillRect(0, y0, w, h/8);
      for (let i = 0; i < 26; i++) {
        g.strokeStyle = lines; g.globalAlpha = 0.15 + rnd() * 0.25; g.lineWidth = 0.6 + rnd() * 1.4;
        const yy = y0 + rnd() * h / 8; g.beginPath(); g.moveTo(0, yy);
        for (let x = 0; x <= w; x += 32) g.lineTo(x, yy + Math.sin(x / 60 + i) * 2.5); g.stroke();
      }
      g.globalAlpha = 1;
      if (knots) for (let k = 0; k < 2; k++) { g.fillStyle = lines; g.globalAlpha = 0.5; g.beginPath(); g.ellipse(rnd()*w, y0 + h/16, 6, 3, 0, 0, 7); g.fill(); g.globalAlpha = 1; }
      g.fillStyle = 'rgba(20,12,6,0.85)'; g.fillRect(0, y0, w, 2);
    }
  };
}
const cedarMap = canvasTex(512, 512, planks('#a8754a', '#5e3a1e', true), [2, 2]);
const teakMap = canvasTex(512, 512, planks('#6b4428', '#2e1a0c', false), [1, 1]);
const grassMap = canvasTex(512, 512, (g, w, h) => {
  g.fillStyle = '#4b5f2e'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 9000; i++) {
    const v = rnd(); g.strokeStyle = v < 0.15 ? '#6b5a3a' : `rgb(${50+v*60},${80+v*60},${30+v*25})`;
    const x = rnd()*w, y = rnd()*h; g.lineWidth = 1; g.beginPath(); g.moveTo(x, y); g.lineTo(x + rnd()*4-2, y - 3 - rnd()*7); g.stroke();
  }
}, [14, 14]);
const leafTex = canvasTex(256, 256, (g, w, h) => {
  g.clearRect(0, 0, w, h);
  for (let i = 0; i < 22; i++) {
    const x = 30 + rnd()*196, y = 30 + rnd()*196, a = rnd()*7, s = 14 + rnd()*16, v = rnd();
    g.save(); g.translate(x, y); g.rotate(a);
    g.fillStyle = `rgb(${40+v*50},${75+v*55},${28+v*25})`;
    g.beginPath(); g.moveTo(0, -s); g.quadraticCurveTo(s*0.6, 0, 0, s); g.quadraticCurveTo(-s*0.6, 0, 0, -s); g.fill();
    g.strokeStyle = 'rgba(20,40,10,0.5)'; g.lineWidth = 1; g.beginPath(); g.moveTo(0, -s); g.lineTo(0, s); g.stroke(); g.restore();
  }
});
const skyTex = canvasTex(4, 512, (g, w, h) => {
  const gr = g.createLinearGradient(0, 0, 0, h);
  gr.addColorStop(0, '#5b8fc4'); gr.addColorStop(0.55, '#a9c9de'); gr.addColorStop(1, '#e9dcc4');
  g.fillStyle = gr; g.fillRect(0, 0, w, h);
});
skyTex.wrapT = THREE.ClampToEdgeWrapping;

// ---------- sky, fog, lights ----------
const skyMat = new THREE.MeshBasicMaterial({map: skyTex, side: THREE.BackSide, fog: false, color: 0xffffff});
scene.add(new THREE.Mesh(new THREE.SphereGeometry(200, 32, 16), skyMat));
scene.fog = new THREE.Fog(0xc9d6d8, 30, 120);
const hemi = new THREE.HemisphereLight(0xd8e6f0, 0x4a4030, 1.6); scene.add(hemi);
const sun = new THREE.DirectionalLight(0xffe2b8, 4.2);
sun.position.set(14, 18, 10); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, {left: -14, right: 14, top: 18, bottom: -4, near: 1, far: 70});
sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.02; scene.add(sun);

// ---------- materials ----------
const M = (o) => new THREE.MeshStandardMaterial(o);
const bark = M({map: barkMap, bumpMap: barkBump, bumpScale: 3, roughness: 0.95, color: 0xb8a898});
const cedar = M({map: cedarMap, roughness: 0.6, color: 0xffffff});
const teak = M({map: teakMap, roughness: 0.55});
const blackSteel = M({color: 0x1c1e20, metalness: 0.8, roughness: 0.38});
const bronze = M({color: 0xa88a5c, metalness: 0.9, roughness: 0.3});
const plaster = M({color: 0xd9d3c7, roughness: 0.85});
const glass = new THREE.MeshPhysicalMaterial({color: 0x9fb8bf, metalness: 0, roughness: 0.04, transparent: true, opacity: 0.32,
  side: THREE.DoubleSide, depthWrite: false, clearcoat: 1, clearcoatRoughness: 0.05, envMapIntensity: 1});
const warm = M({color: 0xffe0b0, emissive: 0xffa94d, emissiveIntensity: 0});
const fabric = M({color: 0x8a8378, roughness: 1}), linen = M({color: 0xe8e2d6, roughness: 1});
const stone = M({color: 0x8b8a84, roughness: 0.9, flatShading: true});
const leafMat = M({map: leafTex, alphaTest: 0.45, side: THREE.DoubleSide, roughness: 0.8, color: 0xffffff});

const parts = [];
function add(obj, at = -1, drop = 0.8) {
  obj.castShadow = obj.material !== glass; obj.receiveShadow = true; scene.add(obj);
  if (at >= 0) parts.push({obj, at, drop, position: obj.position.clone()});
  return obj;
}
function mesh(g, m, p, at, drop) { const o = new THREE.Mesh(g, m); o.position.set(...p); return add(o, at, drop); }
const box = (s, p, m, at, drop) => mesh(new THREE.BoxGeometry(...s), m, p, at, drop);

// Organic trunk: tapered, wobbled lathe with root flare.
function organicTrunk(height, r0, r1, wob) {
  const g = new THREE.CylinderGeometry(r1, r0, height, 40, 40, true), pos = g.attributes.position, v = new THREE.Vector3();
  for (let i = 0; i < pos.count; i++) {
    v.fromBufferAttribute(pos, i); const a = Math.atan2(v.z, v.x), y = (v.y + height / 2) / height;
    const flare = 1 + 1.3 * Math.pow(Math.max(0, 0.18 - y) / 0.18, 2) * (0.7 + 0.3 * Math.sin(a * 5));
    const k = flare * (1 + wob * (Math.sin(a * 7 + y * 9) * 0.5 + Math.sin(a * 13 - y * 23) * 0.3));
    pos.setXYZ(i, v.x * k + Math.sin(y * 4) * 0.15, v.y, v.z * k);
  }
  g.computeVertexNormals(); return g;
}
// Leaf clusters: instanced textured cards around a set of centres.
function foliage(centres, cards, spread) {
  const geo = new THREE.PlaneGeometry(1.4, 1.4), inst = new THREE.InstancedMesh(geo, leafMat, centres.length * cards);
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), s = new THREE.Vector3(), p = new THREE.Vector3(), col = new THREE.Color();
  let n = 0;
  for (const [cx, cy, cz, r] of centres) for (let i = 0; i < cards; i++) {
    const u = rnd() * 2 - 1, th = rnd() * 6.283, rr = r * Math.cbrt(rnd()) * spread;
    p.set(cx + Math.sqrt(1 - u * u) * Math.cos(th) * rr, cy + u * rr * 0.6, cz + Math.sqrt(1 - u * u) * Math.sin(th) * rr);
    e.set(rnd() * 6.3, rnd() * 6.3, rnd() * 6.3); q.setFromEuler(e); const sc = 0.7 + rnd() * 0.8; s.set(sc, sc, sc);
    m.compose(p, q, s); inst.setMatrixAt(n, m);
    const t = rnd(); col.setRGB(0.75 + t * 0.35, 0.8 + t * 0.3, 0.6 + t * 0.2); inst.setColorAt(n++, col);
  }
  inst.castShadow = true; inst.receiveShadow = true; scene.add(inst); return inst;
}

// ---------- terrain ----------
const tg = new THREE.PlaneGeometry(260, 260, 120, 120); tg.rotateX(-Math.PI / 2);
{ const p = tg.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), d = Math.hypot(x, z);
  p.setY(i, (Math.sin(x * 0.11) * Math.cos(z * 0.09) * 0.8 + Math.sin(x * 0.37 + z * 0.21) * 0.25) * Math.min(1, d / 10) + (d > 40 ? (d - 40) * 0.08 : 0)); }
  tg.computeVertexNormals(); }
mesh(tg, M({map: grassMap, roughness: 1, color: 0xd0d0c0}), [0, 0, 0]);
for (let i = 0; i < 26; i++) { // rocks
  const a = rnd() * 6.28, r = 4 + rnd() * 14, s = 0.2 + rnd() * 0.6;
  const rk = mesh(new THREE.DodecahedronGeometry(s, 0), stone, [Math.cos(a) * r, s * 0.3, Math.sin(a) * r]); rk.scale.y = 0.6; rk.rotation.y = rnd() * 6;
}
// Background forest ring with real-looking trunks and canopies.
const bgCentres = [];
for (let i = 0; i < 34; i++) {
  const a = i / 34 * Math.PI * 2 + rnd() * 0.2, r = 35 + rnd() * 25, h = 9 + rnd() * 8, x = Math.cos(a) * r, z = Math.sin(a) * r;
  mesh(organicTrunk(h, 0.45, 0.22, 0.08), bark, [x, h / 2, z]);
  for (let k = 0; k < 4; k++) bgCentres.push([x + rnd() * 3 - 1.5, h - 1 + rnd() * 3, z + rnd() * 3 - 1.5, 2.2 + rnd()]);
}
foliage(bgCentres, 26, 1);
// Undergrowth ferns.
const fern = []; for (let i = 0; i < 70; i++) { const a = rnd() * 6.28, r = 3 + rnd() * 15; fern.push([Math.cos(a) * r, 0.4, Math.sin(a) * r, 0.7]); }
foliage(fern, 6, 1);

// ---------- ancient oak ----------
const trunk = mesh(organicTrunk(11, 1.25, 0.8, 0.07), bark, [0, 5.5, 0]);
const roots = [];
for (let i = 0; i < 7; i++) {
  const a = i / 7 * Math.PI * 2 + 0.3, curve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(Math.cos(a) * 0.9, 0.9, Math.sin(a) * 0.9), new THREE.Vector3(Math.cos(a) * 2.0, 0.25, Math.sin(a) * 2.0),
    new THREE.Vector3(Math.cos(a + 0.2) * 3.4, -0.1, Math.sin(a + 0.2) * 3.4)]);
  roots.push(mesh(new THREE.TubeGeometry(curve, 16, 0.32, 8, false), bark, [0, 0, 0]));
}
const limbs = [];
for (const [a, y, l] of [[0.4, 9.5, 4], [2.3, 10, 3.6], [3.9, 9.2, 4.2], [5.2, 10.4, 3.4]]) {
  const curve = new THREE.CatmullRomCurve3([new THREE.Vector3(0, y, 0), new THREE.Vector3(Math.cos(a) * l * 0.5, y + 1.2, Math.sin(a) * l * 0.5), new THREE.Vector3(Math.cos(a) * l, y + 2.4, Math.sin(a) * l)]);
  limbs.push(mesh(new THREE.TubeGeometry(curve, 16, 0.3, 8, false), bark, [0, 0, 0]));
}
const crownCentres = [[0, 12.5, 0, 3], [-3.2, 11.6, 0.6, 2.4], [3, 11.9, -0.9, 2.5], [0.8, 11.8, 2.6, 2.2], [-0.9, 12, -3, 2.3], [1.6, 13.8, 0.4, 2], [-1.8, 13.4, 1.4, 1.9], [3.4, 13, 2, 1.8]];
const crown = foliage(crownCentres, 140, 1);

// Black-steel collar rings with bronze bolts (no nails in the tree).
for (const [y, at, r] of [[4.1, 4.8, 1.12], [6.5, 5.3, 1.0], [8.5, 5.8, 0.93]]) {
  const ring = mesh(new THREE.TorusGeometry(r, 0.1, 12, 48), blackSteel, [0, y, 0], at, 1.2); ring.rotation.x = Math.PI / 2;
  for (let b = 0; b < 8; b++) { const a = b / 8 * 6.283; mesh(new THREE.SphereGeometry(0.06, 8, 6), bronze, [Math.cos(a) * (r + 0.08), y, Math.sin(a) * (r + 0.08)], at + 0.1, 1.2); }
}
// Spiral staircase: cedar treads, steel stringers, cable rail.
for (let i = 0; i < 28; i++) {
  const a = i * 0.42, y = 0.25 + i * 0.135, R = 1.95;
  const step = box([1.0, 0.07, 0.4], [Math.cos(a) * R, y, Math.sin(a) * R], cedar, 8.8 + i * 0.055, 0.5); step.rotation.y = -a;
  if (i % 2 === 0) mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.9, 6), blackSteel, [Math.cos(a) * (R + 0.48), y + 0.45, Math.sin(a) * (R + 0.48)], 8.85 + i * 0.055, 0.5);
}
// Radial steel-and-timber cantilever beams.
for (let i = 0; i < 8; i++) {
  const a = i / 8 * Math.PI * 2, b = box([3.8, 0.24, 0.2], [Math.cos(a) * 2.6, 3.85, Math.sin(a) * 2.6], teak, 10.9 + i * 0.12, 0.6); b.rotation.y = -a;
  const br = box([0.08, 1.6, 0.08], [Math.cos(a) * 1.6, 3.1, Math.sin(a) * 1.6], blackSteel, 11 + i * 0.12, 0.6); br.rotation.set(0, -a, 0.75);
}
// Main deck with fascia.
const deck = box([8.4, 0.1, 7.6], [0, 4.05, 0.2], cedar, 12.0, 0.4); cedarMap.repeat.set(2, 2);
box([8.5, 0.28, 0.1], [0, 3.92, 4.0], teak, 12.4, 0.3); box([8.5, 0.28, 0.1], [0, 3.92, -3.6], teak, 12.4, 0.3);
// Glass pavilion builder: slim black frames, slatted soffit roof, warm pendant, interior.
const lamps = [];
function pod([x, y, z], [w, h, d], at) {
  box([w, 0.1, d], [x, y + 0.05, z], teak, at);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) box([0.07, h, 0.07], [x + sx * w / 2, y + h / 2, z + sz * d / 2], blackSteel, at + 0.15);
  for (const sx of [-0.33, 0.33]) box([0.04, h, 0.04], [x + sx * w / 2 * 3 / 1.98, y + h / 2, z + d / 2], blackSteel, at + 0.2);
  box([w, h, 0.02], [x, y + h / 2, z + d / 2], glass, at + 0.3); box([0.02, h, d], [x + w / 2, y + h / 2, z], glass, at + 0.35);
  box([0.02, h, d], [x - w / 2, y + h / 2, z], glass, at + 0.35);
  box([w, h, 0.1], [x, y + h / 2, z - d / 2], cedar, at + 0.3);
  box([w + 0.5, 0.08, d + 0.5], [x, y + h + 0.04, z], blackSteel, at + 0.5);
  box([w + 0.4, 0.12, d + 0.4], [x, y + h - 0.04, z], teak, at + 0.5);
  const l = mesh(new THREE.SphereGeometry(0.13, 16, 12), warm, [x, y + h - 0.45, z], at + 0.55, 0.2); lamps.push(l);
  const pl = new THREE.PointLight(0xffb36b, 0, 6, 1.6); pl.position.set(x, y + h - 0.6, z); scene.add(pl); lamps.push(pl);
  return y + h + 0.08;
}
const k = pod([2.4, 4.1, 1.5], [2.8, 1.9, 2.1], 13.3);
box([2.0, 0.85, 0.55], [2.4, 4.55, 0.85], plaster, 14.0, 0.4); box([2.1, 0.05, 0.62], [2.4, 5.0, 0.85], stone, 14.1, 0.3);
for (const sx of [-0.5, 0, 0.5]) mesh(new THREE.CylinderGeometry(0.12, 0.12, 0.5, 12), bronze, [2.4 + sx, 4.4, 1.7], 14.2, 0.3);
const bTop = pod([-2.5, 4.1, -1.2], [2.8, 2.0, 2.5], 14.6);
box([1.7, 0.32, 1.9], [-2.6, 4.32, -1.3], teak, 15.2, 0.4); box([1.6, 0.14, 1.8], [-2.6, 4.55, -1.3], linen, 15.25, 0.3);
box([1.6, 0.22, 0.3], [-2.6, 4.7, -2.2], fabric, 15.3, 0.3);
// Upper living deck: glass balustrade, bronze cap, lounge sofa.
box([5.2, 0.1, 5.2], [0, 6.6, 0.1], cedar, 15.9, 0.4);
box([5.2, 0.9, 0.03], [0, 7.1, 2.7], glass, 16.5, 0.3); box([5.2, 0.05, 0.08], [0, 7.57, 2.7], bronze, 16.85, 0.3);
box([1.9, 0.35, 0.8], [0.8, 6.85, 1.3], fabric, 17.1, 0.4); box([1.9, 0.4, 0.15], [0.8, 7.05, 0.95], fabric, 17.15, 0.4);
box([0.8, 0.3, 0.5], [-0.8, 6.8, 1.4], teak, 17.2, 0.3);
// Solar panels with aluminium frames.
const pvMap = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#0d1a33'; g.fillRect(0, 0, w, h); g.strokeStyle = '#8a96a8'; g.lineWidth = 2;
  for (let i = 0; i <= 6; i++) { g.beginPath(); g.moveTo(i * w / 6, 0); g.lineTo(i * w / 6, h); g.stroke(); }
  for (let i = 0; i <= 10; i++) { g.beginPath(); g.moveTo(0, i * h / 10); g.lineTo(w, i * h / 10); g.stroke(); } });
for (const [x, y, z, at] of [[2.4, k + 0.08, 1.5, 18.4], [-2.5, bTop + 0.08, -1.2, 18.8]]) {
  const p = box([2.3, 0.05, 1.7], [x, y + 0.1, z], M({map: pvMap, metalness: 0.6, roughness: 0.18}), at, 0.6); p.rotation.x = -0.18;
}
// Rainwater tank (corrugated steel) and downpipe.
const tankGeo = new THREE.CylinderGeometry(0.75, 0.75, 1.5, 48, 1); { const p = tankGeo.attributes.position;
  for (let i = 0; i < p.count; i++) { const a = Math.atan2(p.getZ(i), p.getX(i)), k2 = 1 + 0.015 * Math.sin(a * 48); p.setX(i, p.getX(i) * k2); p.setZ(i, p.getZ(i) * k2); } tankGeo.computeVertexNormals(); }
mesh(tankGeo, M({color: 0x9aa3a5, metalness: 0.75, roughness: 0.42}), [3.6, 0.75, -2.8], 19.9, 0.8);
mesh(new THREE.CylinderGeometry(0.05, 0.05, 3.4, 10), blackSteel, [3.6, 2.4, -2.8], 20.2, 0.5);
// Stargazing deck above the canopy.
mesh(new THREE.CylinderGeometry(1.9, 1.9, 0.12, 40), cedar, [0, 14.9, 0], 21.0, 0.8);
mesh(new THREE.TorusGeometry(1.9, 0.03, 8, 64), bronze, [0, 15.5, 0], 21.2, 0.4).rotation.x = Math.PI / 2;
const fair = [];
for (let i = 0; i < 18; i++) { const a = i / 18 * Math.PI * 2; fair.push(mesh(new THREE.SphereGeometry(0.05, 8, 6), warm, [Math.cos(a) * 1.9, 15.55, Math.sin(a) * 1.9], 21.3 + i * 0.02, 0.2)); }
// Stars at dusk.
const starM = new THREE.PointsMaterial({color: 0xffffff, size: 0.35, transparent: true, opacity: 0, fog: false});
const sg = new THREE.BufferGeometry(), sp = [];
for (let i = 0; i < 500; i++) { const a = rnd() * 6.283, e = 0.2 + rnd() * 1.2, r = 180; sp.push(Math.cos(a) * Math.cos(e) * r, Math.sin(e) * r, Math.sin(a) * Math.cos(e) * r); }
sg.setAttribute('position', new THREE.Float32BufferAttribute(sp, 3)); scene.add(new THREE.Points(sg, starM));

const smooth = t => { t = THREE.MathUtils.clamp(t, 0, 1); return t * t * (3 - 2 * t); };
const back = t => { t = THREE.MathUtils.clamp(t, 0, 1); const c = 1.4; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); };
const day = new THREE.Color(0xffffff), dusk = new THREE.Color(0x4a5080), fogDay = new THREE.Color(0xc9d6d8), fogDusk = new THREE.Color(0x2c2f4a);
window.renderFrame = (s, fixedCamera = false) => {
  const g = smooth((s - 0.2) / 2.3);
  trunk.scale.set(1, Math.max(g, 0.001), 1); trunk.position.y = 5.5 * g;
  roots.forEach((r, i) => r.scale.setScalar(Math.max(smooth((s - 0.8 - i * 0.1) / 1.2), 0.001)));
  limbs.forEach((r, i) => { r.visible = s > 1.8; r.scale.setScalar(Math.max(smooth((s - 1.8 - i * 0.12) / 0.8), 0.001)); });
  crown.visible = s > 2.0; crown.scale.setScalar(Math.max(back((s - 2.0) / 1.2), 0.001));
  crown.position.set(0, 12.5 * (1 - crown.scale.x), 0);
  for (const {obj, at, drop, position} of parts) {
    const p = back((s - at) / 0.45); obj.visible = s > at;
    obj.scale.setScalar(Math.max(Math.min(p, 1.06), 0.001)); obj.position.copy(position); obj.position.y += (1 - smooth((s - at) / 0.45)) * drop;
  }
  const d = smooth((s - 19.5) / 3.5);
  skyMat.color.copy(day).lerp(dusk, d); scene.fog.color.copy(fogDay).lerp(fogDusk, d);
  hemi.intensity = 1.6 - 0.9 * d; renderer.toneMappingExposure = 1.05 + 0.35 * d; sun.intensity = 4.2 - 3.7 * d; sun.color.setHSL(0.08, 0.9, 0.72 - 0.2 * d);
  warm.emissiveIntensity = 0.4 + 7 * d; starM.opacity = d;
  lamps.forEach(l => { if (l.isPointLight) l.intensity = 0.3 + 9 * d; });
  const angle = fixedCamera ? 0.55 : 0.55 + s * 0.035;
  const dist = 32 - 5 * smooth(s / 6) + 5 * smooth((s - 18) / 4);
  camera.position.set(Math.sin(angle) * dist, 6 + 4 * smooth((s - 18) / 5), Math.cos(angle) * dist);
  camera.lookAt(0, 6.5 + 1.8 * smooth((s - 18) / 5), 0);
  renderer.render(scene, camera);
};
window.renderFrame(0);
window.sceneReady = true;
