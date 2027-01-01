// Shared staging for the Channel 3 survival batch: a poseable figure, per-stage camera shots that keep
// the subject large in a vertical frame, a screen-fixed stage label and small labelled props.
// Stylised educational diagrams drawn in code; not a medical or engineering simulation.
import {createKit, THREE} from './kit.mjs';
import {arrow, board, cross, tick, ground} from './props.mjs';
export {THREE};
export const PI = Math.PI, RED = 0xd62b1f, GREEN = 0x2f9e44, BLUE = 0x3a9ad9, AMBER = 0xe0a92a;
const WARN = /\b(NO|NOT|NEVER|DO NOT|DON'T)\b/;

function figure(k, cloth, {skin = 0xd9a07a, trousers = 0x2b2f38, scale = 1.5, ghost = false} = {}) {
  const g = new THREE.Group(), body = new THREE.Group(); g.add(body);
  const mat = color => ghost ? k.M({color: 0x8e959c, transparent: true, opacity: 0.5, depthWrite: false}) : k.M({color, roughness: 0.8});
  const C = mat(cloth), S = mat(skin), T = mat(trousers);
  const part = (geo, m, p, parent) => { const x = new THREE.Mesh(geo, m); x.position.set(...p); x.castShadow = !ghost; x.receiveShadow = true; parent.add(x); return x; };
  const torso = part(new THREE.CapsuleGeometry(0.2, 0.42, 6, 14), C, [0, 1.1, 0], body);
  const head = part(new THREE.SphereGeometry(0.15, 18, 14), S, [0, 1.58, 0], body);
  const limb = (x, y, len, r, m, hand) => { const pivot = new THREE.Group(); pivot.position.set(x, y, 0); body.add(pivot);
    part(new THREE.CapsuleGeometry(r, len, 4, 10), m, [0, -len / 2 - r, 0], pivot);
    if (hand) part(new THREE.SphereGeometry(r * 1.2, 10, 8), S, [0, -len - r * 2, 0], pivot); return pivot; };
  const armL = limb(-0.27, 1.36, 0.5, 0.06, C, true), armR = limb(0.27, 1.36, 0.5, 0.06, C, true);
  const legL = limb(-0.1, 0.78, 0.6, 0.075, T), legR = limb(0.1, 0.78, 0.6, 0.075, T);
  g.scale.setScalar(scale); g.userData.lift = 1.1 * scale;
  const f = {g, body, head, torso, armL, armR, legL, legR, cloth: C, skin: S, scale};
  f.reset = () => { body.rotation.set(0, 0, 0); body.position.set(0, 0, 0); for (const j of [armL, armR, legL, legR]) j.rotation.set(0, 0, 0);
    torso.scale.set(1, 1, 1); g.rotation.set(0, 0, 0); g.visible = true; return f; };
  f.at = (x, y, z, ry = 0) => { g.position.set(x, y, z); g.rotation.y = ry; return f; };
  // l/r: sideways raise in radians (PI = straight up); fl/fr: forward raise.
  f.arms = (l, r = l, fl = 0, fr = fl) => { armL.rotation.set(-fl, 0, -l); armR.rotation.set(-fr, 0, r); return f; };
  f.walk = (s, a = 1, rate = 7) => { const w = Math.sin(s * rate) * 0.55 * a; legL.rotation.x = w; legR.rotation.x = -w; armL.rotation.x = -w * 0.8; armR.rotation.x = w * 0.8; return f; };
  // dir -1: on the back, head away from +z; dir 1: face down, head toward +z (before g.rotation.y).
  f.lie = (t = 1, dir = -1) => { body.rotation.x = dir * PI / 2 * t; body.position.set(0, 0.22 * t, -dir * 0.85 * t); return f; };
  f.swim = (s, a = 1) => { f.lie(1, 1); armL.rotation.x = PI + Math.sin(s * 5) * 0.9 * a; armR.rotation.x = PI - Math.sin(s * 5) * 0.9 * a;
    legL.rotation.x = Math.sin(s * 9) * 0.3 * a; legR.rotation.x = -Math.sin(s * 9) * 0.3 * a; return f; };
  f.star = (t = 1) => { f.lie(1, -1); f.arms(1.9 * t); legL.rotation.z = -0.5 * t; legR.rotation.z = 0.5 * t; return f; };
  f.sit = (t = 1) => { legL.rotation.x = legR.rotation.x = -PI / 2 * t; body.position.y = -0.5 * t; return f; };
  f.shiver = (s, a = 1) => { body.rotation.z = Math.sin(s * 38) * 0.035 * a; return f; };
  f.breathe = (s, rate = 2, a = 0.06) => { const b = 1 + a * Math.sin(s * rate); torso.scale.set(b, 1, b * 1.15); return f; };
  f.wave = (s, right = true) => { (right ? armR : armL).rotation.set(0, 0, (right ? 1 : -1) * (2.5 + 0.4 * Math.sin(s * 8))); return f; };
  f.headPos = () => head.getWorldPosition(new THREE.Vector3()).toArray();
  return f;
}

// Stage label fixed to the screen, high in the frame; red for a warning, green for the closing rule.
function hud(k, labels) {
  k.scene.add(k.camera);
  const planes = labels.map((text, i) => {
    const warn = WARN.test(text), last = i === labels.length - 1, bg = warn ? '#c7372b' : last ? '#1f6f3a' : '#14202c';
    const t = k.canvasTex(1024, 288, (c, W, H) => {
      c.clearRect(0, 0, W, H); c.fillStyle = bg; c.beginPath(); c.roundRect(8, 8, W - 16, H - 16, 44); c.fill();
      c.strokeStyle = 'rgba(255,255,255,0.9)'; c.lineWidth = 8; c.stroke();
      const mark = warn || last, left = mark ? 190 : 40, words = text.split(' '); let lines = [text], px = 118;
      c.font = `900 ${px}px Arial, Helvetica, sans-serif`;
      if (c.measureText(text).width > W - left - 50 && words.length > 1) {
        let best = 1, gap = 1e9;
        for (let j = 1; j < words.length; j++) { const d = Math.abs(c.measureText(words.slice(0, j).join(' ')).width - c.measureText(words.slice(j).join(' ')).width); if (d < gap) { gap = d; best = j; } }
        lines = [words.slice(0, best).join(' '), words.slice(best).join(' ')]; px = 98;
      }
      c.font = `900 ${px}px Arial, Helvetica, sans-serif`;
      while (Math.max(...lines.map(l => c.measureText(l).width)) > W - left - 50) { px *= 0.95; c.font = `900 ${px}px Arial, Helvetica, sans-serif`; }
      c.fillStyle = '#ffffff'; c.textAlign = 'center'; c.textBaseline = 'middle';
      lines.forEach((l, j) => c.fillText(l, left + (W - left - 30) / 2, H / 2 + (j - (lines.length - 1) / 2) * px * 1.06 + px * 0.04));
      if (mark) { c.strokeStyle = '#ffffff'; c.lineWidth = 26; c.lineCap = 'round'; c.beginPath();
        if (warn) { c.moveTo(62, 90); c.lineTo(160, 198); c.moveTo(160, 90); c.lineTo(62, 198); } else { c.moveTo(56, 150); c.lineTo(98, 196); c.lineTo(168, 92); }
        c.stroke(); }
    }, [1, 1]);
    t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping;
    const m = new THREE.Mesh(new THREE.PlaneGeometry(1.52, 0.4275), new THREE.MeshBasicMaterial({map: t, transparent: true, depthTest: false, depthWrite: false, fog: false, toneMapped: false}));
    m.position.set(0, 0.99, -4); m.renderOrder = 999; m.visible = false; k.camera.add(m); return m;
  });
  return n => planes.forEach((m, i) => { m.visible = i === n; });
}

// Offsets from the subject. The stage label covers the top fifth and captions the lower fifth, so shots leave that room.
const SHOT = {w: [5.2, 5.4, 15.6], m: [3.4, 2.6, 9.1], c: [1.9, 1.4, 5.6], x: [1, 0.7, 3.4], t: [0.01, 12, 2.8], l: [-3.2, 0.3, 8], s: [8.6, 2, 2.4], b: [-3.6, 3, -8.4]};

export function run(c, builders, kitOptions = {}) {
  if (!builders[c.kind]) throw new Error('Unknown survival scene: ' + c.kind);
  const k = createKit({seed: c.seed, fov: 42, cues: Array.from({length: 10}, (_, i) => i * 6), ...kitOptions});
  const {scene, mats, M, smooth} = k, tags = [], waves = [], fit = [], tmp = new THREE.Vector3(), TAN = Math.tan(21 * PI / 180);
  const x = {k, scene, mats, M, smooth, THREE, s: 0, n: 0, p: 0, tags, waves};
  x.mk = (geo, mat, p = [0, 0, 0], parent = scene) => { const m = new THREE.Mesh(geo, mat); m.position.set(...p); m.castShadow = !mat.transparent; m.receiveShadow = true; parent.add(m); return m; };
  x.bx = (size, p, mat, parent) => x.mk(new THREE.BoxGeometry(...size), mat, p, parent);
  x.sp = (r, p, mat, parent) => x.mk(new THREE.SphereGeometry(r, 20, 14), mat, p, parent);
  x.cy = (r, h, p, mat, parent, r2 = r) => x.mk(new THREE.CylinderGeometry(r2, r, h, 24), mat, p, parent);
  x.cap = (r, len, p, mat, parent) => x.mk(new THREE.CapsuleGeometry(r, len, 8, 18), mat, p, parent);
  x.tb = (points, r, color, parent) => x.mk(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(points.map(p => new THREE.Vector3(...p))), 48, r, 10, false),
    typeof color === 'number' ? M({color, roughness: 0.8}) : color, [0, 0, 0], parent);
  x.col = (color, o = {}) => M({color, roughness: 0.75, ...o});
  x.clear = (color, opacity = 0.5) => new THREE.MeshPhysicalMaterial({color, transparent: true, opacity, roughness: 0.2, depthWrite: false, side: THREE.DoubleSide});
  x.glow = color => M({color, emissive: color, emissiveIntensity: 0.8});
  x.grp = (p = [0, 0, 0], parent = scene) => { const g = new THREE.Group(); g.position.set(...p); parent.add(g); return g; };
  x.P = (color = 0x28719a, o = {}) => { const f = figure(k, color, o); scene.add(f.g); return f; };
  x.ar = (from, to, color = RED, r = 0.1, parent = scene) => { const a = arrow(k, from, to, color, r); parent.add(a); return a; };
  x.tg = (text, p, {w, h = 0.46, bg = '#f4f1e8', fg = '#1c1e20', parent = scene} = {}) => {
    const b = board(k, text, {w: w || Math.min(Math.max(1.3, text.length * 0.2 + 0.4), parent === scene ? 99 : 2.9), h, bg, fg, size: 0.6}); b.position.set(...p); b.castShadow = false; parent.add(b);
    // Free-standing labels face the camera and draw over the scene; labels on a panel or prop stay flat on it.
    if (parent === scene) { tags.push(b); b.material.forEach(m => { m.depthTest = false; m.fog = false; m.transparent = true; }); b.renderOrder = 990; b.userData.base = b.position.clone(); b.userData.size = [b.geometry.parameters.width, h]; fit.push(b); } return b; };
  x.bad = (text, p, o = {}) => x.tg(text, p, {bg: '#c7372b', fg: '#ffffff', ...o});
  x.good = (text, p, o = {}) => x.tg(text, p, {bg: '#1f6f3a', fg: '#ffffff', ...o});
  x.no = (p, size = 0.7, parent = scene) => { const m = cross(k, size); m.position.set(...p); parent.add(m); tags.push(m); return m; };
  x.yes = (p, size = 0.7, parent = scene) => { const m = tick(k, size); m.position.set(...p); parent.add(m); tags.push(m); return m; };
  x.call = (p, text = 'CALL EMERGENCY SERVICES') => { const g = x.grp(p); x.bx([0.5, 0.9, 0.08], [0, -0.35, 0], x.col(0x1c1e20), g);
    x.bx([0.4, 0.62, 0.02], [0, -0.3, 0.05], x.glow(0x39c46a), g); const t = x.good(text, [0, 0.5, 0], {parent: g, w: Math.max(1.6, text.length * 0.2 + 0.4)}); tags.push(g); g.traverse(o => { if (o.isMesh) { o.renderOrder = 991; [].concat(o.material).forEach(m => { m.depthTest = false; m.fog = false; m.transparent = true; }); } });
    g.userData.base = g.position.clone(); g.userData.size = [t.geometry.parameters.width, 1.6]; g.userData.frac = 0.32; fit.push(g); return g; };
  x.clock = (p, r = 0.6, text = '') => { const g = x.grp(p), up = text ? 0.3 : 0; const face = x.cy(r, 0.06, [0, up, 0], mats.white, g); face.rotation.x = PI / 2;
    const rim = x.mk(new THREE.TorusGeometry(r, r * 0.09, 10, 40), x.col(0x1c1e20), [0, up, 0], g); rim.castShadow = false;
    const hand = x.grp([0, up, 0.05], g); x.bx([r * 0.09, r * 0.8, 0.03], [0, r * 0.4, 0], x.col(RED), hand); g.userData.set = t => { hand.rotation.z = -t * PI * 2; };
    let w0 = r * 2.2; if (text) { const t = x.tg(text, [0, up - r - 0.38, 0], {parent: g, w: Math.max(1.4, text.length * 0.2 + 0.4)}); w0 = Math.max(w0, t.geometry.parameters.width); }
    tags.push(g); g.traverse(o => { if (o.isMesh) { o.renderOrder = o.parent === hand ? 993 : o === face ? 991 : 992; o.material = [].concat(o.material).map(m => { const c = m.clone(); c.depthTest = false; c.fog = false; c.transparent = true; return c; }); if (o.material.length === 1) o.material = o.material[0]; } }); g.userData.base = g.position.clone(); g.userData.size = [w0, r * 2 + (text ? 0.8 : 0.1)]; g.userData.frac = text ? 0.36 : 0.26; fit.push(g); return g; };
  x.panel = (p, title, w = 3.4, h = 3.8) => { const g = x.grp(p); x.bx([w, h, 0.12], [0, 0, 0], x.col(0x18222c), g);
    x.bx([w + 0.16, h + 0.16, 0.06], [0, 0, -0.06], x.col(0xe9e2d2), g); const t = board(k, title, {w: w - 0.3, h: 0.42, bg: '#e0a92a', fg: '#1c1e20', size: 0.6});
    t.position.set(0, h / 2 - 0.36, 0.1); t.castShadow = false; g.add(t); return g; };
  x.land = (mat = mats.grass) => ground(k, {road: false, grass: mat});
  x.sea = ({y = 0, size = 80, color = 0x2484a8, bed = -3.4, bedMat = x.col(0xc3ad83, {roughness: 1}), z = -8, opacity = 0.74} = {}) => {
    x.bx([size, 0.4, size], [0, bed - 0.2, z], bedMat);
    const m = x.mk(new THREE.PlaneGeometry(size, size, 40, 40), new THREE.MeshPhysicalMaterial({color, roughness: 0.25, transparent: true, opacity, depthWrite: false, side: THREE.DoubleSide}), [0, y, z]);
    m.rotation.x = -PI / 2; m.renderOrder = 2; m.castShadow = false;
    waves.push(s => { const a = m.geometry.attributes.position; for (let i = 0; i < a.count; i++) a.setZ(i, 0.07 * Math.sin(a.getX(i) * 0.7 + s * 2) + 0.05 * Math.cos(a.getY(i) * 0.8 + s)); a.needsUpdate = true; });
    return m; };
  x.q = (i, a = 0, b = 1) => k.prog(x.s, i, a, b);
  x.on = (i, j = i) => x.n >= i && x.n <= j;
  x.show = (cond, ...objs) => objs.flat().forEach(o => { o.visible = !!cond; });
  x.lerp = (a, b, t) => a + (b - a) * t;
  x.pulse = (rate = 3, a = 0.1) => 1 + a * Math.sin(x.s * rate);

  const sc = builders[c.kind](x), label = hud(k, c.labels), look = new THREE.Vector3(), from = new THREE.Vector3();
  if (sc.shots.length !== 9) throw new Error('Scene needs nine shots: ' + c.kind);
  const target = key => { const v = typeof sc.focus[key] === 'function' ? sc.focus[key]() : sc.focus[key];
    if (!v) throw new Error('Unknown focus ' + key);
    return v.isObject3D ? look.copy(v.position).add(from.set(0, v.userData.lift || 0, 0)) : look.set(...v); };
  k.start((s, fixed) => {
    const n = Math.min(8, Math.max(0, Array.from({length: 9}, (_, i) => i).filter(i => s >= k.cue(i)).length - 1)), p = k.prog(s, n);
    x.s = s; x.n = n; x.p = p; label(n); waves.forEach(fn => fn(s)); sc.update(s, n, p);
    const shot = sc.shots[n], ease = fixed ? 0 : 0.1 * smooth(p);
    if (typeof shot === 'string') {
      const [style, rest = 'a'] = shot.split(':'), [key, size = '1'] = rest.split('*'), o = SHOT[style], z = Number(size) * (1 - ease);
      target(key); k.camera.position.set(look.x + o[0] * z, Math.max(look.y + o[1] * z, 0.35), look.z + o[2] * z);
    } else { look.set(...shot[1]); from.set(...shot[0]).lerp(look, ease * 0.6); k.camera.position.copy(from); }
    k.camera.lookAt(look);
    for (const t of tags) t.quaternion.copy(k.camera.quaternion);
    // Keep free-standing labels a readable, constant size on screen and inside the frame, clear of the stage label.
    k.camera.updateMatrixWorld(); const aspect = innerWidth / innerHeight;
    const placed = [];
    for (const t of fit) { if (!t.visible) continue; tmp.copy(t.userData.base).applyMatrix4(k.camera.matrixWorldInverse); const d = Math.max(-tmp.z, 1.2), hh = d * TAN, hw = hh * aspect, [w0, h0] = t.userData.size;
      const sc = Math.min((t.userData.frac || 0.092) * hh / h0, 1.84 * hw / w0), w = w0 * sc / hh, h = h0 * sc / hh, mx = Math.max(aspect * 0.96 - w / 2, 0);
      let px = k.clamp(tmp.x / hh, -mx, mx), py = k.clamp(tmp.y / hh, -0.44 + h / 2, 0.44 - h / 2);
      for (let guard = 0; guard < 12; guard++) { const hit = placed.find(r => Math.abs(r[0] - px) < (r[2] + w) / 2 && Math.abs(r[1] - py) < (r[3] + h) / 2 + 0.012); if (!hit) break; py = hit[1] - (hit[3] + h) / 2 - 0.02; }
      placed.push([px, py, w, h]); tmp.set(px * hh, py * hh, -d).applyMatrix4(k.camera.matrixWorld); t.position.copy(tmp); t.scale.setScalar(sc); }
    window.survivalState = {kind: c.kind, stage: n, camera: k.camera.position.toArray().map(v => +v.toFixed(2)), look: look.toArray().map(v => +v.toFixed(2))};
  });
}
