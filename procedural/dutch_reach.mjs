// Original survival scene: a parked car, a bike lane and the door between them.
// Drawn for a left-hand-drive car. Stylised explanation. Stages follow channels/pipnpop/builds/dutch-reach/script.json.
import {createKit, THREE} from './kit.mjs';
import {car, cyclist, arrow, cross, tick, ring, zone, ground, trees, shoot, stage, label, until, RED, GREEN, AMBER} from './props.mjs';
const k = createKit({seed: 131, sky: ['#5b8fc4', '#a9c9de', '#e9dcc4'], fog: [0xc9d6d8, 50, 160], cues: [0, 4.5, 10, 17.5, 24, 28.5, 35, 43, 47, 53]});
const {scene, mats, at, add, box, smooth, prog, clamp} = k;
const PZ = -1.1;
ground(k, {width: 9.4, z: 1.2, centre: null}); box([180, 0.2, 6], [0, 0.1, -6.5], mats.concrete); box([180, 9, 0.4], [0, 4.5, -9.6], mats.plaster);
for (let x = -60; x < 60; x += 9) { box([3, 4, 0.1], [x, 3.2, -9.35], mats.glass).castShadow = false; box([2, 2.6, 0.12], [x + 4.4, 1.4, -9.35], mats.teak); }
trees(k, 12, [-60, 60, -7.5, -5]);
{ const lane = zone(180, 1.6, 0x2f9e44, 0.35); lane.position.set(0, 0.08, 0.6); scene.add(lane); for (let x = -90; x < 90; x += 3) box([1.4, 0.02, 0.12], [x, 0.07, 1.6], mats.white).castShadow = false; }
const c = car(k, 0x2f5f9a); c.group.scale.x = -1; scene.add(c.group);
const hinge = new THREE.Group(); hinge.position.set(0.71, 0.64, 0.88); c.group.add(hinge); c.group.remove(c.door); hinge.add(c.door); c.door.position.set(-0.51, 0, 0);
const rider = cyclist(k); rider.scale.x = -1; scene.add(rider);
const other = car(k, 0x8a8f96); other.group.scale.x = -1; scene.add(other.group);
const L = (t, n, f, look = {}, y = 3.3) => label(k, t, n, f, {p: [0.4, y, 0.2], ...look});
const habit = L('ONE SMALL HABIT', 0, 0.2), nearH = L('NEAR HAND', 1, 0.45, AMBER);
const hit = [stage(k, ring(k, 0.75), [0.2, 0.9, 0.5], 2, 0.5), L('NO ROOM TO STOP', 2, 0.55, RED)]; hit[0].rotation.x = Math.PI / 2;
const thrown = [stage(k, arrow(k, [0, 0, 0], [-0.6, 0, 2.6], 0xd62b1f, 0.12), [1.6, 0.9, 0.9], 3, 0.25), L('DOORING', 3, 0.1, RED)];
const dutch = L('THE DUTCH REACH', 4, 0.2, {bg: '#e8791e', fg: '#ffffff'});
const reach = [stage(k, arrow(k, [0, 0, 0], [0, -0.25, 1.35], 0x2f9e44, 0.07), [-0.15, 1.75, PZ - 0.35], 5, 0.25), L('FAR HAND', 5, 0.4, GREEN)];
const look = [stage(k, arrow(k, [0, 0, 0], [7, 0, 1.2], 0x2f9e44, 0.08), [0.6, 1.75, PZ + 0.5], 6, 0.3), L('YOU LOOK BACK', 6, 0.45, GREEN)];
const slow = L('OPENS A LITTLE', 7, 0.2, GREEN), done = [L('ONE SECOND', 8, 0.2, GREEN), stage(k, tick(k, 0.8), [0.4, 4.5, 0.2], 8, 0.4)];

const keys = [[1, 1.2, 16, 3.6], [0.2, 1.2, 13, 3.2], [2, 1.2, 15, 3.6], [1.5, 1.2, 16, 4.2], [0.4, 1.5, 15, 3.6], [0, 1.3, 10.5, 3.2], [2, 1.4, 14, 3.8], [0.5, 1.2, 15, 3.8], [0.4, 1.4, 16, 4]];
k.start((s, fixed) => {
  c.group.position.set(8 * (1 - smooth(prog(s, 0, 0, 0.8))), 0.07, PZ);
  const wide = s < k.cue(4) ? smooth(prog(s, 1, 0.35, 0.6)) : s >= k.cue(8) ? 0.26 + 0.74 * smooth(prog(s, 8, 0.1, 0.5)) : 0.26 * smooth(prog(s, 7, 0.1, 0.4));
  hinge.rotation.y = 1.15 * wide;
  let rx = 40, rz = 0.45;
  if (s >= k.cue(2) && s < k.cue(4)) { const a = smooth(prog(s, 2, 0, 0.75)); rx = 18 - 15.2 * a; rz = 0.45 + 0.9 * smooth(prog(s, 3, 0.1, 0.5)); }
  if (s >= k.cue(6)) { const a = prog(s, 6, 0.2, 1), b = clamp((s - k.cue(7) - 0.35 * k.span(7)) / 4.5, 0, 1); rx = 20 - 9 * smooth(a) - 26 * b; rz = 0.55; }
  rider.position.set(rx, 0.02, rz); rider.visible = rx < 30 && rx > -14;
  const pass = clamp((s - k.cue(3)) / k.span(3), 0, 1.3); other.group.position.set(22 - 34 * pass, 0.07, 3.6); other.group.visible = s >= k.cue(3) && pass < 1.3;
  until(k, s, [[habit, 1], [nearH, 2], [hit, 3], [thrown, 4], [dutch, 5], [reach, 6], [look, 7], [slow, 8]]);
  k.light(0.2 * smooth(prog(s, 8, 0.3, 1)));
  shoot(k, s, keys, fixed, 0.42, 0);
});
