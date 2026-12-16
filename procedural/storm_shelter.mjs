// Original build reel: an underground storm shelter shown as a cutaway through the soil.
// Stylised concept, not an engineering design. Stages follow the narration lines in
// channels/pipnpop/builds/storm-shelter/script.json.
import {createKit, THREE} from './kit.mjs';
const k = createKit({seed: 23, sky: ['#6f8fb0', '#b3c6d4', '#e4dccb'], fog: [0xc3ced2, 34, 130], dusk: 0x3a3f52, fogDusk: 0x23262f,
  cues: [0, 4, 8.5, 13.5, 18.5, 23, 27.5, 32, 40]});
const {scene, camera, mats, at, add, mesh, box, cyl, lamp, smooth, prog, rnd} = k;
const CUT = 2.3, W = 3.0, DEPTH = 3.5; // front cut plane, pit half-width, pit depth

// Lawn behind the cut plane, with the pit opening left out.
const lawn = new THREE.Shape(); lawn.moveTo(-70, -70); lawn.lineTo(70, -70); lawn.lineTo(70, CUT); lawn.lineTo(-70, CUT); lawn.closePath();
const hole = new THREE.Path(); hole.moveTo(-W, -2); hole.lineTo(W, -2); hole.lineTo(W, CUT); hole.lineTo(-W, CUT); hole.closePath(); lawn.holes.push(hole);
const grassTex = k.tex.grass.clone(); grassTex.repeat.set(0.11, 0.11); grassTex.needsUpdate = true;
const lawnGeo = new THREE.ShapeGeometry(lawn); lawnGeo.rotateX(Math.PI / 2); // shape y -> world z
mesh(lawnGeo, k.M({map: grassTex, roughness: 1, color: 0xd0d0c0, side: THREE.DoubleSide}), [0, 0, 0]);
// Soil face on the cut, with the pit showing as an opening.
const face = new THREE.Shape(); face.moveTo(-70, -6); face.lineTo(70, -6); face.lineTo(70, 0); face.lineTo(-70, 0); face.closePath();
const gap = new THREE.Path(); gap.moveTo(-W, -DEPTH); gap.lineTo(W, -DEPTH); gap.lineTo(W, 0); gap.lineTo(-W, 0); gap.closePath(); face.holes.push(gap);
const soilTex = k.tex.soil.clone(); soilTex.repeat.set(0.12, 1 / 6); soilTex.needsUpdate = true;
const soilFace = k.M({map: soilTex, roughness: 1, side: THREE.DoubleSide});
mesh(new THREE.ShapeGeometry(face), soilFace, [0, 0, CUT]);
// Pit walls and floor.
box([0.1, DEPTH, CUT + 2], [-W - 0.05, -DEPTH / 2, (CUT - 2) / 2], mats.soil); box([0.1, DEPTH, CUT + 2], [W + 0.05, -DEPTH / 2, (CUT - 2) / 2], mats.soil);
box([2 * W, DEPTH, 0.1], [0, -DEPTH / 2, -2.05], mats.soil); box([2 * W + 0.2, 0.1, CUT + 2], [0, -DEPTH - 0.05, (CUT - 2) / 2], mats.soil);
// Display plinth in front of the cut.
box([140, 0.2, 60], [0, -6.1, CUT + 30], k.M({color: 0x2b2d31, roughness: 0.9}));
// The soil that gets dug out, and the grass lid that goes back at the end.
const fill = mesh(new THREE.BoxGeometry(2 * W, DEPTH, CUT + 2), mats.soil, [0, -DEPTH / 2, (CUT - 2) / 2]);
const sod = mesh(new THREE.BoxGeometry(2 * W, 0.08, CUT + 2), mats.grass, [0, 0.0, (CUT - 2) / 2]);
const spoil = mesh(new THREE.ConeGeometry(2.2, 1.6, 14), mats.soil, [-7.5, 0.8, -1.5]);

// The family house behind, with a roof that the storm takes.
box([9, 3.2, 6], [1, 1.6, -11], mats.plaster); box([1.2, 2.1, 0.1], [0.2, 1.05, -7.95], mats.teak);
for (const x of [-2.2, 3.2]) box([1.6, 1.2, 0.08], [x, 1.9, -7.96], mats.glass);
const roof = new THREE.Group(); scene.add(roof); roof.position.set(1, 3.2, -11);
for (const sgn of [-1, 1]) { const r = new THREE.Mesh(new THREE.BoxGeometry(9.6, 0.16, 3.9), k.M({color: 0x8c3b30, roughness: 0.7})); r.position.set(0, 0.95, sgn * 1.6); r.rotation.x = sgn * 0.55; r.castShadow = true; roof.add(r); }
k.forest(30, 26, 55, (x, z) => z < -6 && Math.abs(x - 1) > 8);
for (let i = 0; i < 12; i++) cyl(0.07, 1.2, [-12 + i * 2.2, 0.6, -4.6], mats.white, {}, 8);
box([24.4, 0.1, 0.06], [0.1, 1.05, -4.6], mats.white); box([24.4, 0.1, 0.06], [0.1, 0.6, -4.6], mats.white);

// 2. Reinforced concrete floor: steel bars, then the pour.
for (let i = 0; i < 9; i++) { at(2, i * 0.03); const b = cyl(0.03, 3.9, [-2.6 + i * 0.65, -DEPTH + 0.14, 0.1], mats.blackSteel, {drop: 1.5}, 6); b.rotation.x = Math.PI / 2; }
for (let i = 0; i < 6; i++) { at(2, 0.3 + i * 0.03); const b = cyl(0.03, 5.6, [0, -DEPTH + 0.19, -1.6 + i * 0.68], mats.blackSteel, {drop: 1.5}, 6); b.rotation.z = Math.PI / 2; }
at(2, 0.62); box([5.7, 0.32, 4.1], [0, -DEPTH + 0.16, 0.15], mats.concrete, {drop: -0.4});

// 3. Welded steel room, lowered in (front left open for the cutaway).
const R = {x: 2.5, top: -0.75, bottom: -DEPTH + 0.32, back: -1.7, front: 2.0}; const RH = R.top - R.bottom, RD = R.front - R.back, RZ = (R.front + R.back) / 2, RY = (R.top + R.bottom) / 2;
at(3, 0.1); box([2 * R.x, RH, 0.1], [0, RY, R.back], mats.steel, {drop: 5});
at(3, 0.25); box([0.1, RH, RD], [-R.x, RY, RZ], mats.steel, {drop: 5}); box([0.1, RH, RD], [R.x, RY, RZ], mats.steel, {drop: 5});
for (let i = 0; i < 7; i++) { at(3, 0.45 + i * 0.03); box([0.08, RH, 0.14], [-2.1 + i * 0.7, RY, R.back + 0.1], mats.blackSteel, {drop: 5}); }
at(3, 0.7); box([0.14, RH, 0.14], [-R.x, RY, R.front], mats.yellow, {drop: 5}); box([0.14, RH, 0.14], [R.x, RY, R.front], mats.yellow, {drop: 5});

// 4. Roof plate, entry shaft, inward hatch and ladder.
at(4, 0); box([3.4, 0.12, RD + 0.1], [-0.85, R.top + 0.06, RZ], mats.steel, {drop: 4}); box([0.6, 0.12, RD + 0.1], [2.25, R.top + 0.06, RZ], mats.steel, {drop: 4});
box([1.1, 0.12, 1.5], [1.4, R.top + 0.06, R.back + 0.75], mats.steel, {drop: 4}); box([1.1, 0.12, 1.1], [1.4, R.top + 0.06, R.front - 0.5], mats.steel, {drop: 4});
at(4, 0.3); for (const [x, z, w, d] of [[0.82, 0.3, 0.08, 1.2], [1.98, 0.3, 0.08, 1.2], [1.4, -0.28, 1.24, 0.08], [1.4, 0.88, 1.24, 0.08]]) box([w, 0.95, d], [x, R.top + 0.55, z], mats.steel, {drop: 3});
at(4, 0.5); for (const z of [0.05, 0.55]) cyl(0.035, RH + 0.6, [1.4 - 0.25 + (z > 0.3 ? 0.5 : 0), RY + 0.3, 0.75], mats.yellow, {drop: 3}, 8);
for (let i = 0; i < 8; i++) { at(4, 0.55 + i * 0.02); const r = cyl(0.03, 0.5, [1.4, R.bottom + 0.3 + i * 0.36, 0.75], mats.yellow, {drop: 0.4}, 8); r.rotation.z = Math.PI / 2; }
at(4, 0.8); const hatch = box([1.3, 0.1, 1.3], [1.4, 0.26, 0.3], mats.red, {drop: 2});
cyl(0.12, 0.06, [1.4, 0.34, 0.3], mats.blackSteel, {drop: 2}, 16);

// 5. Two air pipes with hooded tops.
[[-1.9, -1.2], [-1.0, -1.2]].forEach(([x, z], i) => {
  at(5, i * 0.3); cyl(0.11, 2.6, [x, R.top + 1.2, z], mats.white, {drop: 4}, 16);
  at(5, i * 0.3 + 0.18); const hood = mesh(new THREE.TorusGeometry(0.22, 0.11, 12, 20, Math.PI), mats.white, [x + 0.22, R.top + 2.5, z], {drop: 0.6});
  cyl(0.16, 0.06, [x + 0.44, R.top + 2.48, z], mats.blackSteel, {drop: 0.6}, 16);
});
at(5, 0.7); box([0.7, 0.5, 0.35], [-1.45, R.top - 0.45, R.back + 0.3], mats.blue, {drop: 0.5});

// 6. Supplies: bench, water, shelves, radio, first-aid kit, light.
at(6, 0); box([2.6, 0.12, 0.6], [-1.0, R.bottom + 0.55, R.back + 0.45], mats.teak); for (const x of [-2.1, 0.1]) box([0.1, 0.5, 0.5], [x, R.bottom + 0.27, R.back + 0.45], mats.blackSteel);
at(6, 0.18); box([2.4, 0.12, 0.5], [-1.0, R.bottom + 0.67, R.back + 0.42], mats.fabric, {drop: 0.4});
for (let i = 0; i < 4; i++) { at(6, 0.3 + i * 0.05); cyl(0.2, 0.55, [-2.1, R.bottom + 0.28, 0.3 + i * 0.45], mats.blue, {drop: 0.6}, 16); cyl(0.07, 0.08, [-2.1, R.bottom + 0.6, 0.3 + i * 0.45], mats.white, {drop: 0.6}, 10); }
at(6, 0.5); for (const y of [1.45, 2.05]) box([2.4, 0.05, 0.4], [-0.9, R.bottom + y, R.back + 0.3], mats.steel, {drop: 0.4});
at(6, 0.58); for (let i = 0; i < 5; i++) box([0.32, 0.3, 0.3], [-1.85 + i * 0.45, R.bottom + 1.63, R.back + 0.3], [mats.yellow, mats.cedar, mats.linen, mats.cedar, mats.blue][i], {drop: 0.4});
at(6, 0.68); box([0.5, 0.36, 0.25], [-1.6, R.bottom + 2.26, R.back + 0.3], mats.white, {drop: 0.4}); box([0.26, 0.07, 0.02], [-1.6, R.bottom + 2.26, R.back + 0.44], mats.red, {drop: 0.4}); box([0.07, 0.26, 0.02], [-1.6, R.bottom + 2.26, R.back + 0.44], mats.red, {drop: 0.4});
at(6, 0.76); box([0.55, 0.32, 0.25], [-0.5, R.bottom + 2.24, R.back + 0.3], mats.blackSteel, {drop: 0.4}); cyl(0.012, 0.45, [-0.3, R.bottom + 2.6, R.back + 0.3], mats.steel, {drop: 0.4}, 6);
cyl(0.09, 0.02, [-0.6, R.bottom + 2.24, R.back + 0.44], mats.bronze, {drop: 0.4}, 16).rotation.x = Math.PI / 2;
at(6, 0.85); lamp([-0.6, R.top - 0.3, 0.2], {}, 7); lamp([1.0, R.top - 0.3, -0.9], {}, 5);

const backfill = [];
for (const x of [-W + 0.22, W - 0.22]) backfill.push(mesh(new THREE.BoxGeometry(0.42, RH + 0.1, RD), mats.soil, [x, RY, RZ]));
backfill.push(mesh(new THREE.BoxGeometry(3.3, 0.62, RD + 0.3), mats.soil, [-1.3, -0.33, RZ - 0.1]));
backfill.push(mesh(new THREE.BoxGeometry(0.95, 0.62, RD + 0.3), mats.soil, [2.5, -0.33, RZ - 0.1]));
const lid = mesh(new THREE.BoxGeometry(3.3, 0.08, RD + 0.3), mats.grass, [-1.3, 0.0, RZ - 0.1]);
const lid2 = mesh(new THREE.BoxGeometry(0.95, 0.08, RD + 0.3), mats.grass, [2.5, 0.0, RZ - 0.1]);

k.start((s, fixed) => {
  // 1. Excavation: the sod lifts away and the soil level drops.
  const dig = smooth(prog(s, 1, 0.1, 0.9)), sodOff = smooth(prog(s, 1, 0, 0.25));
  sod.visible = sodOff < 0.99; sod.position.y = sodOff * 1.2; sod.scale.setScalar(Math.max(1 - sodOff, 0.001));
  fill.visible = dig < 0.999; fill.scale.y = Math.max(1 - dig, 0.001); fill.position.y = -DEPTH + DEPTH * (1 - dig) / 2;
  spoil.scale.setScalar(Math.max(dig, 0.001)); spoil.position.y = 0.8 * dig;
  // 7. Backfill and the storm.
  const bury = smooth(prog(s, 7, 0, 0.28));
  backfill.forEach(b => { b.visible = bury > 0.001; b.scale.y = Math.max(bury, 0.001); });
  backfill[2].position.y = backfill[3].position.y = -0.64 + 0.31 * bury;
  const grassOn = smooth(prog(s, 7, 0.22, 0.34)); lid.visible = lid2.visible = grassOn > 0.001; lid.scale.setScalar(Math.max(grassOn, 0.001)); lid2.scale.setScalar(Math.max(grassOn, 0.001));
  spoil.scale.multiplyScalar(1 - 0.7 * bury);
  const storm = smooth(prog(s, 7, 0.3, 0.6));
  k.light(0.25 * storm, 0.9 * storm); k.rain(storm, s);
  const blow = smooth(prog(s, 7, 0.55, 0.95));
  roof.position.set(1 + blow * 16, 3.2 + blow * 9, -11 - blow * 4); roof.rotation.set(blow * 1.4, blow * 0.8, blow * 2.2);
  const angle = fixed ? 0.32 : 0.36 - s * 0.012;
  const dist = 34 - 13 * smooth(s / 5) + 7 * storm;
  camera.position.set(Math.sin(angle) * dist, 4.2 - 2.6 * smooth((s - k.cue(2)) / 4) + 4 * storm, Math.cos(angle) * dist);
  camera.lookAt(0, -1.5 + 1.9 * storm, 0);
});
