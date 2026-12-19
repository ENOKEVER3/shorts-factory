// Original survival scene: a subway platform and track bed in section, with the powered third rail.
// Layouts differ between systems; this is a stylised explanation. Stages follow channels/pipnpop/builds/subway-tracks/script.json.
import {createKit, THREE} from './kit.mjs';
import {person, arrow, cross, tick, ring, zone, rails, shoot, stage, label, until, RED, GREEN, AMBER, DARK} from './props.mjs';
const k = createKit({seed: 103, fov: 46, sky: ['#14171d', '#232830', '#3a3f48'], fog: [0x232830, 40, 120], cues: [0, 6.5, 13.5, 19.5, 26, 33.5, 42, 49.5, 56]});
const {scene, mats, at, add, box, cyl, lamp, smooth, prog, clamp} = k;
const PH = 1.3, EDGE = -1.6, tileM = k.M({color: 0xd9d6cc, roughness: 0.5});
box([120, 0.4, 16], [0, -0.2, 0], k.M({color: 0x2c2e31, roughness: 1})); const r = rails(k, 120); r.position.z = 0.4; scene.add(r);
box([120, PH, 7], [0, PH / 2, EDGE - 3.5], mats.concrete); box([120, 0.04, 0.5], [0, PH + 0.02, EDGE - 0.3], mats.yellow); box([120, 6, 0.4], [0, 3 + PH, EDGE - 7], tileM);
for (let x = -40; x <= 40; x += 10) { lamp([x, PH + 4.6, EDGE - 2.5], {}, 13); box([0.5, 5.2, 0.5], [x + 5, PH + 2.6, EDGE - 4.5], tileM); }
const sign = label(k, 'PLATFORM 2', 0, 0, {p: [-3, PH + 3.6, EDGE - 6.75], w: 3, ...DARK});
const third = box([120, 0.16, 0.14], [0, 0.42, 2.5], k.M({color: 0x8f979b, emissive: 0xffa020, emissiveIntensity: 0, metalness: 0.6, roughness: 0.4})); const cover = box([120, 0.05, 0.34], [0, 0.56, 2.55], mats.yellow);
for (let x = -58; x < 60; x += 4) box([0.2, 0.4, 0.2], [x, 0.2, 2.5], mats.blackSteel);
for (let i = 0; i < 4; i++) box([0.7, 0.3 * (4 - i) + 0.05, 1.4], [14 + i * 0.7, 0.15 * (4 - i), EDGE + 0.75], mats.steel);  // steps at the platform end
const you = person(k, 0x2f6f9a); scene.add(you);
const crowd = [[-2, 0xc23b2e], [1.5, 0xe0a92a]].map(([x, col]) => { const p = person(k, col); p.position.set(x, PH, EDGE - 1); scene.add(p); return p; });
const car = new THREE.Group(); scene.add(car);
{ const put = (s3, p, m) => { const b = new THREE.Mesh(new THREE.BoxGeometry(...s3), m); b.position.set(...p); b.castShadow = true; car.add(b); };
  put([20, 2.9, 2.8], [-10, 2.2, 0], mats.steel); put([20, 0.5, 2.82], [-10, 2.0, 0], mats.blue); put([0.06, 1, 2.2], [0.02, 2.7, 0], k.M({color: 0x1c2630, roughness: 0.1}));
  for (const z of [-0.9, 0.9]) put([0.08, 0.3, 0.4], [0.03, 1.3, z], k.M({color: 0xfff2cc, emissive: 0xffe2a0, emissiveIntensity: 3}));
  const l = new THREE.PointLight(0xffe8b0, 30, 30, 1.4); l.position.set(2, 1.5, 0); car.add(l); } car.position.z = 0.4;
// 1. The platform edge.
const tall = [stage(k, arrow(k, [0, 0, 0], [0, PH - 0.1, 0], 0xe0a92a, 0.07), [1.2, 0.05, EDGE + 0.1], 1, 0.2), label(k, 'CHEST HIGH', 1, 0.3, {p: [1.6, PH + 1.4, EDGE + 0.1], w: 2.2, ...AMBER}), stage(k, cross(k, 0.6), [-0.3, PH + 1.5, EDGE + 0.1], 1, 0.5)];
// 2-3. Third rail.
const volts = label(k, '600 VOLTS', 2, 0.35, {p: [1, 2.3, 2.6], w: 2.4, ...RED}), danger = [stage(k, zone(16, 1.1), [1, 0.62, 2.5], 3, 0.1, {drop: 0}), label(k, 'STAY OFF IT', 3, 0.3, {p: [1, 2.3, 2.6], ...RED})];
// 4. No train: walk to the end.
const walk = [stage(k, arrow(k, [0, 0, 0], [9, 0, 0], 0x2f9e44, 0.12), [2.5, 0.7, -0.6], 4, 0.15), label(k, 'WALK TO THE END', 4, 0.3, {p: [7, 3.6, -0.6], ...GREEN})];
// 5. Train coming: away from it, and shout.
const away = label(k, 'MOVE AWAY + SHOUT', 5, 0.15, {p: [9, 3.8, -0.6], ...AMBER});
// 6. Refuge space.
const niche = box([4.4, 0.75, 0.06], [4, 0.5, EDGE + 0.04], k.M({color: 0x0c0d0f})); const ref = [stage(k, ring(k, 1.3, 0xe0a92a), [4, 0.5, EDGE + 0.3], 6, 0.15), label(k, 'NOT EVERYWHERE', 6, 0.35, {p: [4, PH + 1.6, EDGE + 0.1], ...AMBER})]; ref[0].rotation.x = Math.PI / 2;
// 7. A dropped phone.
const phone = stage(k, new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.04, 0.18), k.M({color: 0x101114, emissive: 0x3f9bd6, emissiveIntensity: 0.9})), [6.5, 0.36, -0.2], 7, 0.05);
const leave = [stage(k, cross(k, 0.7), [6.5, 1.7, -0.2], 7, 0.3), label(k, 'TELL STAFF', 7, 0.4, {p: [6.5, PH + 2.4, EDGE + 0.1], ...GREEN})];

const keys = [[0, 1.4, 15, 4.4], [0.6, 1.5, 12, 3.4], [0.8, 0.9, 11, 3.2], [1, 0.9, 13, 4], [6.5, 1.4, 18, 5], [4, 1.8, 17, 5], [4, 1.1, 11, 3.2], [7, 1.5, 14, 4.2]];
k.start((s, fixed) => {
  const fall = smooth(prog(s, 0, 0.3, 0.6)), go = smooth(prog(s, 4, 0.3, 1)), more = smooth(prog(s, 5, 0, 0.9)), up = s >= k.cue(6);
  const x = 12.5 * go * 0.72 + 12.5 * 0.28 * more;
  you.position.set(up ? 15.5 : x, up ? PH : PH * (1 - fall) + 0.42 * fall * 0 + (fall >= 1 ? 0.42 : 0), up ? EDGE - 1.5 : EDGE - 0.4 + 1.2 * fall); you.rotation.y = go > 0 ? Math.PI / 2 : 0; you.rotation.z = fall > 0 && fall < 1 ? fall * 1.2 : 0;
  third.material.emissiveIntensity = s >= k.cue(2) ? 1.2 + 0.8 * Math.sin(s * 10) : 0;
  const come = smooth(prog(s, 5, 0.1, 0.95)); car.position.x = -70 + 62 * come; car.visible = s >= k.cue(5);
  crowd.forEach((p, i) => { p.position.y = PH + (s >= k.cue(5) && s < k.cue(6) ? 0.25 * Math.abs(Math.sin(s * 7 + i)) : 0); });
  until(k, s, [[tall, 2], [volts, 3], [danger, 4], [walk, 5], [away, 6], [ref, 7]]);
  k.light(0.5);
  shoot(k, s, keys, fixed, 0.45);
});
