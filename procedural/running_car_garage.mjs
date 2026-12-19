// Original survival scene: a car idling in a garage, cut open from the front, with exhaust pooling inside.
// Carbon monoxide is invisible; it is tinted purple here so it can be seen. Stylised, not a gas model.
// Stages follow channels/pipnpop/builds/sleeping-in-running-car/script.json.
import {createKit, THREE} from './kit.mjs';
import {car, person, cross, tick, smoke, ground, trees, shoot, stage, label, until, RED, GREEN, DARK} from './props.mjs';
const k = createKit({seed: 79, sky: ['#3b4a66', '#7d8ea6', '#d8c4a6'], fog: [0xa9b3bd, 40, 130], cues: [0, 6, 13, 21, 30, 37.5, 40.5, 47.5, 55]});
const {scene, mats, at, add, box, smooth, prog, clamp} = k;
ground(k, {road: false}); box([9, 0.1, 7], [0, 0.05, 0.6], mats.concrete); trees(k, 30, [-60, 60, -40, -9]);
const c = car(k, 0x6b7f8f); scene.add(c.group); c.group.position.y = 0.1;
const nap = person(k, 0x2f6f9a); nap.scale.setScalar(0.72); nap.position.set(0.05, 0.5, 0.1); nap.rotation.z = 0.5; c.group.add(nap);
const PURPLE = 0x8e4bd6, gasM = new THREE.MeshBasicMaterial({color: PURPLE, transparent: true, opacity: 0, depthWrite: false});
const ex = smoke(k, 12, 0x8a8f96, 0.5, 2.2, [-1.2, 0]); ex.group.position.set(-2.3, 0.4, 0.5); scene.add(ex.group);
const co = smoke(k, 12, PURPLE, 0.6, 2.4, [-0.6, 0]); co.group.position.set(-2.3, 0.4, 0.5); scene.add(co.group);
c.fill.material.color.set(PURPLE); c.fill.visible = true;
const zzz = label(k, 'Z Z Z', 0, 0.4, {p: [0.4, 2.7, 0], w: 1.6, ...DARK});
const coTag = label(k, 'CO: NO SMELL', 1, 0.3, {p: [-2.2, 3.3, 0.5], bg: '#8e4bd6', fg: '#ffffff'});
// 2. The garage closes in around the car.
const W = k.M({color: 0xcfc6b4, roughness: 0.9}), garage = [];
const wallAt = (s3, p, f, m = W) => { at(2, f); const w = box(s3, p, m, {drop: 3}); garage.push(w); return w; };
wallAt([8.4, 3.2, 0.2], [0, 1.7, -2.3], 0); wallAt([0.2, 3.2, 5], [-4.1, 1.7, 0.1], 0.1); const doorWall = wallAt([0.2, 3.2, 5], [4.1, 1.7, 0.1], 0.2, mats.white); wallAt([8.6, 0.2, 5.2], [0, 3.4, 0.1], 0.3, k.M({color: 0x6f5a4a, roughness: 0.9}));
const haze = new THREE.Mesh(new THREE.BoxGeometry(8, 3, 4.7), gasM); haze.position.set(0, 1.7, 0.2); scene.add(haze);
// 3. Blood cell that prefers carbon monoxide.
const cell = stage(k, new THREE.Group(), [0, 5.3, 0.6], 3, 0.05);
{ const d = new THREE.Mesh(new THREE.SphereGeometry(1.1, 28, 18), k.M({color: 0xc23b2e, roughness: 0.5})); d.scale.set(1, 0.42, 1); d.rotation.x = 0.9; cell.add(d); }
const o2 = [0, 1, 2, 3].map(i => { const m = new THREE.Mesh(new THREE.SphereGeometry(0.2, 14, 10), k.M({color: 0x3f9bd6, emissive: 0x1d5f9a, emissiveIntensity: 0.5})); cell.add(m); return m; });
const cos = [0, 1, 2, 3].map(i => { const m = new THREE.Mesh(new THREE.SphereGeometry(0.22, 14, 10), k.M({color: PURPLE, emissive: 0x6a2bb0, emissiveIntensity: 0.6})); cell.add(m); return m; });
const times = label(k, '200× STRONGER', 3, 0.5, {p: [0, 7.0, 0.6], bg: '#8e4bd6', fg: '#ffffff'});
const signs = ['HEADACHE', 'DIZZY', 'SLEEPY'].map((t, i) => label(k, t, 4, 0.1 + i * 0.25, {p: [0, 6.6 - i * 0.85, 0.6], w: 2.4, ...(i === 2 ? RED : {})}));
const none = label(k, 'FEELS NOTHING', 5, 0.1, {p: [0, 5.2, 0.6], ...DARK});
const fix = [label(k, 'ENGINE OFF', 6, 0.1, {p: [0, 3.6, 0.6], ...GREEN}), label(k, 'OPEN AIR', 6, 0.35, {p: [0, 2.8, 0.6], w: 2.2, ...GREEN}), stage(k, tick(k, 0.8), [0, 4.7, 0.6], 6, 0.55)];
const never = [label(k, 'NEVER IN A GARAGE', 7, 0.25, {p: [0, 5.3, 0.6], ...RED}), stage(k, cross(k, 0.9), [0, 6.5, 0.6], 7, 0.4)];

const keys = [[0, 1.3, 15, 3.2], [-1.6, 1.5, 13, 3], [0, 1.9, 19, 4], [0, 3.6, 19, 5], [0, 3.6, 19, 5], [0, 2.6, 17, 4.2], [0, 2.2, 17, 4], [0, 3.2, 20, 5]];
k.start((s, fixed) => {
  const off = s >= k.cue(6) && s < k.cue(7), open = s >= k.cue(7), fillUp = smooth(prog(s, 2, 0.4, 1)) * (off ? 1 - smooth(prog(s, 6, 0, 0.5)) : 1);
  ex.update(s, off ? 0 : 0.9); co.update(s, s >= k.cue(1) && !off ? 1 : 0);
  gasM.opacity = 0.3 * fillUp * (open ? 0.6 : 1); c.fill.scale.y = Math.max(fillUp, 0.001); c.fill.material.opacity = 0.45 * Math.min(fillUp * 2, 1);
  garage.forEach(w => { w.visible = w.visible && !off; }); doorWall.visible = doorWall.visible && !open;
  const swap = smooth(prog(s, 3, 0.25, 0.8));
  o2.forEach((m, i) => { const a = i * 1.57 + 0.4; m.position.set(Math.cos(a) * (0.75 + 2.2 * swap), 0.25 + 1.2 * swap, Math.sin(a) * 0.5 + 0.6); m.visible = swap < 0.98; });
  cos.forEach((m, i) => { const a = i * 1.57 + 0.4; m.position.set(Math.cos(a) * (0.75 + 2.4 * (1 - swap)), 0.25 - 1.3 * (1 - swap), Math.sin(a) * 0.5 + 0.6); m.visible = swap > 0.02; });
  cell.rotation.y = Math.sin(s * 0.6) * 0.3;
  until(k, s, [[zzz, 2], [coTag, 2], [[cell, times], 4], [signs, 5], [none, 6], [fix, 7]]);
  const night = 0.45 + 0.3 * smooth(prog(s, 5, 0, 1)) * (1 - smooth(prog(s, 6, 0, 0.4))); k.light(night);
  shoot(k, s, keys, fixed, 0.3);
});
