// Original survival scene: a road dipping through floodwater, cut open to show the depth.
// Stylised explanation, not a hydraulic model. Stages follow the narration lines in
// channels/pipnpop/builds/flooded-road/script.json.
import {createKit, THREE} from './kit.mjs';
import {car, arrow, board, track} from './props.mjs';
const k = createKit({seed: 53, sky: ['#6f8aa6', '#b4c3cd', '#e0dccf'], fog: [0xbfcacc, 34, 120], dusk: 0x3c4258, fogDusk: 0x262a36,
  cues: [0, 5.5, 12.5, 19, 27.5, 33.5, 38.5, 45.5, 51]});
const {scene, camera, mats, at, add, mesh, box, cyl, lamp, smooth, prog, clamp} = k;
const CUT = 2.4, LOW = -1.0, MID = 1, HALF = 8, FT = 0.3;
const dip = x => { const u = Math.abs(x - MID) / HALF; return u >= 1 ? 0 : LOW * Math.cos(u * Math.PI / 2) ** 2; };
const hole = x => x > 2.6 && x < 4.4;
const slope = x => Math.atan((dip(x + 0.6) - dip(x - 0.6)) / 1.2);

// Ground cross-section (grass on top, soil on the cut), with a washed-out pit under the road.
const profile = new THREE.Shape(); profile.moveTo(-45, -6);
for (let x = -45; x <= 45.01; x += 0.2) profile.lineTo(x, dip(x) - (hole(x) ? 0.75 + 0.2 * Math.sin(x * 9) : 0));
profile.lineTo(45, -6); profile.closePath();
const soilTex = k.tex.soil.clone(); soilTex.repeat.set(0.1, 0.16); soilTex.needsUpdate = true;
const grassTex = k.tex.grass.clone(); grassTex.repeat.set(0.3, 0.3); grassTex.needsUpdate = true;
const land = new THREE.Mesh(new THREE.ExtrudeGeometry(profile, {depth: 44, bevelEnabled: false, curveSegments: 1}), [k.M({map: soilTex, roughness: 1}), k.M({map: soilTex, roughness: 1})]);
land.position.z = CUT - 44; land.receiveShadow = true; scene.add(land);
{ const sh = new THREE.Shape(); sh.moveTo(-45, dip(-45)); for (let x = -45; x <= 45.01; x += 0.2) sh.lineTo(x, dip(x) + 0.04); for (let x = 45; x >= -45.01; x -= 0.2) sh.lineTo(x, dip(x) - 0.02); sh.closePath();
  const g = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, {depth: 39.4, bevelEnabled: false}), k.M({map: grassTex, roughness: 1, color: 0xc8c8b8})); g.position.z = CUT - 44; g.receiveShadow = true; scene.add(g); }
box([160, 0.2, 60], [0, -6.1, CUT + 30], k.M({color: 0x2b2d31, roughness: 0.9}));
const asphalt = k.M({color: 0x303236, roughness: 0.95});
for (const [a, b] of [[-45, 2.6], [4.4, 45]]) { const sh = new THREE.Shape(); sh.moveTo(a, dip(a));
  for (let x = a; x <= b + 0.001; x += 0.2) sh.lineTo(x, dip(x) + 0.07); sh.lineTo(b, dip(b) + 0.07);
  for (let x = b; x >= a - 0.001; x -= 0.2) sh.lineTo(x, dip(x) + 0.01); sh.closePath();
  const r = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, {depth: 4.6, bevelEnabled: false}), asphalt); r.position.z = CUT - 4.6; r.receiveShadow = true; scene.add(r); }
for (let x = -44; x < 44; x += 2.2) if (!hole(x) && !hole(x + 0.9)) { const d = box([0.9, 0.02, 0.12], [x + 0.45, dip(x + 0.45) + 0.085, CUT - 2.3], mats.yellow); d.rotation.z = slope(x + 0.45); d.castShadow = false; }
for (const [x, r] of [[2.9, 0.5], [3.5, -0.4], [4.1, 0.9]]) { const b = box([0.7, 0.07, 1.6], [x, LOW - 0.55, CUT - 1.2 - (x % 1)], asphalt); b.rotation.set(0.2, 0.3, r); }
k.forest(40, 16, 50, (x, z) => z < -6);
k.rocks(18, 6, 20, (x, z) => z < -3.5 && Math.abs(x - MID) > 9);
cyl(0.09, 5.2, [-8.5, 2.6, -3.2], mats.blackSteel, {}, 10); box([0.12, 0.1, 1.6], [-8.5, 5.15, -2.5], mats.blackSteel); lamp([-8.5, 5.0, -1.8], {}, 12);

// Floodwater and drifting foam that shows the current.
const waterMat = new THREE.MeshPhysicalMaterial({color: 0x4f7482, transparent: true, opacity: 0.8, roughness: 0.12, clearcoat: 1, depthWrite: false});
const wg = new THREE.BoxGeometry(60, 3, 43.8); wg.translate(0, -1.5, -0.12);
const water = new THREE.Mesh(wg, waterMat); water.position.set(MID, LOW + FT, CUT - 22); water.receiveShadow = true; scene.add(water);
const foam = []; for (let i = 0; i < 46; i++) { const f = new THREE.Mesh(new THREE.BoxGeometry(0.06 + k.rnd() * 0.08, 0.02, 0.5 + k.rnd() * 0.9), new THREE.MeshBasicMaterial({color: 0xe9e4d6, transparent: true, opacity: 0.7})); f.userData = {x: MID - 5.5 + k.rnd() * 11, z: k.rnd() * 20, v: 2.2 + k.rnd() * 1.6}; scene.add(f); foam.push(f); }

const cars = [car(k, 0xc23b2e), car(k, 0x2f5f9a), car(k, 0xe9e6dc)]; cars.forEach(c => scene.add(c.group));
cars[0].group.scale.setScalar(0.86); cars[1].group.scale.setScalar(1.16);
const put = (c, x, z, yaw, level, t) => {
  const s = c.group.scale.x, ground = dip(x) + 0.07, floatY = level - 0.42 * s, afloat = floatY > ground;
  c.group.position.set(x, Math.max(ground, floatY) + (afloat ? Math.sin(t * 2.3 + x) * 0.04 : 0), z);
  c.group.rotation.set(afloat ? Math.sin(t * 1.7) * 0.05 : 0, yaw, afloat ? Math.sin(t * 1.3) * 0.04 : slope(x) * Math.cos(yaw));
};
const placed = (obj, p, n, f, o) => { obj.position.set(...p); at(n, f); return add(obj, o); };

// 1. The weight drivers trust.
const B = {parent: cars[1].group};
at(1, 0.55); const heavy = add(arrow(k, [0, 3.3, 0], [0, 1.75, 0], 0xe0a92a, 0.12), B);
const tons = placed(board(k, '2 TONS', {w: 1.3, h: 0.4}), [0, 3.65, 0], 1, 0.65, B);
// 2. Depth gauge and the lift from the water.
at(2, 0); cyl(0.06, 2.1, [0.2, LOW + 1.05, CUT - 0.25], mats.white, {drop: 1.5}, 10);
for (let i = 1; i <= 5; i++) { at(2, 0.04 * i); box([0.3, 0.05, 0.05], [0.2, LOW + 0.07 + i * FT, CUT - 0.22], i % 2 ? mats.red : mats.blackSteel, {drop: 0.3}); }
placed(board(k, '1 FT', {w: 0.62, h: 0.26}), [-0.42, LOW + 0.07 + FT, CUT - 0.2], 2, 0.15, {drop: 0.3});
placed(board(k, '2 FT', {w: 0.62, h: 0.26, bg: '#c7372b', fg: '#ffffff'}), [-0.42, LOW + 0.07 + 2 * FT, CUT - 0.2], 2, 0.22, {drop: 0.3});
const lift = [-1.1, 0, 1.1].map((x, i) => { at(2, 0.5 + i * 0.08); return add(arrow(k, [x, -0.75, 1.15], [x, 0.35, 1.15], 0x2f8fd6, 0.09), {...B, from: new THREE.Vector3(0, -0.8, 0)}); });
// 4. What the muddy water hides.
at(4, 0.3); const ring = mesh(new THREE.TorusGeometry(1.25, 0.07, 10, 48).rotateX(Math.PI / 2), k.M({color: 0xd62b1f, emissive: 0xff2a14, emissiveIntensity: 1}), [3.5, LOW + 0.15, CUT - 1.4], {drop: 0.6});
// 5. More than half of flood drownings happen in vehicles.
at(5, 0); for (const x of [-0.6, 2.6]) cyl(0.07, 3.4, [x, 1.4, -3.4], mats.blackSteel, {drop: 2}, 8);
at(5, 0.06); box([4.4, 2.0, 0.1], [1, 3.2, -3.4], mats.white, {drop: 2});
for (let i = 0; i < 10; i++) { at(5, 0.16 + i * 0.06); const m = i < 6 ? mats.red : mats.fabric, x = -0.6 + (i % 5) * 0.8, y = 3.65 - Math.floor(i / 5) * 0.85;
  box([0.6, 0.2, 0.08], [x, y, -3.3], m, {drop: 0.4}); box([0.32, 0.16, 0.08], [x - 0.03, y + 0.18, -3.3], m, {drop: 0.4}); }
// 6. Turn around.
at(6, 0.2); for (const x of [-5.2, -3.6]) { cyl(0.05, 1.1, [x, dip(x) + 0.6, 0.9], mats.white, {drop: 1}, 8); cyl(0.05, 1.1, [x, dip(x) + 0.6, -1.3], mats.white, {drop: 1}, 8); }
const closed = board(k, 'ROAD CLOSED', {w: 2.4, h: 0.55, bg: '#e8791e', fg: '#1c1e20'}); closed.rotation.y = Math.PI / 2 - 0.8;
placed(closed, [-4.4, dip(-4.4) + 0.95, -0.2], 6, 0.28, {drop: 1});

const keys = [[-1, 0.7, 17, 4.5], [-4.8, 1.3, 15, 3.6], [-1.6, 0.5, 13.5, 3.0], [-0.5, 0.5, 16, 3.8], [3.0, -0.6, 10.5, 2.6], [1, 2.6, 16, 3.6], [-6.2, 0.8, 15, 3.6], [-2.5, 1.2, 22, 6]];
k.start((s, fixed) => {
  const rise = smooth(prog(s, 2, 0.2, 0.75)), level = LOW + FT * (1 + rise) + 0.07;
  water.position.y = level; waterMat.opacity = 0.8 - 0.5 * smooth(prog(s, 4, 0, 0.3)) * (1 - smooth(prog(s, 5, 0, 0.4)));
  foam.forEach(f => { const z = CUT - 0.3 - ((f.userData.z + s * f.userData.v) % 20); f.position.set(f.userData.x, level + 0.012, z); f.visible = dip(f.userData.x) + 0.05 < level; });
  // 0. A small car drives in and is carried off.
  const in0 = smooth(prog(s, 0, 0.05, 0.5)), away0 = clamp((s - k.cue(0) - 0.5 * k.span(0)) / 9, 0, 1);
  put(cars[0], -13 + 13.4 * in0 + 1.6 * away0, -0.1 - 13 * away0 * away0, -1.9 * smooth(away0), level, s);
  cars[0].group.visible = away0 < 1;
  // 1-3. A heavier one stops, drives in as the water rises, floats and goes the same way.
  const in1 = smooth(prog(s, 1, 0, 0.5)), in2 = smooth(prog(s, 2, 0.4, 0.95)), away1 = clamp((s - k.cue(3) - 0.12 * k.span(3)) / 10, 0, 1);
  put(cars[1], -17 + 9.6 * in1 + 6.2 * in2 + 2 * away1, -0.1 - 14 * away1 * away1, -1.7 * smooth(away1), level, s);
  cars[1].group.visible = s >= k.cue(1) && away1 < 1;
  for (const o of [heavy, tons]) o.visible = o.visible && s < k.cue(2) + 0.4 * k.span(2);
  lift.forEach(a => { a.visible = a.visible && s < k.cue(4); });
  ring.visible = ring.visible && s < k.cue(5); ring.scale.setScalar(ring.scale.x * (1 + 0.05 * Math.sin(s * 6)));
  // 6. The third driver stops, turns around and leaves.
  const in6 = smooth(prog(s, 6, 0, 0.3)), turn = smooth(prog(s, 6, 0.45, 0.8)), leave = clamp((s - k.cue(6) - 0.8 * k.span(6)) / 6, 0, 1);
  put(cars[2], -18 + 9.5 * in6 - 9 * leave * leave, -0.1 + 1.2 * Math.sin(turn * Math.PI) - 0.2 * turn, Math.PI * turn, level, s);
  cars[2].group.visible = s >= k.cue(6);
  const storm = 0.5 * (1 - smooth(prog(s, 7, 0.2, 0.9)));
  k.light(0.55 * smooth(prog(s, 7, 0.2, 1)), storm); k.rain(storm * 0.9, s);
  const [lx, ly, dist, hgt] = track(k, s, keys), angle = fixed ? 0.42 : 0.42 + 0.08 * Math.sin(s * 0.13);
  camera.position.set(lx + Math.sin(angle) * dist, hgt, Math.cos(angle) * dist); camera.lookAt(lx, ly, 0);
});
