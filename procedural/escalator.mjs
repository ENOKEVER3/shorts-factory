// Original survival scene: an escalator in section, showing the moving steps, the fixed side panel and the comb plate.
// Stylised explanation, not a machine drawing. Stages follow channels/pipnpop/builds/escalator-trap/script.json.
import {createKit, THREE} from './kit.mjs';
import {person, arrow, cross, tick, ring, zone, shoot, stage, label, until, RED, GREEN, AMBER} from './props.mjs';
const k = createKit({seed: 101, fov: 44, sky: ['#cfc4b0', '#e2d8c6', '#efe8dc'], fog: [0xe2d8c6, 60, 160], cues: [0, 5.5, 12, 20.5, 27, 34.5, 42.5, 49, 56]});
const {scene, mats, at, add, box, cyl, lamp, smooth, prog, clamp} = k;
const RUN = 8, RISE = 4.6, ANG = Math.atan(RISE / RUN), LEN = Math.hypot(RUN, RISE), W = 1.1;
const tile = k.M({color: 0xd8d2c4, roughness: 0.6});
box([60, 0.3, 30], [0, -0.15, 0], tile); box([24, 0.3, 14], [16, RISE - 0.15, -1], tile); box([0.4, RISE, 14], [4.4, RISE / 2 - 0.15, -1], mats.plaster); box([60, 14, 0.4], [0, 7, -8], mats.plaster);
for (const x of [-9, 2, 13]) lamp([x, 9.5, -2], {}, 16);
const slant = (s3, off, m) => { const b = box(s3, [off[0] * Math.cos(ANG) - off[1] * Math.sin(ANG), RISE / 2 + off[0] * Math.sin(ANG) + off[1] * Math.cos(ANG), off[2]], m); b.rotation.z = ANG; return b; };
slant([LEN + 1.6, 0.5, W + 0.5], [0, -0.62, 0], mats.blackSteel);
for (const z of [-1, 1]) { slant([LEN + 0.6, 0.34, 0.06], [0, 0.05, z * (W / 2 + 0.05)], mats.steel);
  const g = slant([LEN + 0.6, 0.85, 0.04], [0, 0.65, z * (W / 2 + 0.05)], mats.glass); g.castShadow = false; slant([LEN + 0.8, 0.09, 0.12], [0, 1.12, z * (W / 2 + 0.05)], k.M({color: 0x17181a, roughness: 0.5})); }
for (const [x, y] of [[-RUN / 2 - 0.35, 0.02], [RUN / 2 + 0.35, RISE + 0.02]]) box([0.5, 0.05, W], [x, y, 0], mats.yellow);
const steps = []; for (let i = 0; i < 24; i++) { const s = box([0.36, 0.2, W - 0.04], [0, 0, 0], mats.steel); const e = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.21, W - 0.04), mats.yellow); e.position.x = 0.17; s.add(e); steps.push(s); }
const onStep = (u, z = 0) => [-RUN / 2 + RUN * u, RISE * u + 0.1, z];
const riders = [[0, 0.36, 0x2f6f9a, 1], [5, 0, 0x2f9e44, 1], [6, 0.12, 0x8e4bd6, 1], [6, -0.22, 0xe0a92a, 0.58]].map(([n, z, col, sc]) => { const p = person(k, col); p.scale.setScalar(sc); scene.add(p); return {p, n, z}; });
// 1. A shoe against the side panel.
const shoe = stage(k, ring(k, 0.28), [0, 0, 0], 1, 0.3); const edge = label(k, 'AT THE EDGE', 1, 0.4, {p: [-1, 6.4, 1], ...RED});
// 2. Moving steps, fixed wall, and the gap between them.
const gapLine = slant([LEN, 0.06, 0.06], [0, 0.26, W / 2 + 0.0], k.M({color: 0xd62b1f, emissive: 0xff2a14, emissiveIntensity: 1.4})); gapLine.visible = false;
const move = stage(k, arrow(k, [0, 0, 0], [2.6, 2.6 * RISE / RUN, 0], 0xe0a92a, 0.1), [-1.6, 2.2, 0], 2, 0.15), moveTag = label(k, 'STEPS MOVE', 2, 0.25, {p: [-0.6, 6.6, 1], ...AMBER}), fixTag = label(k, 'WALL DOES NOT', 2, 0.5, {p: [-0.6, 5.7, 1]});
// 3. Comb plate.
const comb = stage(k, ring(k, 0.75, 0xd62b1f), [RUN / 2 + 0.3, RISE + 0.1, 0], 3, 0.2), combTag = label(k, 'COMB PLATE', 3, 0.35, {p: [RUN / 2 - 0.6, RISE + 2.6, 1], ...RED});
// 4. Soft shoes.
const clog = stage(k, new THREE.Group(), [0, 6.6, 1], 4, 0.1);
{ const m = k.M({color: 0x2f9e44, roughness: 0.9}); const a = new THREE.Mesh(new THREE.SphereGeometry(0.7, 20, 14), m); a.scale.set(1.5, 0.75, 0.8); clog.add(a);
  const h = new THREE.Mesh(new THREE.SphereGeometry(0.45, 16, 12), m); h.scale.set(1, 0.9, 0.8); h.position.set(-0.75, 0.25, 0); clog.add(h);
  for (let i = 0; i < 6; i++) { const d = new THREE.Mesh(new THREE.SphereGeometry(0.07, 8, 6), k.M({color: 0x17381f})); d.position.set(0.1 + (i % 3) * 0.3, 0.42 - (i % 3) * 0.06, 0.4 - Math.floor(i / 3) * 0.2); clog.add(d); } }
const clogTag = label(k, 'SOFT SHOES', 4, 0.3, {p: [0, 8.1, 1], ...RED});
// 5-6. Middle of the step, hand on the rail, children by the hand.
const mid = [label(k, 'MIDDLE + HANDRAIL', 5, 0.15, {p: [-0.6, 6.6, 1], ...GREEN}), stage(k, tick(k, 0.8), [-0.6, 7.8, 1], 5, 0.35)];
const kids = label(k, 'HOLD THEIR HAND', 6, 0.2, {p: [-0.6, 6.6, 1], ...GREEN});
// 7. Emergency stop.
const btn = box([0.3, 0.3, 0.12], [-RUN / 2 - 0.9, 0.8, W / 2 + 0.18], k.M({color: 0xd62b1f, emissive: 0xff2010, emissiveIntensity: 0.3})); box([0.5, 1.1, 0.1], [-RUN / 2 - 0.9, 0.55, W / 2 + 0.1], mats.steel);
const stopR = stage(k, ring(k, 0.45), [-RUN / 2 - 0.9, 0.8, W / 2 + 0.3], 7, 0.15); stopR.rotation.x = Math.PI / 2; const stopTag = label(k, 'EMERGENCY STOP', 7, 0.3, {p: [-RUN / 2 + 0.6, 3.2, 1.2], ...RED});

const keys = [[0, 2.9, 16, 3.6], [-0.6, 3.4, 13, 4], [-0.4, 3.4, 12.5, 4], [RUN / 2 - 0.4, RISE + 0.9, 9.5, RISE + 2.2], [0, 4.6, 14.5, 5], [-0.3, 3.6, 13.5, 4.2], [-0.3, 3.6, 13.5, 4.2], [-RUN / 2 + 0.2, 1.5, 10, 2.2]];
const V = 0.075;
k.start((s, fixed) => {
  const halt = k.cue(7) + 0.35 * k.span(7), t = Math.min(s, halt);
  steps.forEach((m, i) => { const u = (i / 24 + t * V) % 1; m.position.set(...onStep(u)); m.position.y -= 0.1; });
  riders.forEach(({p, n, z}) => { const u = 0.04 + (t - k.cue(n)) * V; p.visible = s >= k.cue(n) && u < 0.98 && (n !== 0 || s < k.cue(4)); p.position.set(...onStep(Math.floor(u * 24) / 24 + (t * V) % (1 / 24) * 0 + (u * 24 % 1) / 24, z)); p.rotation.y = Math.PI / 2; });
  const r0 = riders[0].p; shoe.position.set(r0.position.x, r0.position.y + 0.08, 0.5); shoe.visible = shoe.visible && s < k.cue(2) && r0.visible;
  gapLine.visible = s >= k.cue(2) + 0.4 * k.span(2) && s < k.cue(4);
  btn.material.emissiveIntensity = s >= k.cue(7) ? 1.5 + 1.5 * Math.sin(s * 8) : 0.3;
  until(k, s, [[edge, 2], [[move, moveTag, fixTag], 3], [[comb, combTag], 4], [[clog, clogTag], 5], [mid, 6], [kids, 7]]);
  k.light(0.25);
  shoot(k, s, keys, fixed, 0.38);
});
