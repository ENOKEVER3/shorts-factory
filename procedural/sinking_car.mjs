// Original survival scene: a car in deep water, shown as a cutaway through the lake.
// Stylised explanation, not a simulation. Stages follow the narration lines in
// channels/pipnpop/builds/sinking-car-escape/script.json.
import {createKit, THREE} from './kit.mjs';
import {car, person, arrow, board, track} from './props.mjs';
const k = createKit({seed: 31, sky: ['#4f86bd', '#a5c6dc', '#e6dcc6'], fog: [0xc4d3d8, 36, 130], dusk: 0x3c4466, fogDusk: 0x252a3f,
  cues: [0, 6.5, 13, 20, 27, 34, 42, 47.5, 54]});
const {scene, camera, mats, at, add, mesh, box, cyl, smooth, prog, clamp} = k;
const CUT = 2.8, BED = -6.2, EDGE = -3.2;

// Shore with a boat ramp, lake bed, and the water body cut open toward the camera.
const soilTex = k.tex.soil.clone(); soilTex.repeat.set(5, 1); soilTex.needsUpdate = true;
const soil = k.M({map: soilTex, roughness: 1});
box([40, 7.4, 46], [EDGE - 20, 0.5 - 3.7, CUT - 23], soil);
box([40, 0.08, 46], [EDGE - 20, 0.52, CUT - 23], mats.grass);
box([16, 0.1, 3.6], [EDGE - 8, 0.56, 0], mats.concrete);
for (const z of [-1.9, 1.9]) for (let i = 0; i < 6; i++) cyl(0.09, 0.9, [EDGE - 1 - i * 2.4, 1.0, z], mats.yellow, {}, 10);
box([90, 1.2, 46], [EDGE + 45, BED - 0.6, CUT - 23], soil);
box([160, 0.2, 70], [0, BED - 1.3, CUT + 30], k.M({color: 0x2b2d31, roughness: 0.9}));
for (let i = 0; i < 26; i++) { const s = 0.25 + k.rnd() * 0.6; const r = mesh(new THREE.DodecahedronGeometry(s, 0), mats.stone, [EDGE + 1 + k.rnd() * 16, BED + s * 0.25, CUT - 0.6 - k.rnd() * 9]); r.scale.y = 0.6; }
for (let i = 0; i < 14; i++) { const h = 0.8 + k.rnd() * 1.6; cyl(0.04, h, [EDGE + 1 + k.rnd() * 14, BED + h / 2, CUT - 0.5 - k.rnd() * 7], k.M({color: 0x3f6b3a, roughness: 0.9}), {}, 6); }
k.forest(30, 22, 52, (x, z) => x < EDGE - 4 && z < -3);
const waterMat = new THREE.MeshPhysicalMaterial({color: 0x2c6f93, transparent: true, opacity: 0.4, roughness: 0.15, depthWrite: false});
const body = new THREE.Mesh(new THREE.BoxGeometry(90, -BED, 46), waterMat); body.position.set(EDGE + 45, BED / 2, CUT - 23); scene.add(body);
const top = new THREE.Mesh(new THREE.PlaneGeometry(90, 46).rotateX(-Math.PI / 2), new THREE.MeshPhysicalMaterial({color: 0x6fa6bf, transparent: true, opacity: 0.45, roughness: 0.08, clearcoat: 1, depthWrite: false}));
top.position.set(EDGE + 45, 0.01, CUT - 23); scene.add(top);
const splash = new THREE.Mesh(new THREE.TorusGeometry(1, 0.12, 8, 40).rotateX(Math.PI / 2), new THREE.MeshBasicMaterial({color: 0xffffff, transparent: true, opacity: 0, depthWrite: false}));
splash.position.set(1.4, 0.05, 0); scene.add(splash);

const auto = car(k, 0xc23b2e), A = {parent: auto.group}; scene.add(auto.group);
const driver = person(k, 0x2f6f9a); driver.scale.setScalar(0.62); driver.position.set(0.22, 0.52, -0.05); auto.group.add(driver);
const belt = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.62, 0.03), k.M({color: 0x111214})); belt.position.set(0.22, 1.2, 0.2); belt.rotation.z = 0.5; auto.group.add(belt);
const kids = [0xe0a92a, 0x3c9a5f].map((c, i) => { const p = person(k, c); p.scale.setScalar(0.42); p.position.set(-0.75, 0.6, i ? 0.3 : -0.3); auto.group.add(p); return p; });

// 1. Water pressure on the door.
const pressure = [];
[[-0.15, 0.5], [0.2, 0.75], [0.55, 0.5]].forEach(([x, y], i) => { at(1, 0.1 + i * 0.12); pressure.push(add(arrow(k, [x, y, 2.5], [x, y, 0.98]), {...A, from: new THREE.Vector3(0, 0, 1.6)})); });
// 3. The escape window: a clock that fills while the car still floats.
const dial = new THREE.Group(); scene.add(dial); dial.position.set(1.2, 3.1, 0.4);
at(3, 0); add(new THREE.Mesh(new THREE.TorusGeometry(0.95, 0.05, 10, 60), mats.blackSteel), {parent: dial, drop: 0.5});
for (let i = 0; i < 36; i++) { const a = Math.PI / 2 - i / 36 * Math.PI * 2, c = i < 26 ? 0x3aa655 : 0xd62b1f;
  const tick = new THREE.Mesh(new THREE.BoxGeometry(0.11, 0.3, 0.06), k.M({color: c, emissive: c, emissiveIntensity: 0.5}));
  tick.position.set(Math.cos(a) * 0.72, Math.sin(a) * 0.72, 0); tick.rotation.z = a - Math.PI / 2; at(3, 0.08 + i * 0.024); add(tick, {parent: dial, drop: 0.15}); }
const placed = (obj, p, n, f, o) => { obj.position.set(...p); at(n, f); return add(obj, o); };
const dialText = placed(board(k, '30 SEC - 2 MIN', {w: 1.9, h: 0.42}), [0, -1.35, 0], 3, 0.3, {parent: dial, drop: 0.3});
// 4. Way out: the side window.
at(4, 0.5); const way = add(arrow(k, [1.5, 2.6, 1.6], [0.35, 1.45, 0.95], 0x35b85a, 0.09), A);
// 5. Glass types and a rescue tool.
const temp = placed(board(k, 'TEMPERED', {w: 1.25, h: 0.3, bg: '#2f9e52', fg: '#ffffff'}), [-0.75, 2.0, 0.8], 5, 0.05, A);
const lam = placed(board(k, 'LAMINATED', {w: 1.3, h: 0.3, bg: '#c7372b', fg: '#ffffff'}), [1.75, 1.75, 0.8], 5, 0.45, A);
const tool = new THREE.Group();
{ const h = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.4, 10), k.M({color: 0xe8791e, roughness: 0.5})); const tip = new THREE.Mesh(new THREE.ConeGeometry(0.05, 0.14, 10), mats.steel); tip.rotation.z = Math.PI / 2; tip.position.set(-0.08, 0.17, 0); tool.add(h, tip); }
placed(tool, [-0.4, 1.3, 1.02], 5, 0.2, A);

const keys = [[-3, 1.0, 17, 3.4], [1.5, -0.3, 14.5, 1.3], [1.5, -0.6, 14, 1.0], [1.5, 0.3, 16, 1.6], [1.5, -0.8, 13.5, 0.9], [1.5, -0.9, 13.5, 0.9], [2.2, -0.7, 15, 1.2], [1.8, -2.0, 18, 0.6]];
const surf = [[3.0, -1.05, 1.4], [3.9, -1.05, 0.7], [2.4, -1.2, 0.2]], tmp = new THREE.Vector3();
const start = [kids[0], kids[1], driver].map(p => p.position.clone()), scale0 = [0.42, 0.42, 0.62];
k.start((s, fixed) => {
  // 0. Off the ramp and into the lake.
  const p0 = prog(s, 0, 0.05, 0.8), run = clamp(p0 / 0.55, 0, 1), fall = clamp((p0 - 0.55) / 0.45, 0, 1);
  const sink2 = smooth(prog(s, 2, 0.1, 0.9)), sink3 = prog(s, 3), slow = smooth(prog(s, 4)) + smooth(prog(s, 5)) + smooth(prog(s, 6)), gone = smooth(prog(s, 7, 0.05, 0.8));
  const floatY = -0.75 - 0.4 * sink2 - 0.3 * sink3 - 0.25 * slow - 3.9 * gone + (1 - gone) * Math.sin(s * 1.7) * 0.05 * fall;
  const x = -12 + 8.8 * run + 4.6 * smooth(fall), air = Math.sin(Math.min(fall * 1.6, 1) * Math.PI);
  auto.group.position.set(x, fall > 0 ? 0.62 + (floatY - 0.62) * smooth(Math.min(fall * 1.5, 1)) + air * 0.5 : 0.62, 0);
  auto.group.rotation.z = -0.55 * air - 0.1 * fall - 0.06 * sink2 - 0.18 * gone + Math.sin(s * 1.3) * 0.015 * fall;
  auto.wheels.forEach(w => { w.rotation.y = -x * 2.5 * (1 - fall); });
  const hit = clamp((p0 - 0.72) / 0.28, 0, 1); splash.scale.setScalar(0.6 + hit * 3.2); splash.material.opacity = p0 > 0.72 && s < k.cue(1) + 1 ? 0.8 * (1 - hit) : 0; splash.visible = splash.material.opacity > 0.01;
  // 1. Door under pressure.
  const press = s >= k.cue(1) && s < k.cue(3); pressure.forEach(a => { a.visible = a.visible && press; });
  auto.door.material.emissive.setHex(0xff2010); auto.door.material.emissiveIntensity = press ? 0.35 + 0.3 * Math.sin(s * 6) : (s >= k.cue(7) ? 0.5 : 0);
  // 2. Cabin fills.
  auto.fill.visible = sink2 > 0; auto.fill.scale.y = Math.max(0.001, 0.25 + 0.6 * sink2 + 0.15 * smooth(sink3));
  dial.visible = s >= k.cue(3) && s < k.cue(4) + 0.6; dial.position.y = 3.1 + auto.group.position.y * 0.3;
  // 4. Belt off, window down.
  belt.visible = s < k.cue(4) + 0.25 * k.span(4);
  const open = smooth(prog(s, 4, 0.4, 0.75)); auto.win.position.y = 1.2 - 0.52 * open; auto.win.scale.y = 1 - 0.9 * open;
  way.visible = way.visible && (s < k.cue(5) || s >= k.cue(6));
  for (const o of [temp, lam, tool]) o.visible = o.visible && s < k.cue(6);
  if (tool.visible) tool.position.x = -0.4 - 0.12 * Math.abs(Math.sin(s * 5));
  // 6. Children first, then the driver, out through the window to the surface.
  [kids[0], kids[1], driver].forEach((p, i) => {
    const t = smooth(prog(s, 6, i * 0.26, i * 0.26 + 0.42));
    if (t <= 0) { if (p.parent !== auto.group) { auto.group.add(p); } p.position.copy(start[i]); p.rotation.set(0, 0, 0); return; }
    if (p.parent !== scene) scene.add(p);
    const from = auto.group.localToWorld(tmp.set(0.2, 1.05, 0.85)).clone(), mid = Math.min(t * 2, 1), up = clamp(t * 2 - 1, 0, 1);
    const inside = auto.group.localToWorld(tmp.copy(start[i])).clone();
    p.position.lerpVectors(inside, from, smooth(mid)); if (up > 0) p.position.lerp(tmp.set(...surf[i]), smooth(up));
    if (t >= 1) p.position.y += Math.sin(s * 2 + i) * 0.05; p.rotation.z = 0.5 * Math.sin(Math.PI * t); p.scale.setScalar(scale0[i]);
  });
  k.light(0.6 * smooth(prog(s, 7, 0.3, 1)));
  const [lx, ly, dist, hgt] = track(k, s, keys), angle = fixed ? 0.5 : 0.5 + 0.1 * Math.sin(s * 0.12);
  const fx = s < k.cue(1) ? clamp(x, -6, 1) * (1 - smooth(prog(s, 0, 0.8, 1))) + lx * smooth(prog(s, 0, 0.8, 1)) : lx;
  camera.position.set(fx + Math.sin(angle) * dist, hgt, Math.cos(angle) * dist); camera.lookAt(fx, ly, 0);
});
