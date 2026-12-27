// Original staged 3D cutaways for the approved outdoor survival batch.
// Stylised educational diagrams, not engineering or medical simulations.
import {createKit, THREE} from './kit.mjs';
import {person, arrow, board, ground, trees, fire, smoke, cross, tick} from './props.mjs';

export function outdoor(c) {
  const k = createKit({seed: c.seed, fov: 42, cues: Array.from({length: 10}, (_, i) => i * 6)});
  const {scene, mats, box, cyl, M, smooth, prog} = k;
  // Every scene has its own physical layout and moving subject, not a camera pan over a still.
  const actor = person(k, 0x28719a); actor.scale.setScalar(1.5); scene.add(actor);
  const extras = [], anim = [], waterKind = ['rip', 'cold', 'pool', 'ice', 'dam', 'jelly'];
  const water = waterKind.includes(c.kind);
  const base = ground(k, {road: false, grass: water ? M({color: 0xc3ad83, roughness: 1}) : mats.grass});
  if (c.kind === 'sand') base.position.y = -1.4;
  const make = (g, m, p, parent = scene) => { const x = new THREE.Mesh(g, m); x.position.set(...p); x.castShadow = !m.transparent; x.receiveShadow = true; parent.add(x); return x; };
  const tube = (points, r, color, parent = scene) => make(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(points.map(p => new THREE.Vector3(...p))), 40, r, 10, false), M({color, roughness: .8}), [0,0,0], parent);
  const signal = (text, p, color = '#f3ebd9') => { const b = board(k, text, {w: 5.8, h: .85, bg: color}); b.position.set(...p); scene.add(b); return b; };
  if (!water && !['tick', 'spider'].includes(c.kind)) trees(k, 9, [-18, 18, -20, -8]);
  if (water) {
    const sea = make(new THREE.PlaneGeometry(38, 38, 26, 26), new THREE.MeshPhysicalMaterial({color: 0x2484a8, roughness: .25, transparent: true, opacity: .77, depthWrite: false, side: THREE.DoubleSide}), [0,.16,-5]); sea.rotation.x = -Math.PI/2; sea.renderOrder = 1;
    anim.push(s => { const a=sea.geometry.attributes.position; for(let i=0;i<a.count;i++) a.setZ(i,.07*Math.sin(a.getX(i)*.7+s*2)+.05*Math.cos(a.getY(i)*.8+s)); a.needsUpdate=true; sea.geometry.computeVertexNormals(); });
    for(let i=0;i<6;i++) { const line=make(new THREE.BoxGeometry(16,.04,.10),mats.foam,[0,.24,-3-i*2]); extras.push(line); anim.push(s=>{line.position.z=-3-i*2+(s*.7)%2;}); }
  }
  switch(c.kind) {
    case 'rip': {
      box([8,.2,5],[-7,.1,2],mats.stone); box([8,.2,5],[7,.1,2],mats.stone);
      for(let i=0;i<5;i++) scene.add(arrow(k,[0,.45,1-i*2],[0,.45,-1-i*2],0xef5735,.13));
      const escape=arrow(k,[0,.5,-7],[8,.5,-7],0x42bb69,.16);scene.add(escape);
      anim.push(s=>{actor.rotation.x=-Math.PI/2;const p=smooth(prog(s,4));actor.position.set(p*8,.6,-3-Math.min(s/5,4));if(s>=k.cue(6))actor.position.z=-7+smooth(prog(s,6))*10;}); break;
    }
    case 'cold': {
      box([7,.3,3],[-7,.5,3],mats.cedar); for(const x of [-10,-4]) cyl(.2,3,[x,-.5,3],mats.teak);
      const ring=new THREE.Mesh(new THREE.TorusGeometry(.8,.13,10,32),mats.yellow);ring.position.set(2,.5,-2);ring.rotation.x=Math.PI/2;scene.add(ring);
      anim.push(s=>{actor.position.set(s>=k.cue(7)?-smooth(prog(s,7))*5:0,.2+Math.sin(s*1.5)*.04,-2);actor.rotation.x=-smooth(prog(s,5))*Math.PI/2;});break;
    }
    case 'pool': {
      for(const x of [-7,7]) box([.4,1,14],[x,.5,-3],mats.white);box([14,1,.4],[0,.5,-10],mats.white);
      const adult=person(k,0x594a84);adult.scale.setScalar(1.7);adult.position.set(4,0,4);scene.add(adult);
      const lungs=new THREE.Group();for(const x of [-.45,.45]){const l=make(new THREE.SphereGeometry(.5,20,16),M({color:0xe4878c}),[x,0,0],lungs);l.scale.y=1.5;}lungs.position.set(0,3,0);scene.add(lungs);
      anim.push(s=>{actor.position.set(0,s>=k.cue(3)?.3:.15,s>=k.cue(3)?4:-4);lungs.visible=s>=k.cue(4)&&s<k.cue(7);lungs.scale.setScalar(1+.08*Math.sin(s*3));});break;
    }
    case 'sand': {
      box([12,2,10],[0,-1.2,0],mats.soil);box([12,.12,10],[0,-.12,0],M({color:0xc5ae82,roughness:1}));
      const grains=new THREE.Group();scene.add(grains);for(let i=0;i<70;i++)make(new THREE.SphereGeometry(.09,8,6),mats.stone,[(k.rnd()-.5)*3,-.2-k.rnd(),(k.rnd()-.5)*2],grains);
      anim.push(s=>{actor.position.y=-.7*(1-smooth(prog(s,7)));actor.rotation.z=s>=k.cue(5)?-.65*smooth(prog(s,5)):Math.sin(s*7)*.03;actor.position.x=s>=k.cue(7)?smooth(prog(s,7))*7:0;grains.rotation.y=.01*Math.sin(s);});break;
    }
    case 'lightning': {
      const cloud=new THREE.Group();for(let i=0;i<8;i++)make(new THREE.SphereGeometry(1.5,12,10),M({color:0x66717c}),[(i-4)*1.3,10,k.rnd()*2],cloud);scene.add(cloud);
      box([5,3.5,4],[9,1.75,0],mats.plaster);box([5.5,.25,4.6],[9,3.6,0],mats.teak);box([1.2,2.4,.1],[8.4,1.2,2.05],mats.blue);
      const bolt=tube([[-4,10,0],[-3,7,0],[-5,5,0],[-3,1,0]],.06,0xffdf56);
      anim.push(s=>{bolt.visible=s<k.cue(4)&&Math.sin(s*7)>.85;actor.position.x=smooth(prog(s,4))*8;actor.rotation.z=.03*Math.sin(s*5);k.light(.2,.7);});break;
    }
    case 'wasp': {
      const nest=make(new THREE.SphereGeometry(.7,20,16),mats.fabric,[-4,2,0]);nest.scale.y=1.4;
      box([4,3.3,3],[10,1.65,0],mats.plaster);box([1.2,2.5,.08],[9,1.25,1.55],mats.teak);
      for(let i=0;i<22;i++){const bug=make(new THREE.SphereGeometry(.08,8,6),mats.yellow,[0,0,0]);anim.push(s=>bug.position.set(-4+Math.min(s*.7,10)+Math.sin(s*6+i)*.6,1.2+Math.sin(s*4+i)*.7,Math.cos(s*5+i)));}
      anim.push(s=>{actor.position.x=s>=k.cue(4)?smooth(prog(s,4))*9:0;actor.rotation.z=Math.sin(s*5)*.035;});break;
    }
    case 'dog': case 'coyote': {
      const animal=new THREE.Group();scene.add(animal);const coat=M({color:c.kind==='dog'?0x806047:0x9b8b70,roughness:.95});
      const body=make(new THREE.CapsuleGeometry(.38,1.2,6,14),coat,[0,1,0],animal);body.rotation.z=Math.PI/2;
      make(new THREE.SphereGeometry(.35,16,12),coat,[.95,1.3,0],animal);make(new THREE.ConeGeometry(.24,.65,12),coat,[1.3,1.25,0],animal).rotation.z=-Math.PI/2;
      for(const z of [-.22,.22])for(const x of [-.65,.65])make(new THREE.CapsuleGeometry(.08,.55,4,8),coat,[x,.5,z],animal);
      for(const z of [-.2,.2])make(new THREE.ConeGeometry(.13,.35,10),coat,[.85,1.65,z],animal);
      const bag=box([.55,.8,.3],[1,1,1.5],mats.teak);
      anim.push(s=>{animal.position.set(-6+Math.min(s/4,3),0,0);if(s>=k.cue(5))animal.position.x-=smooth(prog(s,5))*4;actor.position.x=s>=k.cue(4)?smooth(prog(s,4))*3:0;bag.visible=c.kind==='dog'&&s>=k.cue(5);bag.position.x=actor.position.x-.4;actor.rotation.z=c.kind==='coyote'?.02*Math.sin(s*4):0;});break;
    }
    case 'rain': {
      box([5,.2,4],[7,3,0],mats.cedar);for(const x of [4.7,9.3])for(const z of [-1.7,1.7])cyl(.12,3,[x,1.5,z],mats.teak);
      for(let i=0;i<6;i++)scene.add(arrow(k,[0,1+i*.2,0],[-2,1+i*.2,0],0x53aeed,.06));
      anim.push(s=>{k.rain(s>=k.cue(6)?.25:.8,s);k.light(.15,.65);actor.position.x=smooth(prog(s,6))*7;actor.rotation.z=s<k.cue(6)?.035*Math.sin(s*16):0;});break;
    }
    case 'tick': case 'spider': {
      box([8,.5,5],[0,.2,0],M({color:0xd69c7b,roughness:.8}));
      const bug=new THREE.Group();scene.add(bug);make(new THREE.SphereGeometry(.4,16,12),mats.teak,[0,.85,0],bug);make(new THREE.SphereGeometry(.22,16,12),mats.blackSteel,[.45,.8,0],bug);
      for(let i=0;i<8;i++){const a=i/8*Math.PI*2;tube([[0,.8,0],[Math.cos(a)*.6,.6,Math.sin(a)*.6],[Math.cos(a)*.9,.48,Math.sin(a)*.9]],.025,0x403224,bug);}
      const tweezer=new THREE.Group();for(const z of [-.18,.18])make(new THREE.BoxGeometry(2,.07,.06),mats.steel,[-.5,1.1,z],tweezer);scene.add(tweezer);
      if(c.kind==='spider'){box([3,.3,2],[-3,.4,0],mats.fabric);box([5,2,.2],[0,1,-3],mats.cedar);}
      actor.visible=false;
      anim.push(s=>{const p=smooth(prog(s,c.kind==='tick'?4:4));tweezer.visible=c.kind==='tick'&&s>=k.cue(4);bug.position.y=p*2;bug.position.x=c.kind==='spider'?p*5:0;});break;
    }
    case 'snake': {
      const snake=tube([[-4,.15,-1],[-3,.15,0],[-4,.15,1],[-5,.15,0],[-4,.15,-1],[-2,.3,-1]],.14,0x9c8353);make(new THREE.SphereGeometry(.23,16,12),M({color:0x806642}),[-2,.3,-1]);
      for(let i=0;i<6;i++)make(new THREE.DodecahedronGeometry(.4,0),mats.stone,[i*2-6,.2,-3]);
      anim.push(s=>{snake.rotation.y=.03*Math.sin(s*2);actor.position.x=s>=k.cue(4)?smooth(prog(s,4))*6:0;});break;
    }
    case 'ice': {
      for(const x of [-6,6])box([8,.35,16],[x,.3,-3],M({color:0xcbe7ed,roughness:.4}));box([4,.35,5],[0,.3,5],mats.foam);
      for(let i=0;i<5;i++)tube([[2,.52,1],[3+i,.52,2+i*.7]],.02,0x446c7c);
      anim.push(s=>{const p=smooth(prog(s,5));actor.position.set(0,.1+p*.6,-2+p*6);actor.rotation.x=-p*Math.PI/2;actor.rotation.z=s>=k.cue(6)?smooth(prog(s,6))*Math.PI*2:0;});break;
    }
    case 'dam': {
      box([14,2.4,1.7],[0,1.2,-2],mats.concrete);
      for(let i=0;i<9;i++){const a=i/9*Math.PI*2;scene.add(arrow(k,[0,1.5+Math.sin(a)*1.2,Math.cos(a)*1.6],[0,1.5+Math.sin(a+.5)*1.2,Math.cos(a+.5)*1.6],0xee6652,.08));}
      const float=make(new THREE.SphereGeometry(.25,12,10),mats.yellow,[0,1,0]);anim.push(s=>{float.position.set(0,1.3+Math.sin(s*1.8),Math.cos(s*1.8)*1.3);actor.position.set(8,0,2);});break;
    }
    case 'sinkhole': {
      box([12,2,8],[0,-1,0],mats.soil);const hole=make(new THREE.CylinderGeometry(2.7,2,2,36),M({color:0x202820}),[0,-.5,0]);
      const rim=make(new THREE.TorusGeometry(3,.10,8,48).rotateX(Math.PI/2),mats.yellow,[0,.2,0]);box([3,2.5,3],[-8,1.25,-2],mats.plaster);
      anim.push(s=>{hole.scale.x=hole.scale.z=.5+.5*smooth(prog(s,3));rim.scale.setScalar(1+.04*Math.sin(s));actor.position.x=5+smooth(prog(s,5))*4;});break;
    }
    case 'canyon': {
      for(const x of [-6,6])box([4,9,26],[x,4.3,-5],mats.soil);const flood=box([8,1,22],[0,.4,-20],M({color:0x906844,roughness:.4}));
      scene.add(arrow(k,[0,1,-9],[0,1,3],0xeec16a,.16));scene.add(arrow(k,[0,1,0],[3,5,0],0x44c277,.16));
      anim.push(s=>{flood.position.z=-20+smooth(prog(s,3))*16;actor.position.set(smooth(prog(s,5))*4,smooth(prog(s,5))*4,3);});break;
    }
    case 'jelly': {
      const j=new THREE.Group();scene.add(j);const bell=make(new THREE.SphereGeometry(.8,24,16,0,Math.PI*2,0,Math.PI/2),new THREE.MeshPhysicalMaterial({color:0xe693c0,transparent:true,opacity:.7,depthWrite:false,side:THREE.DoubleSide}),[0,0,0],j);
      for(let i=0;i<8;i++)tube([[Math.cos(i)*.5,0,Math.sin(i)*.5],[Math.cos(i)*.6,-1,Math.sin(i)*.6],[Math.cos(i)*.4,-2,Math.sin(i)*.4]],.025,0xe9bbda,j);
      anim.push(s=>{j.position.set(-1+Math.sin(s*.7)*.5,2+Math.sin(s)*.15,0);bell.scale.setScalar(1+.06*Math.sin(s*2));actor.position.set(2,.2,0);});break;
    }
    case 'heat': {
      const shade=box([6,.15,5],[6,3.5,0],mats.linen);for(const x of [3.2,8.8])cyl(.1,3.5,[x,1.75,0],mats.teak);
      const gauge=box([.4,3,.3],[-3,1.5,0],mats.red);scene.add(arrow(k,[0,3,0],[6,3,0],0x44b976,.13));
      anim.push(s=>{gauge.scale.y=.6+.4*smooth(prog(s,4));actor.position.x=smooth(prog(s,3))*6;actor.rotation.z=s>=k.cue(5)?.1*Math.sin(s):0;shade.visible=true;});break;
    }
    case 'lost': {
      const shelter=box([4,.15,3],[5,2,0],mats.cedar);shelter.rotation.z=-.3;box([2,.4,1],[0,.2,0],mats.teak);const beacon=make(new THREE.SphereGeometry(.15,12,10),mats.warm,[0,2.8,0]);
      anim.push(s=>{k.light(smooth(prog(s,2))*.8);actor.position.x=s<k.cue(2)?Math.sin(s*.3)*2:0;beacon.material.emissiveIntensity=s>=k.cue(6)&&Math.sin(s*4)>0?3:0;});break;
    }
    case 'ivy': {
      const flame=fire(k,12,1.5), plume=smoke(k,12,0x535050,.5,6);flame.group.position.set(-4,0,0);plume.group.position.set(-4,0,0);scene.add(flame.group,plume.group);
      for(let i=0;i<4;i++)for(let j=0;j<3;j++){const leaf=make(new THREE.SphereGeometry(.28,10,8),mats.grass,[-4+i*.7,.25+j*.05,j*.4]);leaf.scale.set(1,.2,1.6);}
      anim.push(s=>{const a=1-smooth(prog(s,6));flame.update(s,a);plume.update(s,a);actor.position.x=s>=k.cue(6)?smooth(prog(s,6))*7:2;});break;
    }
    default: throw new Error('Unknown outdoor survival scene: '+c.kind);
  }
  const caption=signal(c.labels[0],[0,5.4,3]);
  const marks=[cross(k,.55),tick(k,.55)];marks.forEach(m=>{m.position.set(-3,4,3);scene.add(m);});
  let last=-1;
  k.start((s,fixed)=>{
    const n=Math.min(8,Math.max(0,Array.from({length:9},(_,i)=>i).filter(i=>s>=k.cue(i)).length-1));
    if(n!==last){const next=board(k,c.labels[n],{w:6.6,h:.85,bg:n>=4?'#d9ebd5':'#f3e5d4'});caption.geometry.dispose();const old=caption.material;caption.geometry=next.geometry;caption.material=next.material;for(const m of old){m.map?.dispose();m.dispose();}last=n;}
    anim.forEach(fn=>fn(s));marks[0].visible=n===1;marks[1].visible=n>=7;
    const yaw=fixed?.18:.18+.08*Math.sin(s*.12);k.camera.position.set(Math.sin(yaw)*23,9+(fixed?0:Math.sin(s*.1)*.15),Math.cos(yaw)*23);k.camera.lookAt(0,1,0);
    window.survivalState={kind:c.kind,stage:n,actor:[actor.position.x,actor.position.y,actor.position.z]};
  });
}