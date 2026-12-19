// Original survival scene: a night road seen from behind a car, with the reach of its low beams drawn to scale.
// Distances follow the narration (one unit is about one metre). Stylised explanation, not a lighting simulation.
// Stages follow channels/pipnpop/builds/pedestrian-at-night/script.json.
import {createKit, THREE} from './kit.mjs';
import {car, person, cross, tick, ring, zone, ground, trees, shoot, stage, label, until, RED, GREEN, AMBER, DARK} from './props.mjs';
const k = createKit({seed: 109, fov: 46, sky: ['#0b1020', '#1a2238', '#3a3f55'], fog: [0x1a2238, 60, 230], dusk: 0x9098c0, fogDusk: 0x10141f, cues: [0, 6, 12, 19, 25, 33.5, 41.5, 47, 52]});
const {scene, mats, at, add, box, cyl, lamp, smooth, prog, clamp} = k;
const YAW = -1.22, Y = {yaw: YAW, h: 1.3}, LANE = 1.7, SIDE = 4.6;
ground(k, {len: 400}); trees(k, 70, [-60, 190, -50, -8]); trees(k, 40, [-60, 190, 28, 64]);
const c = car(k, 0x8a8f96); c.group.position.set(0, 0.07, LANE); scene.add(c.group);
const beamL = new THREE.PointLight(0xfff0c0, 0, 26, 1.2); beamL.position.set(9, 1.6, LANE); scene.add(beamL);
const mk = (col, x, glow = 0) => { const p = person(k, col); p.position.set(x, 0, SIDE); p.rotation.y = -Math.PI / 2; if (glow) p.traverse(o => { if (o.material && o.material.color.getHex() === col) { o.material.emissive.set(0xe8ff60); o.material.emissiveIntensity = glow; } }); scene.add(p); return p; };
const dark = mk(0x15171b, 19), pale = mk(0xf1efe8, 52), vest = mk(0xd8e84a, 96, 1.6);
// 1. Three in four.
const four = [0, 1, 2, 3].map(i => { const p = person(k, i < 3 ? 0xc23b2e : 0x8a8f96); return stage(k, p, [9 + i * 0.9, 0, SIDE - 0.4], 1, 0.15 + i * 0.12); }); const fourTag = label(k, '3 OF 4 IN THE DARK', 1, 0.55, {p: [10.4, 3.4, SIDE - 0.4], ...RED, ...Y});
// 2-3. Reach of the low beams.
const beam = stage(k, zone(17, 4.6, 0xfff0b0, 0.3), [2.2 + 8.5, 0.09, LANE + 0.6], 2, 0.3, {drop: 0}), low = label(k, 'LOW BEAMS', 2, 0.5, {p: [10, 3.2, LANE], ...AMBER, ...Y});
const seen = [stage(k, ring(k, 0.9, 0xe0a92a), [19, 0.12, SIDE], 3, 0.2), label(k, 'SEEN AT 55 FT', 3, 0.35, {p: [19, 3.4, SIDE], ...AMBER, ...Y})];
// 4. Stopping distance overshoots.
const stop = [stage(k, zone(33, 1.3), [2.2 + 16.5, 0.11, LANE], 4, 0.15, {drop: 0}), label(k, '100+ FT TO STOP', 4, 0.4, {p: [33, 3.6, LANE], ...RED, ...Y, h: 1.2})];
// 5. White and reflective clothing.
const far = [label(k, 'WHITE: 3× FARTHER', 5, 0.15, {p: [52, 4.2, SIDE], ...Y, h: 1.6}), label(k, 'REFLECTIVE', 5, 0.55, {p: [96, 6, SIDE], ...GREEN, ...Y, h: 2.6})];
// 6. Light and a lit crossing.
at(6, 0.1); cyl(0.12, 7, [30, 3.5, 6.2], mats.blackSteel, {drop: 3}, 10); box([0.16, 0.14, 3], [30, 6.95, 4.8], mats.blackSteel, {drop: 3}); lamp([30, 6.8, 3.5], {}, 22);
for (let i = 0; i < 6; i++) { at(6, 0.2 + i * 0.04); box([2.4, 0.02, 0.55], [30, 0.08, -2.9 + i * 1.15], mats.white, {drop: 0.3}).castShadow = false; }
const lit = label(k, 'CROSS IN THE LIGHT', 6, 0.45, {p: [30, 8.6, 3], ...GREEN, ...Y, h: 1.8});
const last = label(k, 'ASSUME INVISIBLE', 7, 0.2, {p: [14, 4.2, LANE + 1], ...DARK, ...Y});

const keys = [[5, 1.2, 14, 4], [7, 1.4, 15, 4.5], [8, 1.2, 17, 5.5], [13, 1.4, 17, 5], [16, 1.2, 24, 8], [40, 2.5, 50, 15], [22, 3, 26, 8], [10, 1.6, 18, 5.5]];
k.start((s, fixed) => {
  beamL.intensity = 40; c.group.position.x = -6 + 6 * smooth(prog(s, 0, 0, 1)) + 5 * smooth(prog(s, 7, 0, 0.8)); beamL.position.x = c.group.position.x + 9;
  const cross7 = smooth(prog(s, 7, 0.4, 1)); dark.position.set(19, 0, SIDE - 3.4 * cross7); dark.rotation.y = cross7 > 0 ? Math.PI : -Math.PI / 2;
  pale.visible = vest.visible = s >= k.cue(5) && s < k.cue(7);
  until(k, s, [[[fourTag, ...four], 2], [low, 3], [seen, 4], [stop, 5], [beam, 5], [far, 6], [lit, 7]]);
  k.light(0.8);
  shoot(k, s, keys, fixed, YAW, 3.4);
});
