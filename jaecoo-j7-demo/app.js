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
 chrome:P(0xe2e4e4,.13,1),satin:P(0x8b8e8e,.35,.9),silver:P(0xb9bcbb,.36,.85),mesh:P(0x080908,.8,.2),trim:P(0x2b2a28,.8,0),leather:P(0x8a6248,.55,0,{clearcoat:.15,clearcoatRoughness:.5}),stitch:P(0xd9c3a6,.8,0),carpet:P(0x2a2b2c,1,0),
 glass:P(0x24302f,.03,0,{transparent:true,opacity:.42,clearcoat:1,side:THREE.DoubleSide,depthWrite:false}),privacy:P(0x0c0f10,.05,.1,{transparent:true,opacity:.86,clearcoat:1}),lens:P(0xffffff,.03,0,{transparent:true,opacity:.14,clearcoat:1,depthWrite:false}),lensR:P(0x7a0505,.05,0,{transparent:true,opacity:.35,depthWrite:false,clearcoat:1}),mirror:P(0xdfe6e8,.02,1),
 ledW:P(0xffffff,.3,0,{emissive:0xf4f8ff,emissiveIntensity:1.5}),ledR:P(0x9a0707,.3,0,{emissive:0xff1208,emissiveIntensity:.95}),amber:P(0xd98618,.4,0),
 steel:P(0xa9adae,.38,.85),steelDark:P(0x5b5f61,.5,.75),hss:P(0x7d95a5,.34,.8),chassis:P(0x26282a,.5,.5),alloy:P(0x9da0a0,.48,.8),alloyL:P(0xc3c6c5,.4,.8),alloyFin:P(0x84888a,.65,.7),heat:P(0x8a6f58,.42,.9),copper:P(0xc4703a,.28,1),magnet:P(0x3c4144,.3,1),
 rubber:P(0x161616,.86,0),rim:P(0xc4c7c8,.22,.95),rimDark:P(0x1c1e1f,.3,.7),disc:P(0xa2a5a6,.28,.95),caliper:P(0xa62a1c,.35,.3,{clearcoat:.6}),spring:P(0x3a5f8c,.4,.4),
 orange:P(0xf26a12,.5,0),cell:P(0x4a6f8f,.4,.4),cool:P(0x7fb2c9,.3,.7),sensor:P(0x22303c,.4,.3),wire:P(0x303030,.7,0),red:P(0xb01a14,.5,0)};
for(const k in M)M[k].name=k;
const ghost=P(0xe9e8e2,.6,0,{transparent:true,opacity:.13,depthWrite:false}),clay=P(0xc7c6be,.75,0);
const gl=new THREE.MeshPhysicalMaterial({color:0x00a844,roughness:.5,emissive:0x00a844,emissiveIntensity:.5}),gp=new THREE.MeshPhysicalMaterial({color:0x8fdca6,roughness:.6,emissive:0x8fdca6,emissiveIntensity:.3});
gl.toneMapped=gp.toneMapped=false;
const tex=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);const t=new THREE.CanvasTexture(c);t.encoding=THREE.sRGBEncoding;t.anisotropy=8;return t};
const fnt=(g,s,w=600)=>g.font=w+' '+s+'px Archivo,Arial,sans-serif';
const TEX={
 plate:new THREE.MeshStandardMaterial({roughness:.5,map:tex(1000,220,(g,w,h)=>{g.fillStyle='#f1f1ec';g.fillRect(0,0,w,h);g.strokeStyle='#222';g.lineWidth=8;g.strokeRect(12,12,w-24,h-24);g.fillStyle='#161616';fnt(g,170,700);g.textAlign='center';g.fillText('J7  DEMO',w/2,170)})}),
 screen:new THREE.MeshBasicMaterial({map:tex(600,1000,(g,w,h)=>{const d=g.createLinearGradient(0,0,0,h);d.addColorStop(0,'#20323c');d.addColorStop(1,'#0c1114');g.fillStyle=d;g.fillRect(0,0,w,h);g.fillStyle='#fff';fnt(g,92,500);g.fillText('10:24',40,130);fnt(g,34,400);g.fillText('Battery 86%',40,190);g.fillStyle='#33505e';g.fillRect(40,240,520,330);g.strokeStyle='#e9f2f5';g.lineWidth=10;g.beginPath();g.moveTo(80,540);g.bezierCurveTo(200,360,300,520,360,400);g.bezierCurveTo(400,320,470,340,520,270);g.stroke();for(let i=0;i<6;i++){g.fillStyle=['#5f7f8c','#8a6248','#3f6a58'][i%3];g.fillRect(40+(i%3)*180,610+(i/3|0)*150,160,130)}g.fillStyle='#fff';fnt(g,40,500);g.fillText('21°',50,960);g.fillText('21°',480,960)})}),
 cluster:new THREE.MeshBasicMaterial({map:tex(900,300,(g,w,h)=>{g.fillStyle='#0b1013';g.fillRect(0,0,w,h);g.fillStyle='#fff';g.textAlign='center';fnt(g,150,500);g.fillText('0',w/2,180);fnt(g,34,400);g.fillText('mph',w/2,230);g.lineWidth=14;g.strokeStyle='#6ea5bb';g.beginPath();g.arc(150,160,90,2.4,5.6);g.stroke();g.strokeStyle='#c98a5f';g.beginPath();g.arc(750,160,90,2.4,6.4);g.stroke()})})};

const car=new THREE.Group();S.add(car);
const parts=buildCar(M,TEX),ids=Object.keys(PARTS),meshes=[];
const grade={};for(const m of METRICS)if(m.win!=='trail')for(const p of m.parts)if(grade[p]!=='lead')grade[p]=m.win;
for(const id of ids){const p=parts[id];car.add(p.root);p.root.updateMatrixWorld(true);p.d=PARTS[id];p.mesh=[];p.root.traverse(o=>{if(o.isMesh){o.userData.base=o.material;p.mesh.push(o);meshes.push(o)}});
  const main=p.halves[0],b=new THREE.Box3().setFromObject(main);p.c=b.getCenter(V());p.top=V(p.c.x,b.max.y,p.c.z);p.box=new THREE.Box3().setFromObject(p.root)}
$('load').remove();

/* state */
let e=0,eT=0,mask=false,sys='All',sel=null,hover=null,metric=null,labels=true,dirty=0,waveT=1,drop='studio';
const st={mask:false};

function place(){for(const id of ids){const p=parts[id],[, , ,o,t0,sideOut=0]=p.d,k=smooth((e-t0*.75)/(1-.42));
  p.root.position.set(o[0]*k,o[1]*k,o[2]*k);for(const h of p.halves)h.position.z=h.userData.side*sideOut*k}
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
function setE(v,ms=2200){eT=v;if(calm)ms=1;tw={a:e,b:v,s:performance.now(),ms};keepAngle(ms);dockState()}
function dockState(){$('bExplode').textContent=eT>.5?'Assemble':'Explode'}
$('bExplode').onclick=()=>{sel=null;metric=null;syncPanel();setE(eT>.5?0:1);paintParts()};
$('ex').oninput=ev=>{tw=null;const was=eT;e=eT=ev.target.value/1000;dockState();const h=HOME(),k=h.d/((cam.position.distanceTo(C.target))||1);if(!sel){fly=null;const v=cam.position.clone().sub(C.target).multiplyScalar(lerp(1,k,.35));C.target.lerp(h.t,.35);cam.position.copy(C.target).add(v)}paintParts()};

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
$('views').onclick=ev=>{if(ev.target.dataset.v){sel=null;syncPanel();paintParts();goView(ev.target.dataset.v)}};
const tog=(b,v)=>$(b).setAttribute('aria-pressed',v);
$('bLabels').onclick=()=>{labels=!labels;tog('bLabels',labels)};
$('bSpin').onclick=()=>{C.autoRotate=!C.autoRotate;tog('bSpin',C.autoRotate)};
$('bLook').onclick=()=>{const h=$('look').hidden;$('look').hidden=!h;tog('bLook',h)};
let tab=null;
$('bParts').onclick=()=>{sel=metric=null;tab=tab==='parts'?(mask?'mask':null):'parts';syncPanel();paintParts()};
$('bClose').onclick=()=>{sel=metric=null;tab=null;syncPanel();paintParts()};
$('bBack').onclick=()=>{sel=null;tab='parts';syncPanel();paintParts();keepAngle(900)};
$('bAll').onclick=()=>{sel=null;tab=mask?'mask':null;syncPanel();paintParts();keepAngle(900)};
function clean(v){document.body.classList.toggle('clean',v);for(const u of document.querySelectorAll('.ui'))u.style.display=v?'none':'';$('bShow').hidden=!v;if(v){$('bShow').classList.add('hint');setTimeout(()=>$('bShow').classList.remove('hint'),1600)}resize()}
$('bClean').onclick=()=>clean(true);$('bShow').onclick=()=>clean(false);
function setMask(v){mask=v;$('bMask').setAttribute('aria-checked',v);$('mState').textContent=v?'on':'off';sel=metric=null;tab=v?'mask':(tab==='mask'?null:tab);syncPanel();paintParts(true);drawList()}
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
function pick(id){sel=id;metric=null;const d=PARTS[id];$('ptName').textContent=d[0];$('ptSys').textContent=d[1];$('ptDesc').textContent=d[2];
  $('ptWin').innerHTML=METRICS.filter(m=>m.win!=='trail'&&m.parts.includes(id)).map(m=>`<div class="m ${m.win}-r"><strong>${m.name}</strong><small>${m.unit}</small>${bars(m)}<em>${m.say}</em></div>`).join('');
  syncPanel();paintParts();focus([id])}
function syncPanel(){const t=sel?'part':tab;$('panel').hidden=!t;$('pParts').hidden=t!=='parts';$('pPart').hidden=t!=='part';$('pMask').hidden=t!=='mask';tog('bParts',t==='parts');if(!metric)for(const x of $('wins').children)x.classList.remove('on');if(t)$('panel').scrollTop=t==='mask'&&metric?$('panel').scrollTop:0;resize()}

/* picking */
const ray=new THREE.Raycaster(),mp=new THREE.Vector2();let down=null,lastHover=0;
function hit(ev){const r=R.domElement.getBoundingClientRect();mp.set((ev.clientX-r.left)/r.width*2-1,-(ev.clientY-r.top)/r.height*2+1);ray.setFromCamera(mp,cam);
  const near=[];for(const id of ids){const p=parts[id];if(p.is!=='ghost')near.push(...p.mesh)}let h=ray.intersectObjects(near,false).filter(x=>!/^(glass|lens)$/.test(x.object.userData.mat));return h[0]?.object.userData.id||null}
R.domElement.addEventListener('pointerdown',ev=>down=[ev.clientX,ev.clientY]);
R.domElement.addEventListener('pointerup',ev=>{if(down&&Math.hypot(ev.clientX-down[0],ev.clientY-down[1])<5){const id=hit(ev);if(id&&id!==sel)pick(id);else if(!id&&sel)$('bAll').click()}down=null});
R.domElement.addEventListener('pointermove',ev=>{if(ev.buttons||ev.pointerType==='touch'||performance.now()-lastHover<90)return;lastHover=performance.now();hover=hit(ev);R.domElement.style.cursor=hover?'pointer':''});
R.domElement.addEventListener('pointerleave',()=>hover=null);
addEventListener('keydown',ev=>{if(/INPUT|TEXTAREA/.test(ev.target.tagName)&&ev.target.type!=='range')return;if(ev.metaKey||ev.ctrlKey||ev.altKey)return;const k=ev.key.toLowerCase();
  if(k==='e')$('bExplode').click();else if(k==='g')$('bMask').click();else if(k==='l')$('bLabels').click();else if(k==='h')clean(!document.body.classList.contains('clean'));else if(k==='t')$('bSpin').click();else if(k==='escape'){if(document.body.classList.contains('clean'))clean(false);else $('bClose').click()}});

/* labels */
const L={};for(const id of ids){const d=document.createElement('span');d.className='lb';d.textContent=PARTS[id][0];$('labels').append(d);L[id]=d;d.w=0}
const order=['engine','battery','dht','adas','port','biw','pdu','tank','radiator','grille','wheels','hood','roof','pano','doorFR','doorRR','tailgate','seatsF','dash','fsub','exhaust','fbumper','seatsR','rsub','brakes'];const rank=[...order,...ids.filter(i=>!order.includes(i))];
const tv=V();
function drawLabels(){const r=stage.getBoundingClientRect(),taken=[],off=document.body.classList.contains('clean')?0:1;
  if(off&&tab!==undefined)for(const q of['header','#tools','#dock','#panel','#look']){const b=document.querySelector(q).getBoundingClientRect();if(b.width)taken.push([b.left-4,b.top-4,b.right+4,b.bottom+4])}
  const list=hover?[hover,...rank.filter(i=>i!==hover)]:rank;const max=wide()?44:12;let n=0;
  for(const id of list){const p=parts[id],el=L[id];let on=(id===hover||id===sel)||(labels&&!sel&&p.is!=='ghost'&&(mask?!!grade[id]:e>.62));
    if(on&&n<max){const h=p.halves[0];tv.copy(p.top).add(p.root.position);tv.z+=h.position.z;tv.project(cam);if(!el.w){el.style.display='';el.w=el.offsetWidth}
      const x=(tv.x+1)/2*r.width-el.w/2,y=(1-tv.y)/2*r.height-28,b=[x-3,y-2,x+el.w+3,y+26];
      if(tv.z>1||x<4||x+el.w>r.width-4||y<4||y>r.height-30||taken.some(t=>b[0]<t[2]&&b[2]>t[0]&&b[1]<t[3]&&b[3]>t[1]))on=false;
      else{taken.push(b);n++;el.style.transform=`translate(${x|0}px,${y|0}px)`;el.className='lb '+(mask&&grade[id]?grade[id]:'')+(id===hover?' hot':'')}}
    else on=false;const dsp=on?'':'none';if(el.style.display!==dsp)el.style.display=dsp}}

function resize(){const w=stage.clientWidth,h=stage.clientHeight;R.setSize(w,h);cam.aspect=w/h;const pw=!$('panel').hidden&&!document.body.classList.contains('clean');
  const lx=pw&&w>1000?182:0,ly=document.body.classList.contains('clean')?0:(!wide()?(pw?h*.2:h*.05):w<=1180?34:14);cam.setViewOffset(w,h,lx,ly,w,h);cam.updateProjectionMatrix()}
addEventListener('resize',()=>{resize();if(!sel)keepAngle(1)});

function frame(now){requestAnimationFrame(frame);
  if(tw){const t=clamp((now-tw.s)/tw.ms);e=lerp(tw.a,tw.b,t);$('ex').value=e*1000;const b=e>.5;if(st.b!==b){st.b=b;paintParts()}if(t>=1)tw=null}
  if(fly){const t=smooth((now-fly.s)/fly.ms);cam.position.lerpVectors(fly.p0,fly.p1,t);C.target.lerpVectors(fly.t0,fly.t1,t);if(now-fly.s>=fly.ms)fly=null}
  if(dirty)applyLook(now);place();C.update();
  R.render(S,cam);drawLabels()}
M.paint.color.set(PAINT[0][1]);setDrop('studio');syncPanel();dockState();paintParts();applyLook(1e12);
{const h=HOME();cam.position.copy(h.t).addScaledVector(V(...VIEWS[view]).normalize(),h.d);C.target.copy(h.t)}
if(document.fonts)document.fonts.ready.then(()=>ids.forEach(i=>L[i].w=0));
window.demo={setE,setMask,pick,goView,parts,get e(){return e}};
requestAnimationFrame(frame);
}
