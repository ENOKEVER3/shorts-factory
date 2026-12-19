// Original survival scene: a car's hood flips up at highway speed, and the gap that still lets the driver see.
// Stylised explanation, not an aerodynamic model. Stages follow channels/pipnpop/builds/hood-flies-open/script.json.
import {createKit, THREE} from './kit.mjs';
import {car, arrow, cross, tick, ring, zone, ground, trees, follow, path, stage, label, until, RED, GREEN, BLUE, AMBER} from './props.mjs';
const k = createKit({seed: 89, sky: ['#5b8fc4', '#a9c9de', '#e9dcc4'], fog: [0xc9d6d8, 50, 170], cues: [0, 7, 12, 19.5, 26.5, 33.5, 40, 46.5, 54]});
const {scene, mats, at, add, box, smooth, prog, clamp} = k;
ground(k, {len: 260}); box([260, 0.06, 3], [0, 0.03, 5.2], k.M({color: 0x4a4c50, roughness: 1})); trees(k, 60, [-130, 130, -46, -7]);
const c = car(k, 0x2f7d5a, {hood: true}); scene.add(c.group); const B = {parent: c.group};
const behind = car(k, 0x8a8f96); scene.add(behind.group);
const up = (t, n, f, look = {}, y = 3.2) => label(k, t, n, f, {p: [0, y, 0], parent: c.group, ...look});
const blind = up('ROAD GONE', 0, 0.5, RED);
const no = [up("DON'T BRAKE HARD", 1, 0.1, RED), stage(k, cross(k, 0.7), [0, 4.3, 0], 1, 0.3, B)];
const wind = [0, 1, 2].map(i => stage(k, arrow(k, [0, 0, 0], [-1.3, 0.75, 0], 0x3f9bd6, 0.08), [3.3, 0.75 + i * 0.12, -0.5 + i * 0.5], 2, 0.15 + i * 0.1, B)); const sail = up('LIKE A SAIL', 2, 0.4, BLUE);
const gap = stage(k, ring(k, 0.36, 0x2f9e44), [0.86, 1.08, 0.9], 3, 0.25, B); gap.rotation.x = Math.PI / 2; const gapTag = up('USE THE GAP', 3, 0.4, GREEN);
const line = stage(k, zone(9, 0.5, 0x2f9e44, 0.8), [3.5, 0.03, 1.7], 4, 0.3, B); const lineTag = up('LANE LINE', 4, 0.45, GREEN);
const slow = up('HAZARDS + SLOW', 5, 0.1, AMBER), over = up('TO THE SHOULDER', 6, 0.1);
const blink = k.M({color: 0xffb020, emissive: 0xff9a00, emissiveIntensity: 0}); for (const x of [2.1, -2.1]) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.14, 0.2), blink); m.position.set(x, 0.75, 0.8); c.group.add(m); }
const shut = [up('PRESS + TUG', 7, 0.3, GREEN), stage(k, tick(k, 0.7), [0, 4.3, 0], 7, 0.5, B)];

const X = [-100, -74, -54, -34, -14, 6, 24, 36, 37];
const keys = [[1, 1.2, 15, 3.2], [-2.2, 1.6, 19, 3.8], [1.2, 1.3, 12.5, 2.8], [0.8, 1.5, 12, 3], [1, 1.5, 17, 4], [0, 1.6, 16, 3.4], [0, 1.4, 18, 4], [0, 1.6, 16, 3.4]];
k.start((s, fixed) => {
  const x = path(k, s, X), flip = clamp((s - k.cue(0) - 0.35 * k.span(0)) / 0.35, 0, 1), close = smooth(prog(s, 7, 0.1, 0.45)), side = smooth(prog(s, 6, 0.3, 0.9));
  c.hood.rotation.z = 1.2 * smooth(flip) * (1 - close) + (flip > 0 && close === 0 ? 0.04 * Math.sin(s * 14) : 0);
  c.group.position.set(x, 0.07, 1.7 + 3.4 * side); c.group.rotation.y = -0.25 * Math.sin(side * Math.PI);
  const gapB = 9 - 4.5 * smooth(prog(s, 1, 0, 0.6)) + 5 * smooth(prog(s, 2, 0, 1)) + 20 * smooth(prog(s, 5, 0, 1));
  behind.group.position.set(x - gapB, 0.07, 1.7); behind.group.visible = s < k.cue(7);
  blink.emissiveIntensity = s >= k.cue(5) && s < k.cue(7) + 0.3 * k.span(7) && Math.sin(s * 9) > 0 ? 3 : 0;
  until(k, s, [[blind, 1], [no, 2], [[sail, ...wind], 3], [[gap, gapTag], 4], [[line, lineTag], 5], [slow, 6], [over, 7]]);
  k.light(0.25 * smooth(prog(s, 7, 0.4, 1)));
  follow(k, s, keys, fixed, x, 0, 0.42, 1.7);
});
