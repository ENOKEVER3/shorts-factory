// Original survival scene: an electric car lifted off its battery pack to show cells failing one after another.
// Cell counts and timing are illustrative. Stages follow channels/pipnpop/builds/ev-battery-fire/script.json.
import {createKit, THREE} from './kit.mjs';
import {car, person, arrow, cross, tick, fire, smoke, ground, trees, shoot, stage, label, until, RED, GREEN, AMBER, BLUE, DARK} from './props.mjs';
const k = createKit({seed: 113, sky: ['#5b8fc4', '#a9c9de', '#e9dcc4'], fog: [0xc9d6d8, 50, 160], cues: [0, 5.5, 11, 19, 26.5, 34, 42, 49.5, 57]});
const {scene, mats, at, add, box, smooth, prog, clamp} = k;
const Z = 1.7; ground(k); box([180, 0.06, 3], [0, 0.03, 5.2], k.M({color: 0x4a4c50, roughness: 1})); trees(k, 50, [-90, 90, -44, -7]);
const c = car(k, 0xe9e6dc); scene.add(c.group);
const pack = new THREE.Group(); pack.position.set(-0.1, 0.42, Z); scene.add(pack);
{ const b = new THREE.Mesh(new THREE.BoxGeometry(3.1, 0.12, 1.6), mats.blackSteel); b.position.y = -0.1; pack.add(b); }
const cells = []; for (let i = 0; i < 14; i++) for (let j = 0; j < 6; j++) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.17, 0.16, 0.2), k.M({color: 0x4f6f8f, emissive: 0xff4a10, emissiveIntensity: 0, roughness: 0.5})); m.position.set(-1.4 + i * 0.215, 0.04, -0.62 + j * 0.25); m.userData.d = Math.hypot(i - 9, j - 2); pack.add(m); cells.push(m); }
const shell = new THREE.Mesh(new THREE.BoxGeometry(3.2, 0.34, 1.7), new THREE.MeshPhysicalMaterial({color: 0x9fb8bf, transparent: true, opacity: 0.35, roughness: 0.1, depthWrite: false})); shell.position.y = 0.02; pack.add(shell);
const fl = fire(k, 9, 1.1); fl.group.position.set(0.5, 0.3, Z + 0.6); scene.add(fl.group);
const sm = smoke(k, 14, 0x2a2a2c, 0.55, 5); sm.group.position.set(0.5, 0.6, Z); scene.add(sm.group);
const puff = smoke(k, 8, 0xf1efe8, 0.6, 2.2, [-1.4, 0]); puff.group.position.set(3.6, 1.1, Z + 0.8); scene.add(puff.group);
const you = person(k, 0x2f6f9a); scene.add(you);
const tryIt = label(k, 'EXTINGUISHER?', 0, 0.4, {p: [1, 3.6, Z], ...AMBER}), no = [label(k, "DON'T FIGHT IT", 1, 0.1, {p: [1, 3.6, Z], ...RED}), stage(k, cross(k, 0.8), [1, 4.8, Z], 1, 0.3)];
const many = label(k, 'THOUSANDS OF CELLS', 2, 0.5, {p: [0, 4.6, Z]}), run = label(k, 'THERMAL RUNAWAY', 3, 0.15, {p: [0, 4.6, Z], ...RED});
const water = [0, 1, 2].map(i => stage(k, arrow(k, [0, 0, 0], [-1.6, -1.3, 0], 0x3f9bd6, 0.09), [2.4 - i * 1.3, 2.6, Z + 0.9], 4, 0.15 + i * 0.1)), inside = label(k, 'THE HEAT IS INSIDE', 4, 0.45, {p: [0, 4.6, Z], ...DARK});
const again = label(k, 'CAN REIGNITE', 5, 0.3, {p: [0, 4.6, Z], ...RED});
const warn = ['POPPING', 'HISSING', 'SMOKE'].map((t, i) => label(k, t, 6, 0.15 + i * 0.22, {p: [0.2, 4.6 - i * 0.85, Z], w: 2.3, ...AMBER}));
const go = [stage(k, arrow(k, [0, 0, 0], [-6, 0, 0], 0x2f9e44, 0.13), [-3, 0.5, Z + 2.6], 7, 0.1), label(k, '100 FEET AWAY', 7, 0.3, {p: [-3.5, 3.6, Z + 2], ...GREEN}), stage(k, tick(k, 0.8), [-3.5, 4.8, Z + 2], 7, 0.5)];

const keys = [[0.6, 1.3, 15, 3.2], [1, 1.6, 16, 3.4], [0, 1.4, 12, 3.2], [0, 1.4, 11, 3.4], [0, 1.6, 13, 3.4], [0, 1.6, 13, 3.4], [0, 1.6, 15, 3.4], [-3.5, 1.5, 19, 4.4]];
k.start((s, fixed) => {
  const lift = smooth(prog(s, 2, 0, 0.4)) * (1 - smooth(prog(s, 6, 0, 0.35)));
  c.group.position.set(0, 0.07 + 2.5 * lift, Z); pack.visible = lift > 0.02; shell.visible = s >= k.cue(4) && s < k.cue(6);
  const wave = s < k.cue(3) ? 0.6 * smooth(prog(s, 2, 0.5, 1)) : 0.6 + 9 * smooth(prog(s, 3, 0, 0.9)), flare = s >= k.cue(5) ? 0.6 + 0.4 * Math.sin((s - k.cue(5)) * 2.2) : 1;
  cells.forEach(m => { m.material.emissiveIntensity = clamp(wave - m.userData.d, 0, 1) * 3 * flare * (0.8 + 0.2 * Math.sin(s * 11 + m.userData.d * 3)); });
  const walk = smooth(prog(s, 7, 0.1, 0.9)), near = smooth(prog(s, 0, 0.1, 0.6));
  you.position.set(7 - 3.2 * near + (s >= k.cue(2) ? -3.8 : 0) * 0 - 12.6 * walk, 0, Z + 2.4); you.rotation.y = walk > 0 ? -Math.PI / 2 : -1.1; you.visible = s < k.cue(2) || s >= k.cue(6);
  puff.update(s, s >= k.cue(0) + 0.3 * k.span(0) && s < k.cue(1) + 0.5 * k.span(1) ? 0.8 : 0);
  const burn = s < k.cue(2) ? 0.55 : lift > 0.02 ? (s >= k.cue(3) ? 0.5 * flare : 0) : 0.35; fl.update(s, burn); fl.group.position.y = lift > 0.02 ? 0.55 : 0.3; fl.group.position.z = lift > 0.02 ? Z : Z + 0.6;
  sm.update(s, s >= k.cue(3) || s < k.cue(2) ? 0.8 : 0.2);
  until(k, s, [[tryIt, 1], [no, 2], [many, 3], [run, 4], [[inside, ...water], 5], [again, 6], [warn, 7]]);
  k.light(0.3 * smooth(prog(s, 5, 0, 1)));
  shoot(k, s, keys, fixed, 0.42, Z);
});
