// Original survival scene: a front tyre bursts at highway speed and the car is brought to the shoulder.
// Stylised explanation, not a vehicle-dynamics model. Stages follow channels/pipnpop/builds/tire-blowout/script.json.
import {createKit, THREE} from './kit.mjs';
import {car, arrow, cross, tick, ring, ground, trees, follow, path, stage, label, until, RED, GREEN, AMBER} from './props.mjs';
const k = createKit({seed: 83, sky: ['#4f8ad0', '#a6c9e6', '#f0e2c6'], fog: [0xcfdadf, 50, 170], cues: [0, 6, 12, 18, 26, 32, 39, 45.5, 53]});
const {scene, mats, at, add, box, smooth, prog, clamp} = k;
ground(k, {len: 260}); box([260, 0.06, 3], [0, 0.03, 5.2], k.M({color: 0x4a4c50, roughness: 1})); trees(k, 60, [-130, 130, -46, -7]);
const c = car(k, 0xe9e6dc); scene.add(c.group); const B = {parent: c.group}, flat = c.wheels[0];
const up = (t, n, f, look = {}, y = 3.0) => label(k, t, n, f, {p: [0, y, 0], parent: c.group, ...look});
const speed = up('70 MPH', 0, 0.05, {w: 2}), bang = stage(k, ring(k, 0.7, 0xff5a14), [1.38, 0.4, 1.0], 0, 0.5, B); bang.rotation.x = Math.PI / 2;
const bits = [0, 1, 2, 3, 4, 5].map(i => { const m = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.06, 0.2), k.M({color: 0x17181a})); scene.add(m); m.userData = {vx: -3 - i * 0.9, vy: 2.5 + (i % 3), vz: 0.6 + i * 0.3}; return m; });
const no = [up("DON'T BRAKE", 1, 0.1, RED), stage(k, cross(k, 0.7), [0, 4.1, 0], 1, 0.3, B)];
const drag = [stage(k, arrow(k, [0, 0, 0], [-2.6, 0, 0], 0xd62b1f, 0.12), [1.3, 0.5, 1.5], 2, 0.15, B), up('ANCHOR DRAG', 2, 0.35)];
const load = [stage(k, arrow(k, [0, 0, 0], [0, -1.3, 0], 0xe0a92a, 0.12), [1.7, 2.7, 0], 3, 0.15, B), up('MORE PULL', 3, 0.3, AMBER, 3.6)];
const hold = [up('STEER STRAIGHT', 4, 0.1, GREEN), stage(k, tick(k, 0.7), [0, 4.1, 0], 4, 0.3, B), ...[0, 1].map(i => stage(k, arrow(k, [0, 0, 0], [3, 0, 0], 0x2f9e44, 0.11), [2.6 + i * 3.4, 0.4, 0], 4, 0.4 + i * 0.12, B))];
const ease = ['70', '50', '30'].map((t, i) => label(k, t, 5, 0.15 + i * 0.25, {p: [-1 + i, 3.1, 0], parent: c.group, w: 0.9, h: 0.62, ...(i === 2 ? GREEN : {})})); const easeTag = up('EASE OFF', 5, 0.05, {}, 4.0);
const blink = k.M({color: 0xffb020, emissive: 0xff9a00, emissiveIntensity: 0}); for (const x of [2.1, -2.1]) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.14, 0.2), blink); m.position.set(x, 0.75, 0.8); c.group.add(m); }
const gauge = [up('CHECK MONTHLY', 7, 0.2, GREEN), stage(k, ring(k, 0.55, 0x2f9e44), [1.38, 0.4, 1.0], 7, 0.35, B)]; gauge[1].rotation.x = Math.PI / 2;

const X = [-100, -72, -50, -32, -12, 8, 24, 36, 37];
const keys = [[1, 1.0, 16, 3.2], [0, 1.5, 16, 3.2], [0.6, 1.3, 13.5, 2.8], [0.6, 1.6, 14, 3], [0.8, 1.5, 17, 3.6], [0, 1.6, 16, 3.2], [0, 1.2, 18, 4], [0, 1.5, 16, 3.4]];
k.start((s, fixed) => {
  const x = path(k, s, X), burst = s - (k.cue(0) + 0.5 * k.span(0)), gone = burst > 0;
  const pull = gone && s < k.cue(4) ? 0.5 + 0.3 * Math.sin(s * 3.1) : gone && s < k.cue(6) ? 0.15 : 0, side = smooth(prog(s, 6, 0.15, 0.8));
  c.group.position.set(x, 0.07, 1.7 + pull * 0.9 + 3.4 * side); c.group.rotation.set(gone ? 0.035 : 0, -pull * 0.16 - 0.25 * Math.sin(side * Math.PI), gone ? -0.02 : 0);
  flat.scale.z = gone ? 0.55 : 1; flat.position.y = gone ? 0.24 : 0.34;
  bits.forEach(m => { const t = burst, u = m.userData; m.visible = t > 0 && t < 1.6; m.position.set(x + 1.4 + u.vx * t, Math.max(0.4 + u.vy * t - 4.5 * t * t, 0.1), 2.6 + u.vz * t); m.rotation.set(t * 9, t * 5, 0); });
  bang.scale.setScalar(bang.scale.x * (1 + clamp(burst, 0, 1) * 1.5)); bang.visible = bang.visible && burst < 1;
  blink.emissiveIntensity = s >= k.cue(6) && Math.sin(s * 9) > 0 ? 3 : 0;
  until(k, s, [[speed, 1], [no, 2], [drag, 3], [load, 4], [hold, 5], [[easeTag, ...ease], 6]]);
  k.light(0.25 * smooth(prog(s, 7, 0.3, 1)));
  follow(k, s, keys, fixed, x, 0, 0.42, 1.7);
});
