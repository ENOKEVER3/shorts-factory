// Non-graphic, original 3D first-aid cutaways (stories 41-48). Each of the nine stages demonstrates
// the narrated step on an enlarged, labelled model. Not a diagnostic or training simulation.
import {run, THREE, PI, RED, GREEN, BLUE, AMBER} from './survival_stage.mjs';
import {ring} from './props.mjs';

const SKIN = 0xd9a07a;
function room(x, table = true) { x.bx([60, 0.3, 40], [0, -0.15, 0], x.col(0xb9b3a6, {roughness: 1})); x.bx([60, 16, 0.3], [0, 8, -5], x.col(0xdfe6e4, {roughness: 1})); if (table) x.bx([12, 0.3, 4.4], [0, 1.2, 0], x.col(0xe9e2d2)); }
// Mitten-style hand, fingers toward -z, palm down.
function hand(x, color = SKIN) { const g = x.grp(), m = x.col(color); x.bx([0.9, 0.3, 1.0], [0, 0, 0], m, g); [-0.33, -0.11, 0.11, 0.33].forEach(px => { x.cap(0.1, 0.6, [px, 0, -0.9], m, g).rotation.x = PI / 2; });
  const th = x.cap(0.11, 0.4, [-0.6, 0, -0.2], m, g); th.rotation.set(PI / 2, 0, 0.7); x.cap(0.22, 1.2, [0, 0, 1.3], m, g).rotation.x = PI / 2; return g; }
const tapOn = (x, p, len = 2) => { const g = x.grp(p); x.cy(0.1, 0.7, [0, len / 2 + 0.6, -0.3], x.mats.steel, g).rotation.x = PI / 2.4; x.cy(0.09, len, [0, 0, 0], x.glow(BLUE), g, 0.07); return g; };

const F = {
  bleeding(x) {
    const {q} = x; room(x); const arm = x.cap(0.7, 7, [-0.5, 2.05, 0], x.col(SKIN)); arm.rotation.z = PI / 2; x.sp(0.78, [-2.9, 2.05, 0], x.col(0xcf9672));
    const wound = x.cap(0.1, 0.7, [1, 2.76, 0.05], x.col(0x8a1c16)); wound.rotation.z = PI / 2; const spurt = Array.from({length: 9}, () => x.sp(0.08, [0, 0, 0], x.glow(RED)));
    const pad = x.bx([1.5, 0.2, 1.3], [1, 2.9, 0.05], x.mats.white), pad2 = x.bx([1.6, 0.2, 1.4], [1, 3.1, 0.05], x.mats.white), red1 = x.col(0xb5382c), h1 = hand(x, 0x4f8fd0), h2 = hand(x, 0x4f8fd0);
    const press = x.ar([1, 5.4, 0.05], [1, 4.1, 0.05], GREEN, 0.14), gauze = x.tb([[2.6, 4.2, 0.4], [1.8, 3.6, 0.2], [1.1, 3.0, 0.05], [1, 2.6, 0.05]], 0.07, 0xf4f1e8);
    const tq = x.grp([-1.3, 2.05, 0]); x.mk(new THREE.TorusGeometry(0.76, 0.13, 10, 36), x.col(0x1c1e20), [0, 0, 0], tq).rotation.y = PI / 2; const rod = x.grp([0, 0.9, 0], tq); x.cy(0.06, 1.1, [0, 0, 0], x.mats.steel, rod).rotation.x = PI / 2;
    const tag = x.tg('TIME ON: 14:05', [-1.3, 3.75, 0.4]), clock = x.clock([-3.4, 4.3, 0.4], 0.6), call = x.call([-3.2, 4.6, 0.6]);
    const t0 = x.bad('SEVERE BLEEDING', [1, 4.6, 0]), t1 = x.bad('LIFTING BREAKS THE CLOT', [1, 5, 0]), t3 = x.good('FIRM · CONTINUOUS · BARRIER', [1, 5.9, 0]), t4 = x.tg('WOUND PACKING: ONLY IF TRAINED', [1, 5, 0]), t5 = x.good('ADD ON TOP · NEVER REMOVE', [1, 5.2, 0]);
    const t6 = x.tg('TOURNIQUET: IF TRAINED · NOT ON A JOINT', [-1, 4.2, 0.4]), elbow = x.bad('ELBOW', [-2.9, 3.2, 0.6]), t8 = x.good('PRESS UNTIL HELP TAKES OVER', [1, 5.6, 0]);
    return {focus: {w: [1, 3, 0], tq: [-1.3, 2.7, 0], arm: [0, 2.8, 0]}, shots: ['c:w*1.25', 'c:w*1.2', 'm:arm*0.9', 'c:w*1.35', 'c:w*1.1', 'c:w*1.3', 'c:tq*1.3', 'c:tq*1.15', 'm:arm*0.85'],
      update(s, n) {
        spurt.forEach((b, i) => { b.visible = n === 0 || n === 2; const t = (s * 1.3 + i / 9) % 1; b.position.set(1 + t * (0.4 + (i % 3) * 0.3), 2.8 + Math.sin(t * PI) * (0.8 + (i % 2) * 0.4), 0.05 + (i % 3 - 1) * 0.12); });
        x.show(n === 0, t0); x.show(n === 1, t1); x.show(n === 2 || n === 8, call); x.show(n === 3, t3, press); x.show(n === 4, t4, gauze); x.show(n === 5, t5); x.show(n === 6, t6, elbow); x.show(n === 7, tag, clock); clock.userData.set(q(7)); x.show(n === 8, t8);
        const lift = n === 1 ? Math.max(0, Math.sin(s * 2.4)) * 0.9 : 0; x.show(n === 1 || n === 3 || n >= 5, pad); pad.position.y = 2.9 + lift; pad.material = n >= 5 ? red1 : x.mats.white; x.show(n >= 5 && (n > 5 || q(5) > 0.4), pad2);
        const top = n >= 5 ? 3.2 : 3.0; x.show(n === 1 || n === 3 || n === 5 || n === 8, h1); h1.position.set(1, top + 0.25 + lift + (n === 3 ? (1 - q(3, 0, 0.3)) * 1.5 : 0), 0.9); x.show(n === 3 || n === 8, h2); h2.position.set(1.15, top + 0.56 + (n === 3 ? (1 - q(3, 0.2, 0.5)) * 1.5 : 0), 0.95); h2.rotation.y = 0.4;
        gauze.scale.y = 1; gauze.position.y = -q(4) * 0.5; x.show(n >= 6, tq); rod.rotation.x = n === 6 ? q(6, 0.3, 0.9) * PI * 3 : 0; tq.scale.set(1, n >= 6 ? 1 - 0.08 * q(6, 0.3, 0.9) : 1, 1);
      }};
  },
  stroke(x) {
    const {q} = x; room(x, false); const g = x.grp([0, 0, 0]), skin = x.col(SKIN), head = x.sp(1.5, [0, 4.4, 0], skin, g); head.scale.set(0.85, 1, 0.9); x.cy(0.5, 1, [0, 2.8, 0], skin, g); x.cap(1.1, 2.4, [0, 1.9, 0], x.col(0x3c6f8f), g).rotation.z = PI / 2;
    for (const px of [-0.45, 0.45]) { x.sp(0.17, [px, 4.7, 1.2], x.mats.white, g); x.sp(0.085, [px, 4.7, 1.33], x.col(0x2b2f38), g); x.bx([0.44, 0.07, 0.1], [px, 5.02, 1.24], x.col(0x5a3a22), g); } const lidR = x.bx([0.42, 0.1, 0.12], [0.45, 4.9, 1.3], skin, g);
    const mL = x.grp([0, 3.85, 1.32], g), mR = x.grp([0, 3.85, 1.32], g); x.cap(0.055, 0.5, [-0.3, 0, 0], x.col(0x8a2f2a), mL).rotation.z = PI / 2; x.cap(0.055, 0.5, [0.3, 0, 0], x.col(0x8a2f2a), mR).rotation.z = PI / 2;
    const arms = [-1, 1].map(sd => { const p = x.grp([sd * 1.75, 2.4, 0], g); x.cap(0.26, 1.9, [0, -1.1, 0], x.col(0x3c6f8f), p); x.sp(0.3, [0, -2.3, 0], skin, p); return p; });
    const brain = x.sp(0.95, [0, 4.75, 0], x.col(0xe894a3), g); brain.scale.set(1, 0.75, 0.9); const vessel = x.tb([[-0.7, 4.3, 0.75], [-0.2, 4.7, 0.9], [0.3, 4.75, 0.9], [0.75, 5, 0.75]], 0.06, x.glow(RED), g), clot = x.sp(0.15, [0.3, 4.75, 0.92], x.glow(AMBER), g), dead = x.sp(0.36, [0.6, 5, 0.6], x.col(0x6a6a72), g);
    const names = ['F · FACE', 'A · ARMS', 'S · SPEECH', 'T · TIME'], tiles = names.map((l, i) => x.tg(l, [-2.4, 6.4 - i * 0.55, 1], {bg: '#14202c', fg: '#ffffff'})), hot = names.map((l, i) => x.tg(l, [-2.4, 6.4 - i * 0.55, 1], {bg: '#e0a92a'})), plain = tiles.map(t => t.material); hot.forEach(t => { t.visible = false; t.userData.size = [0, 0]; });
    const speech = x.bad('"THE... SKY... BLEW..."', [1.2, 3.1, 1.6]), jumble = x.bad('"WORDS... COME... OUT... WRONG"', [0.6, 6.5, 1]), t1 = x.bad('DON\'T WAIT TO SEE IF IT PASSES', [0, 6.6, 1]), t2 = x.bad('BLOCKED OR BLEEDING VESSEL', [0, 6.6, 1]), droop = x.ar([1.9, 4.4, 1.3], [0.85, 3.8, 1.4], RED, 0.07);
    const drift = x.bad('ONE ARM DRIFTS DOWN', [1.6, 6.5, 1]), call = x.call([2.6, 5.6, 1.2], 'CALL NOW · EVEN IF IT FADES'), clock = x.clock([2.7, 5.3, 1.2], 0.7, 'LAST WELL: 9:40'), cup = x.cy(0.25, 0.5, [-2.6, 3, 1.6], x.mats.white), pill = x.cap(0.1, 0.3, [-1.9, 3, 1.6], x.col(0xf4f1e8)), nos = [x.no([-2.6, 3.1, 2], 0.7), x.no([-1.9, 3.1, 2], 0.5)], t8 = x.good('TIME LOST IS BRAIN LOST', [0, 6.6, 1]);
    return {focus: {face: [0, 4.4, 0.6], bust: [0, 3.9, 0.4], brain: [0, 4.8, 0.5], mouth: [0.2, 4.1, 1], low: [0, 2.9, 0.4]}, shots: ['c:face*1.5', 'm:bust*0.9', 'c:brain*1.5', 'm:bust*0.9', 'c:mouth*1.3', 'm:low*1.2', 'm:bust*0.9', 'm:bust*0.9', 'm:bust*0.95'],
      update(s, n) {
        const d = n === 0 ? q(0, 0.15, 0.6) : n === 4 ? 0.4 + 0.6 * q(4, 0.2, 0.6) : 1, smile = n === 4 ? q(4, 0.1, 0.5) : 0; mR.rotation.z = -0.5 * d; mR.position.y = 3.85 - 0.08 * d; mL.rotation.z = -0.35 * smile; lidR.position.y = 4.92 - 0.09 * d;
        const cut = n === 2; head.material.transparent = cut; head.material.opacity = cut ? 0.28 : 1; head.material.depthWrite = !cut; x.show(cut, brain, vessel, clot, dead, t2); dead.scale.setScalar(0.4 + q(2) * 0.9);
        x.show(n === 0, jumble); x.show(n === 1, t1); const active = n === 4 ? 0 : n === 5 ? (q(5) < 0.5 ? 1 : 2) : n === 6 ? 3 : -1;
        tiles.forEach((t, i) => { t.material = i === active ? hot[i].material : plain[i]; t.visible = n >= 3 && n <= 6 && (n > 3 || q(3) > i * 0.2); }); x.show(n === 4, droop);
        const raise = n === 5 ? q(5, 0.05, 0.25) : 0, fall = n === 5 ? q(5, 0.28, 0.48) : 0; arms[0].rotation.x = -1.5 * raise; arms[1].rotation.x = -1.5 * raise + 0.9 * fall; x.show(n === 5 && q(5) > 0.3 && q(5) < 0.5, drift); x.show(n === 5 && q(5) >= 0.5, speech);
        x.show(n === 6, call); x.show(n === 7, clock, cup, pill, nos); clock.userData.set(q(7)); x.show(n === 8, t8);
      }};
  },
  sugar(x) {
    const {q} = x; room(x, false); const p = x.P(0x6a8f5a, {scale: 2.2}), h = x.P(0x2f6f9a, {scale: 2.2}); x.bx([2.6, 0.2, 1.8], [2.6, 2.3, 1], x.mats.teak); const chair = x.bx([1.5, 1.1, 1.3], [0, 0.55, 0.5], x.col(0x8a6a4a)); for (const px of [1.5, 3.7]) x.cy(0.1, 1.2, [px, 1.75, 1], x.mats.teak);
    const sweat = Array.from({length: 7}, () => x.sp(0.07, [0, 0, 0], x.glow(BLUE))), swirl = x.mk(new THREE.TorusGeometry(0.45, 0.05, 8, 24, 4.5), x.glow(AMBER));
    const pan = x.panel([-4.4, 4.6, 1], 'BRAIN FUEL', 3.2, 3.6), brain = x.sp(0.8, [0, 0.2, 0.2], x.col(0xe894a3), pan); brain.scale.set(1.1, 0.8, 0.4); x.tg('BRAIN', [0, 0.2, 0.6], {parent: pan, w: 1.1, h: 0.36}); x.bx([2.4, 0.4, 0.08], [0, -1.2, 0.1], x.mats.white, pan); const fuel = x.bx([2.3, 0.3, 0.1], [0, -1.2, 0.14], x.glow(GREEN), pan); x.tg('GLUCOSE', [0, -0.75, 0.2], {parent: pan, w: 1.3, h: 0.34});
    const juice = x.cy(0.22, 0.6, [2.1, 2.7, 1.2], x.glow(0xf2901c)), tabs = [0, 1, 2, 3].map(i => x.cy(0.13, 0.07, [2.8 + (i % 2) * 0.32, 2.44, 1 + Math.floor(i / 2) * 0.32], x.mats.white)), tj = x.good('≈15 g FAST SUGAR', [2.6, 3.6, 1.2]);
    const clock = x.clock([2.8, 5.2, 1], 0.7, 'RECHECK IN 15 MIN'), diet = x.cy(0.2, 0.6, [2.2, 2.7, 1.2], x.mats.steel), choc = x.bx([0.7, 0.14, 0.4], [3.1, 2.47, 1.2], x.col(0x4a2c1a)), nos = [x.no([2.2, 3.4, 1.4], 0.6), x.no([3.1, 3.0, 1.4], 0.6)], td = x.bad('DIET: NO SUGAR · CHOCOLATE: TOO SLOW', [2.6, 4.2, 1.2]);
    const cup = x.cy(0.2, 0.5, [0, 0, 0], x.mats.white), noCup = x.no([0, 0, 0], 0.7), t5 = x.bad('DROWSY? NOTHING BY MOUTH', [0, 5.2, 1]), call = x.call([3, 3.6, 1.2]), kit = x.bx([0.9, 0.3, 0.6], [-3, 0.3, 2.6], x.col(0xf06a1c)), tk = x.tg('GLUCAGON: IF PRESCRIBED AND TRAINED', [-1.5, 2.2, 2.6]), side = x.good('ON THEIR SIDE IF BREATHING', [0, 2.9, 2]);
    const pen = x.grp([2.6, 2.6, 1.2]); x.cy(0.14, 1.6, [0, 0, 0], x.col(0x2f6f9a), pen).rotation.z = PI / 2; x.cy(0.03, 0.4, [0.95, 0, 0], x.mats.steel, pen).rotation.z = PI / 2; const noPen = x.no([2.6, 3.3, 1.5], 0.6), tp = x.bad('NO INSULIN FOR A COLLAPSE', [2, 3.4, 2.4]), t8 = [x.good('AWAKE: SUGAR', [-2, 3.6, 2]), x.good('UNCONSCIOUS: AMBULANCE', [2, 3.6, 2])];
    return {focus: {p: p.g, up: [0, 3.3, 1], pan: [-4.4, 4.5, 1], table: [1.3, 3, 1.1], floor: [0, 1, 2.2], pen: [2.4, 2.8, 1.2]}, shots: ['m:up*0.8', 'm:pan*1.1', 'm:table', 'm:up*0.95', 'c:table*1.4', 'm:up*0.85', 'm:floor*0.9', 'c:pen*1.2', 'w:floor*0.6'],
      update(s, n) {
        p.reset(); h.reset(); const down = n >= 6; x.show(n === 0, swirl); const hp = p.headPos(); swirl.position.set(hp[0], hp[1] + 0.7, hp[2]); swirl.rotation.set(PI / 2, 0, s * 4);
        sweat.forEach((d, i) => { d.visible = n <= 1; const t = (s * 0.8 + i / 7) % 1; d.position.set(Math.sin(i * 2.3) * 0.4, 3.9 - t * 1.4, 1.45 + Math.cos(i) * 0.1); });
        x.show(n === 1, pan); fuel.scale.x = 1 - 0.85 * q(1, 0.1, 0.9); fuel.position.x = -1.15 * 0.85 * q(1, 0.1, 0.9); fuel.material.emissive.setHex(q(1) > 0.6 ? RED : GREEN); fuel.material.color.setHex(q(1) > 0.6 ? RED : GREEN);
        x.show(n === 2 || n === 3, juice, tabs); x.show(n === 2, tj); juice.position.set(2.1 - q(2, 0.4, 0.9) * 1.5, 2.7 + q(2, 0.4, 0.9) * 0.9, 1.2 + q(2, 0.4, 0.9) * 0.3); x.show(n === 3, clock); clock.userData.set(q(3));
        x.show(n === 4, diet, choc, nos, td); x.show(n === 5, cup, noCup, t5); cup.position.set(1.2, 3.6, 1.6); noCup.position.set(1.2, 4.3, 1.8); x.show(n === 6 || n === 8, call); x.show(n === 6, kit, tk, side); x.show(n === 7, pen, noPen, tp); x.show(n === 8, t8);
        x.show(n >= 2 && n !== 7 && n !== 4, h.g); x.show(!down, chair);
        if (!down) { p.sit(1).arms(0.2, 0.2, n === 2 && q(2) > 0.5 ? 1.6 : 0.5).shiver(s, n <= 1 ? 1.4 : n === 5 ? 0 : 0.5).at(0, 1.1, 1, 0); p.body.rotation.x = n === 5 ? 0.5 : 0; h.arms(0.2, 0.2, 1.1).at(3.4, 0, -0.9, -0.5); }
        else { p.lie(1, -1).at(0, 0, 2.2, PI / 2); p.body.rotation.y = PI / 2; p.body.position.y = 0.3; p.legR.rotation.x = -1; p.armR.rotation.x = -1.4; h.sit(0.5).arms(0.2, n === 6 ? 2.3 : 0.3, 0.8, 0).at(0.4, 0, 0.2, 0); }
      }};
  },
  allergy(x) {
    const {q} = x; room(x, false); const p = x.P(0x7a5c9a, {scale: 2.2}), h = x.P(0x2f6f9a, {scale: 2.2}), lips = x.sp(0.05, [0, 1.52, 0.13], x.glow(RED), p.body), hives = Array.from({length: 12}, (_, i) => x.sp(0.028, [Math.sin(i * 2.4) * 0.2, 1.05 + (i % 6) * 0.09, 0.2 - Math.abs(Math.sin(i * 2.4)) * 0.06], x.glow(RED), p.body));
    const wheeze = [0, 1, 2].map(() => x.mk(new THREE.TorusGeometry(0.3, 0.025, 8, 24, 2), x.glow(0x9fd4f2)));
    const pan = x.panel([-4.4, 4.6, 1], 'AIRWAY (CUTAWAY)', 3.2, 3.8), wall = [-1, 1].map(sd => x.cap(0.3, 1.8, [sd * 0.75, 0.2, 0.2], x.col(0xe4878c), pan)), air = x.cy(0.2, 2.2, [0, 0.2, 0.2], x.glow(0x9fd4f2), pan), bp = x.bx([0.3, 1, 0.1], [1.25, -0.9, 0.14], x.glow(RED), pan); x.tg('BLOOD PRESSURE DROPS', [-0.2, -1.6, 0.2], {parent: pan, w: 2.2, h: 0.34}); x.bad('AIRWAY SWELLS SHUT', [0, 1.25, 0.2], {parent: pan, w: 2.6, h: 0.36});
    const box = x.bx([1.2, 0.7, 0.3], [2.8, 3.4, 1.2], x.mats.white), noBox = x.no([3.5, 4, 1.5], 0.45), t2 = x.bad('TABLETS ARE NOT THE TREATMENT', [2, 4.4, 1.2]);
    const thigh = x.cap(0.75, 4.4, [12, 2.2, 1], x.col(0x4a5a7a)); thigh.rotation.z = PI / 2; x.sp(0.8, [14.6, 2.2, 1], x.col(0x4a5a7a)); const target = ring(x.k, 0.4, GREEN); target.position.set(11.6, 2.97, 1); x.scene.add(target);
    const mkPen = () => { const g = x.grp(); x.cy(0.2, 2, [0, 0, 0], x.col(AMBER), g); x.cy(0.21, 0.3, [0, 1.1, 0], x.col(0x2f6f9a), g); x.cy(0.16, 0.25, [0, -1.1, 0], x.col(0xf06a1c), g); return g; }; const pen = mkPen(), pen2 = mkPen();
    const hold = x.clock([10, 5, 1.4], 0.5, 'HOLD AS THE LABEL SAYS'), t3 = x.good('EPINEPHRINE · EARLY', [2.4, 5.4, 1.2]), t4 = x.good('OUTER MID-THIGH', [11.6, 5.9, 1.2]), call = x.call([2.8, 4.6, 1.4], 'CALL EVEN IF THEY IMPROVE'), raised = x.bx([1.4, 0.9, 1.4], [2.9, 0.45, 2.6], x.mats.linen);
    const t6 = x.good('LIE DOWN · OR SIT IF BREATHING IS HARD', [0, 3.4, 2.6]), noStand = x.bad('NO STANDING OR WALKING', [0, 2.8, 2.6]), c2 = x.clock([3.6, 4.6, 1.4], 0.6, 'SECOND DOSE AFTER 5 MIN IF NEEDED'), t8 = x.good('EPINEPHRINE FIRST · AMBULANCE ALWAYS', [0, 3.8, 2.6]);
    return {focus: {up: [0, 3.5, 0.6], pan: [-4.4, 4.5, 1], box: [2.4, 3.7, 1.2], pen: [2.6, 4.1, 1.2], thigh: [11.6, 3.6, 1], floor: [0.6, 1.2, 2.6]}, shots: ['m:up*0.8', 'm:pan*1.1', 'c:box*1.3', 'c:pen*1.2', 'c:thigh*1.35', 'm:up', 'm:floor', 'c:pen*1.4', 'w:floor*0.62'],
      update(s, n) {
        p.reset(); h.reset(); const down = n >= 6; lips.scale.setScalar(1 + (n === 0 ? q(0) : 1) * 0.9); hives.forEach((v, i) => { v.visible = n > 0 || q(0) > i * 0.07; });
        wheeze.forEach((w, i) => { w.visible = n <= 3; const t = (s * 0.8 + i / 3) % 1, hp = p.headPos(); w.position.set(hp[0] + 0.5 + t, hp[1] - 0.1, hp[2] + 0.4); w.scale.setScalar(0.5 + t * 1.2); });
        x.show(n === 1, pan); const tight = q(1, 0.1, 0.8); wall.forEach((w, i) => { w.position.x = (i ? 1 : -1) * (0.75 - 0.4 * tight); }); air.scale.set(1 - 0.75 * tight, 1, 1 - 0.75 * tight); bp.scale.y = 1 - 0.7 * tight; bp.position.y = -0.9 - 0.35 * tight;
        x.show(n === 2, box, noBox, t2); x.show(n === 3 || n === 4, pen); x.show(n === 3, t3); x.show(n === 4, t4, hold, target); hold.userData.set(q(4, 0.5, 1));
        if (n === 3) { pen.position.set(2.6, 4.1, 1.2); pen.rotation.set(0, 0, 0.5 + Math.sin(s * 2) * 0.1); pen.scale.setScalar(x.pulse(4, 0.05)); } else { pen.rotation.set(0, 0, 0); pen.scale.setScalar(1); pen.position.set(11.6, 5.4 - q(4, 0.1, 0.45) * 1.2, 1); }
        x.show(n === 5 || n === 8, call); x.show(down, raised); x.show(n === 6, t6, noStand); x.show(n === 7, c2, pen2); pen2.position.set(2.2, 4, 1.4); pen2.rotation.z = 0.5; c2.userData.set(q(7)); x.show(n === 8, t8);
        if (!down) { p.arms(0.3, 0.3, 1.6).breathe(s, 10, 0.12).at(0, 0, 0.6, 0); h.arms(0.2, n === 5 ? 2.3 : 0.2, 1, 0).at(2.6, 0, -0.6, -0.5); x.show(n === 5, h.g); }
        else { p.lie(1, -1).breathe(s, 5, 0.08).at(0, 0, 2.6, PI / 2); p.legL.rotation.x = p.legR.rotation.x = -0.45; h.sit(0.5).arms(0.2, 0.2, 1).at(-0.6, 0, 0.6, 0); }
      }};
  },
  nose(x) {
    const {q} = x; room(x, false); const g = x.grp([0, 3.4, 0]), skin = x.col(SKIN), head = x.sp(1.5, [0, 1, 0], skin, g); head.scale.set(0.85, 1, 0.95); const neck = x.cy(0.55, 1.4, [0, -0.8, 0], x.clear(SKIN, 1), g);
    for (const px of [-0.5, 0.5]) { x.sp(0.2, [px, 1.3, 1.25], x.mats.white, g); x.sp(0.1, [px, 1.3, 1.41], x.col(0x2b2f38), g); } const bridge = x.cap(0.14, 0.4, [0, 1.15, 1.42], x.col(0xcf9672), g), soft = x.sp(0.27, [0, 0.72, 1.55], x.clear(0xdba58a, 1), g);
    const mouth = x.sp(0.16, [0, 0.2, 1.36], x.col(0x5a1c18), g); mouth.scale.set(1.5, 0.4, 0.4); const vessels = [0, 1, 2, 3].map(i => x.tb([[0, 0.9, 1.5], [0.04 * (i - 1.5), 0.78, 1.6], [0.07 * (i - 1.5), 0.62 + i * 0.02, 1.62]], 0.018, x.glow(RED), g));
    const throat = x.tb([[0, 0.7, 1.3], [0, 0.5, 0.6], [0, 0, 0.2], [0, -1.2, 0.1]], 0.08, x.glow(RED), g), drops = Array.from({length: 5}, () => x.sp(0.07, [0, 0, 0], x.glow(RED), g));
    const thumb = x.cap(0.14, 0.7, [0, 0, 0], skin, g), finger = x.cap(0.14, 0.7, [0, 0, 0], skin, g), ts = x.good('PINCH THE SOFT PART', [0, 6.2, 1]), tb = x.bad('NOT THE BONY BRIDGE', [0, 5.6, 1]);
    const clock = x.clock([2.6, 5.4, 1], 0.75, '10–15 MIN · NO PEEKING'), tissue = x.bx([0.7, 0.5, 0.1], [1.6, 4.1, 1.8], x.mats.white), noT = x.no([2.1, 4.6, 2.1], 0.4), bowl = x.cy(0.6, 0.3, [-1.6, 1.5, 1.6], x.mats.white, undefined, 0.4), call = x.call([2.6, 5.2, 1.2], 'GET URGENT ADVICE');
    const t1 = x.bad('BLOOD RUNS DOWN THE THROAT', [0, 6.3, 0.6]), t2 = x.tg('TINY VESSELS ON THE SEPTUM', [0, 5.6, 1]), t3 = x.good('UPRIGHT · LEAN FORWARD · MOUTH BREATHE', [0, 6.3, 0.6]), t6 = x.bad('NO BLOWING OR PICKING FOR A DAY', [0, 6.3, 0.6]), s7 = [x.bad('STILL BLEEDING · HEAVY', [-2.2, 6.2, 1]), x.bad('DIZZY · INJURY · BLOOD THINNERS', [-1.4, 5.6, 1])], t8 = x.good('LEAN FORWARD · PINCH LOW · WAIT', [0, 6.3, 0.6]);
    return {focus: {face: [0, 4.2, 0.6], nose: [0, 4.1, 1.5], side: [0, 3.9, 0.4]}, shots: ['c:face*1.5', 's:side*1.15', 'c:nose', 's:side*1.15', 'c:nose*1.1', 'c:face*1.55', 'c:face*1.55', 'm:face*0.9', 'c:face*1.5'],
      update(s, n) {
        const tilt = n === 1 ? -0.55 * q(1, 0, 0.4) : n >= 3 ? 0.3 * (n === 3 ? q(3, 0, 0.4) : 1) : 0; g.rotation.x = tilt; const pinch = n === 4 ? q(4, 0.2, 0.6) : n >= 5 && n !== 7 ? 1 : 0;
        neck.material.opacity = n === 1 ? 0.35 : 1; neck.material.depthWrite = n !== 1; x.show(n === 1, throat, t1); soft.material.opacity = n === 2 ? 0.4 : 1; x.show(n === 2, vessels, t2); mouth.scale.y = n >= 3 ? 1 : 0.4;
        drops.forEach((d, i) => { d.visible = n === 0 || n === 2 || n === 3 || n === 6; const t = (s * 0.7 + i / 5) % 1; d.position.set(0.08 * (i % 2 ? 1 : -1), 0.55 - t * 1.6, 1.6); });
        x.show(pinch > 0, thumb, finger); thumb.position.set(-0.75 + 0.42 * pinch, 0.72, 1.62); finger.position.set(0.75 - 0.42 * pinch, 0.72, 1.62); thumb.rotation.z = 0.5; finger.rotation.z = -0.5; soft.scale.x = 1 - 0.3 * pinch;
        x.show(n === 4, ts, tb); x.show(n === 3, t3); x.show(n === 5, clock); clock.userData.set(q(5)); x.show(n === 6, tissue, noT, bowl, t6); s7.forEach((t, i) => { t.visible = n === 7 && q(7) > i * 0.35; }); x.show(n === 7, call); x.show(n === 8, t8);
      }};
  },
  eye(x) {
    const {q} = x; x.bx([60, 0.3, 40], [0, -0.15, 0], x.col(0xb9b3a6, {roughness: 1})); x.bx([60, 16, 0.3], [0, 8, -5], x.col(0xdfe6e4, {roughness: 1}));
    const g = x.grp([0, 3.6, 0]), skin = x.col(SKIN); x.bx([7, 5, 0.6], [0, 0, -0.9], skin, g); const ball = x.sp(1.5, [0, 0, 0], x.mats.white, g), iris = x.sp(0.72, [0, 0, 0.92], x.col(0x4a7a9a), g); iris.scale.z = 0.45; const pupil = x.sp(0.34, [0, 0, 1.2], x.col(0x121416), g); pupil.scale.z = 0.3;
    const cornea = x.mk(new THREE.SphereGeometry(0.95, 28, 18, 0, PI * 2, 0, PI / 2.6), x.clear(0xbfe6f5, 0.4), [0, 0, 0.68], g); cornea.rotation.x = PI / 2;
    const lidU = x.grp([0, 0, 0], g), lidL = x.grp([0, 0, 0], g); x.mk(new THREE.SphereGeometry(1.58, 28, 14, 0, PI * 2, 0, PI / 2.3), skin, [0, 0, 0], lidU); x.mk(new THREE.SphereGeometry(1.58, 28, 14, 0, PI * 2, PI - PI / 3.2, PI / 3.2), skin, [0, 0, 0], lidL);
    const grit = x.mk(new THREE.DodecahedronGeometry(0.1, 0), x.col(0x2b2f38), [0, 0, 0], g), scratch = x.tb([[-0.5, 0.15, 1.6], [0, 0.1, 1.66], [0.5, 0.2, 1.6]], 0.02, x.glow(RED), g), nerves = Array.from({length: 14}, (_, i) => x.sp(0.045, [Math.sin(i * 2.4) * 0.55, Math.cos(i * 2.4) * 0.55, 1.5], x.glow(AMBER), g));
    const finger = x.cap(0.3, 1.6, [0, 0, 0], skin, g), tears = Array.from({length: 6}, () => x.sp(0.07, [0, 0, 0], x.glow(BLUE), g)), bottle = x.cy(0.3, 1, [-2.6, 1.6, 1.8], x.col(0xdfe9ee), g), rinse = Array.from({length: 9}, () => x.sp(0.09, [0, 0, 0], x.glow(BLUE), g)), flow = x.ar([-1.6, -1.9, 1.8], [1.6, -1.9, 1.8], BLUE, 0.07, g);
    const tw = x.grp([2, 0.8, 2.4], g); for (const sd of [-1, 1]) x.bx([0.06, 1.8, 0.12], [sd * 0.08, 0.9, 0], x.mats.steel, tw).rotation.z = -sd * 0.08; tw.rotation.z = 1.9; const swab = x.grp([2, -0.8, 2.4], g); x.cy(0.035, 1.8, [0, 0.9, 0], x.mats.white, swab); x.sp(0.12, [0, 0, 0], x.mats.white, swab); swab.rotation.z = 1.4;
    const nos = [x.no([1.4, 0.9, 2.6], 0.6, g), x.no([1.4, -0.8, 2.6], 0.6, g)], tapG = tapOn(x, [0, 5.6, 1.9], 2.6), clock = x.clock([2.4, 6, 1.2], 0.7, '15+ MIN · THEN GET HELP'), shard = x.mk(new THREE.ConeGeometry(0.1, 0.9, 6), x.mats.steel, [0.3, 0.2, 1.8], g); shard.rotation.x = PI / 2.4;
    const cupM = x.cy(1.25, 1.5, [0, 0, 2.2], x.clear(0xf4f1e8, 0.75), g, 0.85); cupM.rotation.x = PI / 2; const call = x.call([2.4, 6.2, 1.2], 'EMERGENCY CARE');
    const t1 = x.bad('RUBBING DRAGS IT ACROSS', [0, 5.9, 1]), t2 = x.tg('CORNEA · PACKED WITH NERVE ENDINGS', [0, 5.9, 1]), t3 = x.good('BLINK · LET TEARS WORK', [0, 5.9, 1]), t4 = x.good('INNER CORNER → OUTWARD', [0, 1.3, 1.8]), t5 = x.bad('NOTHING TOUCHES THE EYEBALL', [0, 5.9, 1]), t7 = x.bad('DON\'T PRESS OR PULL · COVER LOOSELY', [0, 6, 1]), t8 = x.good('RINSE · NEVER RUB', [0, 5.9, 1]);
    return {focus: {eye: [0, 3.7, 1], side: [0, 3.7, 0.8]}, shots: ['m:eye*0.9', 'c:eye*1.45', 's:side*1.1', 'c:eye*1.6', 'm:eye*0.9', 'm:eye*0.9', 'm:eye', 'm:eye*0.95', 'm:eye*0.9'],
      update(s, n) {
        const blink = n === 3 ? Math.max(0, Math.sin(s * 5)) : n === 1 ? 0.55 : 0; lidU.rotation.x = -0.75 + blink * 0.75; lidL.rotation.x = 0.35 - blink * 0.3;
        const gx = n === 0 ? [3 - q(0, 0, 0.5) * 2.7, 1.2 - q(0, 0, 0.5) * 1.0, 3 - q(0, 0, 0.5) * 1.4] : n === 1 ? [Math.sin(s * 5) * 0.5, 0.15, 1.6] : n === 2 ? [0.3, 0.2, 1.62] : n === 3 ? [0.3 - q(3) * 1.5, 0.2 - q(3) * 0.9, 1.6] : n === 4 ? [-1.2 + q(4, 0.2, 0.8) * 3.4, -0.7 - q(4, 0.2, 0.8) * 0.8, 1.7] : [0, -9, 0];
        grit.position.set(...gx); grit.visible = n <= 4; x.show(n === 1 || n === 2, scratch); scratch.scale.x = n === 1 ? q(1) : 1; x.show(n === 2, nerves, t2); nerves.forEach((v, i) => v.scale.setScalar(x.pulse(5 + i % 3, 0.35)));
        x.show(n === 0 && q(0) > 0.5 || n === 1, finger); finger.position.set(n === 1 ? Math.sin(s * 5) * 0.7 : 2.6 - q(0, 0.5, 1) * 1.6, n === 1 ? 0.9 : 1.6 - q(0, 0.5, 1) * 0.5, 2.3); finger.rotation.z = 0.5; x.show(n === 1, t1); x.show(n === 3, t3);
        tears.forEach((d, i) => { d.visible = n === 3; const t = (s * 0.6 + i / 6) % 1; d.position.set(-1.2 + (i % 3) * 0.2, -0.9 - t * 1.4, 1.55); });
        x.show(n === 4, bottle, flow, t4); rinse.forEach((d, i) => { d.visible = n === 4 || n === 6; const t = (s * 0.8 + i / 9) % 1; d.position.set(n === 4 ? -1.6 + t * 3.4 : (i % 3 - 1) * 0.5, n === 4 ? 0.3 - Math.sin(t * PI) * 0.5 - t * 0.9 : 1.4 - t * 3.4, 1.7); });
        x.show(n === 5, tw, swab, nos, t5); tw.position.x = 2.6 - q(5, 0, 0.4) * 0.6; x.show(n === 6, tapG, clock); clock.userData.set(q(6)); x.show(n === 7, shard, t7); x.show(n === 7 && q(7) > 0.45, cupM); cupM.position.z = 3.6 - q(7, 0.45, 0.75) * 1.4; x.show(n === 7 && q(7) > 0.75, call); x.show(n === 8, t8);
      }};
  },
  burn(x) {
    const {q} = x; room(x); const g = x.grp([0, 2.3, 0.4]), skin = x.col(SKIN); x.bx([2.6, 0.7, 2.8], [0, 0, 0], skin, g); const fingers = [-0.96, -0.32, 0.32, 0.96].map(px => { const f = x.cap(0.3, 1.7, [px, 0, -2.5], skin, g); f.rotation.x = PI / 2; return f; });
    const th = x.cap(0.32, 1.1, [-1.8, 0, -0.4], skin, g); th.rotation.set(PI / 2, 0, 0.8); x.cap(0.75, 1.6, [0, -0.1, 2.5], skin, g).rotation.x = PI / 2; const scald = x.sp(1, [0.2, 0.3, -0.1], x.col(0xb5382c), g); scald.scale.set(1.1, 0.14, 1.2); const blister = x.sp(0.2, [0.5, 0.45, -0.3], x.col(0xe9b0a0), g);
    const kettle = x.grp([-2.8, 5.2, 0]); x.cy(0.7, 1.1, [0, 0, 0], x.mats.steel, kettle); x.cy(0.1, 0.9, [0.8, 0.2, 0], x.mats.steel, kettle).rotation.z = -1; const splash = Array.from({length: 10}, () => x.sp(0.09, [0, 0, 0], x.glow(0xcfe8f2)));
    const butter = x.bx([0.9, 0.5, 0.6], [-3, 3.2, 1.6], x.col(0xf2d36a)), ice = [0, 1, 2].map(i => x.bx([0.4, 0.4, 0.4], [2.6 + (i % 2) * 0.45, 3.1 + Math.floor(i / 2) * 0.42, 1.6], x.clear(0xbfe6f5, 0.8))), nos = [x.no([-3, 3.4, 2.1], 0.8), x.no([2.8, 3.4, 2.1], 0.8)], t1 = x.bad('BUTTER TRAPS HEAT · ICE HARMS SKIN', [0, 5.2, 1]);
    const pan = x.panel([5, 4.4, 1], 'SKIN LAYERS', 3.2, 3.8); [[0.9, 0xe9b89a, 'SURFACE'], [0.1, 0xd88a78, 'DEEPER SKIN'], [-0.9, 0xe6c56a, 'FAT']].forEach(([py, c, name]) => { x.bx([2.8, 0.85, 0.1], [0, py - 0.1, 0.1], x.col(c), pan); x.tg(name, [0.7, py - 0.1, 0.24], {parent: pan, w: 1.3, h: 0.3}); }); const heatBand = x.bx([2.8, 0.3, 0.12], [0, 1, 0.18], x.glow(0xff7a18), pan), tp = x.bad('HEAT KEEPS SINKING', [0, -1.6, 0.2], {parent: pan});
    const tap = tapOn(x, [0.2, 4.2, 0.3], 2.9), clock = x.clock([2.9, 5.2, 1], 0.75, '20 MINUTES'), t4 = x.good('STILL HELPS UP TO 3 HOURS LATER', [0, 6.1, 1]), ringJ = x.mk(new THREE.TorusGeometry(0.36, 0.09, 10, 28), x.col(AMBER), [0.32, 0, -2.2], g), stuck = x.bx([0.7, 0.06, 0.6], [-0.7, 0.4, 0.5], x.col(0x5a7a9a), g);
    const t5 = x.good('RINGS OFF BEFORE SWELLING', [0.6, 4.6, -1]), t5b = x.bad('LEAVE ANYTHING STUCK', [-1.4, 3.6, 1.6]), film = x.bx([3.4, 0.03, 3.6], [0, 0, 0], x.clear(0xeaf6fb, 0.45), g), t6 = x.good('LOOSE COVER · DON\'T POP BLISTERS', [0, 5, 1]), call = x.call([2.8, 5, 1.2], 'SEEK CARE');
    const s7 = [x.bad('LARGE · FACE, HANDS, JOINTS', [-1.6, 5.4, 1]), x.bad('WHITE OR CHARRED SKIN', [-1.9, 4.8, 1]), x.bad('CHEMICAL OR ELECTRICAL', [-1.9, 4.2, 1])], t8 = x.good('COOL WATER · 20 MIN · NOTHING ELSE', [0, 6.1, 1]);
    return {focus: {hand: [0, 2.9, 0.2], pan: [5, 4.3, 1], ring: [0.3, 2.7, -1.6], wide: [0, 3.6, 0.4]}, shots: ['m:wide*0.85', 'c:wide*1.4', 'm:pan*1.1', 'c:wide*1.45', 'm:wide*0.85', 'c:ring*1.3', 'c:hand*1.5', 'm:wide*0.9', 'm:wide*0.85'],
      update(s, n) {
        const cool = n === 3 ? q(3) : n > 3 ? 1 : 0; scald.material.color.setHex(cool > 0.6 ? 0xd88780 : 0xb5382c); scald.visible = n > 0 || q(0) > 0.45; blister.visible = n >= 6;
        x.show(n === 0, kettle); kettle.rotation.z = -q(0, 0.1, 0.4) * 0.9; splash.forEach((d, i) => { d.visible = n === 0 && q(0) > 0.3 && q(0) < 0.8; const t = (s * 1.4 + i / 10) % 1; d.position.set(-1.9 + t * 2 + (i % 3) * 0.15, 5.1 - t * t * 2.4, 0.2 + (i % 3 - 1) * 0.2); });
        x.show(n === 0 && q(0) > 0.6 || n === 1, butter, ice); x.show(n === 1, nos, t1); x.show(n === 2, pan); heatBand.position.y = 1 - q(2, 0.1, 0.9) * 1.9;
        x.show(n === 3 || n === 4 || n === 8, tap, clock); clock.userData.set(n === 3 ? q(3) : 1); x.show(n === 4, t4); ringJ.position.z = -2.2 - (n === 5 ? q(5, 0.1, 0.6) : n > 5 ? 1 : 0) * 2.4; ringJ.visible = n <= 5; x.show(n === 5, t5, stuck); x.show(n === 5 && q(5) > 0.6, t5b);
        x.show(n === 6 || n === 7, film); film.position.set(0, 0.62 + (n === 6 ? (1 - q(6, 0, 0.5)) * 2 : 0), -0.4); x.show(n === 6, t6); s7.forEach((t, i) => { t.visible = n === 7 && q(7) > i * 0.25; }); x.show(n === 7, call); x.show(n === 8, t8);
      }};
  },
  puncture(x) {
    const {q} = x; x.land(x.col(0x6f5a3c, {roughness: 1})); const skin = x.col(SKIN), g = x.grp([0, 2, 0]); x.bx([1.6, 0.9, 3.6], [0, 0, 0], skin, g); x.sp(0.85, [0, 0.1, -1.7], skin, g); x.cap(0.6, 2.2, [0, 1.5, 1.3], skin, g); [-0.5, -0.17, 0.17, 0.5].forEach(px => x.sp(0.24, [px, -0.1, -2.45], skin, g));
    x.bx([5, 0.25, 1.2], [0, 0.13, -0.6], x.mats.cedar); const nail = x.cy(0.07, 1.3, [0, 0.8, -0.6], x.col(0x8a5a3a)), hole = x.sp(0.1, [0.82, -0.2, -0.6], x.glow(RED), g);
    const pan = x.panel([5, 3.6, 0.6], 'INSIDE THE PUNCTURE', 3.4, 4); x.bx([3, 2.6, 0.1], [0, -0.2, 0.1], x.col(0xe4a48c), pan); const chan = x.cy(0.09, 1.9, [0, 0.1, 0.18], x.col(0x3a1a16), pan), lidSkin = x.bx([0.5, 0.14, 0.1], [0, 1.1, 0.22], x.col(SKIN), pan);
    const spores = Array.from({length: 7}, (_, i) => x.sp(0.07, [Math.sin(i * 2) * 0.12, -0.75 + (i % 3) * 0.1, 0.24], x.glow(AMBER), pan)), rods = Array.from({length: 5}, (_, i) => { const r = x.cap(0.045, 0.2, [Math.sin(i * 2) * 0.16, -0.6 + (i % 3) * 0.14, 0.26], x.glow(0x7ad06a), pan); r.rotation.z = i; return r; });
    const nerve = x.tb([[0.2, -0.8, 0.22], [0.8, -0.3, 0.22], [1.1, 0.5, 0.22], [1.3, 1.2, 0.22]], 0.05, x.glow(0xf2e36a), pan), tox = Array.from({length: 8}, () => x.sp(0.06, [0, 0, 0.3], x.glow(0xb06bd6), pan)), tp1 = x.bad('CLOSED · LOW OXYGEN', [0, -1.75, 0.2], {parent: pan}), tp2 = x.bad('TOXIN → NERVES', [0, -1.75, 0.2], {parent: pan});
    const soilSp = Array.from({length: 18}, (_, i) => x.sp(0.07, [-6 + Math.sin(i * 2.3) * 1.6, 0.08, 1 + Math.cos(i * 1.7) * 1.2], x.glow(AMBER))), ts = x.tg('SPORES: SOIL · DUST · MANURE', [-6, 1.6, 1]), rusty = x.cy(0.09, 1.6, [-3.4, 0.9, 1.6], x.col(0x9a4a2a)), tr = x.tg('RUST IS NOT THE CAUSE', [-3.4, 2.3, 1.6]);
    const p = x.P(0x5a6f8f, {scale: 2}), jaw = x.sp(0.07, [0, 1.5, 0.12], x.glow(RED), p.body), s4 = [x.bad('STIFF JAW', [-9, 5, 1]), x.bad('MUSCLE SPASMS', [-9, 4.4, 1]), x.bad('TROUBLE SWALLOWING', [-9, 3.8, 1])];
    const tap = tapOn(x, [1.05, 2.9, -0.6], 1.8), band = x.bx([1.75, 0.5, 1], [0, -0.2, -0.6], x.mats.white, g), t5 = x.good('RINSE · WASH AROUND · COVER', [0, 4.6, 0]), no5 = x.bad('NO DIGGING · NO FORCED BLEEDING', [0, 4, 0]);
    const shard = x.mk(new THREE.ConeGeometry(0.16, 1.5, 5), x.clear(0xbfe6f5, 0.8), [1.4, -0.1, 0.4], g); shard.rotation.z = PI / 2; const puller = x.cap(0.2, 1, [3, -0.1, 0.4], skin, g); puller.rotation.z = PI / 2; const no6 = x.no([2.6, 2.9, 0.9], 0.6), t6 = x.bad('LEAVE IT IN · GET CARE', [0, 4.4, 0]);
    const syr = x.grp([5, 3, 2]); x.cy(0.16, 1.4, [0, 0, 0], x.clear(0xdfe9ee, 0.6), syr).rotation.z = PI / 2; x.cy(0.02, 0.7, [1.05, 0, 0], x.mats.steel, syr).rotation.z = PI / 2; x.cy(0.2, 0.08, [-0.75, 0, 0], x.col(0x2f6f9a), syr).rotation.z = PI / 2;
    const t7 = x.good('ASK A CLINICIAN ABOUT A BOOSTER', [5, 4.1, 2]), t7b = x.tg('DIRTY WOUND: BOOSTER IF 5+ YEARS', [5, 2.1, 2]), t8 = x.good('THE BOOSTER MATTERS MORE THAN THE BANDAGE', [0, 4.9, 0]);
    return {focus: {foot: [0, 1.5, -0.4], pan: [5, 3.5, 0.6], soil: [-5, 0.9, 1.2], p: p.g, syr: [5, 3.1, 2], wide: [0, 2.2, 0]}, shots: ['l:foot*0.85', 'm:pan*1.15', 'm:soil', 'm:pan*1.1', 'm:p*0.85', 'm:foot*0.95', 'm:foot*0.95', 'c:syr*1.3', 'm:wide*0.95'],
      update(s, n) {
        p.reset(); const step = n === 0 ? q(0, 0.15, 0.55) : 1; g.position.y = n === 0 ? 3.4 - step * 2 : n === 5 || n === 6 ? 2.2 : 1.4 + (n >= 1 ? 0.6 : 0); x.show(n === 0, nail);
        x.show(n === 1 || n === 3, pan); lidSkin.visible = true; x.show(n === 1, tp1); x.show(n === 3, tp2, rods, nerve, tox); spores.forEach(sp => { sp.visible = n === 1 || n === 3 && q(3) < 0.3; }); rods.forEach(r => { r.visible = n === 3 && q(3) >= 0.3; });
        tox.forEach((t, i) => { const u = (s * 0.3 + i / 8) % 1; t.visible = n === 3 && q(3) > 0.45; t.position.set(0.2 + u * 1.1, -0.8 + u * 2, 0.3); });
        x.show(n === 2, soilSp, ts, rusty, tr); x.show(n === 4, p.g, jaw, s4); s4.forEach((t, i) => { t.visible = n === 4 && q(4) > i * 0.28; }); p.arms(0.6, 0.6, 0.5).at(-9, 0, 0, 0.3); p.body.rotation.x = n === 4 ? -0.25 - 0.08 * Math.sin(s * 9) : 0; jaw.scale.setScalar(x.pulse(7, 0.5));
        x.show(n === 5 && q(5) < 0.6, tap); x.show(n === 5, t5, no5); x.show(n === 5 && q(5) >= 0.6 || n >= 7, band); x.show(n === 6, shard, puller, no6, t6); x.show(n === 7, syr, t7, t7b); x.show(n === 8, t8); hole.visible = n >= 1 && n !== 6 && !band.visible;
      }};
  },
};

export function firstAid(c) { run(c, F, {sky: ['#758e9e', '#b9cad0', '#e5ded0']}); }
