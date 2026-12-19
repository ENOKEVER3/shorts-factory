// Original survival scene: a car stalled on a level crossing, a freight train, and where the wreckage goes.
// Stylised explanation, not a crash model. Stages follow channels/pipnpop/builds/stalled-on-train-tracks/script.json.
import {createKit, THREE} from './kit.mjs';
import {car, person, arrow, cross, tick, zone, ground, rails, train, trees, shoot, stage, label, until, RED, GREEN, BLUE} from './props.mjs';
const k = createKit({seed: 71, fov: 50, sky: ['#5b8fc4', '#a9c9de', '#e9dcc4'], fog: [0xc9d6d8, 60, 190], cues: [0, 6, 11.5, 19.5, 25.5, 34, 40, 48.5, 54]});
const {scene, mats, at, add, box, cyl, smooth, prog, clamp} = k;
const YAW = 1.22, Y = {yaw: YAW};
ground(k, {road: false}); scene.add(rails(k, 260));
box([7, 0.5, 60], [0, 0.22, 0], k.M({color: 0x303236, roughness: 0.95})); for (let z = -28; z < 28; z += 3) box([0.12, 0.02, 1.4], [0, 0.48, z], mats.yellow).castShadow = false;
trees(k, 70, [-150, 70, -70, -16]); trees(k, 24, [-150, -30, 12, 46]);
for (const z of [-4.2, 4.2]) { cyl(0.08, 3.6, [z > 0 ? 3.8 : -3.8, 1.8, z], mats.white, {}, 8);
  for (const r of [-0.6, 0.6]) { const b = box([2.2, 0.26, 0.06], [z > 0 ? 3.8 : -3.8, 3.3, z], mats.white); b.rotation.z = r; } }
const c = car(k, 0xc23b2e); c.group.rotation.y = -Math.PI / 2; scene.add(c.group);
const tr = train(k, 6); scene.add(tr.group);
const you = person(k, 0x2f6f9a); scene.add(you); const ghost = person(k, 0x8a8378); scene.add(ghost);
const stalled = label(k, 'STALLED', 0, 0.45, {p: [0, 3.6, 0], w: 2.4, ...RED, ...Y});
// 1. The instinct: straight down the track, away from the train.
const bad = [stage(k, arrow(k, [0, 0, 0], [9, 0, 0], 0xd62b1f, 0.14), [2.6, 0.75, 2.6], 1, 0.15), stage(k, cross(k, 0.9), [6, 3.4, 2.6], 1, 0.4)]; bad[1].rotation.y = YAW;
// 2. The train cannot stop.
const mile = label(k, '1 MILE TO STOP', 2, 0.3, {p: [-3, 4.6, -3], w: 3.6, h: 0.8, ...Y});
// 3. Wreckage travels with the train.
const debris = [0, 1, 2].map(i => stage(k, arrow(k, [0, 0, 0], [8 + i, 1.2 - i * 0.6, (i - 1) * 3.2], 0xd62b1f, 0.13), [2.4, 1.4, (i - 1) * 0.8], 3, 0.15 + i * 0.1));
const hit = stage(k, zone(13, 5), [9.5, 0.52, 0], 3, 0.45, {drop: 0}); const hitTag = label(k, 'DEBRIS', 3, 0.55, {p: [6, 3.6, 0], w: 2.4, ...RED, ...Y});
// 4-5. Away from the rails, at an angle, toward the train.
const way = stage(k, arrow(k, [0, 0, 0], [-9, 0, -2.6], 0x2f9e44, 0.16), [-1.6, 0.75, -2.4], 4, 0.3);
const safe = stage(k, zone(7, 4.5, 0x2f9e44, 0.45), [-12.5, 0.05, -5.6], 5, 0.1, {drop: 0}); const ok = stage(k, tick(k, 1.1), [-12.5, 3.6, -5.6], 5, 0.3); ok.rotation.y = YAW;
// 6. Blue emergency sign.
at(6, 0.1); cyl(0.06, 2.6, [3.9, 1.3, -6.4], mats.steel, {drop: 1.5}, 8);
label(k, 'EMERGENCY  CALL', 6, 0.2, {p: [3.9, 2.6, -6.4], w: 2.4, h: 0.9, ...BLUE, ...Y, drop: 1.5});

const keys = [[-1, 1.6, 13, 3.6], [1, 1.6, 15, 4], [-4, 2.2, 17, 4.2], [1, 1.6, 17, 5], [-4, 1.6, 18, 5.5], [-5, 1.6, 19, 6], [1, 1.8, 14, 4], [-3, 2.2, 19, 5]];
k.start((s, fixed) => {
  const run = smooth(prog(s, 4, 0.25, 1)), g = smooth(prog(s, 1, 0.1, 0.9));
  you.position.set(-1.2 - 11 * run, 0, -2.6 - 3 * run); you.visible = s >= k.cue(4); you.rotation.y = 0.9;
  ghost.position.set(2.5 + 8 * g, 0, 2.6); ghost.visible = s >= k.cue(1) && s < k.cue(2);
  const far = smooth(prog(s, 2, 0, 1)), near = clamp((s - k.cue(7)) / (0.55 * k.span(7)), 0, 1.6);
  const nose = s < k.cue(7) ? -140 + 80 * far + 22 * clamp((s - k.cue(3)) / (k.cue(7) - k.cue(3)), 0, 1) : -38 + 38 * Math.min(near, 1) + 26 * Math.max(near - 1, 0) * 1.7;
  tr.group.position.set(nose, 0.02, 0); tr.group.visible = s >= k.cue(2);
  const push = Math.max(nose - (-2.2), 0); c.group.position.set(push, 0.5 + Math.min(push, 4) * 0.12, 0); c.group.rotation.z = -Math.min(push, 14) * 0.09; c.group.rotation.x = Math.min(push, 14) * 0.04;
  until(k, s, [[stalled, 1], [bad, 2], [mile, 3], [[hitTag, ...debris], 4], [way, 6], [[safe, ok], 6]]); hit.visible = hit.visible && s < k.cue(6);
  k.light(0.3 * smooth(prog(s, 7, 0.5, 1)));
  shoot(k, s, keys, fixed, YAW);
});
