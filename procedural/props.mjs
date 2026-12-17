// Shared props for Channel 3 survival scenes: a car, a simple figure, arrows, text boards and
// a per-stage camera track. Everything is drawn in code, like kit.mjs; nothing is downloaded.
import {THREE} from './kit.mjs';

const put = (parent, geo, mat, p, shadow = true) => {
  const m = new THREE.Mesh(geo, mat); m.position.set(...p); m.castShadow = shadow && !mat.transparent; m.receiveShadow = true; parent.add(m); return m;
};
const B = (...s) => new THREE.BoxGeometry(...s);

// Car facing +x, wheels resting on y = 0. Returns handles for the parts scenes animate.
export function car(k, color = 0xb5382c) {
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
  return {group: g, door, win, fill, wheels, paint};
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
