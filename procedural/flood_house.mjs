// Original build reel: a house on a buoyant hull that rises on guide posts when the river floods.
// Stylised concept, not an engineering design. Stages follow the narration lines in
// channels/pipnpop/builds/flood-proof-house/script.json.
import {createKit, THREE} from './kit.mjs';
const k = createKit({seed: 11, cues: [0, 3.5, 8, 13, 18, 23.5, 27.5, 31.5, 40]});
const {scene, camera, mats, at, add, mesh, box, cyl, lamp, smooth, prog, rnd} = k;

// Terrain with a river channel on the left; the flood later covers the whole lot.
const tg = new THREE.PlaneGeometry(260, 260, 130, 130); tg.rotateX(-Math.PI / 2);
{ const p = tg.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), d = Math.hypot(x, z);
    const bank = smooth((-x - 9 + Math.sin(z * 0.15) * 1.5) / 5), far = smooth((-x - 30) / 8);
    p.setY(i, -2.2 * bank * (1 - far) + Math.sin(x * 0.3 + z * 0.2) * 0.06 + (d > 45 ? (d - 45) * 0.1 : 0)); }
  tg.computeVertexNormals(); }
mesh(tg, mats.grass, [0, 0, 0]);
const water = mesh(new THREE.PlaneGeometry(260, 260).rotateX(-Math.PI / 2), mats.water, [0, -0.7, 0]);
k.forest(34, 34, 58, (x) => x > -6 || x < -34);
k.rocks(26, 7, 20, (x, z) => x > -7 && (Math.abs(x) > 6 || Math.abs(z) > 5));
// Fence posts and a mailbox give the rising water something to climb.
for (let i = 0; i < 9; i++) cyl(0.07, 1.1, [7.5, 0.55, -6 + i * 1.5], mats.teak, {}, 8);
box([0.06, 0.1, 12.2], [7.5, 0.95, 0], mats.teak); box([0.06, 0.1, 12.2], [7.5, 0.55, 0], mats.teak);

// 1. Concrete dock.
at(1, 0); box([8.6, 0.25, 7.0], [0, 0.02, 0], mats.concrete, {drop: -1});
[[0, 3.4, 8.6, 0.3], [0, -3.4, 8.6, 0.3]].forEach(([x, z, w, d], i) => { at(1, 0.25 + i * 0.15); box([w, 0.7, d], [x, 0.45, z], mats.concrete); });
[[4.15, 0], [-4.15, 0]].forEach(([x, z], i) => { at(1, 0.55 + i * 0.15); box([0.3, 0.7, 6.5], [x, 0.45, z], mats.concrete); });

// 2. Four steel guide posts with bronze caps.
[[-4.75, -2.6], [4.75, -2.6], [-4.75, 2.6], [4.75, 2.6]].forEach(([x, z], i) => {
  at(2, i * 0.2); cyl(0.16, 7.4, [x, 3.3, z], mats.steel, {drop: 5}); box([0.7, 0.3, 0.7], [x, 0.15, z], mats.concrete);
  at(2, i * 0.2 + 0.15); cyl(0.22, 0.12, [x, 7.05, z], mats.bronze, {drop: 0.4});
});

// Everything from here floats together.
const house = new THREE.Group(); scene.add(house); const H = {parent: house};
// 3. Buoyant hull: foam blocks, then the sealed concrete shell.
for (let i = 0; i < 8; i++) { at(3, i * 0.07); box([1.7, 0.6, 2.6], [-2.7 + (i % 4) * 1.8, 0.55, i < 4 ? -1.4 : 1.4], mats.foam, {...H, drop: 2}); }
at(3, 0.62); box([7.7, 0.12, 5.9], [0, 0.2, 0], mats.concrete, H);
[[0, 2.92, 7.7, 0.12], [0, -2.92, 7.7, 0.12]].forEach(([x, z, w, d]) => box([w, 0.8, d], [x, 0.6, z], mats.concrete, H));
at(3, 0.72); [[3.8, 0], [-3.8, 0]].forEach(([x, z]) => box([0.12, 0.8, 5.9], [x, 0.6, z], mats.concrete, H));
// Sliding collars that ride the posts.
[[-4.75, -2.6], [4.75, -2.6], [-4.75, 2.6], [4.75, 2.6]].forEach(([x, z], i) => {
  at(3, 0.85 + i * 0.03); const ring = mesh(new THREE.TorusGeometry(0.3, 0.09, 10, 28), mats.blackSteel, [x, 0.95, z], {...H, drop: 0.5}); ring.rotation.x = Math.PI / 2;
  box([Math.abs(x) - 3.8, 0.12, 0.16], [x - Math.sign(x) * (Math.abs(x) - 3.8) / 2, 0.95, z], mats.blackSteel, {...H, drop: 0.5});
});

// 4. Floor frame, deck, walls and glass.
for (let i = 0; i < 9; i++) { at(4, i * 0.025); box([0.12, 0.2, 5.9], [-3.6 + i * 0.9, 1.1, 0], mats.teak, {...H, drop: 0.6}); }
at(4, 0.28); box([8.4, 0.1, 6.5], [0, 1.25, 0], mats.cedar, H);
at(4, 0.42); box([6.4, 2.7, 0.14], [-0.2, 2.65, -2.4], mats.cedar, {...H, drop: 3});
at(4, 0.5); box([0.14, 2.7, 4.2], [-3.4, 2.65, -0.3], mats.cedar, {...H, drop: 3});
at(4, 0.58); box([0.14, 2.7, 1.6], [3.0, 2.65, -1.6], mats.cedar, {...H, drop: 3}); box([0.03, 2.5, 2.6], [3.0, 2.6, 0.5], mats.glass, {...H, drop: 3});
at(4, 0.68); for (const x of [-3.4, -1.3, 0.85, 3.0]) box([0.09, 2.7, 0.09], [x, 2.65, 1.8], mats.blackSteel, {...H, drop: 3});
at(4, 0.78); box([6.4, 2.6, 0.03], [-0.2, 2.6, 1.8], mats.glass, {...H, drop: 3});
// Interior, seen through the glass.
at(4, 0.86); box([2.2, 0.4, 0.9], [-1.8, 1.55, -1.6], mats.fabric, H); box([2.2, 0.45, 0.2], [-1.8, 1.95, -2.0], mats.fabric, H);
box([1.1, 0.35, 0.7], [-1.7, 1.5, -0.3], mats.teak, H);
at(4, 0.9); box([1.9, 0.9, 0.6], [1.6, 1.75, -2.0], mats.plaster, H); box([2.0, 0.05, 0.66], [1.6, 2.22, -2.0], mats.stone, H);
lamp([-0.2, 3.5, -0.3], H, 9); lamp([-2.6, 3.5, -1.2], H, 6);

// 5. Light roof and solar panels.
at(5, 0); const roof = box([7.6, 0.14, 5.6], [-0.2, 4.12, -0.2], mats.blackSteel, {...H, drop: 3}); roof.rotation.x = 0.05;
at(5, 0.12); const soffit = box([7.4, 0.1, 5.4], [-0.2, 4.02, -0.2], mats.teak, {...H, drop: 3}); soffit.rotation.x = 0.05;
for (let i = 0; i < 3; i++) { at(5, 0.4 + i * 0.14); const pv = box([2.0, 0.05, 3.0], [-2.5 + i * 2.3, 4.34, -0.6], mats.pv, {...H, drop: 1.5}); pv.rotation.x = 0.05; }
at(5, 0.75); box([8.4, 0.9, 0.03], [0, 1.75, 3.2], mats.glass, H); box([8.4, 0.05, 0.08], [0, 2.22, 3.2], mats.bronze, H);

// 6. Flexible service lines: coiled hoses from the ground to the hull.
const coils = [];
[[5.6, -1.2, mats.blue], [5.6, -0.2, mats.yellow], [5.6, 0.8, mats.blackSteel]].forEach(([x, z, m], i) => {
  at(6, i * 0.2); box([0.5, 0.5, 0.5], [x, 0.25, z], mats.concrete);
  const pts = []; for (let j = 0; j <= 60; j++) { const t = j / 60; pts.push(new THREE.Vector3(x - t * 1.75, 0.5 + t * 0.35 + Math.sin(t * Math.PI) * 0.5, z + Math.sin(t * 30) * 0.16 * Math.sin(t * Math.PI))); }
  at(6, i * 0.2 + 0.1); const hose = mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 90, 0.05, 8), m, [0, 0, 0], {drop: 0.4}); coils.push(hose);
});

k.start((s, fixed) => {
  // 7. The flood: water climbs, the house rides up the posts, then settles as it drains.
  const up = smooth(prog(s, 7, 0.02, 0.3)), down = smooth(prog(s, 7, 0.4, 0.62)), level = up * (1 - down);
  water.position.y = -0.7 + 2.9 * level; house.position.y = Math.max(0, 2.9 * level - 1.0);
  coils.forEach(c => { c.scale.y = (0.85 + house.position.y) / 0.85; });
  water.material.color.setHex(0x3f6f86).lerp(new THREE.Color(0x6b6a55), level * 0.6);
  const storm = smooth(prog(s, 7, 0, 0.15)) * (1 - smooth(prog(s, 7, 0.36, 0.55)));
  k.light(0.75 * smooth(prog(s, 7, 0.6, 0.92)), 0.6 * storm); k.rain(storm, s);
  const angle = fixed ? 0.6 : 0.6 + s * 0.02;
  const dist = 37 - 7 * smooth(s / 5);
  camera.position.set(Math.sin(angle) * dist, 7.5 + 2 * up, Math.cos(angle) * dist);
  camera.lookAt(0, 2.4 + house.position.y * 0.7, 0);
});
