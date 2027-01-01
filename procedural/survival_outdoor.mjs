// Original staged 3D cutaways for the approved outdoor survival batch (stories 21-40).
// Each scene has nine staged demonstrations, one per narration line, shot close enough to read on a phone.
// Stylised educational diagrams, not engineering or medical simulations.
import {run, THREE, PI, RED, GREEN, BLUE, AMBER} from './survival_stage.mjs';
import {fire, smoke, trees, ring} from './props.mjs';
import {B} from './survival_outdoor_b.mjs';

const sand = x => x.col(0xc9b386, {roughness: 1});
// Four-legged animal facing +x; legs swing with run(s, amount).
export function beast(x, color, scale = 1) {
  const g = x.grp(), coat = x.col(color, {roughness: 0.95}), legs = [];
  x.cap(0.38, 1.2, [0, 1, 0], coat, g).rotation.z = PI / 2; x.sp(0.36, [0.95, 1.32, 0], coat, g);
  x.mk(new THREE.ConeGeometry(0.22, 0.6, 12), coat, [1.32, 1.25, 0], g).rotation.z = -PI / 2;
  for (const z of [-0.2, 0.2]) x.mk(new THREE.ConeGeometry(0.13, 0.36, 10), coat, [0.85, 1.68, z], g);
  x.cap(0.07, 0.7, [-1.05, 1.15, 0], coat, g).rotation.z = 0.9;
  for (const z of [-0.22, 0.22]) for (const px of [-0.65, 0.65]) { const p = x.grp([px, 0.85, z], g); x.cap(0.08, 0.55, [0, -0.4, 0], coat, p); legs.push(p); }
  g.scale.setScalar(scale); g.userData.lift = 1 * scale;
  g.userData.run = (s, a = 1) => legs.forEach((p, i) => { p.rotation.z = Math.sin(s * 11 + (i % 2 ? PI : 0) + (i > 1 ? 1 : 0)) * 0.6 * a; });
  return g;
}

const A = {
  rip(x) {
    const {q, on, s} = x; x.sea(); x.bx([80, 0.8, 16], [0, -0.1, 14], sand(x));
    for (const sx of [-1, 1]) x.bx([24, 0.9, 3.4], [sx * 14.4, -0.5, 2], x.col(0xe6d3a0, {roughness: 1}));
    const channel = x.mk(new THREE.PlaneGeometry(4.6, 22), new THREE.MeshBasicMaterial({color: 0x124f6e, transparent: true, opacity: 0.55, depthWrite: false}), [0, 0.06, -5]); channel.rotation.x = -PI / 2; channel.renderOrder = 3;
    const foam = []; for (const sx of [-1, 1]) for (let i = 0; i < 3; i++) foam.push(x.bx([24, 0.08, 0.45], [sx * 14.4, 0.1, 1 + i * 1.6], x.mats.foam));
    const out = []; for (let i = 0; i < 6; i++) out.push(x.ar([0, 0.25, 0], [0, 0.25, -2.2], RED, 0.09));
    const side = x.ar([0.5, 0.3, -10.6], [8, 0.3, -10.6], GREEN, 0.16), home = x.ar([9.6, 0.3, -9], [12.6, 0.3, 4], GREEN, 0.16);
    const t1 = x.tg('RIP CURRENT', [0, 1.4, -4]), t2 = x.tg('SANDBAR', [-10, 1.2, 2]), t3 = x.tg('SANDBAR', [10, 1.2, 2]), t4 = x.good('CALM GAP = THE RIP', [0, 1.6, 2]);
    const a = x.P(0xe0672c);
    return {focus: {a: a.g, gap: [0, 0, -2], all: [4, 0, -3]},
      shots: ['m:a', [[0, 15, 13], [0, 0, -2]], 'c:a*1.3', 'w:a*0.8', 't:a*1.1', 'c:a*1.5', 'w:a*0.8', [[0, 15, 13], [0, 0, -2]], [[6, 13, 19], [5, 0, -2]]],
      update(s, n) {
        foam.forEach((f, i) => { f.position.z = 1 + ((i * 1.6 + s * 0.8) % 4.8); });
        out.forEach((o, i) => { o.position.z = 4 - ((i * 3.2 + s * 2.2) % 19); o.position.x = i % 2 ? 1.7 : -1.7; o.visible = n < 8; });
        x.show(n === 1 || n === 3, t1); x.show(n === 1, t2, t3); x.show(n === 7, t4); x.show(n === 4 || n === 8, side); x.show(n === 6 || n === 8, home);
        a.reset();
        if (n <= 3) a.swim(s, n === 2 ? 1.6 : 1).at(0, -0.3, n === 0 ? -1 - q(0) * 4 : n === 1 ? -5 - q(1) : n === 2 ? -6 - q(2) * 1.5 : -7.5 - q(3) * 1.5);
        else if (n === 4) a.swim(s).at(q(4) * 8, -0.3, -9, PI / 2);
        else if (n === 5) a.star(0.6).wave(s).at(8, -0.25, -9);
        else if (n === 6) a.swim(s).at(8 + q(6) * 3, -0.3, -9 + q(6) * 11, 0.26);
        else a.arms(0.15).at(11, 0.3, 8.5, PI);
      }};
  },
  cold(x) {
    const {q} = x; x.sea({color: 0x2b6f8c}); x.bx([7, 0.3, 3.4], [-6, 0.95, 1], x.mats.cedar); for (const px of [-9, -3]) for (const pz of [-0.3, 2.3]) x.cy(0.18, 4.6, [px, -1.3, pz], x.mats.teak);
    x.bx([80, 0.8, 10], [0, -0.1, 14], x.mats.grass);
    const a = x.P(0x356c94), vest = x.cap(0.27, 0.3, [0, 1.12, 0], x.col(0xf06a1c), a.body);
    const heart = x.sp(0.08, [0.07, 1.2, 0.2], x.glow(RED), a.body), buoy = x.mk(new THREE.TorusGeometry(0.55, 0.14, 10, 30).rotateX(PI / 2), x.col(0xf06a1c));
    const splash = ring(x.k, 1, 0xdfe9ee), bubbles = Array.from({length: 10}, (_, i) => x.sp(0.07, [0, 0, 0], x.mats.foam));
    const t1 = x.tg('60°F / 15°C OR BELOW', [0, 3.4, 0]), t2 = x.bad('GASP REFLEX', [0, 2.1, 0]), t3 = x.bad('FAST BREATHING · RACING HEART', [0, 2.5, 0]), t4 = x.good('LEAN BACK · SPREAD OUT', [0, 2.2, 0]); x.scene.add(splash);
    return {focus: {a: a.g, fall: [-0.8, 0.5, 0.5], head: () => [a.g.position.x, a.g.position.y + 2.35, a.g.position.z]},
      shots: ['m:fall', 'c:head*1.2', 'x:head*1.3', 'c:head*1.2', 'm:head', 't:head*0.8', 'm:head', 'c:head*1.1', 'w:head*0.8'],
      update(s, n) {
        a.reset(); x.show(n >= 7, vest); x.show(n === 3, heart, t3); heart.scale.setScalar(1 + 0.5 * Math.abs(Math.sin(s * 9)));
        x.show(n === 1, t1); x.show(n === 2, t2); x.show(n === 5, t4); x.show(n === 6, buoy); x.show(n === 0 && q(0) > 0.45, splash);
        splash.position.set(0, 0.08, 0); splash.scale.setScalar(0.5 + q(0, 0.45, 1) * 3);
        bubbles.forEach((b, i) => { b.visible = n === 2; b.position.set(Math.sin(i * 2.1) * 0.25, -0.9 + ((s * 0.9 + i * 0.13) % 1) * 0.8, 0.25 + Math.cos(i) * 0.15); });
        if (n === 0) { const t = q(0, 0.1, 0.5); a.arms(1.2 + t).at(-3.2 + t * 3.2, 1.1 + Math.sin(t * PI) * 1.2 - t * 3.1, 1 - t); a.g.rotation.z = -t * 0.9 * (1 - q(0, 0.5, 0.7)); }
        else if (n === 1) a.arms(0.9, 0.9, 0.6).breathe(s, 9, 0.1).at(0, -2 + Math.sin(s * 2) * 0.05, 0);
        else if (n === 2) a.arms(1.4).at(0, -2 - 0.55 * Math.sin(q(2) * PI), 0);
        else if (n === 3) a.arms(0.9, 0.9, 0.6).breathe(s, 11, 0.13).at(0, -2, 0);
        else if (n === 4) { a.swim(s, 1.8).at(-q(4) * 1.6, -0.35 - q(4, 0.5, 1) * 0.6, 0, -PI / 2); }
        else if (n === 5) { const t = q(5, 0, 0.4); a.star(t).at(0, -2 + t * 1.8, 0); a.body.rotation.x *= t; }
        else if (n === 6) { a.star(1).wave(s).at(0, -0.2, 0); buoy.position.set(5 - q(6) * 3.9, 0.05, 0.4); }
        else if (n === 7) a.arms(0.7).breathe(s, 2).at(0, -1.55 + Math.sin(s * 1.5) * 0.05, 0);
        else a.star(1).at(0, -0.15, 0);
      }};
  },
  pool(x) {
    const {q} = x; x.bx([60, 0.6, 60], [0, -3.5, 0], x.col(0x8fb9c9)); const tile = x.col(0xd9d3c7);
    for (const [sz, p] of [[[60, 3.6, 24], [0, -1.5, 19]], [[60, 3.6, 24], [0, -1.5, -19]], [[24, 3.6, 14], [-19, -1.5, 0]], [[24, 3.6, 14], [19, -1.5, 0]]]) x.bx(sz, p, tile);
    const w = x.mk(new THREE.PlaneGeometry(14, 14, 16, 16), x.clear(0x35a7d1, 0.7), [0, 0, 0]); w.rotation.x = -PI / 2;
    const kid = x.P(0xd9483b, {scale: 1.05}), adult = x.P(0x594a84, {scale: 1.6}), other = x.P(0x2e9c6b, {scale: 1.05});
    const pan = x.panel([4.6, 2.5, 8.2], 'LUNGS (CUTAWAY)', 3.2, 3.6);
    x.cy(0.12, 0.9, [0, 0.9, 0.12], x.col(0xe8c4b8), pan); const lobes = [-0.62, 0.62].map(px => { const l = x.sp(0.55, [px, -0.2, 0.2], x.col(0xe4878c), pan); l.scale.set(1, 1.5, 0.5); return l; });
    const fluid = [-0.62, 0.62].map(px => { const l = x.sp(0.5, [px, -0.75, 0.42], x.glow(BLUE), pan); l.scale.set(1, 0.1, 0.4); return l; });
    const t1 = x.bad('FLUID BUILDS UP', [0, -1.45, 0.2], {parent: pan}), ok = x.good('ORDINARY SWIM: NOT THIS', [-3, 2, -2]);
    const signs = [x.bad('COUGH THAT WON\'T STOP', [0, 3.3, 9.4]), x.bad('FAST, HARD BREATHING', [0, 2.75, 9.4]), x.bad('CHEST PAIN · VOMITING', [0, 2.2, 9.4]), x.bad('UNUSUAL SLEEPINESS', [0, 1.65, 9.4])];
    const clock = x.clock([-1.6, 2.6, 9], 0.6, 'HOURS LATER'), call = x.call([2.4, 3.2, 9], 'GET MEDICAL HELP NOW');
    const bubbles = Array.from({length: 8}, () => x.sp(0.06, [0, 0, 0], x.mats.foam));
    return {focus: {kid: kid.g, adult: adult.g, pan: [4.6, 2.4, 8.2], poolside: [0, 0.5, 6], swim: [-3, 0, -2], deck: [0.6, 1.3, 8.6]},
      shots: ['m:poolside', 'c:deck*1.4', 'm:swim', 'c:poolside*1.4', 'm:pan*1.15', 'm:deck*0.8', 'm:deck*0.8', 'm:deck', 'w:deck*0.7'],
      update(s, n) {
        kid.reset(); adult.reset(); other.reset(); const under = n === 0 ? Math.sin(Math.min(q(0, 0, 0.6), 1) * PI) : n === 3 ? 0.5 + 0.5 * Math.sin(q(3) * PI) : 0;
        x.show(n === 2, ok, other.g); other.swim(s).at(-3 + Math.sin(s * 0.6) * 2.5, -0.25, -2, PI / 2);
        x.show(n === 4 || n === 1 || n === 6, pan); fluid.forEach(f => { const t = n === 4 ? q(4) : n === 6 ? 0.6 + 0.4 * q(6) : 0; f.scale.y = 0.1 + t * 0.9; f.position.y = -0.95 + t * 0.35; f.visible = n !== 1; });
        lobes.forEach(l => l.scale.setScalar(1).multiply(new THREE.Vector3(1, 1.5, 0.5)).multiplyScalar(x.pulse(n === 4 ? 6 : 3, 0.05))); t1.visible = n === 4 || n === 6;
        signs.forEach((t, i) => { t.visible = n === 5 && q(5, i * 0.2, i * 0.2 + 0.05) > 0; }); x.show(n === 6, clock); clock.userData.set(q(6) * 3); x.show(n >= 7, call);
        bubbles.forEach((b, i) => { b.visible = under > 0.3; b.position.set(Math.sin(i * 2) * 0.3, -1.2 + ((s + i * 0.15) % 1) * 1.1, 5.2 + Math.cos(i) * 0.2); });
        if (n === 0 || n === 3) { const outT = n === 0 ? q(0, 0.6, 1) : 0; kid.arms(2.6 - outT * 2.4).at(0, -1.25 - under * 0.9 + outT * 1.55, 5.2 + outT * 3.3); adult.arms(0.3, 0.3, 1.1).at(-2.2, 0.3, 7.6, 0.5); adult.body.rotation.x = 0.5 * (1 - outT); }
        else if (n === 2) { kid.at(0.3, 0.3, 8.6); adult.at(-1.7, 0.3, 8.2, 0.5); }
        else if (n === 6) { kid.lie(1, -1).breathe(s, 9, 0.12).at(0.2, 0.3, 8.6, PI / 2); adult.sit(0.5).arms(0.2, 0.2, 0.8).at(-1.9, 0.3, 8.2, 0.6); }
        else { kid.sit(n >= 5 ? 1 : 0).arms(0.2, 0.2, 1.3).breathe(s, n >= 5 ? 10 : 7, 0.12).at(0.3, 0.3, 8.6); kid.body.rotation.x = n === 5 || n === 1 ? 0.18 * Math.max(0, Math.sin(s * 6)) : 0;
          adult.arms(0.2, n >= 7 ? 2.4 : 0.2, n >= 7 ? 0 : 0.5).at(-1.7, 0.3, 8.2, 0.5); if (n === 8) adult.sit(0.6); }
      }};
  },
  sand(x) {
    const {q} = x; x.land(x.col(0x9a8a62, {roughness: 1})); x.cy(3.4, 0.06, [0, 0.02, 0], x.col(0x7d6a48, {roughness: 0.35})); x.bx([14, 0.25, 9], [10.5, 0.12, 0], x.mats.grass);
    const river = x.mk(new THREE.PlaneGeometry(60, 14), x.clear(0x3d87a3, 0.75), [0, 0.05, -11]); river.rotation.x = -PI / 2;
    const tide = x.mk(new THREE.PlaneGeometry(60, 26), x.clear(0x3d87a3, 0.6), [0, 0.02, -4]); tide.rotation.x = -PI / 2;
    const a = x.P(0xb5543a), pack = x.bx([0.7, 0.9, 0.45], [0, 0, 0], x.col(0x3d5c3a));
    const pan = x.panel([4.6, 2.7, 1.5], 'WET SAND (CUTAWAY)', 3.4, 3.9), leg = x.cap(0.3, 1.5, [0, 0.1, 0.35], x.col(0x2b2f38), pan);
    const grains = Array.from({length: 60}, (_, i) => { const g = x.sp(0.11, [0, 0, 0.3], x.col(0xd3b678), pan); g.userData = {a: i * 2.4, r: 0.45 + (i % 6) * 0.2, y: -1.2 + (i % 10) * 0.22}; return g; });
    const drops = Array.from({length: 24}, (_, i) => { const g = x.sp(0.06, [0, 0, 0.42], x.glow(BLUE), pan); g.userData = {a: i * 1.7, r: 0.5 + (i % 5) * 0.22, y: -1.2 + (i % 8) * 0.28}; return g; });
    const t1 = x.bad('GRAINS LOCK TIGHT', [0, -1.6, 0.3], {parent: pan}), t2 = x.good('WATER SEEPS BACK IN', [0, -1.6, 0.3], {parent: pan});
    const up = x.ar([0.9, 0.4, 0], [0.9, 2.4, 0], GREEN, 0.12), t3 = x.good('YOU FLOAT IN IT', [0, 3.3, 0]), t4 = x.bad('TIDE COMING IN', [-3, 1.6, -2]);
    const yank = x.ar([-0.9, 0.3, 0], [-0.9, 2.6, 0], RED, 0.14), t5 = x.bad('PULL ≈ LIFTING A CAR', [0, 3.3, 0]), t6 = x.good('LEAN BACK · SMALL SLOW CIRCLES', [0, 3.1, 0]);
    return {focus: {a: a.g, pan: [4.6, 2.6, 1.5], spot: [0, 1.2, 0]},
      shots: ['m:spot', 'm:pan*1.2', 'c:spot*1.3', 'w:spot*0.8', 'c:spot*1.4', 'm:spot*0.9', 'm:pan*1.2', 'm:a*0.9', 'w:a*0.7'],
      update(s, n) {
        a.reset(); const tight = n === 1 ? q(1, 0.35, 0.9) : n === 6 ? 1 - q(6, 0.1, 0.7) : n >= 2 && n < 6 ? 1 : 0;
        x.show(n === 1 || n === 6 || n === 4, pan); leg.position.y = 0.1 + (n === 6 ? q(6, 0.5, 1) * 0.9 : 0) + (n === 4 ? Math.max(0, Math.sin(s * 9)) * 0.06 : 0);
        grains.forEach(g => { const r = g.userData.r * (1 - 0.45 * tight) + 0.34; g.position.set(Math.cos(g.userData.a) * r, g.userData.y + 0.04 * Math.sin(s * 2 + g.userData.a) * (1 - tight), 0.3); });
        drops.forEach(d => { d.visible = tight < 0.85; const r = d.userData.r + 0.3; d.position.set(Math.cos(d.userData.a + s * 0.4) * r, d.userData.y, 0.42); });
        x.show(n === 1 && tight > 0.6 || n === 4, t1); x.show(n === 6, t2); x.show(n === 2, up, t3); x.show(n === 3, t4, tide); tide.position.y = 0.03 + q(3) * 0.5;
        x.show(n === 4, yank, t5); x.show(n === 5, t6); x.show(n >= 5, pack); pack.position.set(-2.2, 0.45, 1.2);
        if (n === 0) a.arms(0.6 + 0.4 * Math.sin(s * 5)).at(-2 + q(0, 0, 0.3) * 2, -q(0, 0.3, 0.8) * 0.75, 0, PI / 2 * (1 - q(0, 0.3, 0.6)));
        else if (n <= 3) a.arms(0.7).at(0, n === 2 ? -1.15 + 0.08 * Math.sin(s * 2) : -0.75 - q(1) * 0.4, 0);
        else if (n === 4) a.arms(1.2 + 0.5 * Math.sin(s * 9)).at(0, -1.15 + Math.max(0, Math.sin(s * 9)) * 0.12, 0);
        else if (n === 5 || n === 6) { const t = n === 5 ? q(5, 0.2, 0.7) : 1; a.lie(0.72 * t, -1).arms(1.5 * t).at(0, -1.15 + t * 0.95 + (n === 6 ? q(6) * 0.2 : 0), 0, PI / 2); a.legL.rotation.x = 1.1 * t; a.legR.rotation.x = 1.1 * t - (n === 6 ? q(6) * 0.9 : 0) + Math.sin(s * 2.2) * 0.3; a.legR.rotation.z = Math.cos(s * 2.2) * 0.3; }
        else if (n === 7) { a.swim(s * 0.5, 0.7).at(0.5 + q(7) * 6.5, 0.05 - 0.4 * (1 - q(7, 0, 0.3)), 0, PI / 2); }
        else a.arms(0.2).at(8, 0.25, 0);
      }};
  },
  lightning(x) {
    const {q} = x; x.land(); trees(x.k, 7, [-26, 26, -26, -14]);
    const cloud = x.grp([0, 12, -4]); for (let i = 0; i < 12; i++) x.sp(1.9, [(i - 6) * 1.7, Math.sin(i) * 0.5, Math.cos(i * 2) * 1.5], x.col(0x59626c), cloud);
    x.cy(0.35, 5, [-6, 2.5, -2], x.mats.bark); x.sp(2.4, [-6, 6, -2], x.col(0x4d6b33, {roughness: 1}));
    x.bx([5.4, 3.6, 4.4], [9, 1.8, -4], x.mats.plaster); x.mk(new THREE.ConeGeometry(4.3, 1.8, 4), x.mats.teak, [9, 4.5, -4]).rotation.y = PI / 4; const door = x.bx([1.2, 2.5, 0.1], [9, 1.25, -1.75], x.mats.blue), win = x.bx([1.3, 1.1, 0.1], [7.3, 2.2, -1.76], x.glow(0xffc766)), inside = x.good('INSIDE · DOORS AND WINDOWS SHUT', [9, 4.2, -1]);
    x.bx([3.6, 1, 1.7], [3.5, 0.8, -6], x.col(0x8a2f2a)); x.bx([2, 0.75, 1.6], [3.5, 1.6, -6], x.col(0x2b3a48)); for (const px of [2.2, 4.8]) x.cy(0.38, 1.8, [px, 0.38, -6], x.col(0x1c1e20)).rotation.x = PI / 2;
    for (let i = 0; i < 7; i++) x.cy(0.07, 1.4, [-12 + i * 1.6, 0.7, 4], x.mats.steel); x.bx([10, 0.05, 0.05], [-7.2, 1.2, 4], x.mats.steel);
    const bolt = x.tb([[-6, 12, -2], [-5.2, 10, -2], [-6.6, 8.6, -2], [-6, 7.6, -2]], 0.1, x.glow(0xfff0a0)), flash = x.tb([[-5.7, 2.2, -2], [-4.8, 2.6, -1.6], [-4.2, 2, -1.3]], 0.06, x.glow(0xfff0a0));
    const far = x.tb([[-16, 12, -18], [-15, 8, -18], [-17, 4, -18], [-16, 0, -18]], 0.09, x.glow(0xfff0a0));
    const rings = [0, 1, 2].map(() => { const r = ring(x.k, 1, 0xffd23a); x.scene.add(r); return r; });
    const a = x.P(0xc05a2e), ghost = x.P(0, {ghost: true}), group = [x.P(0x3c7a55, {scale: 1.3}), x.P(0x7a4c8a, {scale: 1.3}), x.P(0x2f6f9a, {scale: 1.3})];
    const hair = Array.from({length: 7}, (_, i) => x.cy(0.012, 0.3, [Math.sin(i) * 0.09, 1.78, Math.cos(i * 2) * 0.09], x.col(0x3a2a1c), a.body));
    const charge = Array.from({length: 14}, () => x.sp(0.07, [0, 0, 0], x.glow(0xffd23a)));
    const t1 = x.bad('CHARGE BUILDING', [0, 3.6, 0]), t2 = x.bad('SIDE FLASH', [-4.4, 3.2, -1.2]), t3 = x.bad('GROUND CURRENT', [-6, 0.8, 1.6]), t4 = x.good('BUILDING OR HARD-TOP CAR', [7, 5.9, -1]);
    const t5 = x.bad('NO SAFE POSTURE OUTDOORS', [-2, 3.2, 1]), clock = x.clock([9, 6.5, -1.5], 0.7, 'WAIT 30 MIN'), t6 = x.tg('AWAY FROM TREES · WATER · FENCES', [0, 4.2, 2]);
    return {focus: {a: a.g, tree: [-5.4, 2.2, -2], base: [-6, 0, -1], house: [8.6, 2.2, -2], mid: [1, 1.2, 0]},
      shots: ['c:a*1.2', 'm:a', 'm:tree*1.15', 'w:base*0.8', 'm:a*1.1', 'w:mid', 'm:a*1.1', 'm:house*1.2', 'w:house*0.9'],
      update(s, n) {
        x.k.light(0.2, 0.75); a.reset(); ghost.reset(); cloud.children.forEach((c, i) => { c.material.emissive?.setHex(Math.sin(s * 13 + i) > 0.96 ? 0x666a70 : 0); });
        hair.forEach(h => { h.visible = n <= 1; h.scale.y = 0.3 + q(0) * 1.4; h.position.y = 1.7 + h.scale.y * 0.12; });
        charge.forEach((c, i) => { c.visible = n <= 1; c.position.set(Math.sin(i * 2.4) * 1.3, ((s * 0.8 + i * 0.21) % 1) * 3, Math.cos(i * 2.4) * 1.3); });
        x.show(n === 1, t1); const strike = (n === 2 || n === 3) && Math.sin(s * 5) > 0.2; x.show(strike, bolt); x.show(strike && n === 2, flash); x.show(n === 2, t2, ghost.g);
        ghost.arms(0.2).at(-4, 0, -1.2); rings.forEach((r, i) => { r.visible = n === 3; const t = (s * 0.5 + i / 3) % 1; r.position.set(-6, 0.06, -2); r.scale.setScalar(1 + t * 6); });
        x.show(n === 3, t3); x.show(n === 4, t4); x.show(n === 5, t6); x.show(n === 6, t5); x.show(n >= 7, clock, far); far.visible = n >= 7 && Math.sin(s * 3) > 0.7; clock.userData.set(q(7));
        group.forEach((g, i) => { g.reset(); g.g.visible = n === 5; g.walk(s).at(-4 + i * 0.6 + q(5) * (3 + i * 2.2), 0, 1 + (i - 1) * (0.5 + q(5) * 2.2), PI / 2); });
        door.rotation.y = n >= 7 ? 0 : -1.1; door.position.x = n >= 7 ? 9 : 8.55; win.material.emissiveIntensity = n >= 7 ? 1.4 : 0.1; inside.visible = n >= 7;
        if (n <= 3) a.arms(0.25).shiver(s, n === 1 ? 1 : 0).at(0, 0, 0);
        else if (n === 4) a.walk(s, 1.3, 10).at(q(4) * 7.5, 0, -0.4 * q(4), PI / 2);
        else if (n === 5) a.walk(s).at(7.5, 0, -0.4, PI / 2).g.visible = false;
        else if (n === 6) a.walk(s, 1.2, 9).at(3 + q(6) * 5.5, 0, -0.5, PI / 2);
        else a.g.visible = false;
      }};
  },
  wasp(x) {
    const {q} = x; x.land(); trees(x.k, 6, [-26, 26, -26, -14]);
    x.cy(0.3, 5, [-5.2, 2.5, -1], x.mats.bark); x.cy(0.1, 2.6, [-4.2, 3.6, -0.6], x.mats.bark).rotation.z = PI / 2.4; x.sp(2.2, [-5.2, 5.6, -1], x.col(0x4d6b33, {roughness: 1}));
    const nest = x.sp(0.6, [-3.4, 2.7, -0.4], x.col(0xb9aa8a, {roughness: 1})); nest.scale.y = 1.35;
    x.bx([5, 3.6, 4.4], [11, 1.8, -3], x.mats.plaster); x.mk(new THREE.ConeGeometry(4.2, 1.6, 4), x.mats.teak, [11, 4.4, -3]).rotation.y = PI / 4; const door = x.bx([1.3, 2.6, 0.1], [10, 1.3, -0.75], x.mats.teak);
    const pond = x.cy(3, 0.08, [-1, 0.03, 7], x.clear(0x2f86a8, 0.8)); for (let i = 0; i < 8; i++) x.sp(0.9, [1 + i * 1.1, 0.6, -2.4 - (i % 2) * 0.9], x.col(0x3f6a34, {roughness: 1}));
    const a = x.P(0x2f7a8c), ghost = x.P(0, {ghost: true}), mask = x.bx([0.24, 0.16, 0.2], [0, 1.52, 0.08], a.cloth, a.body);
    const bugs = Array.from({length: 34}, () => x.sp(0.075, [0, 0, 0], x.glow(0xf2c230))), scent = Array.from({length: 5}, () => x.sp(0.3, [0, 0, 0], x.clear(0xb06bd6, 0.28)));
    const big = x.grp([-9.5, 2.6, 3]); x.cap(0.28, 0.5, [0, 0, 0], x.col(0xf2c230), big).rotation.z = PI / 2; for (const px of [-0.2, 0.1]) x.cy(0.29, 0.1, [px, 0, 0], x.col(0x1c1e20), big).rotation.z = PI / 2;
    x.sp(0.2, [0.62, 0.05, 0], x.col(0x1c1e20), big); const sting = x.mk(new THREE.ConeGeometry(0.05, 0.4, 8), x.col(0x1c1e20), [-0.62, -0.12, 0], big); sting.rotation.z = -2.2;
    for (const pz of [-0.25, 0.25]) x.mk(new THREE.PlaneGeometry(0.9, 0.3), x.clear(0xdfe9ee, 0.5), [-0.1, 0.35, pz], big).rotation.x = pz * 3;
    x.cap(0.5, 3, [-9.5, 1.5, 3], x.col(0xd9a07a)).rotation.z = PI / 2; const welts = [-0.8, 0, 0.8].map(px => x.sp(0.13, [-9.5 + px, 2.0, 3.1], x.glow(RED)));
    const zone = ring(x.k, 5, RED); zone.position.set(-3.4, 0.08, -0.4); x.scene.add(zone); const run = x.ar([-2, 0.3, 1.4], [8.5, 0.3, 1.4], GREEN, 0.14);
    const t1 = x.bad('ALARM SCENT CALLS MORE', [0, 3.6, 0]), t2 = x.bad('THEY WAIT ABOVE THE WATER', [-1, 2.6, 7]), t3 = x.bad('STINGS AGAIN AND AGAIN', [-9.5, 3.8, 3]), t4 = x.tg('NEST DEFENCE ZONE', [-3.4, 0.9, 4.2]);
    const tap = x.cy(0.07, 1.2, [0, 0, 0], x.glow(BLUE)), call = x.call([8.5, 4, 1.2], 'TROUBLE BREATHING? CALL');
    return {focus: {a: a.g, pond: [-1, 0.8, 7], big: [-9.5, 2.3, 3], field: [2.5, 0, 0.5], door: [9.5, 1.4, 0.5]},
      shots: ['m:a', 'm:a', 'm:pond', 'c:big*1.3', 'm:a*1.1', 'm:door*1.1', [[2.5, 13, 17], [2.5, 0, 0]], 'm:a', 'm:a*1.2'],
      update(s, n) {
        a.reset(); ghost.reset(); const ax = n <= 3 ? -2.4 : n === 4 ? -2.4 + q(4) * 9 : n === 5 ? 6.6 + q(5, 0, 0.7) * 2.6 : n === 6 ? 9.2 : 8.4, az = n >= 7 ? 1.6 : 1.4;
        const follow = n <= 3 ? 1 : n === 4 ? 1 - 0.75 * q(4) : n === 5 ? 0.25 * (1 - q(5)) : 0, live = n === 2 ? 14 : Math.round(34 * (n <= 3 ? Math.min(1, 0.3 + q(0) * 2 + n) : follow + 0.25));
        const cx = n === 2 ? -1 : -3.4 + (ax + 3.4) * follow, cz = n === 2 ? 7 : -0.4 + (az + 0.4) * follow, cy = n === 2 ? 1 : 2.4 - 0.8 * follow;
        bugs.forEach((b, i) => { b.visible = i < live && n !== 3; const r = n === 2 ? 1.2 : 0.5 + (1 - follow) * 1.2 + (i % 5) * 0.14; b.position.set(cx + Math.sin(s * 6 + i * 1.7) * r, cy + Math.sin(s * 4.3 + i) * 0.7, cz + Math.cos(s * 5 + i * 1.3) * r); });
        scent.forEach((p, i) => { p.visible = n === 1; const t = (s * 0.4 + i / 5) % 1; p.position.set(ax + Math.sin(i * 2) * t * 1.6, 2.6 + t, az - 0.6 + Math.cos(i * 2) * t * 0.8); p.scale.setScalar(0.4 + t * 1.6); });
        x.show(n === 1, t1); x.show(n === 2, t2, ghost.g); ghost.arms(1.8).at(-1, -1.75 + 0.5 * Math.max(0, Math.sin(s * 2)), 7);
        x.show(n === 3, big, t3); big.position.y = 2.75 - Math.abs(Math.sin(s * 4)) * 0.45; welts.forEach((w, i) => { w.visible = n === 3 && q(3) > i * 0.3; });
        x.show(n === 6, zone, t4); x.show(n === 4 || n === 6, run); x.show(n >= 5 && n <= 6, mask); x.show(n === 7, tap); x.show(n >= 7, call);
        door.rotation.y = n === 5 ? -1.2 * (1 - q(5, 0.8, 1)) : n < 5 ? -1.2 : 0; door.position.x = 10 - Math.sin(-door.rotation.y) * 0.45; door.position.z = -0.75 + (1 - Math.cos(door.rotation.y)) * 0.65;
        if (n === 0) a.arms(0.4, 1.6 * q(0, 0, 0.3)).at(ax, 0, az);
        else if (n === 1) a.arms(1.6 + Math.sin(s * 14) * 0.9, 1.6 + Math.cos(s * 12) * 0.9).at(ax, 0, az);
        else if (n <= 3) a.arms(0.3).at(ax, 0, az);
        else if (n <= 5) { a.walk(s, 1.5, 12).at(ax, 0, az - (n === 5 ? q(5, 0.6, 1) * 2 : 0), PI / 2); if (n === 5) a.armR.rotation.set(-2.2, 0, -0.6); }
        else if (n === 6) a.g.visible = false;
        else { a.arms(0.2, 0.2, 1.2, 0).at(ax, 0, az); tap.position.set(ax - 0.42, 1.9, az + 0.9); }
      }};
  },
  dog(x) { return canine(x, 'dog'); }, coyote(x) { return canine(x, 'coyote'); },
  rain(x) {
    const {q} = x; x.land(); trees(x.k, 9, [-26, 26, -26, -12]); x.bx([60, 0.05, 2.4], [0, 0.03, 0.6], x.col(0x7a6a52, {roughness: 1}));
    x.bx([5.4, 0.2, 4.4], [7, 3.3, 0], x.mats.cedar).rotation.z = -0.12; for (const px of [4.6, 9.4]) for (const pz of [-1.9, 1.9]) x.cy(0.12, 3.3, [px, 1.65, pz], x.mats.teak); x.bx([5, 2.6, 0.15], [7, 1.3, -2.1], x.mats.cedar);
    const a = x.P(0x3b6f9e), helper = x.P(0xa8452f, {scale: 1.5}), hat = x.sp(0.17, [0, 1.66, 0], x.col(0xe0672c), a.body), blanket = x.cap(0.3, 0.5, [0, 1.05, 0], x.col(0xcfd6da, {metalness: 0.5, roughness: 0.3}), a.body);
    const core = x.sp(0.1, [0, 1.2, 0.22], x.glow(RED), a.body), warm = [[0, 1.42, 0.16], [0, 1.2, 0.24]].map(p => x.sp(0.09, p, x.glow(0xff8a2a), a.body));
    const heat = Array.from({length: 8}, (_, i) => x.sp(0.09, [0, 0, 0], x.glow(0xff8a2a))), wind = Array.from({length: 7}, () => x.ar([0, 0, 0], [2.2, 0, 0], 0x9fd4f2, 0.05));
    const wet = x.cap(0.3, 0.5, [5.2, 0.3, 1.4], x.col(0x27496b)); wet.rotation.z = PI / 2; const map = x.bx([0.4, 0.02, 0.3], [0, 0, 0], x.mats.white);
    const t1 = x.tg('50°F / 10°C · RAIN', [0, 3.5, 0.6]), t2 = x.bad('COOL + WET + WIND', [0, 3.5, 0.6]), t3 = x.bad('WET CLOTH PULLS HEAT OUT', [0, 3.4, 0.6]), t4 = x.bad('CORE TEMPERATURE FALLS', [0, 3.4, 0.6]);
    const signs = [x.bad('SHIVERING', [-1.6, 3.6, 1]), x.bad('CLUMSY HANDS', [1.5, 3.1, 1]), x.bad('SLURRED SPEECH', [-1.6, 2.6, 1]), x.bad('CONFUSION', [1.5, 2.1, 1])];
    const t5 = x.bad('SHIVERING STOPS = OUT OF FUEL', [0, 3.2, 0.6]), t6 = x.good('OUT OF WIND · DRY LAYERS · HAT', [7, 4.2, 1]), call = x.call([9, 3.6, 1.4], 'CONFUSED OR DROWSY? CALL');
    return {focus: {a: a.g}, shots: ['m:a', 'w:a*0.8', 'c:a', 'c:a', 'm:a*0.9', 'm:a*0.8', 'm:a', 'c:a*1.2', 'w:a*0.75'],
      update(s, n) {
        x.k.rain(n >= 6 ? 0.5 : 0.9, s); x.k.light(0.2, 0.65); a.reset(); helper.reset(); const dry = n >= 6 && (n > 6 || q(6) > 0.45);
        a.cloth.color.setHex(dry ? 0xe0672c : n >= 2 ? 0x27496b : 0x3b6f9e); x.show(dry, hat, wet); x.show(n >= 7, blanket, helper.g, call); x.show(n === 7, warm); warm.forEach(w => w.scale.setScalar(x.pulse(4, 0.3)));
        const ax = n === 0 ? -3 + q(0) * 3 : n < 6 ? 0 : n === 6 ? Math.min(q(6, 0, 0.4), 1) * 7 : 7;
        heat.forEach((h, i) => { h.visible = n === 2 || n === 3; const t = (s * 0.5 + i / 8) % 1, ang = i * 0.8; h.position.set(ax + Math.cos(ang) * (0.4 + t * 1.5) + (n === 3 ? t * 2 : 0), 1.7 + Math.sin(ang) * 0.5 + t * 0.4, 0.6 + 0.5); h.scale.setScalar(1.2 - t); });
        wind.forEach((w, i) => { w.visible = n === 1 || n === 3; w.position.set(-6 + ((s * 4 + i * 1.9) % 12), 0.8 + (i % 4) * 0.7, 1.2 + (i % 3) * 0.4); });
        x.show(n === 3, core); core.scale.setScalar(1.6 - q(3)); core.material.emissive.setHex(q(3) > 0.6 ? 0x3a9ad9 : RED); core.material.color.setHex(q(3) > 0.6 ? 0x3a9ad9 : RED);
        x.show(n === 0, t1); x.show(n === 1, t2); x.show(n === 2, t3); x.show(n === 3, t4); signs.forEach((t, i) => { t.visible = n === 4 && q(4) > i * 0.22; }); x.show(n === 5, t5); x.show(n === 6, t6);
        x.show(n === 4, map); map.position.set(0.9, Math.max(0.05, 1.5 - q(4, 0.3, 0.6) * 1.5), 1.2);
        if (n === 0) a.walk(s, 0.6, 5).shiver(s).at(ax, 0, 0.6, PI / 2);
        else if (n <= 3) a.arms(0.15, 0.15, 0.9).shiver(s, 1.3).at(0, 0, 0.6);
        else if (n === 4) { a.arms(0.5, 0.2, 0.6).shiver(s, 2).at(Math.sin(s * 1.6) * 0.5, 0, 0.6); a.body.rotation.z += Math.sin(s * 1.6) * 0.16; }
        else if (n === 5) { a.sit(q(5, 0, 0.4)).arms(0.1, 0.1, 0.3).at(0, 0, 0.6); a.body.rotation.x = 0.35 * q(5, 0.2, 0.6); }
        else if (n === 6) { q(6) < 0.4 ? a.walk(s, 0.8, 6).at(ax, 0, 0.6 - q(6, 0, 0.4) * 0.6, PI / 2) : a.arms(0.3, 0.3, 0.5).at(7, 0, 0); }
        else { a.sit(1).arms(0.2, 0.2, 0.7).at(7, 0, 0); helper.arms(0.3, 0.3, 1.1).at(8.3, 0, 0.5, -0.9); }
      }};
  },
  tick(x) {
    const {q} = x; x.land(x.col(0x7f9a66, {roughness: 1})); const skin = x.col(0xd9a07a);
    x.cap(1.3, 9, [0, -0.5, 0], skin).rotation.z = PI / 2;
    const tk = x.grp([0, 0.8, 0]); const body = x.sp(0.34, [0, 0.16, 0], x.col(0x5a3a22), tk); body.scale.set(1, 0.6, 1.25); x.sp(0.13, [0, 0.0, 0.34], x.col(0x1c1e20), tk);
    for (let i = 0; i < 8; i++) { const sd = i < 4 ? -1 : 1, j = i % 4; x.tb([[sd * 0.2, 0.14, 0.2 - j * 0.14], [sd * 0.5, 0.2, 0.3 - j * 0.2], [sd * 0.62, 0.0, 0.36 - j * 0.24]], 0.025, 0x2a1a10, tk); }
    const tw = x.grp([0, 0.8, 0]); const prongs = [-1, 1].map(sd => { const p = x.grp([0, 0, 0], tw); x.bx([0.07, 2.6, 0.16], [0, 1.3, 0], x.mats.steel, p); p.userData.sd = sd; return p; });
    const match = x.grp([2.2, 1.6, 0.6]); x.cy(0.05, 1.6, [0, 0, 0], x.mats.cedar, match).rotation.z = 1.1; const fl = fire(x.k, 5, 0.5); fl.group.position.set(-0.75, 0.3, 0); match.add(fl.group);
    const jar = x.cy(0.4, 0.7, [-2.4, 1.2, 0.9], x.col(0xe9dfb8)); const badT = x.bad('NO HEAT · NO JELLY · NO POLISH', [0, 3.2, 0]), noA = x.no([2.2, 2.5, 0.6], 0.6), noB = x.no([-2.4, 2.1, 0.9], 0.6);
    x.bx([5, 0.2, 2.4], [8, 1.2, 0], x.mats.white); const trio = [[-1.5, 0x5a3a22, 0.7], [0, 0x8a2f2a, 1], [1.5, 0x2b2f38, 1.3]].map(([px, c, sc]) => { const g = x.grp([px + 8, 1.5, 0.3]); const b = x.sp(0.34 * sc, [0, 0, 0], x.col(c), g); b.scale.set(1, 0.6, 1.25); x.sp(0.13 * sc, [0, -0.1, 0.36 * sc], x.col(0x1c1e20), g); return g; });
    const tt = [x.tg('RISK DEPENDS ON SPECIES', [8, 3.6, 0]), x.tg('WHERE YOU ARE', [8, 3.1, 0]), x.tg('TIME ATTACHED', [8, 2.6, 0])];
    const clock = x.clock([1.9, 2.5, 0.4], 0.7, 'SOONER IS SAFER'), up = x.ar([1, 1, 0], [1, 3, 0], GREEN, 0.1), t1 = x.good('GRIP AT THE SKIN · PULL STRAIGHT UP', [0, 4.3, 0]);
    const pad = x.bx([0.9, 0.16, 0.9], [0, 0.95, 0], x.mats.white), t2 = x.good('CLEAN THE BITE', [0, 2.3, 0.4]), t3 = x.bad('NO TWIST · NO SQUEEZE', [0, 3.9, 0]);
    const rash = ring(x.k, 1, RED); x.scene.add(rash); rash.position.set(0, 0.82, 0); const signs = [x.bad('SPREADING RASH', [-1.9, 2.6, 0.4]), x.bad('FEVER · ACHES', [1.9, 2.1, 0.4]), x.bad('UNUSUAL TIREDNESS', [0, 3.2, 0.4])];
    const call = x.call([0, 2.9, 0.6], 'TELL A CLINICIAN ABOUT THE BITE'), bag = x.bx([1.4, 0.9, 0.5], [0, 2.2, 0], x.clear(0xdfe9ee, 0.35)), t4 = x.good('REMOVE IT EARLY', [0, 3.5, 0]);
    return {focus: {tick: [0, 1.1, 0], up: [0, 1.8, 0], trio: [8, 1.9, 0]},
      shots: ['m:tick*0.8', 'c:up*1.1', 'm:trio', 'c:up', 'x:tick*1.5', 'c:up*1.15', 'c:up', 'c:up*1.2', 'c:up*1.1'],
      update(s, n) {
        const pull = n === 4 ? q(4, 0.45, 0.95) : n >= 5 ? 1 : 0, grip = n === 4 ? q(4, 0.05, 0.4) : n === 5 || n === 8 ? 1 : 0;
        tk.position.set(0, 0.78 + pull * 1.5, 0); tk.rotation.x = -PI / 2 + 0.25; tk.visible = n !== 6; tk.children.forEach((c, i) => { if (i > 1) c.rotation.y = pull < 1 && n !== 4 ? Math.sin(s * 5 + i) * 0.05 : 0; });
        x.show(n === 4 || n === 5 || n === 8, tw); tw.position.set(0, 0.86 + pull * 1.5, 0); prongs.forEach(p => { p.rotation.z = -p.userData.sd * (0.12 + 0.2 * (1 - grip)); p.position.x = p.userData.sd * 0.04; });
        x.show(n === 1, match, jar, badT, noA, noB); fl.update(s, n === 1 ? 1 : 0); match.position.x = 2.2 - q(1) * 0.9;
        x.show(n === 2, trio, tt); x.show(n === 3, clock); clock.userData.set(q(3) * 2); x.show(n === 4, up, t1); x.show(n === 5, t2, t3, pad); pad.position.x = Math.sin(s * 5) * 0.35;
        x.show(n === 6, rash, signs); rash.scale.setScalar(0.3 + q(6) * 1.2); signs.forEach((t, i) => { t.visible = n === 6 && q(6) > i * 0.28; }); x.show(n === 7, call); x.show(n >= 7, bag); x.show(n === 8, t4);
        if (n >= 7) { tk.position.set(0, 2.2, 0); tw.visible = false; }
      }};
  },
};

function canine(x, kind) {
  const {q} = x, dog = kind === 'dog'; x.land(dog ? x.mats.grass : x.col(0x5f6a52, {roughness: 1})); trees(x.k, 6, [-26, 26, -26, -14]);
  x.bx([60, 0.08, 3.4], [0, 0.04, 0.3], x.col(dog ? 0x8f8a80 : 0x9a968c, {roughness: 1}));
  const an = beast(x, dog ? 0x806047 : 0x9b8b70, dog ? 1.15 : 1.05), a = x.P(0x2f7a5c), ghost = x.P(0, {ghost: true}), ghost2 = x.P(0, {ghost: true});
  const bag = x.bx([0.5, 0.75, 0.3], [0, 0, 0], x.col(0x8a2f2a)), stream = x.cy(0.07, 1.4, [0, 0, 0], x.glow(BLUE));
  const child = x.P(0xe0a92a, {scale: 0.8}), pet = beast(x, 0xd9c9a8, 0.45), leash = x.cy(0.02, 1.6, [0, 0, 0], x.col(0x1c1e20)); leash.rotation.z = PI / 2.6;
  const rings = [0, 1, 2].map(() => x.mk(new THREE.TorusGeometry(0.5, 0.03, 8, 30), x.glow(0xffd23a))), can = x.cy(0.09, 0.26, [0, 0, 0], x.mats.steel);
  x.bx([5, 3.4, 4], [9, 1.7, -5], x.mats.plaster); const bin = x.cy(0.6, 1.5, [5, 0.75, -2.4], x.col(0x3d5c3a)), lid = x.cy(0.66, 0.12, [5, 1.56, -2.4], x.col(0x2b3a2b)), bowl = x.cy(0.4, 0.22, [6.8, 0.11, -2.2], x.col(0xc7372b), undefined, 0.3);
  const an2 = beast(x, 0x9b8b70, 1.05), route = x.ar([-5, 0.3, 1.6], [-10, 0.3, 1.6], GREEN, 0.16);
  const T = dog ? [x.bad('RUNNING TRIGGERS THE CHASE', [3, 3.6, 0.3]), x.bad('NO SCREAMING · NO FLAILING', [0, 3.6, 0.3]), x.good('SIDE-ON · ARMS IN · NO STARE', [0, 3.6, 0.3]), x.good('BAG BETWEEN YOU AND TEETH', [-0.6, 3.6, 0.3]), x.good('CURL UP · COVER NECK AND EARS', [0, 2.4, 0.3]), x.good('SOAP + RUNNING WATER · THEN CARE', [0, 3.7, 0.3])]
    : [x.bad('RUNNING OR CROUCHING INVITES IT', [3, 3.6, 0.3]), x.bad('FOOD NEAR HOMES', [5.6, 2.9, -2]), x.good('BIG AND LOUD', [2, 4.3, 0.3]), x.good('LEAVE IT A WAY OUT', [-9, 1.6, 0]), x.good('PICK UP KIDS AND SMALL PETS', [3, 3.9, 0.3]), x.bad('NEVER FEED · REPORT AGGRESSION', [5.8, 3.2, -2])];
  const noFood = x.no([6.8, 1.1, -2.2], 0.6), okLid = x.yes([5, 2.5, -2.4], 0.6);
  return {focus: {a: a.g, an: an, mid: dog ? [-1.8, 1.2, 0.3] : [-0.4, 1.2, 0.3], ghost: ghost.g, bin: [5.4, 1.1, -2], away: [-5, 0, 0], low: [-0.4, 0.6, 0.3], pair: () => [(an.position.x + a.g.position.x) / 2, 1.3, 0.3]},
    shots: dog ? ['w:mid', 'm:ghost', 'm:pair', 'm:a', 'w:pair*0.8', 'm:pair', 'w:low*0.8', 'm:a', 'w:mid'] : ['w:mid*1.1', 'w:mid*1.1', 'm:bin', 'm:a*1.25', 'w:mid*1.1', 'w:mid*1.25', 'm:a', 'm:bin', 'w:mid*1.1'],
    update(s, n) {
      if (!dog) x.k.light(0.5); a.reset(); ghost.reset(); ghost2.reset(); child.reset(); an.rotation.y = 0; an.position.y = 0; an.userData.run(s, 0); an2.visible = !dog && n === 2;
      an2.position.set(4, 0, -1.2); an2.rotation.y = -0.6; x.show(!dog && (n === 2 || n === 7), bin, bowl); x.show(!dog && n !== 7, lid); lid.position.set(n === 2 ? 5.9 : 5, n === 2 ? 0.1 : 1.56, -2.4); x.show(!dog && n === 7, noFood, okLid);
      T.forEach(t => { t.visible = false; }); x.show(false, bag, stream, child.g, pet, leash, rings, can, route, ghost.g, ghost2.g);
      const face = -PI / 2;
      if (dog) {
        if (n === 0) { an.position.x = -9.5 + q(0) * 5; an.userData.run(s, 1); a.arms(0.2).at(0, 0, 0.3, face); }
        else if (n === 1) { ghost.g.visible = true; ghost.walk(s, 1.5, 12).at(1 + q(1) * 5, 0, 0.3, PI / 2); an.position.x = -5 + q(1) * 9.5; an.userData.run(s, 1.3); a.arms(0.2).at(0, 0, 0.3, face).g.visible = false; T[0].visible = true; }
        else if (n === 2) { a.arms(2 + Math.sin(s * 11), 2 + Math.cos(s * 9)).at(0, 0, 0.3, face); an.position.set(-3, Math.abs(Math.sin(s * 7)) * 0.5, 0.3); an.userData.run(s, 0.8); T[1].visible = true; }
        else if (n === 3) { a.arms(0.08).at(0, 0, 0.3, 0); a.head.position.x = 0.03; an.position.x = -4 + q(3, 0, 0.5) * 1.2; an.userData.run(s, 1 - q(3, 0, 0.5)); T[2].visible = true; }
        else if (n === 4) { a.arms(0.08).walk(s, 0.35, 3).at(q(4, 0.3, 1) * 3, 0, 0.3, 0); an.position.x = -2.8 - q(4, 0.2, 1) * 2; an.rotation.y = PI * q(4, 0.2, 0.5); }
        else if (n === 5) { a.arms(0.1, 0.1, 1.4).at(0, 0, 0.3, face); an.position.x = -4.6 + q(5, 0, 0.35) * 2.6 - Math.sin(q(5, 0.4, 1) * PI * 3) * 0.25; an.userData.run(s, 0.6); bag.visible = true; bag.position.set(-1.05, 1.9, 0.3); T[3].visible = true; }
        else if (n === 6) { a.lie(1, 1).arms(0.3, 0.3, 2.9).at(0, 0, 0.3, PI / 2); a.legL.rotation.x = a.legR.rotation.x = -2; an.position.x = -2.4 + Math.sin(s * 3) * 0.2; an.userData.run(s, 0.3); T[4].visible = true; }
        else if (n === 7) { a.arms(0.2, 0.2, 1.3, 0).at(0, 0, 0.3, 0); stream.visible = true; stream.position.set(-0.42, 1.85, 1.2); an.position.x = -40; T[5].visible = true; }
        else { a.arms(0.08).at(0, 0, 0.3, 0); an.position.x = -4 - q(8) * 5; an.rotation.y = PI; an.userData.run(s, 0.5); }
      } else {
        const cx = n <= 3 ? -3.6 : n === 4 ? -3.6 - q(4) * 3 : n === 5 ? -6.6 - q(5) * 4 : n === 6 ? -5 : -7; an.position.x = cx; if (n === 4 || n === 5) { an.rotation.y = PI; an.userData.run(s, 1); }
        if (n === 0) a.arms(0.2).at(1.5, 0, 0.3, face);
        else if (n === 1) { a.g.visible = false; x.show(true, ghost.g, ghost2.g); ghost.walk(s, 1.5, 12).at(1.5 + q(1) * 3, 0, 0.3, PI / 2); ghost2.sit(0.8).at(0.6, 0, 1.4, face); an.position.x = -3.6 + q(1) * 2; an.userData.run(s, 0.8); T[0].visible = true; }
        else if (n === 2) { a.arms(0.2).at(2, 0, 0.3, face); T[1].visible = true; }
        else if (n === 3) { a.arms(0.3 + q(3, 0, 0.4) * 2.4).at(2 - q(3, 0.4, 1) * 0.8, 0, 0.3, face); T[2].visible = true; }
        else if (n === 4) { a.arms(2.5 + Math.sin(s * 9) * 0.5, 2.5 + Math.cos(s * 9) * 0.5).at(1.2, 0, 0.3, face); x.show(true, rings, can); can.position.set(1.2, 4.3 + Math.sin(s * 20) * 0.08, 0.9);
          rings.forEach((r, i) => { const t = (s * 0.8 + i / 3) % 1; r.position.set(0.6 - t * 2.5, 2.5, 0.3); r.rotation.y = PI / 2; r.scale.setScalar(0.6 + t * 2.4); }); }
        else if (n === 5) { a.arms(2.2).at(1.2, 0, 0.3, face); route.visible = true; T[3].visible = true; }
        else if (n === 6) { a.arms(0.2, 0.9, 0.2, 0.9).walk(s, 0.3, 3).at(2 + q(6, 0.4, 1) * 2.5, 0, 0.3, face); x.show(true, child.g, pet, leash); child.sit(0.6).at(a.g.position.x + 0.1, 1.15, 0.85, face); pet.position.set(a.g.position.x + 0.2, 0, 1.6); pet.rotation.y = PI; leash.position.set(a.g.position.x + 0.3, 1.1, 1.3); leash.rotation.set(0.9, 0, 0); T[4].visible = true; }
        else if (n === 7) { a.arms(0.2).at(3, 0, 0.3, face); T[5].visible = true; }
        else { a.arms(2.4).at(1.5, 0, 0.3, face); an.position.x = -4.5 - q(8) * 3; an.rotation.y = PI; an.userData.run(s, 0.8); }
      }
    }};
}

export function outdoor(c) { run(c, {...A, ...B}); }
