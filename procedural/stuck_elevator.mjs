// Original survival scene: an elevator car stopped between two floors, cut open from the front.
// Stylised explanation, not an engineering drawing. Stages follow channels/pipnpop/builds/stuck-elevator/script.json.
import {createKit, THREE} from './kit.mjs';
import {person, arrow, cross, tick, ring, shoot, stage, label, until, RED, GREEN, AMBER} from './props.mjs';
const k = createKit({seed: 73, fov: 46, sky: ['#3a4658', '#59677a', '#8a8f96'], fog: [0x59636e, 40, 120], cues: [0, 7, 12.5, 18, 24.5, 31, 38.5, 47, 54]});
const {scene, mats, at, add, box, cyl, lamp, smooth, prog} = k;
const F = 3.4, STUCK = F - 1.35, wall = k.M({color: 0xb9b4a8, roughness: 0.9}), inner = k.M({color: 0x6f747a, roughness: 0.8});
box([40, 0.4, 30], [0, -0.2 - F, 0], mats.concrete);
// Shaft: back and left walls, right wall with a doorway at each landing, hallways to the right.
box([3.2, F * 3.4, 0.2], [0, F * 0.7, -1.4], inner); box([0.2, F * 3.4, 2.8], [-1.6, F * 0.7, 0], inner);
for (let i = -1; i <= 2; i++) { const y = i * F;
  box([0.2, F - 2.3, 2.8], [1.6, y + 2.3 + (F - 2.3) / 2, 0], wall); box([0.2, 2.3, 0.5], [1.6, y + 1.15, -1.15], wall); box([0.2, 2.3, 0.5], [1.6, y + 1.15, 1.15], wall);
  box([7, 0.3, 2.8], [5.2, y - 0.15, 0], mats.concrete); box([7, F - 0.3, 0.2], [5.2, y + (F - 0.3) / 2, -1.4], wall);
  lamp([4.2, y + F - 0.55, 0], {}, 7);
  const n = k.M({color: 0x1c1e20}); box([0.5, 0.36, 0.06], [2.3, y + 2.6, -1.28], n); }
for (const z of [-1.0, 1.0]) cyl(0.05, F * 3.4, [-1.42, F * 0.7, z], mats.steel, {}, 8);
// The car: open toward the camera and toward the landing door.
const cab = new THREE.Group(); scene.add(cab);
const part = (s, p, m) => { const x = new THREE.Mesh(new THREE.BoxGeometry(...s), m); x.position.set(...p); x.castShadow = x.receiveShadow = true; cab.add(x); return x; };
part([2.7, 0.14, 2.4], [0, 0, 0], mats.steel); part([2.7, 0.14, 2.4], [0, 2.5, 0], mats.steel); part([2.7, 2.4, 0.1], [0, 1.25, -1.15], mats.plaster); part([0.1, 2.4, 2.4], [-1.3, 1.25, 0], mats.plaster);
part([0.06, 0.06, 2.2], [-1.2, 1.0, 0], mats.bronze); const panel = part([0.06, 0.9, 0.4], [1.28, 1.3, -0.95], mats.blackSteel);
const alarm = part([0.08, 0.16, 0.16], [1.25, 1.1, -0.95], k.M({color: 0xe0a92a, emissive: 0xffb020, emissiveIntensity: 0.2}));
const glow = new THREE.PointLight(0xfff0d0, 6, 6, 1.5); glow.position.set(0, 2.2, 0.2); cab.add(glow);
const doors = [-1, 1].map(d => part([0.06, 2.3, 1.0], [1.32, 1.2, d * 0.5], mats.steel));
for (const x of [-0.5, 0.5]) { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 14, 8), mats.blackSteel); c.position.set(x, 9.6, 0); cab.add(c); }
const you = person(k, 0x2f6f9a); cab.add(you); you.position.set(-0.2, 0.07, 0.1);
const C = {parent: cab};
// 1. Climbing out.
const ghost = stage(k, person(k, 0x8a8378), [1.35, 0.9, 0.1], 1, 0.1, C); ghost.rotation.z = -1.2;
const no = stage(k, cross(k, 0.8), [2.6, 3.0, 0.4], 1, 0.4, C), noTag = label(k, "DON'T CLIMB OUT", 1, 0.5, {p: [0.9, 3.6, 1.3], h: 0.56, parent: cab, ...RED});
// 2. It can move again.
const jolt = [1, -1].map((d, i) => stage(k, arrow(k, [0, 0, 0], [0, d * 1.2, 0], 0xd62b1f, 0.1), [-2.3, 1.3 + d * 0.3, 1.2], 2, 0.1 + i * 0.1, C));
// 3. The open shaft under the gap.
const fall = stage(k, arrow(k, [0, 0, 0], [0, -2.6, 0], 0xd62b1f, 0.12), [1.46, -0.2, 0.6], 3, 0.2, C), pit = label(k, 'OPEN SHAFT', 3, 0.4, {p: [0.9, -1.4, 1.3], h: 0.56, parent: cab, ...RED});
// 4. Air gets in.
const air = [0, 1, 2].map(i => stage(k, arrow(k, [0, 0, 0], [0.9, 0, 0], 0x3f9bd6, 0.07), [-2.4, 0.5 + i * 0.8, 0.9], 4, 0.15 + i * 0.1, C)), airTag = label(k, 'NOT AIRTIGHT', 4, 0.45, {p: [0.9, 3.3, 1.3], h: 0.56, parent: cab, ...GREEN});
// 5. Alarm and phone.
const press = stage(k, ring(k, 0.34, 0xe0a92a), [1.1, 1.1, -0.95], 5, 0.15, C); press.rotation.z = Math.PI / 2;
const call = label(k, 'ALARM + PHONE', 5, 0.3, {p: [0.9, 3.3, 1.3], h: 0.56, parent: cab, ...AMBER});
// 6. Wait for the people who secure the car.
const tech = stage(k, person(k, 0xe0a92a), [2.6, F, 0.3], 6, 0.5); const wait = label(k, 'SIT AND WAIT', 6, 0.15, {p: [0.9, 3.3, 1.3], h: 0.56, parent: cab, ...GREEN});
const done = stage(k, tick(k, 0.9), [0, 3.3, 1.3], 7, 0.45, C);

const keys = [[0.8, 4.0, 17.5, 6.4], [1, 3.65, 14.5, 4.6], [0.4, 3.45, 15.5, 4.4], [1.2, 1.45, 13.5, 3.0], [0, 3.65, 14.5, 4.4], [0.6, 3.55, 12.0, 4.0], [1.2, 3.85, 15.5, 4.6], [1.2, 4.8, 16.5, 5.4]];
k.start((s, fixed) => {
  const drop = smooth(prog(s, 0, 0, 0.45)), jerk = s >= k.cue(2) && s < k.cue(3) ? Math.sin(prog(s, 2) * Math.PI) * Math.sin(s * 7) * 0.22 : 0, level = smooth(prog(s, 7, 0, 0.4));
  cab.position.y = 2 * F - (2 * F - STUCK) * drop + jerk + (F - STUCK) * level;
  const open = 0.12 * smooth(prog(s, 0, 0.6, 0.9)) + 0.88 * smooth(prog(s, 7, 0.35, 0.7)); doors.forEach((d, i) => { d.position.z = (i ? 1 : -1) * (0.5 + 0.48 * open); });
  const sit = smooth(prog(s, 6, 0.1, 0.4)) * (1 - level); you.scale.y = 1 - 0.38 * sit; you.position.x = -0.2 - 0.5 * sit;
  alarm.material.emissiveIntensity = s >= k.cue(5) ? 1.5 + 1.5 * Math.sin(s * 8) : 0.2;
  until(k, s, [[[ghost, no, noTag], 2], [jolt, 3], [[fall, pit], 4], [[airTag, ...air], 5], [[press, call], 6], [wait, 7]]);
  k.light(0.5);
  shoot(k, s, keys, fixed, 0.3);
});
