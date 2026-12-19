// Original survival scene: smoke from under a car's hood, and what a rush of fresh air does to a starved fire.
// Stylised explanation, not a fire model. Stages follow channels/pipnpop/builds/burning-car-hood/script.json.
import {createKit, THREE} from './kit.mjs';
import {car, truck, person, arrow, cross, tick, ring, fire, smoke, ground, trees, shoot, stage, label, until, RED, GREEN, AMBER, BLUE, DARK} from './props.mjs';
const k = createKit({seed: 127, sky: ['#5b8fc4', '#a9c9de', '#e9dcc4'], fog: [0xc9d6d8, 50, 160], cues: [0, 6.5, 12.5, 19.5, 26.5, 32, 40, 50, 56]});
const {scene, mats, at, add, box, smooth, prog, clamp} = k;
const Z = 1.7; ground(k); box([180, 0.06, 3], [0, 0.03, 5.2], k.M({color: 0x4a4c50, roughness: 1})); trees(k, 50, [-90, 90, -44, -7]);
const c = car(k, 0x2f5f9a, {hood: true}); c.group.position.set(0, 0.07, Z); scene.add(c.group); const B = {parent: c.group};
const fl = fire(k, 10, 1); fl.group.position.set(1.55, 0.95, 0); c.group.add(fl.group);
const dark = smoke(k, 14, 0x232325, 0.6, 4.5), steam = smoke(k, 12, 0xf4f4f4, 0.45, 3.2); for (const p of [dark, steam]) { p.group.position.set(1.5, 1.0, 0); c.group.add(p.group); }
const you = person(k, 0xe0a92a); scene.add(you);
const eng = truck(k, 0xc7372b); eng.group.scale.x = -1; scene.add(eng.group);
const up = (t, n, f, look = {}, y = 3.6, x = 1) => label(k, t, n, f, {p: [x, y, 0], parent: c.group, ...look});
const s0 = up('SMOKE!', 0, 0.3, AMBER), ball = [up('FIREBALL', 1, 0.35, RED, 4.6), stage(k, cross(k, 0.8), [1, 5.8, 0], 1, 0.5, B)];
const starved = up('STARVED OF AIR', 2, 0.1, DARK), air = [0, 1, 2].map(i => stage(k, arrow(k, [0, 0, 0], [-1.5, -0.25, 0], 0x3f9bd6, 0.08), [4.2, 1.5 - i * 0.15, -0.5 + i * 0.5], 2, 0.5 + i * 0.08, B)), oxy = up('FRESH OXYGEN', 2, 0.6, BLUE, 4.5);
const st = up('STEAM: WHITE + THIN', 3, 0.15), fi = up('FIRE: DARK SMOKE', 4, 0.15, RED);
const cap = [stage(k, ring(k, 0.3), [1.9, 1.05, 0.3], 5, 0.15, B), up('HOT CAP: LEAVE IT', 5, 0.3, RED), stage(k, cross(k, 0.7), [1, 4.8, 0], 5, 0.5, B)];
const away = [stage(k, arrow(k, [0, 0, 0], [-7, 0, 0], 0x2f9e44, 0.13), [-3.4, 0.5, Z + 2.4], 6, 0.3), label(k, 'EVERYONE OUT', 6, 0.1, {p: [-3, 3.6, Z], ...GREEN}), label(k, '100 FEET AWAY', 6, 0.5, {p: [-4, 4.5, Z + 1], ...GREEN})];
const shut = [label(k, 'LEAVE IT SHUT', 7, 0.25, {p: [1, 4.4, Z], ...GREEN}), stage(k, tick(k, 0.8), [1, 5.6, Z], 7, 0.45)];

const keys = [[1.4, 1.5, 14, 3.2], [1.6, 2, 14.5, 3.6], [1.6, 1.7, 12.5, 3.2], [1.4, 2, 14, 3.4], [1.4, 2, 14, 3.4], [1.6, 1.6, 12, 3.2], [-3, 1.5, 19, 4.4], [2, 1.8, 20, 4.6]];
k.start((s, fixed) => {
  const st1 = s >= k.cue(1) && s < k.cue(2), open1 = st1 ? smooth(prog(s, 1, 0.1, 0.35)) : 0, peek = s >= k.cue(2) && s < k.cue(3) ? 0.3 * smooth(prog(s, 2, 0.45, 0.7)) : 0;
  c.hood.rotation.z = 0.95 * open1 + peek;
  fl.update(s, st1 ? 0.3 + 1.5 * smooth(prog(s, 1, 0.25, 0.5)) : s >= k.cue(2) && s < k.cue(3) ? 0.3 + 0.5 * peek / 0.3 : s >= k.cue(4) && s < k.cue(5) ? 0.3 : 0);
  const isSteam = s >= k.cue(3) && s < k.cue(4) || s >= k.cue(5) && s < k.cue(6);
  steam.update(s, isSteam ? 0.9 : 0); dark.update(s, isSteam ? 0 : st1 ? 1 : 0.75);
  const near = smooth(prog(s, 0, 0.3, 0.9)), back = st1 ? smooth(prog(s, 1, 0.4, 0.7)) : 0, flee = smooth(prog(s, 6, 0.25, 0.95));
  you.position.set(-0.5 + 4 * near + 1.2 * back - 13 * flee, 0, Z + 1.6 + 1.0 * flee); you.rotation.y = flee > 0 ? -Math.PI / 2 : Math.PI + 0.9; if (flee === 0 && near > 0.5) you.rotation.y = -1.6;
  const arrive = smooth(prog(s, 7, 0, 0.6)); eng.group.position.set(60 - 47 * arrive, 0.02, Z + 0.4); eng.group.visible = s >= k.cue(7);
  until(k, s, [[s0, 1], [ball, 2], [[starved, oxy, ...air], 3], [st, 4], [fi, 5], [cap, 6], [away, 7]]);
  k.light(0.25 * smooth(prog(s, 7, 0.3, 1)));
  shoot(k, s, keys, fixed, 0.42, Z);
});
