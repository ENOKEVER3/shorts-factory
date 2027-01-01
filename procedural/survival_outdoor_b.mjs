// Second half of the outdoor survival batch (stories 30-40); see survival_outdoor.mjs.
import {THREE, PI, RED, GREEN, BLUE, AMBER} from './survival_stage.mjs';
import {fire, smoke, trees, ring} from './props.mjs';

export const B = {
  snake(x) {
    const {q} = x; x.land(); trees(x.k, 8, [-26, 26, -26, -12]); x.bx([60, 0.06, 3], [0, 0.03, 0.4], x.col(0x8a7558, {roughness: 1}));
    for (let i = 0; i < 9; i++) x.mk(new THREE.DodecahedronGeometry(0.35 + (i % 3) * 0.15, 0), x.mats.stone, [-7 + i * 1.7, 0.2, -1.6 - (i % 2) * 0.5]);
    const sn = x.grp([-2.2, 0, 0.3]), skin = x.col(0x9c8353); for (let i = 0; i < 3; i++) x.mk(new THREE.TorusGeometry(0.75 - i * 0.2, 0.16, 12, 36).rotateX(PI / 2), skin, [0, 0.16 + i * 0.26, 0], sn);
    const neck = x.grp([0, 0.75, 0], sn); x.cap(0.13, 0.9, [0.3, 0.35, 0], skin, neck).rotation.z = -0.7; const head = x.sp(0.2, [0.75, 0.7, 0], x.col(0x806642), neck); head.scale.set(1.4, 0.8, 1);
    const rattle = x.cap(0.07, 0.4, [-0.7, 0.5, 0.4], x.col(0xd9c79a), sn); const reach = ring(x.k, 1.9, RED); reach.position.set(-2.2, 0.08, 0.3); x.scene.add(reach);
    const a = x.P(0x4a7a3c), ghost = x.P(0, {ghost: true}), v = x.P(0x8a5a9a), helper = x.P(0x2f6f9a);
    const bite = x.sp(0.05, [0, -0.5, 0.07], x.glow(RED), v.armL), watch = x.mk(new THREE.TorusGeometry(0.085, 0.03, 8, 20).rotateX(PI / 2), x.col(AMBER), [0, 0, 0]);
    const back = x.ar([0.6, 0.3, 1.4], [5.5, 0.3, 1.4], GREEN, 0.14), clock = x.clock([8.6, 3.6, 0.6], 0.6, 'NOTE THE TIME'), call = x.call([6, 3.8, 0.6]);
    const icons = x.grp([7, 3.1, 1]); x.bx([0.9, 0.08, 0.2], [-1.6, 0, 0], x.mats.steel, icons).rotation.z = 0.5; x.bx([0.45, 0.45, 0.45], [0, 0, 0], x.clear(0xbfe6f5, 0.8), icons); x.mk(new THREE.TorusGeometry(0.28, 0.07, 8, 24), x.col(0x1c1e20), [1.6, 0, 0], icons);
    const nos = [-1.6, 0, 1.6].map(px => x.no([px + 0.45, 0.5, 0.3], 0.4, icons)); x.tags.splice(-3, 3); x.tags.push(icons); icons.scale.setScalar(1.5); const t7 = x.bad('NO CUTTING · SUCKING · ICE · TOURNIQUET', [7, 4.6, 1]);
    const amb = x.grp([20, 0, -3]); x.bx([4.2, 2, 2], [0, 1.4, 0], x.mats.white, amb); x.bx([1.2, 1.3, 1.9], [2.6, 1.05, 0], x.mats.white, amb); x.bx([1.2, 0.3, 0.06], [0, 1.6, 1.02], x.col(RED), amb); x.bx([0.3, 1.2, 0.06], [0, 1.6, 1.02], x.col(RED), amb); for (const px of [-1.3, 2.3]) x.cy(0.4, 2.1, [px, 0.4, 0], x.col(0x1c1e20), amb).rotation.x = PI / 2;
    const t1 = x.bad('SUDDEN MOVES GET PEOPLE BITTEN', [-1, 3.6, 0.4]), t2 = x.tg('IT DEFENDS · IT DOES NOT HUNT YOU', [-2.2, 2.6, 0.3]), t3 = x.bad('STRIKE RANGE: ⅓–½ BODY LENGTH', [-2.2, 0.8, 3]), t4 = x.good('STILL · RINGS OFF · CALL', [7, 4.6, 0.6]), t5 = x.good('ANTIVENOM IN HOSPITAL', [7, 4.4, 0.6]);
    return {focus: {a: a.g, sn: [-2, 0.7, 0.3], near: [-1, 1, 0.3], v: v.g, icons: [7, 2.6, 1]},
      shots: ['m:near*0.85', 'm:near', 'c:sn*1.2', 't:sn*0.75', 'm:a', 'm:v*0.85', 'm:v*0.85', 'm:icons*0.8', 'w:v*0.9'],
      update(s, n) {
        a.reset(); ghost.reset(); v.reset(); helper.reset(); rattle.rotation.z = Math.sin(s * 40) * 0.25; const strike = n === 1 ? Math.max(0, Math.sin(s * 3.2)) : 0;
        neck.rotation.z = -strike * 0.7; neck.position.x = strike * 0.6; neck.rotation.y = Math.sin(s * 1.5) * 0.25; reach.visible = n === 3; t3.visible = n === 3; t1.visible = n === 1; t2.visible = n === 2;
        x.show(n === 1, ghost.g); ghost.arms(1.6 + Math.sin(s * 9)).at(0.2, Math.abs(Math.sin(s * 6)) * 0.5, 0.3, -PI / 2);
        x.show(n === 4, back); x.show(n >= 5, v.g, helper.g); x.show(n === 5, watch, t4); x.show(n === 5 || n === 8, call); x.show(n === 6, clock); clock.userData.set(q(6)); x.show(n === 7, icons, t7); x.show(n === 8, amb, t5); amb.position.x = 22 - q(8, 0, 0.7) * 12;
        watch.position.set(6.55 + q(5, 0.3, 0.8) * 1.2, 0.95 + q(5, 0.3, 0.8) * 0.6, 1.45);
        if (n <= 3) a.arms(0.15).at(0, 0, 0.3, -PI / 2).g.visible = n !== 1; else if (n === 4) a.arms(0.15).walk(s, 0.35 * (q(4) > 0.35), 3).at(q(4, 0.35, 1) * 5, 0, 0.3, -PI / 2); else a.g.visible = false;
        v.sit(1).arms(0.5, 0.2, 0.9, 0.2).breathe(s, 2).at(7, 0, 0.6, 0); if (n >= 6) { v.legL.rotation.x = -PI / 2; v.armL.rotation.set(-0.6, 0, -0.5); }
        helper.sit(0.5).arms(0.2, 0.2, 1.1).at(5.6, 0, 1.1, 0.9);
      }};
  },
  ice(x) {
    const {q} = x; x.sea({color: 0x1d4f66, opacity: 0.8}); const ice = x.col(0xd8eef3, {roughness: 0.35});
    for (const [sz, p] of [[[60, 0.3, 28], [0, 0.12, -15.6]], [[60, 0.3, 28], [0, 0.12, 15.6]], [[28.4, 0.3, 3.2], [-15.8, 0.12, 0]], [[28.4, 0.3, 3.2], [15.8, 0.12, 0]]]) x.bx(sz, p, ice);
    for (let i = 0; i < 6; i++) x.tb([[1.6, 0.29, 1.6], [2.4 + i * 0.5, 0.29, 2 + i * 0.5], [3.6 + i * 0.8, 0.29, 2.2 + i * 0.9]], 0.025, 0x446c7c);
    for (let i = 0; i < 7; i++) x.cy(0.16, 0.02, [(i % 2 ? 0.25 : -0.25), 0.285, 2.6 + i * 1.1], x.col(0x9fbfc9));
    const chunk = x.bx([1, 0.3, 0.7], [0, 0.12, -1.75], ice), way = x.ar([0, 0.5, 2], [0, 0.5, 8], GREEN, 0.16), a = x.P(0xb5382c), bar = x.bx([2, 0.25, 0.1], [0, 3.6, 0], x.glow(GREEN));
    const t1 = x.good('HOLD THE EDGE · SLOW YOUR BREATH', [0, 2.6, 0]), t2 = x.bad('NO RELIABLE COUNTDOWN', [0, 3.1, 0]), t3 = x.bad('EDGE BREAKS · LEGS HANG DOWN', [0, 2.8, 0]), t4 = x.good('THAT ICE HELD YOU', [0, 1.4, 5]);
    const t5 = x.good('KICK LEVEL · SLIDE LIKE A SEAL', [0, 2.4, 2]), t6 = x.good('ROLL · THEN CRAWL', [0, 2, 5]), t7 = x.good('ARMS ON THE ICE · CALL FOR HELP', [0, 2.6, 0]);
    return {focus: {a: a.g, hole: [0, 0.5, 0], edge: () => [a.g.position.x, a.g.position.y + 2.2, a.g.position.z]},
      shots: ['m:hole', 'c:edge*1.2', 'c:edge*1.2', 's:edge*0.75', 't:hole*1.1', 's:edge*1.15', 'm:edge*0.9', 'c:edge*1.2', 'w:edge*0.75'],
      update(s, n) {
        a.reset(); x.show(n === 1, t1); x.show(n === 2, t2, bar); bar.scale.x = 1 - 0.6 * q(2); x.show(n === 3, t3); x.show(n === 4, t4, way); x.show(n === 5, t5); x.show(n === 6, t6); x.show(n === 7, t7);
        chunk.position.y = n === 3 ? 0.12 - q(3, 0.4, 0.8) * 1.2 : n > 3 ? -5 : 0.12; chunk.rotation.x = n === 3 ? q(3, 0.4, 0.8) * 1.2 : 0;
        if (n === 0) { const t = q(0, 0.15, 0.4); a.arms(0.3 + t * 1.6).at(0, 0.27 - t * 2.05, -0.3, PI); }
        else if (n === 1 || n === 2) a.arms(0.5, 0.5, 1.5).breathe(s, n === 1 ? 10 - q(1) * 7 : 3, 0.1).at(0, -1.78, -0.75, PI);
        else if (n === 3) a.arms(0.5, 0.5, 1.5).at(0, -1.78 + Math.sin(q(3, 0, 0.8) * PI) * 0.8, -0.75, PI);
        else if (n === 4) a.arms(0.5, 0.5, 1.5).at(0, -1.78, -0.75 + q(4, 0.2, 0.7) * 1.5, PI * (1 - q(4, 0.2, 0.7)));
        else if (n === 5) { const t = q(5, 0.25, 0.6), u = q(5, 0.6, 1); a.lie(t, 1).at(0, -1.78 + t * 1.75 + u * 0.25, 0.75 + u * 2.4); a.armL.rotation.x = a.armR.rotation.x = 1.5 + t * 1.6; a.legL.rotation.x = Math.sin(s * 12) * 0.45 * t; a.legR.rotation.x = -Math.sin(s * 12) * 0.45 * t; }
        else if (n === 6) { const t = q(6, 0, 0.55); a.lie(1, 1).at(0, 0.22, 3.2 + t * 2 + q(6, 0.55, 1) * 2); a.body.rotation.z = t * PI * 4; if (t >= 1) a.swim(s * 0.5, 0.6); }
        else if (n === 7) a.arms(0.4, 0.4, 1.5).wave(s).at(0, -1.78, 0.75, 0);
        else a.swim(s * 0.5, 0.6).at(0, 0.22, 7.2 + q(8) * 2);
      }};
  },
  dam(x) {
    const {q} = x; x.bx([80, 0.4, 30], [0, -2.6, -8], x.col(0x6f6a5c, {roughness: 1})); x.bx([80, 5, 12], [0, 0, 11], x.mats.grass); x.bx([80, 5, 10], [0, 0, -22], x.mats.grass); trees(x.k, 7, [-26, 26, -30, -22], () => 2.5);
    x.bx([1.6, 3.6, 22], [0, -0.8, -6], x.mats.concrete); const wm = x.clear(0x2f86a8, 0.72);
    const upW = x.bx([40, 3.9, 22], [-20.8, -0.5, -6], wm), dnW = x.bx([40, 2.4, 22], [20.8, -1.25, -6], wm); upW.castShadow = dnW.castShadow = false;
    const sheet = x.mk(new THREE.CylinderGeometry(1.1, 1.1, 22, 20, 1, true, 0, PI / 2), x.clear(0xcfe8f2, 0.8), [0.2, 0.35, -6]); sheet.rotation.x = PI / 2;
    const loop = x.grp([2.6, -0.9, 5.05]); for (let i = 0; i < 8; i++) { const a0 = i / 8 * PI * 2, a1 = a0 - 0.6; x.ar([Math.cos(a0) * 1.4, Math.sin(a0) * 1.0, 0], [Math.cos(a1) * 1.4, Math.sin(a1) * 1.0, 0], RED, 0.07, loop); }
    const dummy = x.P(0xe0672c, {scale: 0.55}), jacket = x.cap(0.3, 0.4, [0, 0, 0], x.col(0xf06a1c)), bubbles = Array.from({length: 40}, () => x.sp(0.08, [0, 0, 0], x.mats.foam));
    const kayak = x.grp(); x.cap(0.3, 2.6, [0, 0, 0], x.col(0xe0a92a), kayak).rotation.z = PI / 2; const pad = x.P(0x2f6f9a, {scale: 0.9}); kayak.add(pad.g); pad.g.position.set(0, -0.5, 0);
    const carrier = x.P(0x2f6f9a), carried = x.cap(0.3, 2.6, [0, 0, 0], x.col(0xe0a92a)); carried.rotation.z = PI / 2; const land = x.ar([-7, 2.9, 7], [7, 2.9, 7], GREEN, 0.16);
    const rescuer = x.P(0x8a2f2a), rope = x.tb([[2.2, 4, 6.2], [2.5, 3.4, 5.4], [2.8, 0.2, 4.6]], 0.04, 0xf2e7c9), ghost = x.P(0, {ghost: true});
    const t1 = x.tg('LOW-HEAD DAM', [0, 2.6, 2]), t2 = x.bad('"THE DROWNING MACHINE"', [0, 2, 2]), t3 = x.bad('WATER CURLS BACK UPSTREAM', [2.6, 1.3, 5.2]), t4 = x.bad('DOWN · UP · BACK · AGAIN', [2.6, 1.3, 5.2]), t5 = x.bad('AIR-FILLED WATER: LESS LIFT', [2.8, 1.5, 5.2]);
    const t6 = x.bad('THE DROP IS HIDDEN', [-1, 3.6, -6]), t7 = x.good('CARRY AROUND ON LAND', [0, 5.8, 7]), t8 = x.good('THROW A ROPE · CALL', [2, 6.3, 6.4]), no = x.no([4.4, 3.4, 6], 0.8);
    return {focus: {dam: [0.5, 0.2, 3], roll: [2.6, -0.6, 5.05], bank: carrier.g, rescue: [2.6, 2.6, 5.6]},
      shots: [[[8, 14, 21], [0, 0, -3]], [[6, 12, 18], [0, 0.4, -1]], 'c:roll*1.3', 'c:roll*1.2', 'x:roll*1.9', [[-12, 2.3, -6], [4, 0.6, -6]], 'm:bank', [[9, 8.5, 16.5], [2.6, 2.8, 5.8]], [[8, 14, 21], [0, 0, -3]]],
      update(s, n) {
        dummy.reset(); carrier.reset(); rescuer.reset(); ghost.reset(); pad.reset(); loop.rotation.z = 0; loop.children.forEach((c, i) => { c.visible = n >= 2 && n <= 4 || n === 7; });
        const ang = -s * 1.6, lx = 2.6 + Math.cos(ang) * 1.4, ly = -0.9 + Math.sin(ang) * 1.0;
        x.show(n === 3 || n === 7, dummy.g); dummy.arms(2).at(lx, ly - 0.4, 5.05); dummy.g.rotation.z = ang; x.show(n === 4, jacket, t5); jacket.position.set(lx, Math.min(ly, 0), 5.05); jacket.rotation.z = ang;
        bubbles.forEach((b, i) => { b.visible = n >= 2; b.position.set(1.2 + (i % 8) * 0.42, -2.2 + ((s * (0.5 + (i % 5) * 0.12) + i * 0.17) % 1) * 2.2, 5 - (i % 5) * 0.5); });
        x.show(n <= 1 || n === 5 || n === 8, kayak); pad.sit(1).arms(0.3, 0.3, 1 + Math.sin(s * 4) * 0.4, 1 - Math.sin(s * 4) * 0.4); pad.g.rotation.y = PI / 2; kayak.position.set(n === 0 ? -14 + q(0) * 6 : n === 5 ? -9 + q(5) * 4 : n === 8 ? -30 : -8, 1.45, n === 5 ? -6 : 1);
        x.show(n === 1, t1, t2); x.show(n === 2, t3); x.show(n === 3, t4); x.show(n === 5, t6); x.show(n === 6, t7, land, carrier.g, carried); x.show(n === 7, t8, rescuer.g, rope, ghost.g, no);
        carrier.walk(s, 0.8, 6).arms(0.2, 2.6).at(-6 + q(6) * 11, 2.5, 7.4, PI / 2); carried.position.set(carrier.g.position.x, 5.2, 7.4);
        rescuer.arms(0.3, 0.3, 1.5).at(2, 2.5, 6.6, PI); ghost.arms(2.4).at(4.4, 2.5, 6, PI); ghost.body.rotation.x = 0.6;
      }};
  },
  sinkhole(x) {
    const {q} = x, soil = x.mats.soil, lawn = x.mats.grass;
    for (const [sz, p] of [[[60, 6, 27], [0, -3, 16.5]], [[60, 6, 27], [0, -3, -16.5]], [[27, 6, 6], [-16.5, -3, 0]], [[27, 6, 6], [16.5, -3, 0]]]) { const m = x.bx(sz, p, [soil, soil, lawn, soil, soil, soil]); }
    x.bx([6, 0.3, 6], [0, -6, 0], x.col(0x141a14)); const lid = x.bx([6, 0.5, 6], [0, -0.25, 0], [soil, soil, lawn, soil, soil, soil].map(m => m.clone()));
    x.bx([6, 3.6, 5], [-9, 1.8, -6], x.mats.plaster); x.mk(new THREE.ConeGeometry(5, 2, 4), x.mats.teak, [-9, 4.6, -6]).rotation.y = PI / 4; const door = x.bx([1.3, 2.6, 0.12], [-9, 1.3, -3.45], x.mats.blue); door.rotation.z = 0.05;
    x.bx([4, 0.1, 9], [-9, 0.05, 2], x.mats.concrete); const cracks = [x.tb([[-10.6, 0.12, 0.5], [-9.6, 0.12, 1.2], [-8.6, 0.12, 0.8], [-7.4, 0.12, 1.6]], 0.04, 0x1c1e20), x.tb([[-4, 0.03, -1.5], [-3.4, 0.03, 0], [-3.8, 0.03, 1.6]], 0.04, 0x1c1e20)];
    const post = x.cy(0.1, 2, [4.4, 1, -2.4], x.mats.teak); post.rotation.z = -0.35; const puddle = x.cy(1.3, 0.03, [5.5, 0.03, 2.6], x.clear(0x3d87a3, 0.8));
    const pan = x.panel([7.5, 2.9, 4.6], 'UNDERGROUND (CUTAWAY)', 3.6, 4); x.bx([3.3, 0.3, 0.1], [0, 1.2, 0.1], x.col(0x5a7a3a), pan); x.bx([3.3, 0.8, 0.1], [0, 0.65, 0.1], x.col(0x6d5238), pan); x.bx([3.3, 2, 0.1], [0, -0.75, 0.1], x.col(0xb9b5a8), pan);
    const cave = x.sp(0.5, [0, -0.6, 0.16], x.col(0x141a14), pan); cave.scale.set(1, 0.6, 0.1); const drops = Array.from({length: 9}, () => x.sp(0.06, [0, 0, 0.22], x.glow(BLUE), pan)), lt = x.tg('LIMESTONE', [-1, -0.1, 0.2], {parent: pan, w: 1.3, h: 0.32}), ht = x.bad('HIDDEN HOLLOW', [0, -1.55, 0.2], {parent: pan});
    const zone = ring(x.k, 7.5, RED); zone.position.y = 0.1; x.scene.add(zone); const a = x.P(0x2f6f9a), kid = x.P(0xe0a92a, {scale: 0.9});
    const cones = [[5.2, 5.2], [-5.2, 5.2], [5.2, -5.2], [-5.2, -5.2], [0, 6.4], [6.4, 0]].map(([px, pz]) => x.mk(new THREE.ConeGeometry(0.3, 0.8, 12), x.col(0xf06a1c), [px, 0.4, pz])), tape = x.tb([[-5.2, 0.8, 5.2], [0, 0.8, 6.4], [5.2, 0.8, 5.2], [6.4, 0.8, 0], [5.2, 0.8, -5.2]], 0.04, 0xe0a92a);
    const chunks = Array.from({length: 10}, (_, i) => x.mk(new THREE.DodecahedronGeometry(0.4, 0), x.mats.soil, [Math.sin(i * 2) * 2.4, 0, Math.cos(i * 2) * 2.4]));
    const t1 = x.bad('SAGGING PATCH · FRESH CRACK', [-3, 2.4, 2]), t2 = x.bad('HIDDEN VOID BELOW', [0, 1.6, 3]), t3 = x.bad('NEW CRACKS · STICKING DOORS', [-8, 4.2, 0]), t4 = x.bad('LEANING POSTS · ROUND DIPS', [5, 2.7, 0]), t5 = x.bad('UNDERCUT EDGE ZONE', [0, 0.9, 8.6]), t6 = x.good('MARK IT · KEEP EVERYONE BACK', [2, 3.4, 6]), call = x.call([10.4, 4.1, 5], 'CALL CITY OR EMERGENCY LINE');
    return {focus: {a: a.g, hole: [0, 0, 1], in: [0, -1.5, 0], pan: [7.5, 2.8, 4.6], signs: [-2.5, 1.2, 0], top: [1.5, 0, 0], side: [3, 0.8, 4]},
      shots: ['m:hole', 'm:pan*1.15', 'm:pan*1.05', 'm:hole*1.1', 'w:signs*0.8', [[3, 17, 15], [1.5, 0, 0]], 'm:side*1.2', 'm:a', 'w:hole*0.95'],
      update(s, n) {
        a.reset(); kid.reset(); const fall = n === 3 ? q(3, 0.25, 0.7) : n > 3 ? 1 : 0; lid.position.y = -0.25 - (n === 0 ? q(0, 0.2, 0.9) * 0.4 : n >= 1 ? 0.4 : 0) - fall * 5; lid.rotation.z = fall * 0.3;
        
        chunks.forEach((c, i) => { c.visible = n === 3 && fall > 0.05; c.position.y = -fall * (2 + (i % 4)); }); x.show(n === 0, t1); x.show(n === 1, t2); x.show(n === 1 || n === 2, pan);
        const grow = n === 1 ? 0 : q(2, 0.2, 0.9); cave.scale.set(0.4 + grow * 1.6, 0.3 + grow * 0.9, 0.1); drops.forEach((d, i) => { d.visible = n === 2; const t = (s * 0.5 + i / 9) % 1; d.position.set(-1.2 + (i % 5) * 0.6, 1.2 - t * 1.9, 0.22); });
        if (n === 3) x.k.rain(0.6, s); else x.k.rain(0, s); x.show(n === 4, t3, t4); x.show(n === 5, zone, t5); x.show(n >= 6, cones, tape); x.show(n === 6, t6, kid.g); x.show(n >= 7, call);
        kid.walk(s, 0.8).at(4 + q(6) * 5, 0, 7.5, PI / 2);
        if (n <= 4) a.arms(0.2, n === 0 ? 1.2 : 0.2, 0, n === 0 ? 0.6 : 0).at(4.6, 0, 3.4, -0.9);
        else if (n === 5) a.walk(s, 0.5, 4).at(4.6 + q(5) * 5, 0, 3.4 + q(5) * 1.2, PI / 2 + 0.2);
        else if (n === 6) a.arms(1.3, 0.2).at(9.6, 0, 5, -0.9); else a.arms(0.2, 2.4).at(9.6, 0, 5, -0.4);
      }};
  },
  canyon(x) {
    const {q} = x, rock = x.col(0xb86f47, {roughness: 1}), rock2 = x.col(0xa55f3c, {roughness: 1}); x.bx([14, 0.4, 120], [0, -0.2, -30], x.col(0xc9a57a, {roughness: 1}));
    for (const sx of [-1, 1]) { x.bx([30, 14, 120], [sx * 22, 7, -30], rock); for (let i = 0; i < 10; i++) x.bx([1.4, 14, 5], [sx * 7.2, 7, 6 - i * 11 + (sx > 0 ? 4 : 0)], rock2); }
    x.bx([2.2, 0.5, 5], [-5.9, 3.2, 2], rock2); for (let i = 0; i < 6; i++) x.bx([1.6, 0.5, 1], [-5.6 + (i % 2) * 0.4, 0.5 + i * 0.5, 4.6 - i * 0.3], rock2);
    const mud = x.col(0x8a5a36, {roughness: 0.4}), flood = x.bx([14, 3.4, 60], [0, 0, 0], mud), stream = x.bx([14, 0.2, 60], [0, 0, -10], x.clear(0x5f95a8, 0.7));
    const debris = Array.from({length: 9}, (_, i) => i % 3 ? x.cy(0.22, 2.6, [0, 0, 0], x.mats.bark) : x.mk(new THREE.DodecahedronGeometry(0.7, 0), x.mats.stone, [0, 0, 0]));
    const cloud = x.grp([0, 21, -50]); for (let i = 0; i < 10; i++) x.sp(4, [(i - 5) * 4, Math.sin(i) * 1.2, Math.cos(i) * 3], x.col(0x4c545e), cloud);
    const streaks = Array.from({length: 26}, () => x.cy(0.05, 2.4, [0, 0, 0], x.glow(BLUE))), runoff = Array.from({length: 10}, (_, i) => x.ar([0, 0, 0], [(i % 2 ? -1 : 1) * 2.6, -0.4, 1.2], BLUE, 0.14));
    const twigs = Array.from({length: 7}, () => x.cy(0.04, 0.7, [0, 0, 0], x.mats.bark)), tent = x.mk(new THREE.ConeGeometry(1.1, 1.3, 4), x.col(0xf06a1c), [2.5, 0.65, -4]);
    const a = x.P(0x2f6f9a), ghost = x.P(0, {ghost: true}), up = x.ar([-2, 0.6, 3.4], [-5.2, 3.8, 2.6], GREEN, 0.16);
    const t1 = x.tg('BLUE SKY HERE', [0, 4.6, 0]), t2 = x.bad('STORM MILES UPSTREAM', [0, 16, -52]), t3 = x.bad('ROCK SHEDS RAIN LIKE PAVEMENT', [0, 17.5, -22]), t4 = x.bad('LOGS · BOULDERS · MUD', [0, 5.6, -20]), t5 = x.bad('ROAR · MUDDY WATER · TWIGS · RISING', [0, 3.6, 1]);
    const t6 = x.good('CLIMB · EVEN A FEW YARDS', [-3, 5.4, 2]), t7 = x.bad('NEVER CAMP OR CROSS HERE', [2, 3.4, -2]), t8 = x.good('CHECK THE WHOLE UPSTREAM FORECAST', [-4, 6.8, 2]);
    const front = () => [0, 2, flood.position.z + 30];
    return {focus: {a: a.g, front, floor: [0, 0.8, 2]},
      shots: ['m:a', [[0, 30, 24], [0, 9, -40]], [[0, 30, 6], [0, 10, -26]], 'c:front*2.1', 'm:a*0.9', 'm:a', 'm:a*1.15', 'c:a*1.15', 'w:a*0.8'],
      update(s, n) {
        a.reset(); ghost.reset(); const fz = n <= 2 ? -70 : n === 3 ? -62 + q(3) * 34 : n === 4 ? -28 + q(4) * 12 : n === 5 ? -16 + q(5) * 14 : n === 6 ? -2 + q(6) * 22 : 30;
        flood.position.set(0, 0.2, fz - 30); x.show(n >= 3, flood); debris.forEach((d, i) => { d.visible = n >= 3; d.position.set(-5 + (i * 1.3) % 10, 2 + Math.sin(s * 2 + i) * 0.25, fz - 1 - (i % 4) * 1.6); d.rotation.set(s * (0.6 + i * 0.1), i, PI / 2); });
        x.show(n === 4 || n === 5, stream); stream.position.y = n === 4 ? 0.02 + q(4) * 0.45 : 0.5; stream.material.color.setHex(n === 4 && q(4) < 0.3 ? 0x5f95a8 : 0x8a5a36);
        twigs.forEach((t, i) => { t.visible = n === 4; t.position.set(-4 + i * 1.3, stream.position.y + 0.13, -8 + ((s * 3 + i * 2.3) % 14)); t.rotation.set(PI / 2, 0, i); });
        streaks.forEach((r, i) => { r.visible = n === 1; r.position.set(-18 + (i % 13) * 3, 19 - ((s * 9 + i * 1.7) % 15), -50 + (i % 4) * 3); }); runoff.forEach((r, i) => { r.visible = n === 2; r.position.set((i % 2 ? 1 : -1) * (12 - ((s * 2 + i * 0.7) % 4.5)), 14.6, -6 - i * 4.2); });
        x.show(n === 0, t1); x.show(n === 1, t2); x.show(n === 2, t3); x.show(n === 3, t4); x.show(n === 4, t5); x.show(n === 5, t6, up, ghost.g); x.show(n === 6, t7, tent); x.show(n === 7, t8);
        tent.position.set(2.5, n === 6 && fz > -4 ? 3.6 : 0.65, n === 6 && fz > -4 ? fz + 1 : -4); tent.rotation.z = n === 6 && fz > -4 ? s * 2 : 0; ghost.walk(s, 1.5, 12).at(1.5, 0.5, 4 + q(5) * 9, 0);
        const c = n === 5 ? q(5, 0.1, 0.8) : n > 5 ? 1 : 0;
        if (n < 5) a.walk(s, n === 0 ? 0.7 : 0, 5).arms(0.2, n === 4 ? 1.1 : 0.2, 0, n === 4 ? 0.8 : 0).at(0, 0, 3 - (n === 0 ? q(0) * 1.5 : 1.5), PI);
        else { a.at(-1 - c * 4.9, c * 3.45, 1.5 + c * 0.6, c < 1 ? -PI / 2 : 0); if (c < 1) a.walk(s, 1.2, 9).arms(1.2, 1.2, 1); else a.arms(0.2, n === 7 ? 2.3 : 0.2); }
      }};
  },
  jelly(x) {
    const {q} = x; x.sea({color: 0x2aa3b8, bed: -2.2}); x.bx([80, 1.2, 20], [0, -0.3, 15.5], x.col(0xdcc594, {roughness: 1}));
    const mkJelly = color => { const j = x.grp(); const bell = x.mk(new THREE.SphereGeometry(0.6, 24, 16, 0, PI * 2, 0, PI / 2), x.clear(color, 0.75), [0, 0, 0], j);
      for (let i = 0; i < 8; i++) x.tb([[Math.cos(i) * 0.35, 0, Math.sin(i) * 0.35], [Math.cos(i) * 0.45, -0.7, Math.sin(i) * 0.45], [Math.cos(i) * 0.3, -1.5, Math.sin(i) * 0.3]], 0.025, 0xf0c4de, j); j.userData.bell = bell; return j; };
    const j = mkJelly(0xe693c0), a = x.P(0x2f8f6a, {trousers: 0xd9a07a}), guard = x.P(0xc7372b), welts = [0.2, 0.32, 0.44].map(py => x.bx([0.17, 0.035, 0.17], [0, -py, 0], x.glow(RED), a.legR));
    const pan = x.panel([-4.6, 3, 9.4], 'SKIN CLOSE-UP', 3.6, 4); x.bx([3.2, 0.9, 0.12], [0, -1.2, 0.1], x.col(0xd9a07a), pan); x.tb([[-1.5, -0.55, 0.25], [-0.5, -0.45, 0.25], [0.5, -0.6, 0.25], [1.5, -0.5, 0.25]], 0.09, 0xf0c4de, pan);
    const caps = Array.from({length: 9}, (_, i) => { const g = x.grp([-1.3 + i * 0.32, -0.3 + (i % 2) * 0.12, 0.3], pan); const b = x.sp(0.1, [0, 0, 0], x.glow(BLUE), g), th = x.cy(0.02, 0.5, [0, -0.5, 0], x.glow(RED), g); g.userData = {b, th}; return g; });
    const firedM = x.glow(RED), idleM = x.glow(BLUE); const rub = x.cap(0.14, 0.9, [0, 0.2, 0.5], x.col(0xd9a07a), pan); rub.rotation.z = 0.5; const pt1 = x.tg('BLUE = NOT FIRED YET', [0, 0.8, 0.2], {parent: pan}), pt2 = x.bad('RUBBING FIRES MORE', [0, 0.8, 0.2], {parent: pan});
    const bucket = x.cy(0.3, 0.5, [0, 0, 0], x.col(0x2f6f9a), undefined, 0.36), pour = x.cy(0.06, 0.9, [0, 0, 0], x.glow(BLUE)), card = x.bx([0.5, 0.02, 0.32], [0, 0, 0], x.mats.white);
    const bottle = x.cy(0.22, 0.8, [3.6, 3.2, 9.4], x.clear(0xe9e6c8, 0.8)), j2 = mkJelly(0x7fb6e8), j3 = mkJelly(0xf0b25a), q1 = x.tg('VINEGAR?', [3.6, 4, 9.4]), q2 = x.tg('DEPENDS ON SPECIES AND PLACE', [5.4, 4.6, 9.4]);
    const tub = x.bx([0.9, 0.4, 0.7], [0, 0, 0], x.col(0x7fa8b8)), steam = smoke(x.k, 6, 0xffffff, 0.35, 1.4, [0.1, 0]), t7 = x.good('HOT, NEVER SCALDING', [0, 3.6, 9.6]); x.scene.add(steam.group);
    const t0 = x.bad('NO URINE · NO RUBBING', [0, 3.9, 9.6]), t4 = x.good('SEAWATER RINSE · LIFT TENTACLES OFF', [0, 3.9, 9.6]), call = x.call([-2.4, 3.9, 9.8]), t8 = x.bad('BREATHING TROUBLE · CHEST PAIN', [1, 4.5, 9.6]);
    const beach = [0, 0.3, 9.6];
    return {focus: {a: a.g, sea: [0, 0.3, 3], pan: [-4.6, 2.9, 9.4], icons: [5, 2.9, 9.4], leg: () => [a.g.position.x + 0.2, a.g.position.y + 0.9, a.g.position.z + 0.2]},
      shots: ['m:sea*0.8', 'm:a', 'm:pan*1.15', 'm:pan*1.1', 'c:leg*1.1', 'm:icons*1.1', 'c:leg*1.2', 'm:a', 'w:a*0.7'],
      update(s, n) {
        a.reset(); guard.reset(); j.userData.bell.scale.setScalar(x.pulse(2, 0.07)); j.position.set(n === 0 ? 2.8 - q(0, 0, 0.5) * 2 : 4 + s * 0.05, -0.1 + Math.sin(s) * 0.08, 3.9); x.show(n === 0 || n === 8, j);
        welts.forEach(w => { w.visible = n > 0 || q(0) > 0.5; }); x.show(n === 2 || n === 3, pan); x.show(n === 2, pt1); x.show(n === 3, pt2, rub); rub.position.x = Math.sin(s * 4) * 1.1;
        caps.forEach((c, i) => { const fired = i % 3 === 0 || n === 3 && q(3) > 0.15 + i * 0.08; c.userData.th.visible = fired; c.userData.b.material = fired ? firedM : idleM; });
        x.show(n === 1, t0); x.show(n === 4, bucket, pour, card, t4); x.show(n === 5, bottle, j2, j3, q1, q2); j2.position.set(5.2, 3.4, 9.4); j3.position.set(6.8, 3.4, 9.4);
        x.show(n === 6, tub, t7); steam.update(s, n === 6 ? 1 : 0); x.show(n >= 7, call); x.show(n === 7, t8); x.show(n >= 1, guard.g);
        if (n === 0) a.arms(0.5 + q(0, 0.5, 0.7)).at(0, -1.05, 3, 0.4);
        else if (n === 1) a.walk(s, 0.8 * (q(1) < 0.6), 6).arms(0.3).at(0, -1.05 + q(1, 0, 0.6) * 1.35, 3 + q(1, 0, 0.6) * 6.6, 0);
        else if (n === 6) { a.sit(1).arms(0.2, 0.2, 0.5).at(0, 0.3, 9.6, 0); a.legR.rotation.x = -1.1; tub.position.set(0.16, 0.5, 10.8); steam.group.position.set(0.16, 0.8, 10.8); }
        else if (n === 7) a.sit(1).arms(0.2, 0.2, 1.2).breathe(s, 10, 0.12).at(0, 0.3, 9.6, 0);
        else a.arms(0.25).at(...beach, 0);
        guard.arms(0.2, n >= 7 ? 2.4 : 0.2, n === 4 ? 1.2 : 0.2, 0.2).at(n === 1 ? 6 - q(1) * 4.5 : 1.5, 0.3, 10, -0.9); if (n === 4 || n === 6) guard.sit(0.5);
        bucket.position.set(0.75, 1.5, 10.3); bucket.rotation.z = 0.9; pour.position.set(0.42, 1.0, 10.2); pour.scale.y = x.pulse(9, 0.15); card.position.set(0.2 + q(4, 0.5, 1) * 0.5, 0.95 + q(4, 0.5, 1) * 0.4, 10.05);
      }};
  },
  heat(x) {
    const {q} = x; x.land(x.col(0xb9a878, {roughness: 1})); const sun = x.sp(2.2, [-7, 13, -14], x.glow(0xffd23a));
    x.bx([6, 0.15, 5], [8, 3.6, 0], x.mats.linen); for (const px of [5.2, 10.8]) for (const pz of [-2.2, 2.2]) x.cy(0.1, 3.6, [px, 1.8, pz], x.mats.teak);
    const p1 = x.P(0x2f6f9a), p2 = x.P(0x8a5a2a), h = x.P(0x3c7a55), sweat = Array.from({length: 8}, () => x.sp(0.05, [0, 0, 0], x.glow(BLUE))), swirl = x.mk(new THREE.TorusGeometry(0.3, 0.035, 8, 24, 4.5), x.glow(AMBER));
    const cloth = x.bx([0.3, 0.1, 0.26], [0, 1.44, -0.08], x.glow(BLUE), p1.body), cup = x.cy(0.1, 0.24, [0, 0, 0], x.mats.white), cup2 = x.cy(0.12, 0.28, [0, 0, 0], x.mats.white), noCup = x.no([0, 0, 0], 0.6);
    const packs = [[0, 1.42, 0.14], [-0.27, 1.25, 0.1], [0.27, 1.25, 0.1], [0, 0.8, 0.14]].map(p => x.bx([0.2, 0.12, 0.14], p, x.glow(0x7fd0f2), p2.body)), pour = x.cy(0.07, 1.6, [0, 0, 0], x.glow(BLUE)), jug = x.cy(0.2, 0.5, [0, 0, 0], x.col(0x2f6f9a));
    const gauge = x.grp([-5.2, 1.6, 1]); x.bx([0.3, 2.6, 0.12], [0, 0, 0], x.mats.white, gauge); const merc = x.bx([0.16, 1, 0.14], [0, 0, 0.03], x.glow(RED), gauge); x.tags.push(gauge);
    const t0 = [x.tg('SWEATY · DIZZY', [-2.6, 3.4, 0]), x.bad('CONFUSED · BURNING HOT', [2.6, 3.9, 0])], t1 = x.bad('HEAT STROKE = EMERGENCY', [2.6, 3.6, 0]), s2 = [x.tg('SWEATING', [-4.2, 3.3, 0]), x.tg('HEADACHE · NAUSEA', [-1, 3.3, 0]), x.tg('CRAMPS · WEAKNESS', [-2.6, 3.9, 0])];
    const t3 = x.good('SHADE · LOOSEN · COOL · SIPS IF ALERT', [8, 4.4, 1]), t4 = x.bad('DON\'T WAIT FOR A THERMOMETER', [-3.4, 3.5, 1]), s5 = [x.bad('CONFUSION', [-3.6, 1.9, 1.4]), x.bad('SLURRED SPEECH', [-0.2, 1.9, 1.4]), x.bad('FAINTING · SEIZURES', [-2, 2.5, 1.4])];
    const t6 = x.good('COLD WATER · ICE AT NECK, ARMPITS, GROIN', [-2, 3.2, 0]), call = x.call([1.2, 2.8, 0.6], 'CALL NOW');
    return {focus: {p1: p1.g, p2: p2.g, both: [0, 1.3, 0], lying: [-2.2, 0.5, 1], head: () => p2.headPos()},
      shots: ['w:both*0.95', 'm:p2*0.85', 'm:p1*0.85', 'm:p1', 'm:lying*0.95', 'x:head*1.7', 't:lying*0.62', 'c:head*1.3', 'w:lying*0.7'],
      update(s, n) {
        p1.reset(); p2.reset(); h.reset(); const down = n === 4 ? q(4, 0.15, 0.6) : n > 4 ? 1 : 0; p2.skin.color.setHex(n >= 1 ? 0xd9634a : 0xd9a07a); sun.scale.setScalar(x.pulse(1.5, 0.04));
        const p1x = n <= 2 ? -2.6 : n === 3 ? -2.6 + Math.min(1, q(3, 0, 0.45)) * 10 : 7.4, c1 = p1.g.position;
        if (n === 3 && q(3) < 0.45) p1.walk(s, 0.6, 5).at(p1x, 0, 0, PI / 2); else if (n >= 3) p1.sit(1).arms(0.2, 0.2, 0.5).at(7.4, 0, 0); else p1.arms(0.2, 1.3, 0, n === 2 ? 2.4 : 0).at(-2.6, 0, 0).body.rotation.z = Math.sin(s * 1.4) * 0.06;
        sweat.forEach((d, i) => { d.visible = n <= 2; const t = (s * 0.9 + i / 8) % 1; d.position.set(c1.x + Math.sin(i * 2.3) * 0.3, 2.5 - t * 1.2, c1.z + 0.3 + Math.cos(i) * 0.1); });
        x.show(n >= 3, cloth); x.show(n === 3, cup, t3, h.g); cup.position.set(7.9, 1.75, 0.6);
        if (n < 4) { p2.arms(0.4, 0.2).at(2.6 + Math.sin(s * 1.1) * 0.5, 0, 0); p2.body.rotation.z = Math.sin(s * 1.7) * 0.2; } else { p2.lie(down, -1).at(2.6 - down * 4.8, 0, 1, PI / 2 * down); }
        x.show(n === 1 || n === 5, swirl); const hp = p2.headPos(); swirl.position.set(hp[0], hp[1] + 0.5, hp[2]); swirl.rotation.set(PI / 2, 0, s * 4);
        x.show(n === 0, t0); x.show(n === 1, t1); s2.forEach((t, i) => { t.visible = n === 2 && q(2) > i * 0.3; }); x.show(n === 4, gauge, t4); merc.scale.y = 0.6 + q(4) * 1.6; merc.position.y = -1.1 + merc.scale.y * 0.5;
        s5.forEach((t, i) => { t.visible = n === 5 && q(5) > i * 0.3; }); x.show(n >= 6, packs); x.show(n === 6, pour, jug, t6); x.show(n >= 6, call, h.g); pour.position.set(-2.2, 1.3, 0.8); jug.position.set(-2.2, 2.3, 0.6); jug.rotation.z = 1.9;
        x.show(n === 7, cup2, noCup); cup2.position.set(hp[0], hp[1] + 0.75, hp[2] + 0.4); noCup.position.set(hp[0], hp[1] + 0.8, hp[2] + 0.6);
        if (n === 3) h.arms(0.2, 0.2, 1.1).at(8.6, 0, 0.6, -0.8); else if (n >= 6) h.sit(0.5).arms(0.3, 0.3, 1.2).at(-2.2, 0, -0.5, 0);
      }};
  },
  spider(x) {
    const {q} = x; x.bx([40, 0.3, 30], [0, -0.15, 0], x.mats.cedar); x.bx([40, 12, 0.3], [0, 6, -4], x.mats.cedar); x.bx([9, 0.3, 4], [0, 1.6, -1], x.mats.teak); for (const px of [-4, 4]) x.bx([0.3, 1.6, 3.6], [px, 0.8, -1], x.mats.teak);
    const gl = x.grp([0, 1.95, -0.6]), gm = x.clear(0xc9a15a, 1), solid = x.col(0xc9a15a, {roughness: 1}); const palm = x.bx([1.3, 0.42, 1.5], [0, 0, 0], gm, gl), cuff = x.bx([1.1, 0.44, 0.7], [0, 0, 1.05], x.col(0x8a5a2a), gl);
    const fingers = [-0.48, -0.16, 0.16, 0.48].map(px => { const f = x.cap(0.15, 0.8, [px, 0, -1.2], gm, gl); f.rotation.x = PI / 2; return f; }); const thumb = x.cap(0.16, 0.5, [-0.85, 0, -0.1], gm, gl); thumb.rotation.z = PI / 2.6; thumb.rotation.x = PI / 2;
    const sp = x.grp(); x.sp(0.16, [0, 0, 0], x.col(0x2a1a14), sp); x.sp(0.1, [0, 0, -0.2], x.col(0x1c1e20), sp); for (let i = 0; i < 8; i++) { const sd = i < 4 ? -1 : 1, jj = i % 4; x.tb([[0, 0, -0.1 + jj * 0.06], [sd * 0.22, 0.14, -0.2 + jj * 0.12], [sd * 0.38, -0.08, -0.26 + jj * 0.16]], 0.016, 0x1c1e20, sp); }
    const hand = x.grp(); const hs = x.col(0xd9a07a); x.bx([0.9, 0.3, 1.0], [0, 0, 0], hs, hand); [-0.33, -0.11, 0.11, 0.33].forEach(px => { x.cap(0.1, 0.7, [px, 0, -0.95], hs, hand).rotation.x = PI / 2; }); x.cap(0.2, 1.4, [0, 0, 1.4], hs, hand).rotation.x = PI / 2;
    const pinch = x.sp(0.2, [0, 2.2, -1.5], x.glow(RED));
    const hides = x.grp([9, 0, 0]); x.bx([1, 1.6, 2], [-2.6, 0.8, 0], x.col(0x2b2f38), hides); for (let i = 0; i < 5; i++) x.cy(0.3, 2.2, [0.2, 0.3 + (i % 2) * 0.55, -0.8 + i * 0.4], x.mats.bark, hides).rotation.z = PI / 2; x.bx([1.6, 1.2, 1.4], [2.8, 0.6, 0], x.col(0xb08a5a), hides); x.bx([1.4, 0.5, 1.2], [5, 0.25, 0], x.col(0x5a7a9a), hides);
    const ht = [x.tg('BOOTS', [6.4, 2.2, 0]), x.tg('WOODPILE', [9.2, 1.9, 0]), x.tg('BOXES', [11.8, 1.8, 0]), x.tg('FOLDED CLOTHES', [14, 1.2, 0])];
    const bin = x.bx([2.2, 1.3, 2.6], [-6, 0.65, 1], x.clear(0xdfe9ee, 0.35)), binLid = x.bx([2.3, 0.1, 2.7], [-6, 1.35, 1], x.col(0x2f6f9a)), torch = x.mk(new THREE.ConeGeometry(0.9, 2.4, 20, 1, true), x.clear(0xfff0a0, 0.3), [0, 0, 0]);
    const arm = x.grp([-12, 2.2, 0]); x.cap(0.55, 4, [0, 0, 0], hs, arm).rotation.z = PI / 2; const mark = x.sp(0.1, [0, 0.55, 0.1], x.glow(RED), arm), sore = ring(x.k, 0.3, RED); sore.position.set(0, 0.57, 0.1); arm.add(sore);
    const wet = x.bx([1.2, 0.14, 0.9], [0, 0.66, 0.1], x.glow(0x9fd4f2), arm), tap = x.cy(0.07, 1.6, [0, 1.5, 0.1], x.glow(BLUE), arm), cushion = x.bx([2, 0.7, 1.4], [-11, 1.1, 0], x.mats.linen);
    const t1 = x.bad('PRESSED AGAINST SKIN', [0, 3.3, -0.6]), t3 = x.tg('IT BITES ONLY WHEN TRAPPED', [0, 3.4, -0.6]), t4 = x.good('SHAKE IT OUT · STORE SEALED', [-2, 4.6, 0]), t5 = x.good('GLOVES ON · LOOK FIRST', [9.2, 3.4, 0]), t6 = x.good('WASH · COOL CLOTH · RAISE IT', [-12, 4.4, 0]);
    const s7 = [x.bad('SEVERE PAIN · CRAMPS', [-12, 4.6, 0.4]), x.bad('GROWING SORE · FEVER', [-12, 4.05, 0.4])], call = x.call([-9.4, 3.9, 0.6], 'GET MEDICAL CARE');
    return {focus: {glove: [0, 2.1, -0.8], tip: [0, 2, -1.6], bin: [-6, 0.9, 1], hides: [10.2, 1, 0], sp: () => [sp.position.x, sp.position.y, sp.position.z], shake: [-2.6, 2.6, 0.4], wood: [9.2, 1.2, 0], arm: [-12, 2.8, 0]},
      shots: ['c:glove', 'x:tip*1.3', [[10.4, 5.5, 12], [10.4, 0.9, 0]], 'c:sp*0.9', 'c:shake*1.2', 'c:wood*1.1', 'c:arm', 'c:arm*1.1', 'm:bin*0.9'],
      update(s, n) {
        const see = n <= 1; [palm, ...fingers, thumb].forEach(m => { m.material = see ? gm : solid; }); gm.opacity = 0.45;
        gl.position.set(n === 4 || n === 8 ? -2.6 : 0, n === 4 ? 3.3 + Math.sin(s * 14) * 0.18 * (q(4) < 0.6) : n === 8 ? 0.6 : 1.95, n === 4 ? 0.4 : n === 8 ? 1 : -0.6); gl.rotation.x = n === 4 ? -PI / 2 : 0; if (n === 8) gl.position.x = -6;
        const reachIn = n === 0 ? q(0, 0, 0.6) : n === 1 ? 1 : 0; x.show(n <= 1 || n === 3 || n === 4, hand); hand.rotation.set(0, 0, 0);
        if (n <= 1) hand.position.set(0, 1.97, 2.6 - reachIn * 2.2); else if (n === 3) hand.position.set(1.8, 1.9, 1.2); else { hand.position.set(-2.6, 4.9, 0.4); hand.rotation.x = -PI / 2; }
        x.show(n === 0 && q(0) > 0.6, pinch); pinch.scale.setScalar(x.pulse(12, 0.4)); x.show(n === 1, t1); x.show(n === 2, ht); x.show(n === 3, t3); x.show(n === 4, t4); x.show(n === 4 || n === 8, bin, binLid);
        if (n <= 1) sp.position.set(0.16, 1.95, -1.5); else if (n === 2) sp.position.set(9.2, 1.75, 0.2); else if (n === 3) sp.position.set(-q(3) * 3.4, 1.82, -0.6 - q(3) * 2.2); else if (n === 4) sp.position.set(-2.6, 2.8 - q(4, 0.3, 0.7) * 2.7, 0.4 + q(4, 0.7, 1)); else if (n === 5) sp.position.set(9.2 + q(5, 0.5, 1), 0.2, 1.4); else sp.position.set(0, -5, 0);
        sp.rotation.y = n === 3 ? 2.2 : 0; sp.scale.setScalar(n === 3 || n === 5 ? 1.6 : 1.2); sp.children.forEach((c, i) => { if (i > 1) c.rotation.x = Math.sin(s * 14 + i) * 0.12 * (n === 3 || n === 4 || n === 5); });
        x.show(n === 5, torch, t5); torch.position.set(9.6, 1.5, 2.6); torch.rotation.x = -2.2;
        hides.children[2].position.y = 0.3 + (n === 5 ? q(5, 0.1, 0.5) * 1.6 : 0);
        x.show(n === 6 || n === 7, arm, cushion); x.show(n === 6, t6, tap, wet); tap.visible = n === 6 && q(6) < 0.45; wet.visible = n === 6 && q(6) >= 0.45; arm.rotation.z = n === 6 ? q(6, 0.7, 1) * 0.2 : n === 7 ? 0.2 : 0;
        mark.visible = true; sore.visible = n === 7; sore.scale.setScalar(1 + q(7) * 2.2); s7.forEach((t, i) => { t.visible = n === 7 && q(7) > i * 0.3; }); x.show(n === 7 && q(7) > 0.6, call);
      }};
  },
  lost(x) {
    const {q} = x; x.land(x.col(0x4b5a36, {roughness: 1})); trees(x.k, 26, [-30, 30, -30, -5]); trees(x.k, 5, [-30, -12, -4, 6]); trees(x.k, 5, [12, 30, -4, 6]);
    const logSeat = x.cy(0.4, 2.4, [0, 0.4, 0], x.mats.bark); logSeat.rotation.z = PI / 2; const a = x.P(0x4f6f8f), ghost = x.P(0, {ghost: true}), friend = x.P(0x8a5a9a);
    const steps = Array.from({length: 12}, (_, i) => x.cy(0.14, 0.03, [3 + i * 1.6, 0.03, 3 + Math.sin(i) * 1.5], x.col(RED))), zone = ring(x.k, 5, GREEN); zone.position.set(0, 0.08, 0); x.scene.add(zone);
    const stop = ['S · STOP', 'T · THINK', 'O · OBSERVE', 'P · PLAN'].map((t, i) => x.good(t, [-1.7 + (i % 2) * 3.4, 3.9 - Math.floor(i / 2) * 0.6, 0.4]));
    const pri = ['1 · SHELTER', '2 · SAFE WATER', '3 · SIGNAL', '4 · EMERGENCY CALL'].map((t, i) => x.tg(t, [2.6, 3.6 - i * 0.6, 0.4])), apple = x.sp(0.2, [-1.8, 2.6, 0.6], x.col(0xc7372b)), later = x.tg('FOOD CAN WAIT', [-1.8, 3.2, 0.6]), cold = x.bad('COLD AND WET COME FIRST', [0.6, 3.9, 0.4]);
    const ridge = x.cy(0.09, 4.4, [0, 2.2, -1.4], x.mats.bark); ridge.rotation.z = PI / 2; const forks = [-2, 2].map(px => x.cy(0.09, 2.3, [px, 1.1, -1.4], x.mats.bark)), ribs = Array.from({length: 9}, (_, i) => { const r = x.cy(0.06, 3.2, [-2 + i * 0.5, 1.15, -2.5], x.mats.bark); r.rotation.x = -0.75; return r; });
    const thatch = x.bx([4.4, 0.16, 3.3], [0, 1.2, -2.55], x.col(0x4d6b33, {roughness: 1})); thatch.rotation.x = PI / 2 - 0.75; const mat = x.bx([1.6, 0.25, 1.2], [0, 0.13, -1.9], x.col(0x5a7a3a, {roughness: 1}));
    const flag = x.bx([1.4, 0.03, 1], [3.4, 0.05, 2.4], x.glow(0xf06a1c)), rings = [0, 1, 2].map(() => x.mk(new THREE.TorusGeometry(0.4, 0.03, 8, 30), x.glow(0xffd23a))), lamp = x.sp(0.12, [0, 0, 0], x.k.mats.warm), beam = x.mk(new THREE.ConeGeometry(0.8, 3, 18, 1, true), x.clear(0xfff0a0, 0.28));
    const note = x.bx([0.9, 1.1, 0.05], [-8.5, 2.4, 4.6], x.mats.white), nt = x.good('ROUTE + RETURN TIME', [-8.5, 3.6, 4.6]), search = [0, 1].map(() => x.sp(0.2, [0, 0, 0], x.glow(0xfff0a0)));
    const t1 = x.bad('WANDERING LEAVES THE SEARCH AREA', [6, 0.9, 6]), t5 = x.good('STAY PUT · LAYERS · OFF BARE GROUND', [0, 4.3, 0]), t6 = x.good('BRIGHT CLOTH · 3 WHISTLE BLASTS · LIGHT', [1.4, 4.2, 1]), t8 = x.good('STAY STILL · GET FOUND', [0, 4.3, 0]);
    return {focus: {a: a.g, map: [5, 0, 2], camp: [0, 1.3, -1], sig: [1.6, 1.2, 1], note: [-8.4, 2.5, 4]},
      shots: ['m:a', [[10, 13, 19], [9, 0, 3]], 'c:a*1.2', 'm:a', 'c:a', 'w:camp*0.7', 'm:sig*1.1', 'm:note*0.8', 'w:camp*0.8'],
      update(s, n) {
        x.k.light(Math.min(0.8, 0.25 + s / 70)); a.reset(); ghost.reset(); friend.reset(); if (n === 4) x.k.rain(0.5, s); else x.k.rain(0, s);
        x.show(n === 1, steps, ghost.g, zone, t1); steps.forEach((st, i) => { st.visible = n === 1 && q(1) * 12 > i; }); ghost.walk(s, 1.3, 11).at(3 + q(1) * 18, 0, 3 + Math.sin(q(1) * 11) * 1.5, PI / 2);
        stop.forEach((t, i) => { t.visible = n === 2 && q(2) > 0.15 + i * 0.2; }); pri.forEach((t, i) => { t.visible = n === 3 && q(3) > i * 0.22; }); x.show(n === 4, apple, later, cold);
        const b = n === 5 ? q(5) : n > 5 ? 1 : 0; x.show(b > 0.05, forks); x.show(b > 0.2, ridge); ribs.forEach((r, i) => { r.visible = b > 0.3 + i * 0.03; }); x.show(b > 0.62, thatch); x.show(b > 0.75, mat); x.show(n === 5 && b > 0.5, t5);
        a.cloth.color.setHex(b > 0.45 ? 0xe0672c : 0x4f6f8f); x.show(n >= 6, flag, lamp); x.show(n === 6, rings, t6, beam);
        rings.forEach((r, i) => { const t = (s * 0.9 + i / 3) % 1; r.position.set(0.4 + t * 2, 2.4, -1.2 + t); r.rotation.y = 0.6; r.scale.setScalar(0.5 + t * 2.5); r.visible = n === 6 && (s % 3) < 2; });
        lamp.position.set(0.5, 1.6, -1.1); lamp.material.emissiveIntensity = Math.sin(s * 5) > 0 ? 9 : 0.4; beam.position.set(1.6, 2.2, 0); beam.rotation.set(0.9, 0, -0.9); beam.visible = n === 6 && Math.sin(s * 5) > 0;
        x.show(n === 7, note, nt, friend.g); friend.arms(0.2, 0.2, 1.2).at(-7.4, 0, 4, -0.6); search.forEach((l, i) => { l.visible = n === 8; l.position.set(14 - q(8) * 7 + i * 2, 1.8, 5 + i * 2); }); x.show(n === 8, t8);
        if (n === 0) a.walk(s, 0.9, 6).at(Math.sin(s * 0.5) * 3, 0, 1.6, PI / 2 * Math.sign(Math.cos(s * 0.5)));
        else if (n === 1) a.g.visible = false;
        else if (n <= 4) a.sit(Math.min(1, n === 2 ? q(2, 0, 0.2) : 1)).arms(0.2, 0.2, 0.6).shiver(s, n === 4 ? 1.5 : 0).at(0, 0.42, 0.25);
        else if (n === 5) { if (b < 0.7) a.walk(s, 0.7, 6).arms(0.2, 1.4, 0.8).at(Math.sin(b * 9) * 1.6, 0, 0.9); else a.sit(1).arms(0.2, 0.2, 0.6).at(0, 0.25, -1.9); }
        else if (n === 7) a.arms(0.2, 0.2, 1.2).at(-9.6, 0, 4, 0.6);
        else a.sit(1).arms(0.2, n === 6 ? 1.2 : 2.5, 1.2, 0).at(0, 0.25, -1.9);
      }};
  },
  ivy(x) {
    const {q} = x; x.land(); trees(x.k, 7, [-26, 26, -26, -12]); x.bx([40, 1.6, 0.12], [0, 0.8, -5], x.mats.cedar);
    const flame = fire(x.k, 12, 1.6), plume = smoke(x.k, 16, 0x6a6660, 0.5, 6, [1.6, 0]); flame.group.position.set(-4, 0.3, 0); plume.group.position.set(-4, 0.6, 0); x.scene.add(flame.group, plume.group);
    for (let i = 0; i < 9; i++) x.cy(0.07, 2.4, [-4 + Math.sin(i) * 0.5, 0.3 + (i % 3) * 0.16, Math.cos(i) * 0.6], x.mats.bark).rotation.set(i, i * 2, PI / 2);
    const leafM = x.col(0x4f8a34), trip = (p, sc, parent) => { const g = x.grp(p, parent); [[0, 0.5, 0], [-0.42, 0.05, 0.5], [0.42, 0.05, -0.5]].forEach(([px, py, rz]) => { const l = x.sp(0.3, [px, py, 0], leafM, g); l.scale.set(0.7, 1.25, 0.12); l.rotation.z = rz * 1.6; }); x.cy(0.03, 0.6, [0, -0.3, 0], x.col(0x7a4a3a), g); g.scale.setScalar(sc); return g; };
    const vines = [[-4.6, 0.9, 0.9], [-3.8, 1.0, 0.8], [-3.2, 0.7, 0.9], [-4.3, 1.4, 0.7]].map(p => trip(p, 0.8)), big = trip([-10, 2.6, 2], 2.4), oil = Array.from({length: 10}, (_, i) => x.sp(0.07, [Math.sin(i * 2.2) * 0.4, 0.2 + Math.cos(i * 1.4) * 0.4, 0.07], x.glow(AMBER), big));
    const dots = Array.from({length: 16}, () => x.sp(0.09, [0, 0, 0], x.glow(AMBER))), n1 = x.P(0x8a5a9a), b1 = x.P(0x2f6f9a), sore = [[0, 1.42, 0.16], [0, 1.2, 0.22], [0, 1.6, 0.14]].map(p => x.sp(0.07, p, x.glow(RED), n1.body));
    const row = x.grp([0, 0, 9]); x.cy(0.05, 2, [-3, 0.9, 0], x.mats.bark, row).rotation.z = 0.5; x.cy(0.05, 1.8, [-1, 0.9, 0], x.mats.teak, row); x.bx([0.5, 0.6, 0.06], [-1, 0.1, 0], x.mats.steel, row); x.bx([0.6, 0.8, 0.3], [1, 0.8, 0], x.col(0xc9a15a), row);
    const pet = x.grp([3, 0, 0], row); x.cap(0.3, 0.9, [0, 0.7, 0], x.col(0xd9c9a8), pet).rotation.z = PI / 2; x.sp(0.28, [0.75, 0.95, 0], x.col(0xd9c9a8), pet);
    const rowOil = [-3, -1, 1, 3].map(px => x.sp(0.1, [px + 0.15, 1.35, 0.25], x.glow(AMBER), row)), rt = x.bad('ACTIVE FOR MONTHS · SOMETIMES YEARS', [0, 2.6, 9]);
    const sack = x.cap(0.6, 0.8, [-7, 0.9, 2], x.col(0x1c1e20)), tap = x.cy(0.07, 1.3, [0, 0, 0], x.glow(BLUE)), noFire = x.no([-4, 2.6, 0.6], 1.1), call = x.call([7.4, 4, 0.6]);
    const t0 = x.bad('DOWNWIND · STRUGGLING TO BREATHE', [5, 4, 0]), t1 = x.bad('LEAVES OF THREE', [-4, 2.3, 1]), t2 = x.bad('URUSHIOL OIL', [-10, 4.6, 2]), t3 = x.bad('THE OIL RIDES THE SMOKE', [0, 4.6, 0]), t4 = x.bad('LUNGS · THROAT · EYES · SKIN', [6, 4.1, 0]), t6 = x.good('COVER UP · BAG IT · WASH TOOLS', [-7, 3.9, 2]), t7 = x.good('SOAP + COOL WATER, FAST', [-7, 3.9, 2]);
    return {focus: {yard: [1, 1.4, 0], pile: [-4, 0.9, 0.6], leaf: [-10, 2.9, 2], plume: [0.5, 2.6, 0], n: n1.g, b: b1.g, row: [0, 1, 9]},
      shots: ['w:yard*0.8', 'c:pile', 'c:leaf*1.2', 'm:plume', 'm:n*0.85', 'w:row*0.6', 'm:b', 'c:b*1.1', 'm:n'],
      update(s, n) {
        n1.reset(); b1.reset(); const burn = n >= 6 ? 0 : 1; flame.update(s, burn); plume.update(s, burn); x.show(n === 0, t0); x.show(n === 1, t1); vines.forEach(v => { v.scale.setScalar(n === 1 ? 0.8 * x.pulse(4, 0.1) : 0.8); });
        x.show(n === 2, big, t2); oil.forEach((o, i) => { o.visible = q(2) > i * 0.08; }); dots.forEach((d, i) => { d.visible = n === 3 || n === 4; const t = (s * 0.22 + i / 16) % 1; d.position.set(-4 + t * 10, 1 + t * 3.2 + Math.sin(i * 3) * 0.5 - (n === 4 ? t * t * 2.6 : 0), Math.cos(i * 2) * 0.6); });
        x.show(n === 3, t3); x.show(n === 4, t4, sore); sore.forEach(o => o.scale.setScalar(x.pulse(6, 0.4))); x.show(n === 5, row, rt); x.show(n === 6, noFire, t6); x.show(n >= 6, sack); x.show(n === 7, tap, t7); x.show(n === 8, call);
        n1.arms(0.3, 0.3, n <= 4 || n === 8 ? 2.2 : 0.2).breathe(s, n <= 4 || n === 8 ? 10 : 2, 0.12).at(6, 0, 0, -0.5); n1.body.rotation.x = n <= 4 ? 0.25 + 0.1 * Math.sin(s * 6) : 0;
        if (n < 6) b1.arms(0.2, 1.2, 0, 0.6).at(-7.4, 0, 1.4, 0.8); else if (n === 6) { b1.arms(0.3, 0.3, 1.2).at(-7, 0, 3, 0.2); b1.body.rotation.x = 0.4; b1.cloth.color.setHex(0xe0a92a); } else { b1.arms(0.25, 0.25, 1.3).at(-7, 0, 3, 0); tap.position.set(-7, 1.9, 3.9); }
      }};
  },
};
