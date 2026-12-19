// Original survival scene: a divided highway at night seen from behind your car, with a wrong-way driver ahead.
// Stylised explanation, not a traffic model. Stages follow channels/pipnpop/builds/wrong-way-driver/script.json.
import {createKit, THREE} from './kit.mjs';
import {car, arrow, cross, tick, zone, ground, trees, shoot, stage, label, until, RED, GREEN, AMBER, DARK} from './props.mjs';
const k = createKit({seed: 137, fov: 46, sky: ['#0b1020', '#1a2238', '#3a3f55'], fog: [0x1a2238, 70, 260], dusk: 0x9098c0, fogDusk: 0x10141f, cues: [0, 5, 11.5, 17.5, 21.5, 29, 35.5, 42.5, 49, 55]});
const {scene, mats, at, add, box, smooth, prog, clamp} = k;
const YAW = -1.25, Y = {yaw: YAW, h: 1.5}, LANE = 3.6;
ground(k, {len: 500, width: 11.6, z: 0, centre: null}); box([500, 0.06, 3], [0, 0.03, 7.3], k.M({color: 0x4a4c50, roughness: 1}));
box([500, 0.9, 0.5], [0, 0.45, -6.3], mats.concrete); box([500, 0.06, 11.6], [0, 0.03, -12.6], k.M({color: 0x303236, roughness: 0.95}));
trees(k, 50, [-60, 220, -60, -20]); trees(k, 40, [-60, 220, 12, 46]);
const dashes = []; for (const z of [-1.8, 1.8]) for (let x = -60; x < 240; x += 6) { const d = box([2.4, 0.02, 0.14], [x, 0.07, z], mats.white); d.castShadow = false; d.userData.x = x; dashes.push(d); }
const me = car(k, 0xe9e6dc), wrong = car(k, 0xc23b2e); wrong.group.scale.x = -1; scene.add(me.group, wrong.group);
const myL = new THREE.PointLight(0xfff0c0, 40, 26, 1.2), wL = new THREE.PointLight(0xfff0c0, 60, 30, 1.2); scene.add(myL, wL);
const alarm = label(k, 'WRONG WAY', 0, 0.45, {p: [30, 5.5, -LANE], ...RED, ...Y, h: 2});
const left = [stage(k, arrow(k, [0, 0, 0], [3.5, 0, -2.4], 0xd62b1f, 0.14), [2.6, 0.6, -LANE], 1, 0.2), label(k, "DON'T SWERVE LEFT", 1, 0.35, {p: [17, 5.0, -LANE], ...RED, ...Y}), stage(k, cross(k, 1.2), [17, 7.2, -LANE], 1, 0.5)]; left[2].rotation.y = YAW;
const headOn = label(k, 'USUALLY HEAD-ON', 2, 0.2, {p: [17, 5.2, -LANE], ...RED, ...Y}), night = label(k, 'MOSTLY AT NIGHT', 3, 0.15, {p: [17, 5.2, -LANE], ...DARK, ...Y});
const theirs = [stage(k, zone(70, LANE - 0.4, 0xe0a92a, 0.4), [38, 0.09, -LANE], 4, 0.15, {drop: 0}), label(k, 'YOUR FAST LANE', 4, 0.4, {p: [17, 5.2, -LANE], ...AMBER, ...Y})];
const right = [stage(k, zone(70, 2 * LANE - 0.4, 0x2f9e44, 0.35), [38, 0.09, LANE / 2], 5, 0.15, {drop: 0}), label(k, 'KEEP RIGHT AT NIGHT', 5, 0.4, {p: [17, 5.2, 0], ...GREEN, ...Y})];
const over = [stage(k, arrow(k, [0, 0, 0], [5, 0, 5.4], 0x2f9e44, 0.15), [2.8, 0.6, 0.6], 6, 0.1), label(k, 'SLOW + MOVE RIGHT', 6, 0.3, {p: [17, 5.2, 3], ...GREEN, ...Y})];
const horn = label(k, 'HORN + LIGHTS', 7, 0.15, {p: [17, 5.2, 5], ...AMBER, ...Y}), best = [label(k, 'STAY RIGHT', 8, 0.3, {p: [17, 5.4, 4], ...GREEN, ...Y}), stage(k, tick(k, 1.2), [17, 7.4, 4], 8, 0.5)]; best[1].rotation.y = YAW;

const keys = [[5, 1.5, 17, 5.5], [5, 1.6, 17, 5.5], [6, 1.8, 17, 5.5], [6, 1.8, 17, 5.5], [8, 1.5, 19, 6.5], [7, 1.5, 19, 6.5], [5, 1.6, 17, 6], [5, 1.6, 17, 5.5], [5, 1.6, 18, 6]];
k.start((s, fixed) => {
  const slowing = smooth(prog(s, 6, 0, 1)), dist = s * 9 - 0 * slowing; dashes.forEach(d => { d.position.x = d.userData.x - dist % 6; });
  const mid = smooth(prog(s, 5, 0.2, 0.8)), side = smooth(prog(s, 6, 0.15, 0.85)), z = -LANE + LANE * mid + (7.1 - 0) * side;
  me.group.position.set(0, 0.07, z); me.group.rotation.y = -0.22 * (Math.sin(mid * Math.PI) + Math.sin(side * Math.PI)); myL.position.set(9, 1.6, z);
  const flash = s >= k.cue(7) && s < k.cue(8) && Math.sin(s * 10) > 0; myL.intensity = flash ? 110 : 40;
  const pass = clamp((s - k.cue(8)) / (0.6 * k.span(8)), 0, 1.4), wx = 150 - 60 * smooth(prog(s, 0, 0, 1)) - 45 * clamp((s - k.cue(1)) / (k.cue(8) - k.cue(1)), 0, 1) - 80 * pass;
  wrong.group.position.set(wx, 0.07, -LANE); wL.position.set(wx - 9, 1.6, -LANE); alarm.position.x = Math.min(wx - 6, 40);
  until(k, s, [[alarm, 2], [left, 2], [headOn, 3], [night, 4], [theirs, 5], [right, 7], [over, 7], [horn, 8]]);
  k.light(0.82);
  shoot(k, s, keys, fixed, YAW, z * 0.75 - 0.6);
});
