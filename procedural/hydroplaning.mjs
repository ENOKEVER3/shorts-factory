// Original survival scene: a car on a rain-soaked road and a giant tyre riding up on a film of water.
// Stylised explanation, not a tyre model. Stages follow channels/pipnpop/builds/hydroplaning/script.json.
import {createKit, THREE} from './kit.mjs';
import {car, arrow, cross, tick, ground, trees, follow, path, stage, label, until, RED, GREEN, BLUE} from './props.mjs';
const k = createKit({seed: 67, sky: ['#63788e', '#9fb0bd', '#cfd2cc'], fog: [0xb4bfc4, 30, 110], dusk: 0x3c4258, fogDusk: 0x30343c, cues: [0, 5, 12, 19.5, 26, 33, 39.5, 45.5, 54]});
const {scene, mats, at, add, smooth, prog, clamp} = k;
ground(k, {color: 0x1f2227}); trees(k, 44, [-95, 95, -40, -7]);
const sheen = new THREE.Mesh(new THREE.BoxGeometry(180, 0.02, 7.4), new THREE.MeshPhysicalMaterial({color: 0x6f8ea0, transparent: true, opacity: 0.38, roughness: 0.05, clearcoat: 1, depthWrite: false})); sheen.position.y = 0.09; scene.add(sheen);
const c = car(k, 0x2f5f9a); scene.add(c.group); const B = {parent: c.group};
const up = (text, n, f, look = {}, y = 3.0) => label(k, text, n, f, {p: [0, y, 0], parent: c.group, w: 3, h: 0.7, ...look});
// Giant tyre callout above the car: slab of road, water film, grooved tyre.
const rig = stage(k, new THREE.Group(), [0, 2.9, 0.3], 1, 0.05, B);
const slab = new THREE.Mesh(new THREE.BoxGeometry(3.4, 0.22, 1.1), k.M({color: 0x2a2c30, roughness: 0.9})); rig.add(slab);
const film = new THREE.Mesh(new THREE.BoxGeometry(3.4, 0.16, 1.1), new THREE.MeshPhysicalMaterial({color: 0x3f9bd6, transparent: true, opacity: 0.75, roughness: 0.08, depthWrite: false})); film.position.y = 0.19; rig.add(film);
const tyre = new THREE.Group(); rig.add(tyre);
{ const t = new THREE.Mesh(new THREE.CylinderGeometry(1.05, 1.05, 0.8, 36), k.M({color: 0x17181a, roughness: 0.9})); t.rotation.x = Math.PI / 2; tyre.add(t);
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.52, 0.52, 0.84, 24), mats.steel); hub.rotation.x = Math.PI / 2; tyre.add(hub);
  for (let i = 0; i < 14; i++) { const g = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.16, 0.86), k.M({color: 0x55595e})); const a = i / 14 * 6.283; g.position.set(Math.cos(a) * 1.02, Math.sin(a) * 1.02, 0); g.rotation.z = a + Math.PI / 2; tyre.add(g); } }
const wedge = new THREE.Mesh(new THREE.ConeGeometry(0.34, 1.1, 4), film.material); wedge.rotation.z = -Math.PI / 2; wedge.position.set(1.25, 0.36, 0); rig.add(wedge);
const filmTag = up('FILM OF WATER', 1, 0.5, BLUE, 5.4);
const pumps = [-1, 1].map((d, i) => stage(k, arrow(k, [0, 0, 0], [0, 0, d * 1.5], 0x3f9bd6, 0.09), [0.9, 3.2, 0.3 + d * 0.5], 2, 0.2 + i * 0.1, B));
const groove = up('GROOVES PUMP', 2, 0.35, {}, 5.6);
const mph = up('FROM 35 MPH', 3, 0.1, RED, 5.6);
const no = [up("DON'T BRAKE", 4, 0.1, RED, 5.4), stage(k, cross(k, 0.7), [0, 6.4, 0], 4, 0.25, B)];
const yes = [up('EASE OFF GAS', 5, 0.1, GREEN, 5.4), stage(k, tick(k, 0.7), [0, 6.4, 0], 5, 0.3, B), stage(k, arrow(k, [0.5, 1.9, 0], [3.2, 1.9, 0], 0x2f9e44, 0.1), [0.5, 1.9, 0], 5, 0.45, B)];
const grip = up('GRIP RETURNS', 6, 0.35, GREEN, 5.6);
const slow = up('CRUISE OFF', 7, 0.15);

const X = [-66, -52, -36, -20, -6, 8, 22, 36, 52];
const keys = [[1, 1.0, 16, 3.2], [0, 2.8, 15, 3.6], [0, 2.9, 14, 3.8], [0, 2.9, 15, 3.6], [0, 2.9, 17, 3.8], [0.5, 2.9, 17, 3.6], [0, 2.8, 15, 3.6], [0, 1.6, 18, 4.2]];
k.start((s, fixed) => {
  const x = path(k, s, X), spin = s >= k.cue(4) && s < k.cue(5) ? Math.sin(prog(s, 4, 0.25, 1) * Math.PI) : 0;
  const drift = s < k.cue(6) ? Math.sin(s * 1.3) * 0.25 * smooth(prog(s, 0, 0.3, 0.8)) : 0;
  c.group.position.set(x, 0.07, drift + spin * 0.9); c.group.rotation.y = spin * 0.75 * Math.sin(s * 3) + drift * 0.2;
  const down = smooth(prog(s, 6, 0.1, 0.6)); tyre.position.y = 0.11 + 1.05 + 0.2 * (1 - down); tyre.rotation.z = -s * 7;
  film.scale.y = 1 - 0.75 * down; film.position.y = 0.11 + 0.08 * film.scale.y; wedge.visible = down < 0.9; wedge.scale.setScalar(1 + 0.15 * Math.sin(s * 14));
  until(k, s, [[filmTag, 2], [[groove, ...pumps], 3], [mph, 4], [no, 5], [yes, 6], [grip, 7], [rig, 7]]);
  const calm = smooth(prog(s, 7, 0.2, 1)); k.light(0.25 * calm, 0.55 * (1 - calm)); k.rain(0.9 * (1 - 0.7 * calm), s);
  follow(k, s, keys, fixed, x, 0);
});
