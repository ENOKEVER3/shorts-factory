// Original survival scene: a long downhill road cut open in section, ending in a gravel escape lane.
// Stylised explanation, not a vehicle-dynamics model. Stages follow the narration lines in
// channels/pipnpop/builds/brakes-fail-downhill/script.json.
import {createKit, THREE} from './kit.mjs';
import {car, arrow, board, cross, land, trees, follow, path, stage, label, until, RED, GREEN, DARK} from './props.mjs';
const k = createKit({seed: 61, sky: ['#5f8fc0', '#a9c7dc', '#ead9bd'], fog: [0xc9d6d8, 40, 140], cues: [0, 6, 13, 20, 26.5, 32, 39.5, 49, 55]});
const {scene, mats, at, add, box, cyl, smooth, prog} = k;
const CUT = 2.4, TURN = 24;
const h = x => x < TURN ? -0.11 * x : -0.11 * TURN + 0.3 * (x - TURN) * smooth((x - TURN) / 3 + 0.2);
const L = land(k, h, {x0: -60, x1: 46, base: -8});
L.strip(0.1, 0.02, 4.6, k.M({color: 0xb39a6b, roughness: 1}), CUT, TURN - 1, 46);
for (let x = -59; x < TURN - 2; x += 3) { const d = box([1.4, 0.02, 0.12], [x, h(x) + 0.085, CUT - 2.3], mats.yellow); d.rotation.z = L.slope(x); d.castShadow = false; }
trees(k, 46, [-58, 44, -34, -5], h); k.rocks(0, 1, 2);
for (const x of [-40, -12, 14]) { cyl(0.06, 2.2, [x, h(x) + 1.1, -2.6], mats.steel, {}, 8); const b = board(k, '8% DOWNHILL', {w: 1.5, h: 0.5, bg: '#e0a92a'}); b.position.set(x, h(x) + 2.3, -2.55); scene.add(b); }

const c = car(k, 0xc23b2e); scene.add(c.group);
const B = {parent: c.group}, up = (text, n, f, look = {}, y = 3.1) => label(k, text, n, f, {p: [0, y, 0], parent: c.group, w: 3, h: 0.7, ...look});
const warn = up('NO BRAKES', 0, 0.45, RED);
// 1. The instinct that spins the car.
const wrong = [up("DON'T STAMP", 1, 0.1), stage(k, cross(k, 0.7), [0, 4.2, 0], 1, 0.3, B)];
// 2. Why brakes fade: a glowing disc and pads.
const hot = k.M({color: 0x7c7f84, emissive: 0xff5a14, emissiveIntensity: 0, metalness: 0.7, roughness: 0.4});
const disc = stage(k, new THREE.Group(), [0, 3.4, 0.2], 2, 0.1, B);
{ const d = new THREE.Mesh(new THREE.CylinderGeometry(1.0, 1.0, 0.14, 40), hot); d.rotation.x = Math.PI / 2; disc.add(d);
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.34, 0.3, 20), mats.blackSteel); hub.rotation.x = Math.PI / 2; disc.add(hub);
  for (let i = 0; i < 6; i++) { const v = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.5, 0.16), mats.blackSteel); v.position.set(Math.cos(i) * 0.66, Math.sin(i) * 0.66, 0); v.rotation.z = i; disc.add(v); } }
const cal = stage(k, new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.75, 0.5), mats.red), [0.86, 3.7, 0.2], 2, 0.2, B);
const fade = up('BRAKE FADE', 2, 0.45, DARK, 5.1);
// 3-5. The three moves.
const s1 = up('1  PUMP PEDAL', 3, 0.15), s2 = up('2  SHIFT DOWN', 4, 0.1), s3 = up('3  HANDBRAKE SLOW', 5, 0.1);
const gears = ['4', '3', '2'].map((g, i) => label(k, g, 4, 0.3 + i * 0.2, {p: [-0.8 + i * 0.8, 4.05, 0], parent: c.group, w: 0.66, h: 0.66, ...(i === 2 ? GREEN : {})}));
const drag = stage(k, arrow(k, [1.6, 1.9, 0], [-1.4, 1.9, 0], 0x2f8fd6, 0.1), [1.6, 1.9, 0], 4, 0.5, B);
// 6. Escape lane.
at(6, 0.35); for (const z of [-2.5]) cyl(0.07, 3.2, [TURN + 2, h(TURN + 2) + 1.6, z], mats.steel, {drop: 2}, 8);
label(k, 'ESCAPE LANE', 6, 0.4, {p: [TURN + 2, h(TURN + 2) + 3.3, -2.45], w: 2.8, h: 0.7, drop: 2, ...GREEN});
const blink = k.M({color: 0xffb020, emissive: 0xff9a00, emissiveIntensity: 0});
for (const x of [2.1, -2.1]) for (const z of [0.8, -0.8]) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.14, 0.2), blink); m.position.set(x, 0.75, z); c.group.add(m); }
const calm = up('STAY CALM', 7, 0.3, GREEN);

const X = [-44, -36, -25, -15, -6, 3, 11, 30.5, 31.5];
const keys = [[1.5, 1.0, 17, 3.2], [0.5, 1.4, 16, 3.0], [0, 2.6, 13, 3.4], [0, 1.6, 15, 3.0], [0, 1.9, 15, 3.0], [0, 1.6, 15, 3.0], [1, 1.6, 19, 4.2], [-1, 1.5, 17, 4.5]];
k.start((s, fixed) => {
  let x = path(k, s, X); if (s >= k.cue(6)) x = X[6] + (X[7] - X[6]) * smooth(prog(s, 6, 0, 1.15));
  const spin = s >= k.cue(1) && s < k.cue(2) ? Math.sin(prog(s, 1) * Math.PI) * Math.sin(s * 5) * 0.32 : 0;
  c.group.position.set(x, h(x) + 0.07, CUT - 1.25 + spin * 0.6); c.group.rotation.set(0, spin, L.slope(x));
  hot.emissiveIntensity = 2.2 * smooth(prog(s, 2, 0.2, 0.7)); disc.rotation.z = -s * 6;
  until(k, s, [[warn, 1], [wrong, 2], [[disc, cal, fade], 3], [s1, 4], [[s2, drag, ...gears], 5], [s3, 6]]);
  blink.emissiveIntensity = s >= k.cue(6) && Math.sin(s * 9) > 0 ? 3 : 0;
  k.light(0.35 * smooth(prog(s, 7, 0.2, 1)));
  follow(k, s, keys, fixed, x, h(x), 0.42, CUT - 1.25);
});
