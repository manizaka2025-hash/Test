{
const $=i=>document.getElementById(i), calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
const stage=$('stage');THREE.ColorManagement.legacyMode=false;
const R=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
R.setPixelRatio(Math.min(devicePixelRatio,2));R.outputEncoding=THREE.sRGBEncoding;R.toneMapping=THREE.ACESFilmicToneMapping;R.toneMappingExposure=1.02;
R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFSoftShadowMap;stage.prepend(R.domElement);
const S=new THREE.Scene(),cam=new THREE.PerspectiveCamera(28,1,.3,90);
const C=new THREE.OrbitControls(cam,R.domElement);C.enableDamping=true;C.dampingFactor=.07;C.minDistance=1.6;C.maxDistance=30;C.maxPolarAngle=PI*.56;C.autoRotateSpeed=1.1;

/* studio reflections: softboxes in a dim room */
{ const e=new THREE.Scene(),bx=(w,h,d,x,y,z,c,i)=>{const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),new THREE.MeshBasicMaterial({color:new THREE.Color(c).multiplyScalar(i),side:THREE.DoubleSide}));m.position.set(x,y,z);e.add(m)};
  bx(40,24,40,0,8,0,0xcfd0cc,.42);bx(40,.1,40,0,-3.9,0,0xb9b8b0,.5);
  bx(16,.1,3.2,0,11,0,0xffffff,9);bx(16,.1,1.1,0,10,6.5,0xffffff,6);bx(16,.1,1.1,0,10,-6.5,0xffffff,6);
  bx(.1,5,9,17,4,0,0xffffff,3);bx(13,3.4,.1,-2,5,18,0xfff6ea,3.2);bx(13,3.4,.1,2,5,-18,0xeaf2ff,3.2);bx(.1,4,8,-17,5,0,0xffffff,2.2);
  bx(40,1.4,.1,0,.4,17.5,0x1a1a1a,1);bx(40,1.4,.1,0,.4,-17.5,0x1a1a1a,1);
  const p=new THREE.PMREMGenerator(R);S.environment=p.fromScene(e,.015).texture }
const key=new THREE.DirectionalLight(0xffffff,1.15);key.position.set(4,11,5);key.castShadow=true;key.shadow.mapSize.set(2048,2048);Object.assign(key.shadow.camera,{left:-6,right:6,top:6,bottom:-6,near:2,far:24});key.shadow.bias=-.0004;key.shadow.normalBias=.02;key.shadow.radius=6;S.add(key);
const floor=new THREE.Mesh(new THREE.PlaneGeometry(60,60),new THREE.ShadowMaterial({opacity:.26}));floor.rotation.x=-PI/2;floor.receiveShadow=true;S.add(floor);
const blob=(()=>{const c=document.createElement('canvas');c.width=256;c.height=128;const g=c.getContext('2d');g.translate(128,64);g.scale(1,.5);const r=g.createRadialGradient(0,0,20,0,0,124);r.addColorStop(0,'rgba(0,0,0,.75)');r.addColorStop(.6,'rgba(0,0,0,.5)');r.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=r;g.fillRect(-128,-128,256,256);
  const m=new THREE.Mesh(new THREE.PlaneGeometry(5.5,2.7),new THREE.MeshBasicMaterial({map:new THREE.CanvasTexture(c),transparent:true,depthWrite:false}));m.rotation.x=-PI/2;m.position.y=.002;S.add(m);return m})();

/* materials */
const P=(c,r,m,o={})=>new THREE.MeshPhysicalMaterial({color:c,roughness:r,metalness:m,...o});
const M={paint:P(0x2f4a58,.38,.55,{clearcoat:1,clearcoatRoughness:.03}),under:P(0x33352f,.75,.1),gloss:P(0x0b0c0c,.12,.2,{clearcoat:1,clearcoatRoughness:.03}),black:P(0x121312,.45,.1),plastic:P(0x232422,.72,.05),plastic2:P(0x1a1b1a,.85,0,{side:THREE.DoubleSide}),
 chrome:P(0xe2e4e4,.13,1),satin:P(0x8b8e8e,.35,.9),silver:P(0xb9bcbb,.36,.85),mesh:P(0x080908,.8,.2),trim:P(0x343331,.8,0),leather:P(0x8a6248,.55,0,{clearcoat:.15,clearcoatRoughness:.5}),stitch:P(0xd9c3a6,.8,0),carpet:P(0x2a2b2c,1,0),soft:P(0x2c2d2d,.7,0),headliner:P(0xb7b2a6,.95,0),wood:P(0x5b3c28,.32,0,{clearcoat:1,clearcoatRoughness:.12}),ambient:P(0xffffff,.4,0,{emissive:0xffc27a,emissiveIntensity:1.5}),perf:P(0x4a3022,.8,0),piping:P(0xc9b08e,.6,0),webbing:P(0x17181a,.9,0),felt:P(0x1a1b1b,1,0),airbag:P(0xd9d3c0,.8,0),tank:P(0xe3e2d6,.4,0),panoglass:P(0x0c1012,.05,.1,{transparent:true,opacity:.62,clearcoat:1,side:THREE.DoubleSide,depthWrite:false}),
 glass:P(0x24302f,.03,0,{transparent:true,opacity:.42,clearcoat:1,side:THREE.DoubleSide,depthWrite:false}),privacy:P(0x0c0f10,.05,.1,{transparent:true,opacity:.8,clearcoat:1}),lens:P(0xffffff,.03,0,{transparent:true,opacity:.14,clearcoat:1,depthWrite:false}),lensR:P(0x7a0505,.05,0,{transparent:true,opacity:.35,depthWrite:false,clearcoat:1}),mirror:P(0xdfe6e8,.02,1),
 ledW:P(0xffffff,.3,0,{emissive:0xf4f8ff,emissiveIntensity:1.5}),ledR:P(0x9a0707,.3,0,{emissive:0xff1208,emissiveIntensity:.95}),amber:P(0xd98618,.4,0),
 steel:P(0xa9adae,.38,.85),steelDark:P(0x5b5f61,.5,.75),hss:P(0x7d95a5,.34,.8),chassis:P(0x26282a,.5,.5),alloy:P(0x9da0a0,.48,.8),alloyL:P(0xc3c6c5,.4,.8),alloyFin:P(0x84888a,.65,.7),heat:P(0x8a6f58,.42,.9),copper:P(0xc4703a,.28,1),magnet:P(0x3c4144,.3,1),
 rubber:P(0x161616,.86,0),rim:P(0xc4c7c8,.22,.95),rimDark:P(0x1c1e1f,.3,.7),disc:P(0xa2a5a6,.28,.95),caliper:P(0xa62a1c,.35,.3,{clearcoat:.6}),spring:P(0x3a5f8c,.4,.4),
 orange:P(0xf26a12,.5,0),cell:P(0x4a6f8f,.4,.4),cool:P(0x7fb2c9,.3,.7),sensor:P(0x22303c,.4,.3),wire:P(0x303030,.7,0),red:P(0xb01a14,.5,0)};
for(const k in M)M[k].name=k;
for(const k of['soft','trim','leather','headliner','carpet','perf','stitch','piping','webbing'])M[k].envMapIntensity=.9; // the cabin is shaded by the roof
const ghost=P(0xe9e8e2,.6,0,{transparent:true,opacity:.13,depthWrite:false}),clay=P(0xc7c6be,.75,0);
const gl=new THREE.MeshPhysicalMaterial({color:0x00a844,roughness:.5,emissive:0x00a844,emissiveIntensity:.5}),gp=new THREE.MeshPhysicalMaterial({color:0x8fdca6,roughness:.6,emissive:0x8fdca6,emissiveIntensity:.3});
gl.toneMapped=gp.toneMapped=false;
const tex=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);const t=new THREE.CanvasTexture(c);t.encoding=THREE.sRGBEncoding;t.anisotropy=8;return t};
const fnt=(g,s,w=600)=>g.font=w+' '+s+'px Archivo,Arial,sans-serif';
const TEX={
 plate:new THREE.MeshStandardMaterial({roughness:.5,map:tex(1000,220,(g,w,h)=>{g.fillStyle='#f1f1ec';g.fillRect(0,0,w,h);g.strokeStyle='#222';g.lineWidth=8;g.strokeRect(12,12,w-24,h-24);g.fillStyle='#161616';fnt(g,170,700);g.textAlign='center';g.fillText('J7  DEMO',w/2,170)})}),
 screen:new THREE.MeshBasicMaterial({map:tex(860,1400,(g,w,h)=>{const box=(x,y,a,b,c,r=26)=>{g.fillStyle=c;g.beginPath();g.roundRect(x,y,a,b,r);g.fill()},tx=(s,x,y,z,c='#fff',wt=500)=>{g.fillStyle=c;fnt(g,z,wt);g.fillText(s,x,y)};
   g.fillStyle='#11181b';g.fillRect(0,0,w,h);tx('10:24',40,64,40);tx('21°C   5G',w-220,64,34,'#b9c6ca',400);
   box(30,95,800,600,'#d9ddd2');g.save();g.beginPath();g.roundRect(30,95,800,600,26);g.clip();g.fillStyle='#b8cfae';g.fillRect(520,95,310,210);g.fillStyle='#a9c9d6';g.beginPath();g.moveTo(30,560);g.bezierCurveTo(200,500,260,640,460,695);g.lineTo(30,695);g.fill();
   g.strokeStyle='#fff';for(const[l,p]of[[26,[30,260,830,330]],[26,[260,95,330,695]],[18,[30,430,830,520]],[18,[600,95,560,695]],[12,[30,170,500,215]],[12,[430,95,470,695]],[12,[600,420,830,400]]]){g.lineWidth=l;g.beginPath();g.moveTo(p[0],p[1]);g.lineTo(p[2],p[3]);g.stroke()}
   g.strokeStyle='#1c5bd9';g.lineWidth=18;g.lineJoin='round';g.beginPath();g.moveTo(312,600);g.lineTo(290,455);g.lineTo(578,488);g.lineTo(588,310);g.lineTo(830,331);g.stroke();g.fillStyle='#1c5bd9';g.beginPath();g.arc(312,600,30,0,7);g.fill();g.fillStyle='#fff';g.beginPath();g.moveTo(308,578);g.lineTo(328,616);g.lineTo(311,608);g.lineTo(294,616);g.fill();g.restore();
   box(56,120,330,110,'#11181bee');tx('Turn right',80,168,34);tx('in 350 m',80,208,28,'#b9c6ca',400);
   box(30,720,390,250,'#1f2b30');box(56,746,110,110,'#b5653a',14);tx('Evening drive',190,792,30);tx('Demo track',190,832,25,'#9fb0b5',400);g.fillStyle='#46565c';g.fillRect(56,884,338,6);g.fillStyle='#fff';g.fillRect(56,884,140,6);g.beginPath();g.moveTo(212,912);g.lineTo(212,948);g.lineTo(242,930);g.fill();
   box(440,720,390,250,'#1f2b30');tx('Battery',466,770,28,'#9fb0b5',400);tx('86%',466,850,70);box(466,884,338,26,'#46565c',13);box(466,884,290,26,'#2fb765',13);tx('48 mi electric',466,948,26,'#b9c6ca',400);
   ['Car','Camera','Phone','Media','Seats','Drive'].forEach((n,i)=>{const x=30+i*135;box(x,1000,125,140,['#2c3f47','#3a3430','#2b3d33'][i%3]);g.strokeStyle='#fff';g.lineWidth=5;g.beginPath();if(i%3===0)g.roundRect(x+38,1032,50,36,10);else if(i%3===1)g.arc(x+62,1050,21,0,7);else{g.moveTo(x+40,1066);g.lineTo(x+62,1032);g.lineTo(x+85,1066);g.closePath()}g.stroke();g.textAlign='center';tx(n,x+62,1116,24,'#fff',400);g.textAlign='left'});
   box(30,1170,800,190,'#1a2327');g.textAlign='center';for(const[x,t]of[[140,'21°'],[720,'22°']]){tx('−',x-80,1284,50,'#9fb0b5');tx(t,x,1290,64);tx('+',x+80,1284,50,'#9fb0b5')}tx('Auto',430,1250,30);for(let i=0;i<6;i++)box(340+i*31,1290,22,14,i<3?'#fff':'#46565c',5);g.textAlign='left'})}),
 cluster:new THREE.MeshBasicMaterial({map:tex(1500,500,(g,w,h)=>{const tx=(s,x,y,z,c='#fff',wt=500)=>{g.fillStyle=c;fnt(g,z,wt);g.fillText(s,x,y)};g.fillStyle='#0b1013';g.fillRect(0,0,w,h);g.textAlign='center';
   g.fillStyle='#1b272c';g.beginPath();g.moveTo(560,430);g.lineTo(710,150);g.lineTo(790,150);g.lineTo(940,430);g.fill();g.strokeStyle='#e8eef0';g.lineWidth=7;for(const[a,b]of[[560,710],[940,790]]){g.beginPath();g.moveTo(a,430);g.lineTo(b,150);g.stroke()}g.fillStyle='#8fa3ab';g.beginPath();g.roundRect(700,330,100,74,18);g.fill();g.fillStyle='#ff4a36';g.fillRect(706,362,20,10);g.fillRect(774,362,20,10);
   for(const[x,big,sm,f,c]of[[270,'0','mph',.0,'#6ea5bb'],[1230,'86','% charge',.86,'#2fb765']]){g.lineCap='round';g.lineWidth=20;g.strokeStyle='#26343a';g.beginPath();g.arc(x,260,175,2.4,7.02);g.stroke();if(f){g.strokeStyle=c;g.beginPath();g.arc(x,260,175,2.4,2.4+4.62*f);g.stroke()}for(let i=0;i<=10;i++){const a=2.4+4.62*i/10;g.strokeStyle='#7d9098';g.lineWidth=4;g.beginPath();g.moveTo(x+145*Math.cos(a),260+145*Math.sin(a));g.lineTo(x+130*Math.cos(a),260+130*Math.sin(a));g.stroke()}tx(big,x,295,130);tx(sm,x,350,32,'#9fb0b5',400)}
   tx('P',750,95,64);tx('EV  48 mi     Total  690 mi',750,482,32,'#b9c6ca',400)})})};

const car=new THREE.Group();S.add(car);
const parts=buildCar(M,TEX),ids=Object.keys(PARTS),meshes=[];
const grade={};for(const m of METRICS)if(m.win!=='trail')for(const p of m.parts)if(grade[p]!=='lead')grade[p]=m.win;
for(const id of ids){const p=parts[id];car.add(p.root);p.root.updateMatrixWorld(true);p.d=PARTS[id];p.mesh=[];p.root.traverse(o=>{if(o.isMesh){o.userData.base=o.material;p.mesh.push(o);meshes.push(o)}});
  const main=p.halves[0],b=new THREE.Box3().setFromObject(main);p.c=b.getCenter(V());p.top=V(p.c.x,b.max.y,p.c.z);p.box=new THREE.Box3().setFromObject(p.root)}
$('load').remove();

/* state */
let e=0,eT=0,mask=false,sys='All',sel=null,hover=null,metric=null,labels=true,dirty=0,waveT=1,drop='studio';
const st={mask:false};

/* hinged panels: pivot, axis, angle when fully open */
const HX={fr:['Front right door',V(.82,0,.90),V(0,1,0),1.13],fl:['Front left door',V(.82,0,-.90),V(0,1,0),-1.13],rr:['Rear right door',V(-.35,0,.90),V(0,1,0),1.13],rl:['Rear left door',V(-.35,0,-.90),V(0,1,0),-1.13],bonnet:['Bonnet',V(1.0,1.05,0),V(0,0,1),.86],boot:['Boot',V(-1.70,1.52,0),V(0,0,1),-1.36],roof:['Sunroof',V(-.16,1.65,0),V(0,0,1),.037]};
const SLIDE=k=>V(-.675*smooth((k-.12)/.88),.034*smooth(k*5)-.021*smooth(k),0); // glass lifts, then runs back over the rear pane
const HP={doorFR:'fr',doorFL:'fl',doorRR:'rr',doorRL:'rl',hood:'bonnet',tailgate:'boot',pano:'roof'},MOVE=[['pano','T','roof'],...Object.entries(HP).filter(([p])=>p!=='pano').map(([p,k])=>[p,'*',k]),['taillamps','C','boot'],['adas','R','fr'],['adas','L','fl'],['adas','T','boot']];
const open={},openT={};for(const k in HX)open[k]=openT[k]=0;
const hq=new THREE.Quaternion(),hv=V();
const struts=[['bonnet',V(1.20,.95,.68),V(1.62,1.0,.64)],['boot',V(-1.80,1.22,.60),V(-2.0,1.18,.56)]].flatMap(([k,a,b])=>[1,-1].map(z=>{const g=new THREE.Group(),rod=new THREE.Mesh(cyl(.006,1),M.chrome),tubeM=new THREE.Mesh(cyl(.011,1),M.black);rod.geometry.translate(0,.5,0);tubeM.geometry.translate(0,.5,0);g.add(rod,tubeM);S.add(g);return {k,g,rod,tubeM,a:V(a.x,a.y,a.z*z),b:V(b.x,b.y,b.z*z)}}));
function hinges(dt){const shut=1-smooth(e*6);
  for(const k in HX){const d=openT[k]-open[k];open[k]=calm||Math.abs(d)<.0005?openT[k]:open[k]+Math.sign(d)*Math.min(Math.abs(d),dt/1000*1.15)}
  for(const[id,half,k]of MOVE){const[,pv,ax,an]=HX[k],g=half==='*'?parts[id].root:parts[id].halves.find(h=>h.userData.half===half);hq.setFromAxisAngle(ax,an*smooth(open[k])*shut);g.quaternion.copy(hq);if(half!=='*')g.position.set(0,0,0);g.position.add(pv).sub(hv.copy(pv).applyQuaternion(hq));if(k==='roof')g.position.add(SLIDE(open.roof*shut))}
  for(const s of struts){const[,pv,ax,an]=HX[s.k],on=open[s.k]*shut>.03&&parts[s.k==='boot'?'tailgate':'hood'].is==='real';s.g.visible=on;if(!on)continue;hq.setFromAxisAngle(ax,an*smooth(open[s.k])*shut);hv.copy(s.b).sub(pv).applyQuaternion(hq).add(pv).sub(s.a);const l=hv.length();s.g.position.copy(s.a);s.g.quaternion.setFromUnitVectors(V(0,1,0),hv.normalize());s.rod.scale.y=l;s.tubeM.scale.y=Math.min(l*.95,.24)}}
function setOpen(k,v){openT[k]=v?1:0;if(v&&eT>0){sel=metric=null;syncPanel();setE(0,1500)}openUI()}
function openUI(){$('bRoof').textContent=openT.roof?'Close roof':'Open roof';for(const b of $('opens').children)b.setAttribute('aria-pressed',!!openT[b.dataset.k]);const k=HP[sel];$('bHinge').hidden=!k||eT>.02;if(k)$('bHinge').textContent=openT[k]?'Close it':'Open it'}
function shutAll(){for(const k in openT)openT[k]=0;openUI()}

const HD=new THREE.Color(0x26282a),HB=new THREE.Color(0x7d95a5);
function place(){for(const id of ids){const p=parts[id],[, , ,o,t0,sideOut=0]=p.d,k=smooth((e-t0*.75)/(1-.42));
  p.root.position.set(o[0]*k,o[1]*k,o[2]*k);for(const h of p.halves)h.position.z=h.userData.side*sideOut*k}
  M.hss.color.copy(HD).lerp(HB,sel==='biw'||sys==='Chassis'?1:smooth(e*2.5));M.glass.opacity=lerp(M.glass.opacity,pov?.10:.42,.1);
  blob.material.opacity=1-.85*smooth(e*2)}
function want(id){ // which look a part has now
  const p=parts[id],inSys=sys==='All'||p.d[1]===sys||(sys==='Chassis'&&p.d[1]==='Structure')||(sys==='Powertrain'&&p.d[1]==='Electronics');
  if(sel)return sel===id?(mask&&grade[id]?grade[id]:'real'):'ghost';
  if(metric)return metric.parts.includes(id)?metric.win:'ghost';
  if(!inSys)return 'ghost';
  if(mask)return grade[id]||(e>.5?'clay':'ghost');
  return 'real'}
function paintParts(wave){ghost.opacity=sel||metric?.05:.13;const now=performance.now();for(const id of ids){const p=parts[id],w=want(id);if(p.want===w)continue;p.want=w;p.at=now+(wave&&!calm?(2.3-p.c.x)/4.6*650:0);dirty=1}}
function applyLook(now){let left=0;for(const id of ids){const p=parts[id];if(p.want===p.is)continue;if(now<p.at){left=1;continue}p.is=p.want;
  for(const m of p.mesh){m.material={real:m.userData.base,ghost,clay,lead:gl,part:gp}[p.is];const solid=p.is!=='ghost';m.castShadow=solid&&!/glass|lens/.test(m.userData.mat||'');m.renderOrder=solid?0:2;
    if(p.is==='clay'&&/glass|lens/.test(m.userData.mat||''))m.material=ghost}}
  if(!left)dirty=0}

/* camera */
let fly=null;const W=()=>innerWidth,wide=()=>W()>760;
function go(pos,tgt,ms=1100){if(calm)ms=1;fly={p0:cam.position.clone(),t0:C.target.clone(),p1:pos,t1:tgt,s:performance.now(),ms}}
const fit=()=>Math.max(1,1.5/cam.aspect);
const HOME=()=>({d:lerp(8.3,15.2,eT)*fit(),t:V(lerp(0,.2,eT),lerp(.76,2.05,eT),0)});
const VIEWS={'Front three-quarter':[.80,.30,.66],'Side':[.0,.12,1],'Front':[1,.12,.0],'Rear three-quarter':[-.80,.32,.62],'Top':[.02,1,.001],'Underneath':[.6,-.18,.7]};
let view='Front three-quarter';
const goView=(n,ms)=>{view=n;const h=HOME(),v=V(...VIEWS[n]).normalize();go(h.t.clone().addScaledVector(v,h.d),h.t,ms)};
function keepAngle(ms=1500){const h=HOME(),v=cam.position.clone().sub(C.target).normalize();go(h.t.clone().addScaledVector(v,h.d),h.t,ms)}
function focus(list){const b=new THREE.Box3();for(const id of list){const p=parts[id];for(const h of p.halves)b.union(new THREE.Box3().setFromObject(h))}
  const c=b.getCenter(V()),r=b.getSize(V()).length()/2,v=cam.position.clone().sub(C.target).normalize();if(v.y<.18){v.y=.25;v.normalize()}if(list.length===1&&Math.abs(c.z)>.6&&Math.sign(c.z)!==Math.sign(v.z)){v.z*=-1}
  go(c.clone().addScaledVector(v,clamp(r/Math.sin(cam.fov*PI/360)*1.12*fit()*.82,2.2,24)),c)}
C.addEventListener('start',()=>{fly=null});

/* explode motion */
let tw=null;
function setE(v,ms=2200){if(v>0){shutAll();if(pov)leave(true)}eT=v;if(calm)ms=1;tw={a:e,b:v,s:performance.now(),ms};keepAngle(ms);dockState()}
function dockState(){$('bExplode').textContent=eT>.5?'Assemble':'Explode'}
$('bExplode').onclick=()=>{sel=null;metric=null;syncPanel();setE(eT>.5?0:1);paintParts()};
$('ex').oninput=ev=>{shutAll();tw=null;const was=eT;e=eT=ev.target.value/1000;dockState();const h=HOME(),k=h.d/((cam.position.distanceTo(C.target))||1);if(!sel){fly=null;const v=cam.position.clone().sub(C.target).multiplyScalar(lerp(1,k,.35));C.target.lerp(h.t,.35);cam.position.copy(C.target).add(v)}paintParts()};

/* UI */
const SYS=['All','Body','Cabin','Powertrain','Chassis'];
$('sys').innerHTML=SYS.map(s=>`<button data-s="${s}" aria-pressed="${s==='All'}">${s}</button>`).join('');
$('sys').onclick=ev=>{const s=ev.target.dataset.s;if(!s)return;sys=s;sel=metric=null;for(const b of $('sys').children)b.setAttribute('aria-pressed',b.dataset.s===s);syncPanel();paintParts()};
const PAINT=[['Slate blue','#2f4a58'],['Pearl white','#dfdfda'],['Silver','#8f9496'],['Black','#0c0d0e'],['Forest','#23382c'],['Copper red','#7d2415']],DROP=[['studio','Studio grey','#d6d5cf'],['night','Night','#202224'],['green','Chroma green','#00b140'],['blue','Chroma blue','#0047bb'],['white','White','#ffffff']];
$('paints').innerHTML=PAINT.map(([n,c],i)=>`<button aria-label="${n}" title="${n}" aria-pressed="${!i}" style="background:${c}" data-c="${c}"></button>`).join('');
$('drops').innerHTML=DROP.map(([k,n,c],i)=>`<button aria-label="${n}" title="${n}" aria-pressed="${!i}" style="background:${c}" data-k="${k}"></button>`).join('');
$('views').innerHTML=Object.keys(VIEWS).map(v=>`<button data-v="${v}">${v}</button>`).join('');
const press=(box,b)=>{for(const x of box.children)x.setAttribute('aria-pressed',x===b)};
$('paints').onclick=ev=>{const b=ev.target;if(!b.dataset.c)return;press($('paints'),b);M.paint.color.set(b.dataset.c);M.paint.metalness=b.title==='Pearl white'?.1:.55};
function setDrop(k){drop=k;const c=DROP.find(d=>d[0]===k)[2];S.background=new THREE.Color(c);const chroma=k==='green'||k==='blue';floor.visible=blob.visible=!chroma;document.body.style.background=c;document.body.classList.toggle('dark',k==='night'||k==='blue');floor.material.opacity=k==='night'?.5:.26}
$('drops').onclick=ev=>{const b=ev.target;if(!b.dataset.k)return;press($('drops'),b);setDrop(b.dataset.k)};
$('views').onclick=ev=>{if(ev.target.dataset.v){if(pov)leave(true);sel=null;syncPanel();paintParts();goView(ev.target.dataset.v)}};
$('opens').innerHTML=Object.entries(HX).map(([k,h])=>`<button data-k="${k}" aria-pressed="false">${h[0]}</button>`).join('');
$('opens').onclick=ev=>{const k=ev.target.dataset.k;if(k)setOpen(k,!openT[k])};
$('bAllOpen').onclick=()=>{for(const k in HX)setOpen(k,1)};$('bAllShut').onclick=shutAll;

/* sit inside: walk to the door, get in, look around */
const SEATS={fl:['Passenger',V(-.30,1.25,-.38),'fl'],fr:['Driver',V(-.30,1.25,.38),'fr'],rl:['Rear left',V(-1.02,1.24,-.42),'rl'],rc:['Rear middle',V(-1.02,1.26,0),'rr'],rr:['Rear right',V(-1.02,1.24,.42),'rr']};
let pov=null,walk=null;const look={y:0,p:-.12,ty:0,tp:-.12};
for(const m of document.querySelectorAll('.map')){m.innerHTML=Object.entries(SEATS).map(([k,s])=>`<button data-seat="${k}" aria-pressed="false">${s[0]}</button>`).join('');m.onclick=ev=>{const k=ev.target.dataset.seat;if(k)enter(k)}}
const aim=(p,d)=>{const m=new THREE.Matrix4().lookAt(p,p.clone().add(d),V(0,1,0));return new THREE.Quaternion().setFromRotationMatrix(m)};
const dirOf=(y,p)=>V(Math.cos(p)*Math.cos(y),Math.sin(p),Math.cos(p)*Math.sin(y));
function lens(near){cam.near=near;cam.updateProjectionMatrix()}
function enter(k){if(pov===k&&!walk)return;const[n,eye,door]=SEATS[k],inside=!!pov;closePops();sel=metric=null;if(mask)setMask(false);if(sys!=='All')$('sys').children[0].click();tab=null;syncPanel();
  const wait=e>.01?1500:0;if(wait)setE(0,1500);fly=null;C.enabled=false;C.autoRotate=false;tog('bSpin',false);
  pov=k;document.body.classList.add('sit');$('pov').hidden=document.body.classList.contains('clean');$('sub').textContent=n+' seat. Drag to look around, scroll to zoom, click a door or the roof glass to open it.';
  for(const b of document.querySelectorAll('[data-seat]'))b.setAttribute('aria-pressed',b.dataset.seat===k);
  look.y=look.ty=0;look.p=look.tp=k[0]==='f'?-.13:-.08;const q=aim(eye,dirOf(look.y,look.p)),z=door[1]==='r'?1:-1,was=openT[door];
  const pts=inside?[cam.position.clone(),V((cam.position.x+eye.x)/2,1.36,(cam.position.z+eye.z)/2),eye]:[cam.position.clone(),V(eye.x+.35,1.5,z*2.5),V(eye.x+.02,1.30,z*1.15),eye];
  if(!inside)openT[door]=1;openUI();resize();
  walk={s:performance.now()+wait,ms:calm?1:inside?1100:3200,c:new THREE.CatmullRomCurve3(pts,false,'centripetal'),q0:cam.quaternion.clone(),q1:q,qm:inside?null:aim(V(eye.x+.3,1.45,z*2.3),V(-.1,-.12,-z)),f0:cam.fov,f1:cam.aspect<.8?84:66,end(){if(!inside&&!was){openT[door]=0;openUI()}}};lens(.03)}
function leave(quick){if(!pov)return;const door=SEATS[pov][2],eye=SEATS[pov][1],z=door[1]==='r'?1:-1,was=openT[door];pov=null;document.body.classList.remove('sit');$('pov').hidden=true;$('sub').textContent=SUB;
  for(const b of document.querySelectorAll('[data-seat]'))b.setAttribute('aria-pressed',false);view='Front three-quarter';
  const h=HOME(),v=V(...VIEWS[view]).normalize();v.z*=z;const to=h.t.clone().addScaledVector(v,h.d);resize();
  const fin=()=>{C.target.copy(h.t);C.enabled=true;lens(.3);C.update();if(!was&&!quick){openT[door]=0;openUI()}};
  if(quick){cam.position.copy(to);cam.fov=28;walk=null;fin();return}
  openT[door]=1;openUI();walk={s:performance.now()+(calm?0:500),ms:calm?1:2600,c:new THREE.CatmullRomCurve3([cam.position.clone(),V(eye.x+.02,1.30,z*1.15),V(eye.x+.6,1.55,z*2.6),to],false,'centripetal'),q0:cam.quaternion.clone(),q1:aim(to,h.t.clone().sub(to)),f0:cam.fov,f1:28,end:fin}}
$('bRoof').onclick=()=>setOpen('roof',!openT.roof);
$('bOut').onclick=()=>leave();$('bAhead').onclick=()=>{look.ty=0;look.tp=pov&&pov[0]==='f'?-.13:-.08};
function povFrame(now,dt){if(walk){const t=clamp((now-walk.s)/walk.ms),k=smooth(t);cam.position.copy(walk.c.getPoint(k));
    if(walk.qm){if(k<.5)cam.quaternion.slerpQuaternions(walk.q0,walk.qm,smooth(k*2));else cam.quaternion.slerpQuaternions(walk.qm,walk.q1,smooth((k-.5)*2))}else cam.quaternion.slerpQuaternions(walk.q0,walk.q1,k);
    cam.fov=lerp(walk.f0,walk.f1,smooth(k*1.1-.05));cam.updateProjectionMatrix();if(t>=1){const w=walk;walk=null;w.end()}return true}
  if(!pov)return false;const ease=calm?1:1-Math.exp(-dt/75);look.y+=(look.ty-look.y)*ease;look.p+=(look.tp-look.p)*ease;const eye=SEATS[pov][1];cam.position.copy(eye);cam.position.x+=.05*(1-Math.cos(look.y));cam.quaternion.copy(aim(eye,dirOf(look.y,look.p)));return true}
const POPS={open:'bOpen',sit:'bSit',look:'bLook'};
function closePops(but){for(const p in POPS)if(p!==but){$(p).hidden=true;tog(POPS[p],false)}}
for(const p in POPS)$(POPS[p]).onclick=()=>{const h=$(p).hidden;closePops();$(p).hidden=!h;tog(POPS[p],h)};
const tog=(b,v)=>$(b).setAttribute('aria-pressed',v);
$('bLabels').onclick=()=>{labels=!labels;tog('bLabels',labels)};
$('bSpin').onclick=()=>{if(pov)leave(true);C.autoRotate=!C.autoRotate;tog('bSpin',C.autoRotate)};
let tab=null;
$('bParts').onclick=()=>{closePops();if(pov)leave(true);sel=metric=null;tab=tab==='parts'?(mask?'mask':null):'parts';syncPanel();paintParts()};
$('bClose').onclick=()=>{sel=metric=null;tab=null;syncPanel();paintParts()};
$('bBack').onclick=()=>{sel=null;tab='parts';syncPanel();paintParts();keepAngle(900)};
$('bHinge').onclick=()=>{const k=HP[sel];setOpen(k,!openT[k])};
$('bAll').onclick=()=>{sel=null;tab=mask?'mask':null;syncPanel();paintParts();keepAngle(900)};
function clean(v){document.body.classList.toggle('clean',v);for(const u of document.querySelectorAll('.ui'))u.style.display=v?'none':'';$('bShow').hidden=!v;$('pov').hidden=!pov||v;if(v){$('bShow').classList.add('hint');setTimeout(()=>$('bShow').classList.remove('hint'),1600)}resize()}
$('bClean').onclick=()=>clean(true);$('bShow').onclick=()=>clean(false);
function setMask(v){if(v&&pov)leave(true);mask=v;$('bMask').setAttribute('aria-checked',v);$('mState').textContent=v?'on':'off';sel=metric=null;tab=v?'mask':(tab==='mask'?null:tab);syncPanel();paintParts(true);drawList()}
$('bMask').onclick=()=>setMask(!mask);

function bars(m){const mx=Math.max(...m.v);return m.v.map((v,i)=>`<span class="b ${i?'':'j'}"><span>${['Jaecoo J7','MG HS','BYD Seal U'][i]}</span><u style="width:${v/mx*100}%"></u><span>${m.t?m.t[i]:v}</span></span>`).join('')}
$('wins').innerHTML=METRICS.filter(m=>m.win!=='trail').map(m=>`<button class="m ${m.win}-r" data-m="${m.id}"><strong>${m.name}</strong><small>${m.unit}</small>${bars(m)}<em>${m.say}</em></button>`).join('');
$('losses').innerHTML=METRICS.filter(m=>m.win==='trail').map(m=>`<div class="m"><strong>${m.name}</strong><small>${m.unit}</small>${bars(m)}</div>`).join('');
$('src').innerHTML=SOURCES.map(([n,u])=>`<li><a href="${u}" target="_blank" rel="noopener">${n}</a></li>`).join('');
$('wins').onclick=ev=>{const b=ev.target.closest('.m');if(!b)return;const m=METRICS.find(x=>x.id===b.dataset.m);metric=metric===m||!m.parts.length?null:m;for(const x of $('wins').children)x.classList.toggle('on',!!metric&&x===b);paintParts();metric?focus(m.parts):keepAngle(900)};
function drawList(){const q=$('find').value.trim().toLowerCase();let h='';for(const s of['Body','Structure','Cabin','Powertrain','Electronics','Chassis']){const l=ids.filter(i=>PARTS[i][1]===s&&(PARTS[i][0]+' '+PARTS[i][2]).toLowerCase().includes(q));if(l.length)h+=`<h3>${s}</h3>`+l.map(i=>`<button data-p="${i}">${mask?`<span class="dot ${grade[i]||''}"></span>`:''}${PARTS[i][0]}</button>`).join('')}
  $('list').innerHTML=h||'<p>No part matches that search.</p>'}
$('find').oninput=drawList;drawList();
$('list').onclick=ev=>{const b=ev.target.closest('[data-p]');if(b)pick(b.dataset.p)};
$('list').onpointerover=ev=>{hover=ev.target.closest('[data-p]')?.dataset.p||null};$('list').onpointerleave=()=>hover=null;
function pick(id){closePops();sel=id;metric=null;const d=PARTS[id];$('ptName').textContent=d[0];$('ptSys').textContent=d[1];$('ptDesc').textContent=d[2];
  $('ptWin').innerHTML=METRICS.filter(m=>m.win!=='trail'&&m.parts.includes(id)).map(m=>`<div class="m ${m.win}-r"><strong>${m.name}</strong><small>${m.unit}</small>${bars(m)}<em>${m.say}</em></div>`).join('');
  syncPanel();paintParts();openUI();focus([id])}
function syncPanel(){const t=sel?'part':tab;$('panel').hidden=!t;$('pParts').hidden=t!=='parts';$('pPart').hidden=t!=='part';$('pMask').hidden=t!=='mask';tog('bParts',t==='parts');if(!metric)for(const x of $('wins').children)x.classList.remove('on');if(t)$('panel').scrollTop=t==='mask'&&metric?$('panel').scrollTop:0;resize()}

/* picking */
const ray=new THREE.Raycaster(),mp=new THREE.Vector2();let down=null,lastHover=0,at_=[0,0];
function hit(ev){const r=R.domElement.getBoundingClientRect();mp.set((ev.clientX-r.left)/r.width*2-1,-(ev.clientY-r.top)/r.height*2+1);ray.setFromCamera(mp,cam);
  const near=[];for(const id of ids){const p=parts[id];if(p.is!=='ghost')near.push(...p.mesh)}let h=ray.intersectObjects(near,false).filter(x=>!/^(glass|lens)$/.test(x.object.userData.mat));return h[0]?.object.userData.id||null}
let drag=null;R.domElement.addEventListener('pointerdown',ev=>{down=[ev.clientX,ev.clientY];closePops();if(pov){drag=down.slice();R.domElement.setPointerCapture(ev.pointerId)}});
R.domElement.addEventListener('pointermove',ev=>{at_=[ev.clientX,ev.clientY];if(!pov||!drag||walk)return;const k=.0032*cam.fov/50;look.ty=clamp(look.ty-(ev.clientX-drag[0])*k,-2.7,2.7);look.tp=clamp(look.tp+(ev.clientY-drag[1])*k,-1.25,1.2);drag=[ev.clientX,ev.clientY]});
for(const t of['pointerup','pointercancel'])R.domElement.addEventListener(t,()=>drag=null);
R.domElement.addEventListener('wheel',ev=>{if(!pov||walk)return;ev.preventDefault();cam.fov=clamp(cam.fov+ev.deltaY*.03,26,86);cam.updateProjectionMatrix()},{passive:false});
R.domElement.addEventListener('pointerup',ev=>{if(down&&Math.hypot(ev.clientX-down[0],ev.clientY-down[1])<5){const id=hit(ev);if(pov){const k=HP[id];if(k&&!walk)setOpen(k,!openT[k])}else if(walk){}else if(id&&id!==sel)pick(id);else if(!id&&sel)$('bAll').click()}down=null});
R.domElement.addEventListener('pointermove',ev=>{if(ev.buttons||ev.pointerType==='touch'||performance.now()-lastHover<90)return;lastHover=performance.now();hover=hit(ev);R.domElement.style.cursor=hover?'pointer':''});
R.domElement.addEventListener('pointerleave',()=>hover=null);
addEventListener('keydown',ev=>{if(/INPUT|TEXTAREA/.test(ev.target.tagName)&&ev.target.type!=='range')return;if(ev.metaKey||ev.ctrlKey||ev.altKey)return;const k=ev.key.toLowerCase();
  if(k==='e')$('bExplode').click();else if(k==='g')$('bMask').click();else if(k==='l')$('bLabels').click();else if(k==='h')clean(!document.body.classList.contains('clean'));else if(k==='t')$('bSpin').click();else if(k==='r')setOpen('roof',!openT.roof);else if(k==='o'){const any=Object.values(openT).some(v=>v);if(any)shutAll();else for(const x in HX)setOpen(x,1)}else if('12345'.includes(k)&&k)enter(['fr','fl','rl','rc','rr'][k-1]);else if(pov&&k.startsWith('arrow')){ev.preventDefault();look.ty=clamp(look.ty+({arrowleft:-.18,arrowright:.18}[k]||0),-2.7,2.7);look.tp=clamp(look.tp+({arrowup:.12,arrowdown:-.12}[k]||0),-1.25,1.2)}else if(k==='escape'){if(document.body.classList.contains('clean'))clean(false);else if(pov)leave();else $('bClose').click()}});

/* labels */
const L={};for(const id of ids){const d=document.createElement('span');d.className='lb';d.textContent=PARTS[id][0];$('labels').append(d);L[id]=d;d.w=0}
const order=['engine','battery','dht','adas','port','biw','pdu','tank','radiator','grille','wheels','hood','roof','pano','doorFR','doorRR','tailgate','seatsF','dash','fsub','exhaust','fbumper','seatsR','rsub','brakes'];const rank=[...order,...ids.filter(i=>!order.includes(i))];
const tv=V();
function drawLabels(){const r=stage.getBoundingClientRect(),taken=[],off=document.body.classList.contains('clean')?0:1;
  if(off&&tab!==undefined)for(const q of['header','#tools','#dock','#panel','#look','#open','#sit','#pov']){const b=document.querySelector(q).getBoundingClientRect();if(b.width)taken.push([b.left-4,b.top-4,b.right+4,b.bottom+4])}
  const list=hover?[hover,...rank.filter(i=>i!==hover)]:rank;const max=wide()?44:12;let n=0;
  for(const id of list){const p=parts[id],el=L[id];let on=(id===hover||id===sel)||(labels&&!sel&&p.is!=='ghost'&&(mask?!!grade[id]:e>.62));
    if(pov||walk)on=id===hover&&!walk&&!at_.off;
    if(on&&n<max){const h=p.halves[0];tv.copy(p.top).add(p.root.position);tv.z+=h.position.z;tv.project(cam);if(!el.w){el.style.display='';el.w=el.offsetWidth}
      if(pov)tv.z=0;const x=pov?at_[0]-el.w/2:(tv.x+1)/2*r.width-el.w/2,y=pov?at_[1]-34:(1-tv.y)/2*r.height-28,b=[x-3,y-2,x+el.w+3,y+26];
      if(tv.z>1||x<4||x+el.w>r.width-4||y<4||y>r.height-30||taken.some(t=>b[0]<t[2]&&b[2]>t[0]&&b[1]<t[3]&&b[3]>t[1]))on=false;
      else{taken.push(b);n++;el.style.transform=`translate(${x|0}px,${y|0}px)`;el.className='lb '+(mask&&grade[id]?grade[id]:'')+(id===hover?' hot':'')}}
    else on=false;const dsp=on?'':'none';if(el.style.display!==dsp)el.style.display=dsp}}

function resize(){const w=stage.clientWidth,h=stage.clientHeight;R.setSize(w,h);cam.aspect=w/h;const pw=!$('panel').hidden&&!document.body.classList.contains('clean');
  const lx=pw&&w>1000?182:0,ly=document.body.classList.contains('clean')?0:(!wide()?(pw?h*.2:h*.05):w<=1180?34:14);if(pov)cam.clearViewOffset();else cam.setViewOffset(w,h,lx,ly,w,h);cam.updateProjectionMatrix()}
addEventListener('resize',()=>{resize();if(!sel&&!pov&&!walk)keepAngle(1)});

let last=performance.now();const SUB=$('sub').textContent;
function frame(now){requestAnimationFrame(frame);
  if(tw){const t=clamp((now-tw.s)/tw.ms);e=lerp(tw.a,tw.b,t);$('ex').value=e*1000;const b=e>.5;if(st.b!==b){st.b=b;paintParts()}if(t>=1)tw=null}
  if(fly&&!pov&&!walk){const t=smooth((now-fly.s)/fly.ms);cam.position.lerpVectors(fly.p0,fly.p1,t);C.target.lerpVectors(fly.t0,fly.t1,t);if(now-fly.s>=fly.ms)fly=null}
  if(dirty)applyLook(now);place();const dt=now-last;hinges(Math.min(120,dt));last=now;if(!povFrame(now,dt))C.update();
  R.render(S,cam);drawLabels()}
M.paint.color.set(PAINT[0][1]);setDrop('studio');syncPanel();dockState();paintParts();applyLook(1e12);
{const h=HOME();cam.position.copy(h.t).addScaledVector(V(...VIEWS[view]).normalize(),h.d);C.target.copy(h.t)}
if(document.fonts)document.fonts.ready.then(()=>ids.forEach(i=>L[i].w=0));
window.demo={enter,leave,open,openT,setOpen,look,cam,get pov(){return pov},get walking(){return !!walk},setE,setMask,pick,goView,parts,get e(){return e}};
window.demo.api={S,R,cam,M,key,floor,blob,parts,open,openT,HX,meshes,place,hinges,applyLook,setE(v){e=eT=v}};
if(!window.FILM)requestAnimationFrame(frame);
}
