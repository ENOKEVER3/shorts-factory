// Shared props for Channel 3 survival scenes: a car, a simple figure, arrows, text boards and
// a per-stage camera track. Everything is drawn in code, like kit.mjs; nothing is downloaded.
import {THREE} from './kit.mjs';

const put = (parent, geo, mat, p, shadow = true) => {
  const m = new THREE.Mesh(geo, mat); m.position.set(...p); m.castShadow = shadow && !mat.transparent; m.receiveShadow = true; parent.add(m); return m;
};
const B = (...s) => new THREE.BoxGeometry(...s);

// Car facing +x, wheels resting on y = 0. Returns handles for the parts scenes animate.
export function car(k, color = 0xb5382c, {hood: withHood = false} = {}) {
  const {mats, M} = k, g = new THREE.Group();
  const paint = M({color, roughness: 0.32, metalness: 0.45}), tyre = M({color: 0x17181a, roughness: 0.9});
  const glass = new THREE.MeshPhysicalMaterial({color: 0x9fc4d0, roughness: 0.05, transparent: true, opacity: 0.38, side: THREE.DoubleSide, depthWrite: false});
  put(g, B(4.3, 0.6, 1.75), paint, [0, 0.62, 0]);
  put(g, B(4.36, 0.14, 1.8), mats.blackSteel, [0, 0.36, 0]);
  put(g, B(1.75, 0.08, 1.56), paint, [-0.35, 1.53, 0]);
  for (const z of [-0.76, 0.76]) {
    put(g, B(0.08, 0.62, 0.08), paint, [-0.3, 1.21, z]);
    put(g, B(0.08, 0.78, 0.08), paint, [0.76, 1.21, z]).rotation.z = 0.71;
    put(g, B(0.08, 0.72, 0.08), paint, [-1.4, 1.21, z]).rotation.z = -0.6;
    put(g, B(0.8, 0.5, 0.03), glass, [-0.82, 1.2, z * 1.01]);
  }
  put(g, B(0.03, 0.78, 1.46), glass, [0.76, 1.21, 0]).rotation.z = 0.71;
  put(g, B(0.03, 0.72, 1.46), glass, [-1.4, 1.21, 0]).rotation.z = -0.6;
  put(g, B(0.9, 0.5, 0.03), glass, [0.2, 1.2, -0.77]);
  const win = put(g, B(0.9, 0.5, 0.03), glass.clone(), [0.2, 1.2, 0.77]);
  const door = put(g, B(1.02, 0.56, 0.05), paint.clone(), [0.2, 0.64, 0.88]);
  put(g, B(0.16, 0.035, 0.03), mats.steel, [-0.12, 0.8, 0.92]);
  for (const x of [0.25, -0.75]) { put(g, B(0.5, 0.14, 1.3), mats.fabric, [x, 0.98, 0]); put(g, B(0.12, 0.55, 1.3), mats.fabric, [x - 0.28, 1.2, 0]); }
  const wheels = [];
  for (const x of [1.38, -1.38]) for (const z of [0.82, -0.82]) {
    const w = put(g, new THREE.CylinderGeometry(0.34, 0.34, 0.24, 20), tyre, [x, 0.34, z]); w.rotation.x = Math.PI / 2; wheels.push(w);
    put(g, new THREE.CylinderGeometry(0.19, 0.19, 0.26, 14), mats.steel, [x, 0.34, z]).rotation.x = Math.PI / 2;
  }
  const head = M({color: 0xfff2cc, emissive: 0xffd27a, emissiveIntensity: 1.6}), tail = M({color: 0xb02018, emissive: 0xff2010, emissiveIntensity: 1.2});
  for (const z of [0.6, -0.6]) { put(g, B(0.06, 0.16, 0.36), head, [2.16, 0.7, z]); put(g, B(0.06, 0.14, 0.36), tail, [-2.16, 0.72, z]); }
  // Water that fills the cabin (scale.y 0..1 from the floor up).
  const fillMat = new THREE.MeshPhysicalMaterial({color: 0x2f7fa6, transparent: true, opacity: 0.6, roughness: 0.1, depthWrite: false});
  const fillGeo = B(2.1, 0.62, 1.5); fillGeo.translate(0, 0.31, 0);
  const fill = put(g, fillGeo, fillMat, [-0.3, 0.9, 0], false); fill.scale.y = 0.001; fill.visible = false;
  // Optional hinged hood (rotation.z lifts it); off by default so earlier scenes are unchanged.
  let hood = null;
  if (withHood) { hood = new THREE.Group(); hood.position.set(0.92, 0.93, 0); g.add(hood); put(hood, B(1.22, 0.05, 1.7), paint, [0.61, 0.025, 0]); }
  return {group: g, door, win, fill, wheels, paint, hood};
}

// Simple standing figure, feet at y = 0, about 1.7 units tall at scale 1.
export function person(k, color = 0x2f6f9a, skin = 0xd9a07a) {
  const g = new THREE.Group(), cloth = k.M({color, roughness: 0.8}), sk = k.M({color: skin, roughness: 0.7});
  for (const x of [-0.1, 0.1]) put(g, new THREE.CapsuleGeometry(0.075, 0.6, 4, 10), k.M({color: 0x2b2f38, roughness: 0.9}), [x, 0.42, 0]);
  put(g, new THREE.CapsuleGeometry(0.2, 0.42, 6, 14), cloth, [0, 1.1, 0]);
  for (const x of [-0.27, 0.27]) put(g, new THREE.CapsuleGeometry(0.06, 0.5, 4, 8), cloth, [x, 1.08, 0]);
  put(g, new THREE.SphereGeometry(0.15, 18, 14), sk, [0, 1.58, 0]);
  return g;
}

// Arrow from one point to another (in its parent's space).
export function arrow(k, from, to, color = 0xd62b1f, r = 0.08) {
  const g = new THREE.Group(), a = new THREE.Vector3(...from), b = new THREE.Vector3(...to), len = a.distanceTo(b);
  const mat = k.M({color, emissive: color, emissiveIntensity: 0.55, roughness: 0.5}), headLen = Math.min(r * 4.5, len * 0.45);
  put(g, new THREE.CylinderGeometry(r, r, len - headLen, 12), mat, [0, (len - headLen) / 2, 0], false);
  put(g, new THREE.ConeGeometry(r * 2.4, headLen, 16), mat, [0, len - headLen / 2, 0], false);
  g.position.copy(a); g.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), b.sub(a).normalize());
  return g;
}

// Flat text board; faces +z.
export function board(k, text, {w = 2, h = 0.6, bg = '#f4f1e8', fg = '#1c1e20', size = 0.62} = {}) {
  const t = k.canvasTex(512, Math.round(512 * h / w), (c, W, H) => {
    c.fillStyle = bg; c.fillRect(0, 0, W, H); c.fillStyle = fg; c.textAlign = 'center'; c.textBaseline = 'middle';
    let px = H * size; c.font = `900 ${px}px Arial, Helvetica, sans-serif`;
    while (c.measureText(text).width > W * 0.9) { px *= 0.94; c.font = `900 ${px}px Arial, Helvetica, sans-serif`; }
    c.fillText(text, W / 2, H / 2 + px * 0.04);
  });
  t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping;
  const m = new THREE.Mesh(B(w, h, 0.05), [0, 1, 2, 3].map(() => k.M({color: 0x2a2c2f})).concat([k.M({map: t, roughness: 0.7}), k.M({color: 0x2a2c2f})]));
  m.castShadow = true; return m;
}

// Camera keys per stage, [lookX, lookY, distance, height]; eases from the previous stage's key.
export function track(k, s, keys) {
  let n = 0; while (n < keys.length - 1 && s >= k.cue(n + 1)) n++;
  const a = keys[Math.max(n - 1, 0)], b = keys[n], t = k.smooth(k.prog(s, n, 0, 0.35));
  return b.map((v, i) => a[i] + (v - a[i]) * t);
}

// ---- Shared pieces for the road stories (2026-12-19 batch) ----
// Place a prop and reveal it on a narration stage.
export const stage = (k, obj, p, n, f = 0, o) => { obj.position.set(...p); k.at(n, f); return k.add(obj, o); };

// Flat grass with an optional straight road along x (white edge lines, yellow centre dashes).
export function ground(k, {road = true, len = 180, width = 7.4, z = 0, color = 0x303236, centre = 'dash', grass = k.mats.grass} = {}) {
  const g = new THREE.Group(); k.scene.add(g);
  put(g, B(280, 0.4, 280), grass, [0, -0.2, 0], false);
  if (!road) return g;
  put(g, B(len, 0.06, width), k.M({color, roughness: 0.95}), [0, 0.03, z], false);
  for (const s of [-1, 1]) put(g, B(len, 0.02, 0.12), k.mats.white, [0, 0.07, z + s * (width / 2 - 0.3)], false);
  if (centre === 'dash') for (let x = -len / 2; x < len / 2; x += 3) put(g, B(1.4, 0.02, 0.12), k.mats.yellow, [x + 0.7, 0.07, z], false);
  if (centre === 'solid') put(g, B(len, 0.02, 0.12), k.mats.yellow, [0, 0.07, z], false);
  return g;
}

// Articulated lorry facing +x, about 12.5 long, wheels on y = 0.
export function truck(k, color = 0x2f5f9a) {
  const g = new THREE.Group(), paint = k.M({color, roughness: 0.4, metalness: 0.3}), tyre = k.M({color: 0x17181a, roughness: 0.9});
  const dark = new THREE.MeshPhysicalMaterial({color: 0x26343c, roughness: 0.08, metalness: 0.3});
  put(g, B(2.3, 2.3, 2.4), paint, [4.6, 1.85, 0]); put(g, B(0.06, 0.9, 2.1), dark, [5.77, 2.35, 0]);
  for (const z of [-1.21, 1.21]) { put(g, B(1.0, 0.8, 0.04), dark, [4.9, 2.35, z]); put(g, B(0.08, 0.5, 0.3), k.mats.blackSteel, [5.5, 2.5, z * 1.2]); }
  put(g, B(9.6, 2.9, 2.5), k.mats.white, [-1.4, 2.55, 0]); put(g, B(12.2, 0.25, 1.2), k.mats.blackSteel, [-0.1, 0.95, 0]);
  put(g, B(0.2, 0.5, 2.4), k.mats.steel, [5.8, 0.75, 0]);
  for (const x of [4.9, 2.4, 1.2, -4.0, -5.2]) for (const z of [-1.05, 1.05]) put(g, new THREE.CylinderGeometry(0.5, 0.5, 0.36, 20), tyre, [x, 0.5, z]).rotation.x = Math.PI / 2;
  const lampM = k.M({color: 0xfff2cc, emissive: 0xffd27a, emissiveIntensity: 1.6});
  for (const z of [-0.85, 0.85]) put(g, B(0.06, 0.2, 0.4), lampM, [5.9, 1.0, z]);
  return {group: g};
}

// Railway along x: ballast, sleepers and two rails (top of rail y = 0.45).
export function rails(k, len = 120) {
  const g = new THREE.Group();
  put(g, B(len, 0.3, 3.6), k.M({color: 0x6f6a62, roughness: 1}), [0, 0.15, 0], false);
  const sl = new THREE.InstancedMesh(B(0.26, 0.14, 2.7), k.mats.teak, Math.floor(len / 0.8)), m = new THREE.Matrix4();
  for (let i = 0; i < sl.count; i++) { m.setPosition(-len / 2 + i * 0.8, 0.33, 0); sl.setMatrixAt(i, m); } sl.receiveShadow = true; g.add(sl);
  for (const z of [-0.75, 0.75]) put(g, B(len, 0.12, 0.1), k.mats.steel, [0, 0.42, z]);
  return g;
}

// Freight train facing +x with its nose at x = 0; sits on rails().
export function train(k, wagons = 5) {
  const g = new THREE.Group(), body = k.M({color: 0xd9a21e, roughness: 0.5, metalness: 0.3});
  put(g, B(8, 3.0, 2.9), body, [-4, 2.25, 0]); put(g, B(2.2, 0.9, 2.95), k.mats.blackSteel, [-1.2, 3.4, 0]);
  put(g, B(0.06, 0.7, 2.3), new THREE.MeshPhysicalMaterial({color: 0x26343c, roughness: 0.08}), [-0.08, 3.35, 0]);
  put(g, B(8.2, 0.5, 2.6), k.mats.blackSteel, [-4, 0.75, 0]); put(g, B(0.5, 0.7, 2.9), k.mats.red, [0.1, 0.9, 0]);
  const lampM = k.M({color: 0xfff2cc, emissive: 0xffe2a0, emissiveIntensity: 2.5});
  for (const z of [-0.8, 0.8]) put(g, B(0.08, 0.3, 0.4), lampM, [0.02, 1.7, z]);
  const tints = [0x7a3b2e, 0x3f5d73, 0x55633f, 0x6b6b6b];
  for (let i = 0; i < wagons; i++) { const x = -13.2 - i * 9.6;
    put(g, B(9, 2.8, 2.8), k.M({color: tints[i % 4], roughness: 0.75}), [x, 2.15, 0]); put(g, B(9.4, 0.4, 2.4), k.mats.blackSteel, [x, 0.7, 0]); }
  return {group: g};
}

// Flickering flames; update(s, amount 0..1).
export function fire(k, n = 9, size = 1) {
  const g = new THREE.Group(), bits = [];
  for (let i = 0; i < n; i++) {
    const c = new THREE.Mesh(new THREE.ConeGeometry(0.24 * size, size, 8), new THREE.MeshBasicMaterial({color: i % 3 ? 0xff7a18 : 0xffd23a, transparent: true, opacity: 0.88, depthWrite: false}));
    c.userData = {x: (k.rnd() - 0.5) * size, z: (k.rnd() - 0.5) * 0.7 * size, p: k.rnd() * 6}; g.add(c); bits.push(c);
  }
  const glow = new THREE.PointLight(0xff7a2a, 0, 16, 1.6); glow.position.y = 0.6 * size; g.add(glow);
  const update = (s, amount = 1) => { g.visible = amount > 0.01; glow.intensity = 16 * amount; const a = Math.max(amount, 0.001);
    bits.forEach(c => { const f = 0.75 + 0.35 * Math.sin(s * 9 + c.userData.p); c.scale.set(a, a * f, a); c.position.set(c.userData.x * a, 0.5 * size * a * f, c.userData.z * a); }); };
  update(0, 0); return {group: g, update};
}

// Rising puffs (smoke, steam or exhaust); update(s, amount 0..1).
export function smoke(k, n = 14, color = 0x2a2a2c, opacity = 0.55, rise = 4, drift = [0.6, 0]) {
  const g = new THREE.Group(), bits = [];
  for (let i = 0; i < n; i++) {
    const c = new THREE.Mesh(new THREE.SphereGeometry(0.5, 12, 10), new THREE.MeshBasicMaterial({color, transparent: true, opacity, depthWrite: false}));
    c.userData = {p: i / n + k.rnd() * 0.05, x: k.rnd() - 0.5, z: k.rnd() - 0.5, v: 0.14 + k.rnd() * 0.08}; g.add(c); bits.push(c);
  }
  const update = (s, amount = 1) => { g.visible = amount > 0.01;
    bits.forEach(c => { const t = (s * c.userData.v + c.userData.p) % 1;
      c.position.set(c.userData.x * (0.3 + t) + drift[0] * t * rise * 0.4, t * rise, c.userData.z * (0.3 + t) + drift[1] * t * rise * 0.4);
      c.scale.setScalar((0.35 + t * 1.5) * Math.max(amount, 0.001)); c.material.opacity = opacity * (1 - t * t) * amount; }); };
  update(0, 0); return {group: g, update};
}

// Bicycle with rider, facing +x.
export function cyclist(k, color = 0xe0a92a) {
  const g = new THREE.Group(), tyre = k.M({color: 0x17181a, roughness: 0.9});
  for (const x of [-0.52, 0.52]) put(g, new THREE.TorusGeometry(0.33, 0.035, 8, 24), tyre, [x, 0.36, 0]);
  put(g, B(0.9, 0.05, 0.05), k.mats.red, [0, 0.72, 0]); put(g, B(0.05, 0.5, 0.05), k.mats.red, [-0.2, 0.6, 0]); put(g, B(0.05, 0.62, 0.05), k.mats.red, [0.45, 0.66, 0]).rotation.z = 0.25;
  put(g, B(0.05, 0.05, 0.5), k.mats.blackSteel, [0.38, 1.0, 0]);
  const r = person(k, color); r.scale.setScalar(0.92); r.position.set(-0.22, 0.42, 0); r.rotation.z = -0.3; g.add(r);
  return g;
}

// Flat coloured patch on the ground (blind spots, beams, safe areas).
export function zone(w, d, color = 0xd62b1f, opacity = 0.45) {
  return new THREE.Mesh(B(w, 0.03, d), new THREE.MeshBasicMaterial({color, transparent: true, opacity, depthWrite: false}));
}
// Glowing ring lying flat, to mark a spot.
export function ring(k, r = 1, color = 0xd62b1f) {
  return new THREE.Mesh(new THREE.TorusGeometry(r, r * 0.06 + 0.02, 10, 48).rotateX(Math.PI / 2), k.M({color, emissive: color, emissiveIntensity: 1}));
}
// Red cross / green tick marks facing +z, for "don't" and "do".
export function cross(k, s = 0.6) {
  const g = new THREE.Group(), m = k.M({color: 0xd62b1f, emissive: 0xd62b1f, emissiveIntensity: 0.6});
  for (const r of [-1, 1]) put(g, B(s * 1.4, s * 0.24, 0.08), m, [0, 0, 0], false).rotation.z = r * Math.PI / 4; return g;
}
export function tick(k, s = 0.6) {
  const g = new THREE.Group(), m = k.M({color: 0x2f9e44, emissive: 0x2f9e44, emissiveIntensity: 0.6});
  put(g, B(s * 0.55, s * 0.22, 0.08), m, [-s * 0.32, -s * 0.14, 0], false).rotation.z = -Math.PI / 4;
  put(g, B(s * 1.1, s * 0.22, 0.08), m, [s * 0.2, s * 0.06, 0], false).rotation.z = Math.PI / 4; return g;
}
// Orbit camera driven by track(): keys are [lookX, lookY, distance, height]; `yaw` turns the view.
export function shoot(k, s, keys, fixed, yaw = 0.42, z = 0) {
  const [lx, ly, dist, hgt] = track(k, s, keys), a = fixed ? yaw : yaw + 0.07 * Math.sin(s * 0.13);
  k.camera.position.set(lx + Math.sin(a) * dist, hgt, z + Math.cos(a) * dist); k.camera.lookAt(lx, ly, z);
}

// Hillside cut open along the front: soil body, grass behind and a road strip that follows h(x).
export function land(k, h, {x0 = -45, x1 = 45, cut = 2.4, depth = 44, base = -7, road = 4.6, roadColor = 0x303236, step = 0.25} = {}) {
  const soilTex = k.tex.soil.clone(); soilTex.repeat.set(0.1, 0.16); soilTex.needsUpdate = true;
  const grassTex = k.tex.grass.clone(); grassTex.repeat.set(0.3, 0.3); grassTex.needsUpdate = true;
  const strip = (top, bot, d, mat, zEnd, a = x0, b = x1) => { const sh = new THREE.Shape(); sh.moveTo(a, bot === null ? base : h(a) + bot);
    for (let x = a; x <= b + 1e-3; x += step) sh.lineTo(x, h(x) + top);
    if (bot === null) sh.lineTo(b, base); else for (let x = b; x >= a - 1e-3; x -= step) sh.lineTo(x, h(x) + bot);
    sh.closePath(); const m = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, {depth: d, bevelEnabled: false, curveSegments: 1}), mat);
    m.position.z = zEnd - d; m.receiveShadow = true; k.scene.add(m); return m; };
  strip(0, null, depth, k.M({map: soilTex, roughness: 1}), cut);
  strip(0.04, -0.02, depth - road, k.M({map: grassTex, roughness: 1, color: 0xc8c8b8}), cut - road);
  if (road) strip(0.07, 0.01, road, k.M({color: roadColor, roughness: 0.95}), cut);
  put(k.scene, B(260, 0.2, 80), k.M({color: 0x2b2d31, roughness: 0.9}), [0, base - 0.1, cut + 38], false);
  return {strip, slope: x => Math.atan((h(x + 0.6) - h(x - 0.6)) / 1.2)};
}

// Scattered trees inside [xMin, xMax, zMin, zMax], standing on h(x).
export function trees(k, n, [xa, xb, za, zb], h = () => 0) {
  const c = [];
  for (let i = 0; i < n; i++) { const x = xa + k.rnd() * (xb - xa), z = za + k.rnd() * (zb - za), t = 6 + k.rnd() * 6, y = h(x);
    put(k.scene, new THREE.CylinderGeometry(0.2, 0.4, t, 10), k.mats.bark, [x, y + t / 2, z]);
    for (let j = 0; j < 4; j++) c.push([x + k.rnd() * 3 - 1.5, y + t - 1 + k.rnd() * 3, z + k.rnd() * 3 - 1.5, 2.2 + k.rnd()]); }
  if (c.length) k.foliage(c, 26);
}
// Camera that follows a moving subject at (cx, cy): keys are [aheadX, lookUp, distance, heightAbove].
export function follow(k, s, keys, fixed, cx, cy, yaw = 0.42, z = 0) {
  const d = track(k, s, keys), a = fixed ? yaw : yaw + 0.07 * Math.sin(s * 0.13);
  k.camera.position.set(cx + d[0] + Math.sin(a) * d[2], cy + d[3], z + Math.cos(a) * d[2]); k.camera.lookAt(cx + d[0], cy + d[1], z);
}
// Position along waypoints X[0..n], one leg per narration stage.
export const path = (k, s, X) => { let n = 0; while (n < X.length - 2 && s >= k.cue(n + 1)) n++; return X[n] + (X[n + 1] - X[n]) * k.prog(s, n); };

// Staged text board and a helper that retires temporary callouts at a later stage.
export const RED = {bg: '#c7372b', fg: '#ffffff'}, GREEN = {bg: '#1f6f3a', fg: '#ffffff'}, DARK = {bg: '#1c1e20', fg: '#ffb04a'}, BLUE = {bg: '#1d4f91', fg: '#ffffff'}, AMBER = {bg: '#e0a92a', fg: '#1c1e20'};
export const label = (k, text, n, f = 0, {p = [0, 3.1, 0], parent, w = 2.6, h = 0.62, drop = 0.8, yaw = 0, ...look} = {}) => {
  w = Math.min(Math.max(w, text.length * 0.2 * h / 0.62 + 0.5), 4.4);  // keep long words readable
  const b = stage(k, board(k, text, {w, h, ...look}), p, n, f, {parent: parent || k.scene, drop}); b.rotation.y = yaw; return b; };
export const until = (k, s, pairs) => pairs.forEach(([o, n]) => (Array.isArray(o) ? o : [o]).forEach(x => { x.visible = x.visible && s < k.cue(n); }));
