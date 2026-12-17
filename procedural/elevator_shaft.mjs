// Original survival scene: a passenger elevator in a cutaway shaft, showing ropes, governor and
// rail brakes. Stylised explanation, not an engineering drawing. Stages follow the narration
// lines in channels/pipnpop/builds/elevator-cable-snaps/script.json.
import {createKit, THREE} from './kit.mjs';
import {person, arrow, track} from './props.mjs';
const k = createKit({seed: 41, sky: ['#5a86b8', '#aac5d8', '#e8dcc8'], fog: [0xc6d2d6, 40, 140], dusk: 0x3b4162, fogDusk: 0x25283a,
  cues: [0, 5, 11, 18, 27.5, 35.5, 41, 47.5, 53]});
const {scene, camera, mats, at, add, mesh, box, cyl, lamp, smooth, prog, clamp} = k;
const F = 3.2, FLOORS = 6, H = F * FLOORS, TOP = 4 * F, HELD = TOP - 2.3;
k.sun.shadow.camera.top = 30; k.sun.shadow.camera.updateProjectionMatrix();
const free = (geo, mat, p, parent = scene) => { const m = new THREE.Mesh(geo, mat); m.position.set(...p); m.castShadow = !mat.transparent; m.receiveShadow = true; parent.add(m); return m; };
const BG = (...s) => new THREE.BoxGeometry(...s);

// Ground, the shaft cut open at the front, and the building on both sides.
mesh(new THREE.PlaneGeometry(200, 200).rotateX(-Math.PI / 2), mats.grass, [0, 0, 0]);
box([3.6, H + 2.6, 0.2], [0, (H + 2.6) / 2, -1.5], mats.concrete);
for (const x of [-1.7, 1.7]) box([0.2, H + 2.6, 2.8], [x, (H + 2.6) / 2, -0.1], mats.concrete);
box([3.6, 0.2, 2.8], [0, H + 2.6, -0.1], mats.concrete);
for (const sx of [-1, 1]) {
  box([6, H, 2.6], [sx * 4.8, H / 2, -0.2], mats.plaster);
  for (let f = 0; f <= FLOORS; f++) box([6.1, 0.22, 2.75], [sx * 4.8, f * F, -0.2], mats.concrete);
  for (let f = 0; f < FLOORS; f++) for (const x of [3.3, 5.0, 6.7]) { box([1.1, 1.5, 0.06], [sx * x, f * F + 1.75, 1.11], mats.glass); if ((f + x * 2) % 3 < 1.2) lamp([sx * x, f * F + 2.6, 0.6], {}, 3); }
}
for (let f = 0; f < FLOORS; f++) { box([1.5, 2.25, 0.05], [0, f * F + 1.12, -1.38], mats.steel); box([1.7, 0.1, 0.08], [0, f * F + 2.3, -1.37], mats.blackSteel); box([0.03, 2.25, 0.06], [0, f * F + 1.12, -1.35], mats.blackSteel); }
for (const x of [-1.5, 1.5]) box([0.1, H + 2, 0.14], [x, (H + 2) / 2, -0.1], mats.steel);
// Machine room: drive sheave and motor.
const sheave = free(new THREE.CylinderGeometry(0.6, 0.6, 0.7, 28).rotateX(Math.PI / 2), mats.blackSteel, [0, H + 1.3, -0.1]);
free(new THREE.CylinderGeometry(0.2, 0.2, 0.9, 16).rotateX(Math.PI / 2), mats.bronze, [0, H + 1.3, -0.1]);
box([1.0, 0.8, 0.9], [-0.95, H + 0.7, -0.5], mats.blue); box([3.2, 0.25, 1.4], [0, H + 0.2, -0.3], mats.blackSteel);

// The car: open at the front so the passenger stays in view.
const cab = new THREE.Group(); scene.add(cab); const C = {parent: cab};
free(BG(2.5, 0.16, 2.1), mats.blackSteel, [0, 0, 0], cab); free(BG(2.3, 0.04, 1.9), mats.teak, [0, 0.1, 0], cab);
free(BG(2.5, 0.14, 2.1), mats.blackSteel, [0, 2.5, 0], cab);
for (const x of [-1.2, 1.2]) free(BG(0.06, 2.4, 2.0), mats.steel, [x, 1.25, 0], cab);
for (const x of [-0.92, 0.92]) free(BG(0.56, 2.4, 0.06), mats.steel, [x, 1.25, -1.0], cab);
free(BG(1.3, 0.3, 0.06), mats.steel, [0, 2.3, -1.0], cab);
const railMat = k.M({color: 0xa88a5c, metalness: 0.9, roughness: 0.3, emissive: 0x35d06a, emissiveIntensity: 0});
for (const x of [-1.12, 1.12]) { const r = free(new THREE.CylinderGeometry(0.035, 0.035, 1.7, 10).rotateX(Math.PI / 2), railMat, [x, 1.0, 0], cab); }
free(BG(0.5, 0.05, 0.5), mats.warm, [0, 2.41, 0], cab);
const glow = new THREE.PointLight(0xffd9a8, 6, 6, 1.4); glow.position.set(0, 2.2, 0.2); cab.add(glow);
const rider = person(k, 0x2f6f9a); rider.position.set(-0.25, 0.12, 0.1); cab.add(rider);
// Ropes, counterweight.
const ropeMat = k.M({color: 0xb9c0c4, metalness: 0.8, roughness: 0.35}), ropes = [];
for (let i = 0; i < 5; i++) { const g = new THREE.CylinderGeometry(0.028, 0.028, 1, 8); g.translate(0, 0.5, 0); ropes.push(free(g, ropeMat, [(i - 2) * 0.13, 0, 0.25])); }
const weight = free(BG(0.7, 1.9, 0.35), mats.blackSteel, [0, 0, -1.2]);
{ const g = new THREE.CylinderGeometry(0.028, 0.028, 1, 8); g.translate(0, 0.5, 0); weight.userData.rope = free(g, ropeMat, [0, 0, -0.55]); }
const snapped = free(new THREE.CylinderGeometry(0.028, 0.028, 1.1, 8), ropeMat, [0, 3.1, 0.25], cab); snapped.rotation.z = 0.5;

// 3. Speed governor up top and the safety brakes under the car.
at(3, 0); const gov = mesh(new THREE.TorusGeometry(0.3, 0.07, 10, 28), mats.bronze, [1.15, H + 0.9, 0.7], {drop: 1});
at(3, 0.08); box([0.4, 0.5, 0.3], [1.15, H + 0.45, 0.7], mats.red, {drop: 1});
at(3, 0.15); cyl(0.014, H, [1.42, H / 2 + 0.6, 0.7], ropeMat, {drop: 0.2}, 6);
const wedges = [-1, 1].map(sx => { const w = free(BG(0.16, 0.5, 0.4), k.M({color: 0xd62b1f, emissive: 0xff3a1f, emissiveIntensity: 0.2, roughness: 0.5}), [sx * 1.3, -0.3, -0.1], cab); return w; });
const sparks = []; for (let i = 0; i < 16; i++) sparks.push(free(BG(0.05, 0.16, 0.05), k.M({color: 0xffe08a, emissive: 0xffb020, emissiveIntensity: 4}), [0, 0, 0], cab));
// 4. Fall speed against a jump.
at(4, 0.1); const down = add(arrow(k, [0.75, 2.2, 0.75], [0.75, 0.35, 0.75], 0xd62b1f, 0.11), C);
at(4, 0.55); const hop = add(arrow(k, [0.2, 0.9, 0.75], [0.2, 1.35, 0.75], 0x35b85a, 0.06), C);
// 5. The real danger: the gap at the doors.
const hazard = k.M({color: 0xd62b1f, emissive: 0xff2a14, emissiveIntensity: 0.8});
at(5, 0.1); box([1.5, 0.1, 0.1], [0, 3 * F + 2.3, -1.3], hazard, {drop: 0.3}); for (const x of [-0.78, 0.78]) box([0.1, 2.3, 0.1], [x, 3 * F + 1.15, -1.3], hazard, {drop: 0.3});
at(5, 0.3); for (const r of [0.75, -0.75]) { const b = box([0.12, 1.5, 0.08], [0, HELD + 1.25, -1.25], hazard, {drop: 0.2}); b.rotation.z = r; }
at(5, 0.45); const gap = box([2.4, 0.5, 0.5], [0, HELD - 0.4, -1.2], k.M({color: 0xffc21a, emissive: 0xffa000, emissiveIntensity: 0.9, transparent: true, opacity: 0.75}), {drop: 0.2});

const keys = [[0, TOP + 3.6, 17, TOP + 4], [0, TOP + 3.6, 17, TOP + 4], [0, TOP + 4.6, 15, TOP + 5], [0, HELD + 4.2, 17, HELD + 5], [0, HELD + 1.9, 10.5, HELD + 2.4], [0, HELD + 1.6, 10.5, HELD + 2.2], [0, HELD + 1.6, 9.5, HELD + 2.0], [0, TOP + 3.2, 18, TOP + 4]];
k.start((s, fixed) => {
  // 0-1. The movie version: one rope snaps and the car plunges, then rewinds.
  const movie = prog(s, 0, 0.4, 0.95), back = smooth(prog(s, 1, 0.05, 0.5)), trip = prog(s, 3, 0.5, 0.75), up = smooth(prog(s, 7, 0.2, 0.9));
  const fall = Math.min(1, (trip * 1.5) ** 2), grip = smooth(clamp((trip - 0.5) / 0.3, 0, 1)) * (1 - smooth(prog(s, 7, 0, 0.2)));
  let y = TOP - 12.5 * movie * movie * (1 - back);
  if (s >= k.cue(3)) y = TOP - (TOP - HELD) * fall + (TOP - HELD) * up;
  const shake = (movie > 0 && back < 1 ? 0.03 : trip > 0 && trip < 1 ? 0.04 : 0) * Math.sin(s * 70);
  cab.position.set(shake, y, -0.1);
  const cut0 = s >= k.cue(0) + 0.4 * k.span(0) && s < k.cue(1) + 0.4 * k.span(1), cutAll = trip > 0 && up <= 0;
  ropes.forEach((r, i) => {
    const there = i === 0 ? !cut0 : s >= k.cue(2) + (i - 1) * 0.2 * k.span(2);
    r.visible = there && !cutAll; r.position.y = y + 2.57; r.scale.y = Math.max(H + 1.3 - (y + 2.57), 0.01);
  });
  snapped.visible = cut0 || cutAll;
  weight.position.y = H - 1.5 - y * 0.9; const wr = weight.userData.rope; wr.position.y = weight.position.y + 0.95; wr.scale.y = Math.max(H + 1.3 - wr.position.y, 0.01); wr.visible = !cutAll && !cut0;
  sheave.rotation.z = y * 1.6; gov.rotation.z = -y * 3;
  // 3. Brakes clamp the rails.
  wedges.forEach((w, i) => { const sx = i ? 1 : -1; w.visible = s >= k.cue(3) + 0.25 * k.span(3); w.position.x = sx * (1.3 + 0.1 * grip); w.material.emissiveIntensity = 0.2 + 1.6 * grip * (0.6 + 0.4 * Math.sin(s * 5)); });
  const hot = trip > 0.5 && trip < 1;
  sparks.forEach((p, i) => { p.visible = hot; const a = (s * 9 + i * 0.37) % 1; p.position.set((i % 2 ? 1 : -1) * (1.38 - a * 0.5), -0.3 + a * (1.4 + (i % 5) * 0.2), -0.1 + ((i * 7) % 5 - 2) * 0.08); });
  // 4. A jump only cancels a sliver of the fall.
  for (const o of [down, hop]) o.visible = o.visible && s < k.cue(5);
  const hopping = s >= k.cue(4) + 0.5 * k.span(4) && s < k.cue(5);
  // 6. Stay low and hold the rail.
  const low = smooth(prog(s, 6, 0.1, 0.4)) * (1 - smooth(prog(s, 7, 0.3, 0.6)));
  rider.position.set(-0.25 - 0.55 * low, 0.12 + (hopping ? 0.14 * Math.abs(Math.sin(s * 5)) : 0), 0.1); rider.scale.set(1, 1 - 0.36 * low, 1);
  railMat.emissiveIntensity = 1.6 * low * (0.7 + 0.3 * Math.sin(s * 5));
  gap.visible = gap.visible && s < k.cue(7); gap.material.opacity = 0.45 + 0.3 * Math.sin(s * 6);
  k.light(0.65 * smooth(prog(s, 7, 0.2, 1)));
  const [lx, ly, dist, hgt] = track(k, s, keys), angle = fixed ? 0.32 : 0.32 + 0.08 * Math.sin(s * 0.15);
  const drop = s < k.cue(2) ? (TOP - y) * 0.85 : 0;
  camera.position.set(Math.sin(angle) * dist, hgt - drop, Math.cos(angle) * dist); camera.lookAt(lx, ly - drop, 0);
});
