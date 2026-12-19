// Shared kit for narrated Channel 3 build reels. Every texture is drawn in code here:
// no downloaded models, photos or AI inference. Scenes place parts on numbered stages;
// the reel maker passes each stage's start time (window.CUES) from the measured narration,
// so every part appears while the narrator describes it.
import * as THREE from './node_modules/three/build/three.module.js';
export {THREE};

export function createKit({seed = 7, fov = 38, sky = ['#5b8fc4', '#a9c9de', '#e9dcc4'], fog = [0xc9d6d8, 30, 120],
  dusk = 0x4a5080, fogDusk = 0x2c2f4a, cues = [0, 3, 6, 9, 12, 15, 18, 21, 24]} = {}) {
  let s0 = seed; const rnd = () => (s0 = (s0 * 16807) % 2147483647) / 2147483647;
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(fov, innerWidth / innerHeight, 0.1, 300);
  const renderer = new THREE.WebGLRenderer({antialias: true, preserveDrawingBuffer: true});
  renderer.setSize(innerWidth, innerHeight); renderer.setPixelRatio(1);
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
  document.body.style.margin = '0'; document.body.appendChild(renderer.domElement);

  function canvasTex(w, h, draw, repeat = [1, 1], color = true) {
    const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
    const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repeat);
    if (color) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
  }
  const planks = (base, lines, knots) => (g, w, h) => {
    g.fillStyle = base; g.fillRect(0, 0, w, h);
    for (let p = 0; p < 8; p++) {
      const y0 = p * h / 8, tint = rnd() * 30 - 15;
      g.fillStyle = `rgba(${tint > 0 ? 255 : 0},${tint > 0 ? 220 : 0},${tint > 0 ? 180 : 0},${Math.abs(tint) / 200})`; g.fillRect(0, y0, w, h / 8);
      for (let i = 0; i < 26; i++) {
        g.strokeStyle = lines; g.globalAlpha = 0.15 + rnd() * 0.25; g.lineWidth = 0.6 + rnd() * 1.4;
        const yy = y0 + rnd() * h / 8; g.beginPath(); g.moveTo(0, yy);
        for (let x = 0; x <= w; x += 32) g.lineTo(x, yy + Math.sin(x / 60 + i) * 2.5); g.stroke();
      }
      g.globalAlpha = 1;
      if (knots) for (let k = 0; k < 2; k++) { g.fillStyle = lines; g.globalAlpha = 0.5; g.beginPath(); g.ellipse(rnd() * w, y0 + h / 16, 6, 3, 0, 0, 7); g.fill(); g.globalAlpha = 1; }
      g.fillStyle = 'rgba(20,12,6,0.85)'; g.fillRect(0, y0, w, 2);
    }
  };
  const speckle = (base, dots, n, streak = false) => (g, w, h) => {
    g.fillStyle = base; g.fillRect(0, 0, w, h);
    for (let i = 0; i < n; i++) {
      const v = rnd(); g.fillStyle = dots(v); const x = rnd() * w, y = rnd() * h;
      if (streak) g.fillRect(x, y, 1 + rnd() * 2, 6 + rnd() * 40); else g.fillRect(x, y, 1 + rnd() * 3, 1 + rnd() * 3);
    }
  };
  const tex = {
    cedar: canvasTex(512, 512, planks('#a8754a', '#5e3a1e', true), [2, 2]),
    teak: canvasTex(512, 512, planks('#6b4428', '#2e1a0c', false), [1, 1]),
    grass: canvasTex(512, 512, (g, w, h) => {
      g.fillStyle = '#4b5f2e'; g.fillRect(0, 0, w, h);
      for (let i = 0; i < 9000; i++) {
        const v = rnd(); g.strokeStyle = v < 0.15 ? '#6b5a3a' : `rgb(${50 + v * 60},${80 + v * 60},${30 + v * 25})`;
        const x = rnd() * w, y = rnd() * h; g.lineWidth = 1; g.beginPath(); g.moveTo(x, y); g.lineTo(x + rnd() * 4 - 2, y - 3 - rnd() * 7); g.stroke();
      }
    }, [14, 14]),
    concrete: canvasTex(512, 512, speckle('#a9a7a0', v => `rgba(${70 + v * 120},${70 + v * 118},${66 + v * 112},0.35)`, 14000), [2, 2]),
    soil: canvasTex(512, 512, (g, w, h) => {
      const gr = g.createLinearGradient(0, 0, 0, h);
      gr.addColorStop(0, '#3d2c1c'); gr.addColorStop(0.25, '#5a4028'); gr.addColorStop(0.6, '#6d5238'); gr.addColorStop(1, '#7c6a55');
      g.fillStyle = gr; g.fillRect(0, 0, w, h);
      for (let i = 0; i < 5000; i++) { const v = rnd(); g.fillStyle = `rgba(${40 + v * 120},${30 + v * 95},${20 + v * 70},0.5)`; g.fillRect(rnd() * w, rnd() * h, 1 + rnd() * 4, 1 + rnd() * 3); }
      for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(${120 + rnd() * 50},${115 + rnd() * 45},${105 + rnd() * 40},0.9)`; g.beginPath(); g.ellipse(rnd() * w, h * 0.3 + rnd() * h * 0.7, 3 + rnd() * 9, 2 + rnd() * 6, rnd() * 3, 0, 7); g.fill(); }
    }, [1, 1]),
    steel: canvasTex(256, 256, speckle('#8f979b', v => `rgba(${200 + v * 55},${205 + v * 50},${210 + v * 45},0.12)`, 1800, true), [1, 1]),
    pv: canvasTex(256, 256, (g, w, h) => {
      g.fillStyle = '#0d1a33'; g.fillRect(0, 0, w, h); g.strokeStyle = '#8a96a8'; g.lineWidth = 2;
      for (let i = 0; i <= 6; i++) { g.beginPath(); g.moveTo(i * w / 6, 0); g.lineTo(i * w / 6, h); g.stroke(); }
      for (let i = 0; i <= 10; i++) { g.beginPath(); g.moveTo(0, i * h / 10); g.lineTo(w, i * h / 10); g.stroke(); }
    }),
    leaf: canvasTex(256, 256, (g, w, h) => {
      g.clearRect(0, 0, w, h);
      for (let i = 0; i < 22; i++) {
        const x = 30 + rnd() * 196, y = 30 + rnd() * 196, a = rnd() * 7, s = 14 + rnd() * 16, v = rnd();
        g.save(); g.translate(x, y); g.rotate(a); g.fillStyle = `rgb(${40 + v * 50},${75 + v * 55},${28 + v * 25})`;
        g.beginPath(); g.moveTo(0, -s); g.quadraticCurveTo(s * 0.6, 0, 0, s); g.quadraticCurveTo(-s * 0.6, 0, 0, -s); g.fill(); g.restore();
      }
    }),
    bark: canvasTex(256, 256, speckle('#4a3a2c', v => `rgba(${40 + v * 60},${30 + v * 50},${22 + v * 40},0.7)`, 900, true), [2, 2]),
  };
  const skyTex = canvasTex(4, 512, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, 0, h);
    gr.addColorStop(0, sky[0]); gr.addColorStop(0.55, sky[1]); gr.addColorStop(1, sky[2]); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  });
  skyTex.wrapT = THREE.ClampToEdgeWrapping;
  const skyMat = new THREE.MeshBasicMaterial({map: skyTex, side: THREE.BackSide, fog: false});
  scene.add(new THREE.Mesh(new THREE.SphereGeometry(200, 32, 16), skyMat));
  scene.fog = new THREE.Fog(fog[0], fog[1], fog[2]);
  const hemi = new THREE.HemisphereLight(0xd8e6f0, 0x4a4030, 1.6); scene.add(hemi);
  const sun = new THREE.DirectionalLight(0xffe2b8, 4.2);
  sun.position.set(14, 18, 10); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, {left: -18, right: 18, top: 18, bottom: -12, near: 1, far: 80});
  sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.02; scene.add(sun);

  const M = (o) => new THREE.MeshStandardMaterial(o);
  const mats = {
    cedar: M({map: tex.cedar, roughness: 0.6}), teak: M({map: tex.teak, roughness: 0.55}),
    concrete: M({map: tex.concrete, roughness: 0.92}), soil: M({map: tex.soil, roughness: 1}),
    grass: M({map: tex.grass, roughness: 1, color: 0xd0d0c0}), bark: M({map: tex.bark, roughness: 0.95}),
    steel: M({map: tex.steel, metalness: 0.75, roughness: 0.4}),
    blackSteel: M({color: 0x1c1e20, metalness: 0.8, roughness: 0.38}),
    bronze: M({color: 0xa88a5c, metalness: 0.9, roughness: 0.3}),
    plaster: M({color: 0xd9d3c7, roughness: 0.85}), white: M({color: 0xf1efe8, roughness: 0.7}),
    stone: M({color: 0x8b8a84, roughness: 0.9, flatShading: true}),
    fabric: M({color: 0x8a8378, roughness: 1}), linen: M({color: 0xe8e2d6, roughness: 1}),
    red: M({color: 0xb5382c, roughness: 0.6}), yellow: M({color: 0xe0a92a, roughness: 0.55}),
    blue: M({color: 0x2f6f9a, roughness: 0.5}), foam: M({color: 0xdfe9ee, roughness: 0.95}),
    pv: M({map: tex.pv, metalness: 0.6, roughness: 0.18}),
    leaf: M({map: tex.leaf, alphaTest: 0.45, side: THREE.DoubleSide, roughness: 0.8}),
    warm: M({color: 0xffe0b0, emissive: 0xffa94d, emissiveIntensity: 0}),
    glass: new THREE.MeshPhysicalMaterial({color: 0x9fb8bf, roughness: 0.04, transparent: true, opacity: 0.32,
      side: THREE.DoubleSide, depthWrite: false, clearcoat: 1, clearcoatRoughness: 0.05}),
    water: new THREE.MeshPhysicalMaterial({color: 0x3f6f86, roughness: 0.12, metalness: 0.1, transparent: true, opacity: 0.8, clearcoat: 1}),
  };

  // ----- staged parts -----
  const parts = [], lamps = [];
  let stage = -1, fraction = 0;
  const at = (n, f = 0) => { stage = n; fraction = f; };
  function add(obj, {drop = 0.8, parent = scene, from = null} = {}) {
    obj.castShadow = obj.material !== mats.glass && obj.material !== mats.water; obj.receiveShadow = true; parent.add(obj);
    if (stage >= 0) parts.push({obj, stage, fraction, drop, from, position: obj.position.clone()});
    return obj;
  }
  const mesh = (g, m, p, o) => { const x = new THREE.Mesh(g, m); x.position.set(...p); return add(x, o); };
  const box = (s, p, m, o) => mesh(new THREE.BoxGeometry(...s), m, p, o);
  const cyl = (r, h, p, m, o, seg = 24) => mesh(new THREE.CylinderGeometry(r, r, h, seg), m, p, o);
  function lamp(p, o = {}, reach = 6) {
    const bulb = mesh(new THREE.SphereGeometry(0.12, 16, 12), mats.warm, p, {drop: 0.2, ...o});
    const light = new THREE.PointLight(0xffb36b, 0, reach, 1.6); light.position.set(p[0], p[1] - 0.15, p[2]);
    (o.parent || scene).add(light); lamps.push(light); return bulb;
  }
  function foliage(centres, cards) {
    const inst = new THREE.InstancedMesh(new THREE.PlaneGeometry(1.4, 1.4), mats.leaf, centres.length * cards);
    const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), s = new THREE.Vector3(), p = new THREE.Vector3(), col = new THREE.Color();
    let n = 0;
    for (const [cx, cy, cz, r] of centres) for (let i = 0; i < cards; i++) {
      const u = rnd() * 2 - 1, th = rnd() * 6.283, rr = r * Math.cbrt(rnd());
      p.set(cx + Math.sqrt(1 - u * u) * Math.cos(th) * rr, cy + u * rr * 0.6, cz + Math.sqrt(1 - u * u) * Math.sin(th) * rr);
      e.set(rnd() * 6.3, rnd() * 6.3, rnd() * 6.3); q.setFromEuler(e); const sc = 0.7 + rnd() * 0.8; s.set(sc, sc, sc);
      m.compose(p, q, s); inst.setMatrixAt(n, m);
      const t = rnd(); col.setRGB(0.75 + t * 0.35, 0.8 + t * 0.3, 0.6 + t * 0.2); inst.setColorAt(n++, col);
    }
    inst.castShadow = true; inst.receiveShadow = true; scene.add(inst); return inst;
  }
  // Background trees outside an exclusion test, so the build stays in clear view.
  function forest(count, rMin, rMax, keep = () => true) {
    const centres = [];
    for (let i = 0; i < count; i++) {
      const a = i / count * Math.PI * 2 + rnd() * 0.2, r = rMin + rnd() * (rMax - rMin), h = 7 + rnd() * 7, x = Math.cos(a) * r, z = Math.sin(a) * r;
      if (!keep(x, z)) continue;
      const t = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.42, h, 10), mats.bark); t.position.set(x, h / 2, z); t.castShadow = true; scene.add(t);
      for (let k = 0; k < 4; k++) centres.push([x + rnd() * 3 - 1.5, h - 1 + rnd() * 3, z + rnd() * 3 - 1.5, 2.2 + rnd()]);
    }
    if (centres.length) foliage(centres, 26);
  }
  function rocks(count, rMin, rMax, keep = () => true, y = 0) {
    for (let i = 0; i < count; i++) {
      const a = rnd() * 6.28, r = rMin + rnd() * (rMax - rMin), s = 0.2 + rnd() * 0.6, x = Math.cos(a) * r, z = Math.sin(a) * r;
      if (!keep(x, z)) continue;
      const rk = new THREE.Mesh(new THREE.DodecahedronGeometry(s, 0), mats.stone); rk.position.set(x, y + s * 0.3, z); rk.scale.y = 0.6; rk.rotation.y = rnd() * 6;
      rk.castShadow = rk.receiveShadow = true; scene.add(rk);
    }
  }
  const stars = new THREE.PointsMaterial({color: 0xffffff, size: 0.35, transparent: true, opacity: 0, fog: false});
  { const sg = new THREE.BufferGeometry(), sp = [];
    for (let i = 0; i < 500; i++) { const a = rnd() * 6.283, e = 0.2 + rnd() * 1.2, r = 180; sp.push(Math.cos(a) * Math.cos(e) * r, Math.sin(e) * r, Math.sin(a) * Math.cos(e) * r); }
    sg.setAttribute('position', new THREE.Float32BufferAttribute(sp, 3)); scene.add(new THREE.Points(sg, stars)); }

  // Rain streaks for storm stages; amount 0..1.
  const rainGeo = new THREE.BufferGeometry(), rainSeed = []; for (let i = 0; i < 1400; i++) rainSeed.push(rnd() * 60 - 30, rnd() * 30, rnd() * 60 - 30, 0.8 + rnd() * 0.6);
  rainGeo.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(1400 * 6), 3));
  const rainMat = new THREE.LineBasicMaterial({color: 0xdfe8f0, transparent: true, opacity: 0, fog: false});
  const rainLines = new THREE.LineSegments(rainGeo, rainMat); rainLines.frustumCulled = false; scene.add(rainLines);
  function rain(amount, s) {
    rainMat.opacity = 0.45 * amount; rainLines.visible = amount > 0.01; if (!rainLines.visible) return;
    const p = rainGeo.attributes.position;
    for (let i = 0; i < 1400; i++) { const x = rainSeed[i * 4], z = rainSeed[i * 4 + 2], sp = rainSeed[i * 4 + 3];
      const y = 30 - ((rainSeed[i * 4 + 1] + s * 26 * sp) % 30); p.setXYZ(i * 2, x, y, z); p.setXYZ(i * 2 + 1, x - 0.25, y - 0.9, z); }
    p.needsUpdate = true;
  }
  const clamp = THREE.MathUtils.clamp;
  const smooth = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
  const back = t => { t = clamp(t, 0, 1); const c = 1.4; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); };
  const C = (Array.isArray(window.CUES) && window.CUES.length ? window.CUES : cues).slice();
  const cue = n => n < C.length ? C[n] : C[C.length - 1] + 3 * (n - C.length + 1);
  const span = n => Math.max(cue(n + 1) - cue(n), 0.5);
  // 0..1 progress through a stage (optionally a sub-window of it).
  const prog = (s, n, a = 0, b = 1) => clamp((s - cue(n) - a * span(n)) / Math.max((b - a) * span(n), 0.01), 0, 1);
  const white = new THREE.Color(0xffffff), duskC = new THREE.Color(dusk), fogDay = new THREE.Color(fog[0]), fogDuskC = new THREE.Color(fogDusk);

  function place(s) {
    for (const {obj, stage: n, fraction: f, drop, from, position} of parts) {
      const t0 = cue(n) + f * span(n) * 0.75, p = (s - t0) / 0.45;
      obj.visible = s > t0; obj.scale.setScalar(Math.max(Math.min(back(p), 1.06), 0.001));
      obj.position.copy(position);
      if (from) obj.position.addScaledVector(from, 1 - smooth(p)); else obj.position.y += (1 - smooth(p)) * drop;
    }
  }
  // d: 0 day .. 1 dusk. Warm lamps and stars come up as daylight falls.
  function light(d, storm = 0) {
    skyMat.color.copy(white).lerp(duskC, Math.max(d, storm * 0.85)); scene.fog.color.copy(fogDay).lerp(fogDuskC, Math.max(d, storm * 0.8));
    hemi.intensity = 1.6 - 0.9 * Math.max(d, storm * 0.7); renderer.toneMappingExposure = 1.05 + 0.35 * d;
    sun.intensity = 4.2 - 3.7 * Math.max(d, storm * 0.75); sun.color.setHSL(0.08, 0.9 - 0.6 * storm, 0.72 - 0.2 * d);
    mats.warm.emissiveIntensity = 0.4 + 7 * Math.max(d, storm); stars.opacity = d * (1 - storm);
    lamps.forEach(l => { l.intensity = 0.3 + 9 * Math.max(d, storm); });
  }
  function start(frame) {
    window.renderFrame = (s, fixedCamera = false) => { place(s); frame(s, fixedCamera); renderer.render(scene, camera); };
    window.stageCount = C.length; window.stageCues = C; window.renderFrame(0); window.sceneReady = true;
  }
  return {THREE, scene, camera, renderer, rnd, tex, mats, M, canvasTex, at, add, mesh, box, cyl, lamp, foliage, forest, rocks,
    smooth, back, clamp, cue, span, prog, light, rain, start, sun, end: () => cue(C.length - 1)};
}
