// Non-graphic, original 3D first-aid cutaways. Not a diagnostic simulation.
import {createKit, THREE} from './kit.mjs';
import {person, arrow, board, cross, tick} from './props.mjs';

export function firstAid(c) {
  const k=createKit({seed:c.seed,fov:42,sky:['#758e9e','#b9cad0','#e5ded0'],cues:Array.from({length:10},(_,i)=>i*6)});
  const {scene,mats,M,box,smooth,prog}=k;
  box([30,.3,25],[0,-.2,0],mats.concrete);box([30,8,.3],[0,3.8,-6],mats.plaster);
  const body=person(k,0x347696);body.scale.setScalar(2.6);body.position.set(-4,0,0);scene.add(body);
  const diagram=new THREE.Group();diagram.position.set(2,1.8,0);scene.add(diagram);
  const add=(geo,mat,p,parent=diagram)=>{const m=new THREE.Mesh(geo,mat);m.position.set(...p);m.castShadow=!mat.transparent;m.receiveShadow=true;parent.add(m);return m;};
  const skin=M({color:0xd7a282,roughness:.8}), tissue=M({color:0xdb8781,roughness:.7});
  const anim=[];
  if(['bleeding','burn','puncture'].includes(c.kind)){
    const arm=add(new THREE.CapsuleGeometry(.75,4,10,24),skin,[0,0,0]);arm.rotation.z=Math.PI/2;
    const layer=add(new THREE.BoxGeometry(4,.55,.8),tissue,[0,.2,.25]);
    const wound=add(new THREE.CapsuleGeometry(.12,.65,6,12),mats.red,[.4,.72,.2]);wound.rotation.z=Math.PI/2;
    if(c.kind==='bleeding'){
      const pad=add(new THREE.BoxGeometry(1.2,.18,1.1),mats.white,[.4,2,.2]);
      const pressure=arrow(k,[.4,3,.2],[.4,1,.2],0x47bc75,.14);diagram.add(pressure);
      const strap=add(new THREE.TorusGeometry(.82,.1,10,32),mats.blackSteel,[-1.3,0,0]);strap.rotation.y=Math.PI/2;
      anim.push(s=>{pad.position.y=2-smooth(prog(s,3))*1.12;strap.visible=s>=k.cue(6);pressure.visible=s>=k.cue(3);wound.scale.setScalar(1-.5*smooth(prog(s,3)));});
    } else if(c.kind==='burn'){
      wound.scale.set(3,1,3);const pipe=add(new THREE.CylinderGeometry(.13,.13,2,16),mats.steel,[0,3,0]);pipe.rotation.z=Math.PI/2;
      const stream=add(new THREE.CylinderGeometry(.09,.14,2.2,14),new THREE.MeshPhysicalMaterial({color:0x58b8dd,transparent:true,opacity:.65,depthWrite:false}),[.5,2,0]);
      const cover=add(new THREE.BoxGeometry(2.5,.08,1.8),mats.white,[.4,1.1,0]);
      anim.push(s=>{stream.visible=s>=k.cue(3)&&s<k.cue(6);stream.scale.x=.8+.2*Math.sin(s*8);cover.visible=s>=k.cue(6);wound.material.color.setHex(s>=k.cue(4)?0xd88780:0xb5382c);});
    }else{
      const nail=add(new THREE.CylinderGeometry(.07,.07,2,14),mats.steel,[.4,1.2,.2]);const spores=[];
      for(let i=0;i<15;i++)spores.push(add(new THREE.SphereGeometry(.06,10,8),mats.yellow,[(k.rnd()-.5)*1.4,-k.rnd()*.35,.4]));
      anim.push(s=>{nail.position.y=1.2-smooth(prog(s,1))*.8;spores.forEach((m,i)=>{m.visible=s>=k.cue(3)&&s<k.cue(6);m.scale.setScalar(1+.15*Math.sin(s*2+i));});});
    }
    anim.push(s=>layer.visible=s>=k.cue(2)&&s<k.cue(4));
  } else if(['eye','nose','stroke'].includes(c.kind)){
    const head=add(new THREE.SphereGeometry(1.6,32,24),skin,[0,.5,0]);head.scale.set(.82,1,1);
    for(const x of [-.6,.6]){add(new THREE.SphereGeometry(.35,24,16),mats.white,[x,.8,1.18]);add(new THREE.SphereGeometry(.17,18,14),mats.blue,[x,.8,1.47]);}
    add(new THREE.ConeGeometry(.22,.6,16),skin,[0,.3,1.56]).rotation.x=Math.PI/2;
    const mouth=add(new THREE.CapsuleGeometry(.05,.6,4,12),mats.red,[0,-.3,1.43]);mouth.rotation.z=Math.PI/2;
    if(c.kind==='eye'){
      const grit=add(new THREE.DodecahedronGeometry(.07,0),mats.stone,[.65,.8,1.53]);const rinse=arrow(k,[0,1.3,1.5],[1.6,.3,1.5],0x52badd,.08);diagram.add(rinse);
      anim.push(s=>{rinse.visible=s>=k.cue(4);grit.position.x=.65+smooth(prog(s,4))*2;grit.visible=s<k.cue(5);});
    }else if(c.kind==='nose'){
      const fingers=[-.3,.3].map(x=>add(new THREE.CapsuleGeometry(.12,.6,6,12),skin,[x,.1,2]));
      anim.push(s=>{diagram.rotation.x=smooth(prog(s,3))*.28;fingers.forEach((m,i)=>m.position.x=(i?1:-1)*(.3-.14*smooth(prog(s,4))));});
    }else{
      const brain=add(new THREE.SphereGeometry(.9,24,18),M({color:0xe894a3}),[0,.9,0]);brain.scale.set(1,.75,.8);const vessel=add(new THREE.TorusGeometry(.6,.10,12,32),mats.red,[0,.9,.8]);
      const clot=add(new THREE.SphereGeometry(.13,14,10),mats.yellow,[.6,.9,.8]);
      anim.push(s=>{head.material.transparent=true;head.material.opacity=s>=k.cue(2)&&s<k.cue(4)?.25:1;head.material.depthWrite=head.material.opacity===1;brain.visible=vessel.visible=clot.visible=s>=k.cue(2)&&s<k.cue(4);mouth.rotation.z=Math.PI/2+(s>=k.cue(4)?.2:0);});
    }
  }else if(c.kind==='sugar'){
    const brain=add(new THREE.SphereGeometry(1.2,28,22),M({color:0xe198a1}),[0,1,0]);brain.scale.set(1,.75,.8);
    const cup=add(new THREE.CylinderGeometry(.45,.35,1.4,24),mats.white,[2,0,0]);const cubes=[];
    for(let i=0;i<10;i++)cubes.push(add(new THREE.BoxGeometry(.14,.14,.14),mats.yellow,[-3-i*.25,1,0]));
    anim.push(s=>{cubes.forEach((m,i)=>{m.visible=s>=k.cue(2)&&s<k.cue(5);m.position.x=-3+((s*.6+i*.3)%3);});cup.visible=s<k.cue(5);body.rotation.z=s>=k.cue(6)?Math.PI/2:0;brain.scale.x=1+.025*Math.sin(s*2);});
  }else if(c.kind==='allergy'){
    const thigh=add(new THREE.CapsuleGeometry(.8,3.2,10,24),mats.fabric,[0,.2,0]);
    const pen=new THREE.Group();pen.position.set(3,.2,0);diagram.add(pen);add(new THREE.CylinderGeometry(.18,.18,2.5,20),mats.yellow,[0,0,0],pen).rotation.z=Math.PI/2;add(new THREE.CylinderGeometry(.2,.2,.25,20),mats.blue,[-1.35,0,0],pen).rotation.z=Math.PI/2;
    anim.push(s=>{pen.position.x=3-smooth(prog(s,4))*2;thigh.scale.x=1+.02*Math.sin(s);});
  }else throw new Error('Unknown first-aid scene: '+c.kind);
  const emergency=board(k,'CALL EMERGENCY SERVICES',{w:6,h:.8,bg:'#dbead5'});emergency.position.set(0,4.8,1);scene.add(emergency);
  const title=board(k,c.labels[0],{w:7,h:.85});title.position.set(0,6,0);scene.add(title);let last=-1;
  const wrong=cross(k,.6),safe=tick(k,.6);wrong.position.set(-2,4,2);safe.position.copy(wrong.position);scene.add(wrong,safe);
  k.start((s,fixed)=>{
    const n=Math.min(8,Math.max(0,Array.from({length:9},(_,i)=>i).filter(i=>s>=k.cue(i)).length-1));
    if(n!==last){const b=board(k,c.labels[n],{w:7,h:.85,bg:n>=3?'#dcead7':'#f2dfd1'});title.geometry.dispose();for(const m of title.material){m.map?.dispose();m.dispose();}title.geometry=b.geometry;title.material=b.material;last=n;}
    emergency.visible=['bleeding','stroke','allergy'].includes(c.kind)?n>=2:n>=6;wrong.visible=n===1;safe.visible=n>=7;anim.forEach(f=>f(s));
    const yaw=fixed?.12:.12+Math.sin(s*.12)*.07;k.camera.position.set(Math.sin(yaw)*22,7.5,Math.cos(yaw)*22);k.camera.lookAt(0,2,0);
    window.survivalState={kind:c.kind,stage:n,diagramRotation:diagram.rotation.x};
  });
}