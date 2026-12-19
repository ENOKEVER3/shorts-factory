// Original survival scene: a car stranded in a blizzard, with drifting snow against its exhaust.
// Carbon monoxide is invisible; it is tinted purple here. Stylised explanation, not a weather model.
// Stages follow channels/pipnpop/builds/stranded-snow-car/script.json.
import {createKit, THREE} from './kit.mjs';
import {car, person, arrow, cross, tick, ring, smoke, ground, trees, shoot, stage, label, until, RED, GREEN, AMBER} from './props.mjs';
const k = createKit({seed: 107, sky: ['#aab4bf', '#cfd6dc', '#eef1f3'], fog: [0xe3e8ec, 16, 75], dusk: 0x4a5080, fogDusk: 0x4a5266, cues: [0, 6.5, 11, 19.5, 27, 35, 43, 51, 57]});
const {scene, mats, at, add, box, cyl, smooth, prog, clamp} = k;
const snowM = k.M({color: 0xf2f5f8, roughness: 1});
ground(k, {road: false, grass: snowM}); trees(k, 34, [-50, 50, -40, -6]);
const mound = (p, r, sy = 0.5) => { const m = new THREE.Mesh(new THREE.SphereGeometry(r, 20, 12), snowM); m.position.set(...p); m.scale.y = sy; m.receiveShadow = true; scene.add(m); return m; };
mound([2.6, 0, -1.2], 1.6); mound([0.4, 0, -1.6], 1.9, 0.45); mound([3.2, 0, 1.2], 1.1, 0.4); mound([-7, 0, -4], 3, 0.3); mound([8, 0, -5], 3.4, 0.3);
const block = mound([-2.6, 0, 0.3], 1.25, 0.62);
const c = car(k, 0xc23b2e); scene.add(c.group); c.group.position.y = 0.02; box([1.7, 0.12, 1.5], [-0.35, 1.63, 0], snowM, {parent: c.group}); box([1.2, 0.1, 1.7], [1.5, 0.98, 0], snowM, {parent: c.group});
const PURPLE = 0x8e4bd6; c.fill.material.color.set(PURPLE); c.fill.visible = true;
const ex = smoke(k, 10, 0x9aa0a6, 0.5, 2, [-1.2, 0]); ex.group.position.set(-2.35, 0.4, 0.5); scene.add(ex.group);
const co = smoke(k, 10, PURPLE, 0.6, 1.4, [1.4, 0]); co.group.position.set(-2.2, 0.5, 0.3); scene.add(co.group);
const walker = person(k, 0x2f6f9a); scene.add(walker);
const ideas = [stage(k, arrow(k, [0, 0, 0], [5, 0, 0], 0xe0a92a, 0.1), [3, 0.5, 2.4], 0, 0.2), label(k, 'WALK FOR HELP?', 0, 0.3, {p: [2.2, 3.2, 1], ...AMBER}), label(k, 'HEATER ON?', 0, 0.6, {p: [-0.6, 4.2, 0.4], w: 2.4, ...AMBER})];
const both = [stage(k, cross(k, 0.8), [3.6, 4.2, 1], 1, 0.15), stage(k, cross(k, 0.8), [-0.6, 5.3, 0.4], 1, 0.4)];
const shelter = [stage(k, ring(k, 3.2, 0x2f9e44), [0, 0.15, 0], 2, 0.45), label(k, 'CAR = SHELTER', 2, 0.55, {p: [0, 3.4, 0.4], ...GREEN})];
const blocked = [stage(k, ring(k, 0.8), [-2.5, 0.5, 0.9], 3, 0.15), label(k, 'BLOCKED EXHAUST', 3, 0.3, {p: [-1.2, 3.4, 0.4], ...RED})]; blocked[0].rotation.x = Math.PI / 2;
const ten = [label(k, 'STAY WITH THE CAR', 4, 0.1, {p: [0, 4.3, 0.4], ...GREEN}), label(k, '10 MIN EACH HOUR', 4, 0.45, {p: [0, 3.4, 0.4]})];
const clear = [stage(k, arrow(k, [0, 0, 0], [0.9, -1.2, 0], 0x2f9e44, 0.1), [-3.6, 2.2, 0.6], 5, 0.1), label(k, 'CLEAR THE TAILPIPE', 5, 0.2, {p: [-1.4, 3.4, 0.4], ...GREEN}), label(k, 'CRACK A WINDOW', 5, 0.55, {p: [-1.2, 4.3, 0.4]})];
at(6, 0.15); cyl(0.025, 1.6, [-1.0, 2.3, -0.5], mats.blackSteel, {parent: c.group}, 6); const flag = stage(k, new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.4, 0.03), k.M({color: 0xe0281c, emissive: 0xd0180c, emissiveIntensity: 0.5})), [-0.62, 2.9, -0.5], 6, 0.25, {parent: c.group});
const mark = label(k, 'BRIGHT MARKER', 6, 0.35, {p: [0.6, 4.3, 0.4], ...AMBER}), done = [label(k, 'STAY PUT', 7, 0.2, {p: [0, 3.6, 0.4], ...GREEN}), stage(k, tick(k, 0.8), [0, 4.8, 0.4], 7, 0.4)];
const cabin = new THREE.PointLight(0xffc27a, 0, 6, 1.5); cabin.position.set(-0.3, 1.2, 0); c.group.add(cabin);

const keys = [[1.2, 1.8, 17, 3.6], [1.2, 2.4, 18, 3.8], [0, 1.6, 16, 3.6], [-1.4, 1.5, 13, 3], [0, 2.0, 16, 3.6], [-1.4, 1.8, 14, 3.2], [0, 2.2, 15, 3.6], [0, 2.0, 18, 4.4]];
k.start((s, fixed) => {
  const out = smooth(prog(s, 0, 0.15, 1)), lost = smooth(prog(s, 2, 0, 0.5));
  walker.position.set(2.6 + 5 * out + 9 * lost, 0, 2.4); walker.visible = s < k.cue(3); walker.rotation.y = Math.PI / 2;
  k.scene.fog.far = 75 - 50 * lost + 22 * smooth(prog(s, 7, 0, 1)); k.scene.fog.near = 16 - 10 * lost;
  const cleared = smooth(prog(s, 5, 0.1, 0.5)), gas = smooth(prog(s, 3, 0.2, 0.9)) * (1 - cleared);
  block.scale.setScalar(Math.max(1 - cleared, 0.001)); block.scale.y *= 0.62;
  const running = s < k.cue(4) || s >= k.cue(5) + 0.5 * k.span(5) && s < k.cue(7);
  ex.update(s, running ? (s >= k.cue(3) && cleared < 1 ? 0.25 : 0.9) : 0); co.update(s, gas);
  c.fill.scale.y = Math.max(gas * 0.8, 0.001); c.fill.material.opacity = 0.45 * Math.min(gas * 2, 1);
  c.win.position.y = 1.2 - 0.14 * smooth(prog(s, 5, 0.55, 0.9));
  flag.rotation.y = 0.5 * Math.sin(s * 6); cabin.intensity = 5 * smooth(prog(s, 7, 0.2, 1));
  until(k, s, [[ideas, 2], [both, 2], [shelter, 3], [blocked, 4], [ten, 5], [clear, 6], [mark, 7]]);
  const calm = smooth(prog(s, 7, 0.1, 1)); k.light(0.55 * calm, 0.35 * (1 - calm)); k.rain(0.95 - 0.5 * calm, s * 0.45);
  shoot(k, s, keys, fixed, 0.42);
});
