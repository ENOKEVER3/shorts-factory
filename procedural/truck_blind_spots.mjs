// Original survival scene: a lorry seen from above with its four blind areas drawn on the road.
// Zone sizes are illustrative, following the narration. Stages follow channels/pipnpop/builds/truck-blind-spots/script.json.
import {createKit, THREE} from './kit.mjs';
import {car, truck, arrow, cross, tick, ring, zone, ground, trees, shoot, stage, label, until, RED, GREEN, AMBER} from './props.mjs';
const k = createKit({seed: 97, fov: 46, sky: ['#5b8fc4', '#a9c9de', '#e9dcc4'], fog: [0xc9d6d8, 70, 200], cues: [0, 6, 12.5, 20, 25, 31.5, 41, 48.5, 54]});
const {scene, mats, at, add, box, smooth, prog, clamp} = k;
const YAW = 1.3, Y = {yaw: YAW, h: 1.25}, LANE = 3.6;
ground(k, {len: 300, width: 15, z: 1.8, centre: null}); trees(k, 60, [-140, 140, -50, -9]); trees(k, 30, [-140, 140, 13, 40]);
const dashes = []; for (const z of [-1.8, 1.8, 5.4]) for (let x = -150; x < 150; x += 6) { const d = box([2.4, 0.02, 0.14], [x, 0.07, z], mats.white); d.castShadow = false; d.userData.x = x; dashes.push(d); }
const t = truck(k); scene.add(t.group);
const beside = car(k, 0xc23b2e), tail = car(k, 0x8a8f96), passer = car(k, 0x2f5f9a); [beside, tail, passer].forEach(c => scene.add(c.group));
const mirror = stage(k, ring(k, 0.5, 0xe0a92a), [5.5, 2.5, 1.5], 0, 0.3); mirror.rotation.z = Math.PI / 2; const mTag = label(k, 'CHECK THE MIRROR', 0, 0.45, {p: [3, 5.2, 4], ...AMBER, ...Y});
const bad = [stage(k, cross(k, 1), [-1, 3.2, LANE], 1, 0.2), stage(k, cross(k, 1), [-10.5, 3.2, 0], 1, 0.5)]; bad.forEach(b => { b.rotation.y = YAW; });
const Z = (w, d, p, n, f, col, op) => stage(k, zone(w, d, col, op), p, n, f, {drop: 0});
const front = Z(6, 3, [9, 0.1, 0], 2, 0.15), rear = Z(9, 3, [-10.8, 0.1, 0], 2, 0.5);
const fTag = label(k, '20 FT', 2, 0.25, {p: [9, 1.6, 0], w: 3, ...RED, ...Y}), rTag = label(k, '30 FT', 2, 0.6, {p: [-10.8, 1.6, 0], w: 3, ...RED, ...Y});
const left = Z(11, LANE - 0.3, [0.5, 0.1, -LANE], 3, 0.1), right = Z(13, 2 * LANE - 0.3, [1, 0.1, 1.5 * LANE], 3, 0.5);
const lTag = label(k, '1 LANE', 3, 0.2, {p: [0, 1.6, -LANE], w: 3, ...RED, ...Y}), r2 = label(k, '2 LANES', 3, 0.6, {p: [1, 1.6, 1.5 * LANE], w: 3, ...RED, ...Y});
const stop = [Z(26, 2.4, [20, 0.12, 0], 4, 0.1, 0xe0a92a, 0.75), label(k, '2 FOOTBALL FIELDS', 4, 0.3, {p: [10, 4.2, 0], ...AMBER, ...Y})];
const pass = [stage(k, arrow(k, [0, 0, 0], [22, 0, 0], 0x2f9e44, 0.18), [-10, 0.5, -LANE], 5, 0.05), label(k, 'PASS LEFT', 5, 0.2, {p: [0, 4.6, -LANE], ...GREEN, ...Y})];
const swing = [stage(k, arrow(k, [0, 0, 0], [5.5, 0, -3], 0xe0a92a, 0.16), [6.4, 0.5, 0], 6, 0.1), stage(k, arrow(k, [0, 0, 0], [3.5, 0, 9], 0xe0a92a, 0.16), [12.2, 0.5, -3], 6, 0.3), stage(k, cross(k, 1), [7, 3, 1.3 * LANE], 6, 0.5), label(k, 'IT SWINGS WIDE', 6, 0.4, {p: [5, 5, 0], ...AMBER, ...Y})]; swing[2].rotation.y = YAW;
const seen = [Z(8, 3, [16, 0.1, 0], 7, 0.1, 0x2f9e44, 0.5), Z(8, 3, [-19, 0.1, 0], 7, 0.2, 0x2f9e44, 0.5), label(k, 'STAY VISIBLE', 7, 0.35, {p: [2, 5, 0], ...GREEN, ...Y}), stage(k, tick(k, 1), [2, 6.4, 0], 7, 0.5)]; seen[3].rotation.y = YAW;

const keys = [[2, 1.5, 17, 7], [-3, 1, 24, 13], [-1, 0, 30, 19], [0, 0, 30, 20], [9, 0, 30, 17], [0, 0, 30, 19], [5, 0, 26, 16], [-1, 0.5, 32, 20]];
k.start((s, fixed) => {
  dashes.forEach(d => { d.position.x = d.userData.x - (s * 7) % 6; });
  const squeeze = s >= k.cue(6) && s < k.cue(7);
  beside.group.position.set(squeeze ? 3 + 3 * prog(s, 6) : -1 + 0.4 * Math.sin(s * 0.7), 0.07, LANE); beside.group.visible = s < k.cue(5) || squeeze;
  tail.group.position.set(-10.5 + 0.3 * Math.sin(s * 0.9), 0.07, 0); tail.group.visible = s >= k.cue(1) && s < k.cue(5);
  const go = smooth(prog(s, 5, 0.1, 0.9)), merge = smooth(prog(s, 5, 0.72, 0.98));
  passer.group.position.set(-13 + 34 * go, 0.07, -LANE + LANE * merge); passer.group.rotation.y = -0.3 * Math.sin(merge * Math.PI); passer.group.visible = s >= k.cue(5) && s < k.cue(6) || s >= k.cue(7);
  if (s >= k.cue(7)) { passer.group.position.set(17, 0.07, 0); passer.group.rotation.y = 0; }
  until(k, s, [[[mirror, mTag], 1], [bad, 2], [[fTag, rTag], 4], [[lTag, r2], 4], [stop, 5], [[front, rear, left, right], 7], [pass, 6], [swing, 7]]);
  k.light(0.15 * smooth(prog(s, 7, 0.4, 1)));
  shoot(k, s, keys, fixed, YAW, 1.5);
});
