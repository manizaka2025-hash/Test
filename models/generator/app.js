import * as THREE from 'three';
import {createShell,lerp,clamp,smooth} from './shell.js';
import {AREA,RC,flux,emf,commutate,motorStep} from './physics.js';
const PI=Math.PI,TAU=2*PI,V3=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z),PH=['#ff6b57','#ffd05a','#5fb4ff'];
const m={th:.9,w:0,I:0,back:0,Is:0,T:0},hist=[];let HT=0;
const mode=()=>S.ch.id,isMotor=()=>mode()==='motor',isDC=()=>mode()==='dc'||isMotor();
const now=()=>{const V=S.V,w=isMotor()?m.w:V.rpm*TAU/60,e=isMotor()?-commutate(m.th)*m.back:emf(V.turns,V.field,w,m.th),I=isMotor()?m.I:e/(RC+V.load);
  return{w,e,I,out:isMotor()?m.Is:I*V.load*(isDC()?commutate(m.th):1),phi:flux(V.field,m.th),peak:V.turns*V.field*AREA*w}};
const avg=()=>{const h=hist.filter(p=>HT-p.t<3);return h.length?h.reduce((s,p)=>s+p.i,0)/h.length:m.Is};
const volt=x=>(Math.abs(x)<.005?0:x).toFixed(2)+' V',amp=x=>(Math.abs(x)<.005?0:x).toFixed(2)+' A',deg=()=>Math.round(((m.th*180/PI)%360+360)%360)+'°';
const shot=(d=[.62,.5,1],o={})=>({t:[.1,-.35,.6],d,rx:3.75,ry:2.75,...o});

const chapters=[
{id:'parts',simp:"Friction is ignored. Real generators wind the coil on an iron core.",
 task:{ask:"Double the speed from 40 to 80 rpm. What happens to the lamp's average power?",opts:["It doubles", "It becomes four times as big", "It stays the same"],ans:1,test:"Note the average power at 40 rpm, then slide to 80 rpm.",run:{rpm:80},hold:false,why:"Twice the speed gives twice the voltage and so twice the current. Power is voltage times current, so it goes up four times."},
 name:'Parts',shot:shot(),live:['rpm'],set:{load:10},
 school:'Turn a coil of wire between two magnets and it makes electricity. That is how nearly every power station works, with wind, water or steam doing the turning. Spin it faster and the lamp gets brighter.',
 college:'The coil is the armature, turning in a steady field from the magnets. Mechanical work goes in at the shaft and electrical work comes out at the brushes, less the heat lost in the winding.',
 eq:'P<sub>shaft</sub> = εI = I²(R<sub>coil</sub> + R<sub>lamp</sub>)',
 read:()=>{const n=now();return[['Voltage at the lamp',volt(n.out)],['Current',amp(n.I)],['Average power',((n.peak/(RC+S.V.load))**2/2*S.V.load).toFixed(2)+' W']]},
 q:{ask:'What does a generator do?',opts:['Creates energy from nothing','Turns movement into electricity','Turns electricity into movement'],ans:1,why:'It transfers energy from movement to electricity. A motor does the reverse.'}},
{id:'flux',simp:"The field is drawn perfectly even. Field lines are a drawing aid, and nothing flows along them.",
 task:{ask:"At what angle does no flux pass through the coil?",opts:["0°", "45°", "90°"],ans:2,test:"Slide the angle and watch the blue sheet and the flux reading.",run:{angle:90},hold:false,why:"The angle is measured from the coil's normal. At 90° the coil is edge on, and cos 90° = 0."},
 name:'Magnetic flux',shot:shot([.25,.32,1]),live:['angle'],plot:g2('flux'),
 school:'Flux is the amount of magnetic field passing through the coil. It is greatest when the coil faces the magnets and zero when it is edge on. Drag the angle and watch the blue sheet fill and empty.',
 college:'Flux is the field times the area it crosses at right angles, so only the cosine component counts. Its sign shows which face of the coil the field enters. Multiply by the turns N to get flux linkage.',
 eq:'Φ = BA cos θ',
 read:()=>[['Angle, coil normal to field',deg()],['Flux per turn',(now().phi*1e3).toFixed(1)+' mWb'],['Flux linkage',(now().phi*S.V.turns).toFixed(2)+' Wb']],
 q:{ask:'When is the flux through the coil zero?',opts:['When the coil is edge on to the field','When the coil faces the magnets','It is never zero'],ans:0,why:'Edge on, the field lines skim past the coil and none go through it.'}},
{id:'induction',simp:"Coil resistance stays at 2 Ω. In a real coil, more turns means more resistance.",
 task:{ask:"Double the turns from 100 to 200 at the same speed. What happens to the peak voltage?",opts:["It halves", "It stays the same", "It doubles"],ans:2,test:"Slide the turns to 200 and read the peak voltage.",run:{turns:200},hold:false,why:"Each turn adds its own voltage, so twice the turns gives twice the volts."},
 name:'Induction',shot:shot([.45,.45,1]),live:['rpm','turns'],plot:g2('both'),
 school:'Voltage appears only while the flux is changing. It peaks as the sides of the coil cut straight across the field, and drops to zero when they move along it. More turns, stronger magnets or faster spin all give more volts.',
 college:'Faraday\'s law gives the emf from the rate of change of flux linkage, so voltage lags flux by a quarter turn. Doubling the speed doubles both the frequency and the peak. The minus sign is Lenz\'s law.',
 eq:'ε = −N dΦ/dt = NBAω sin ωt',
 read:()=>{const n=now();return[['Voltage now',volt(n.e)],['Peak voltage',volt(n.peak)],['Flux per turn',(n.phi*1e3).toFixed(1)+' mWb']]},
 q:{ask:'Voltage is greatest when the flux through the coil is...',opts:['Greatest','Zero but changing fastest','Constant'],ans:1,why:'What matters is how fast the flux changes, and that is quickest as it passes through zero.'}},
{id:'ac',simp:"The beads show which way current flows. Real electrons drift at under a millimetre a second.",
 task:{ask:"At 120 rpm, what is the frequency?",opts:["1 Hz", "2 Hz", "120 Hz"],ans:1,test:"Slide the speed to 120 rpm and read the frequency.",run:{rpm:120},hold:false,why:"120 turns a minute is 2 turns a second, and each turn makes one full wave. A 50 Hz supply needs 3,000 rpm from a machine like this."},
 name:'AC, slip rings',shot:shot([.75,.42,1],{t:[.25,-.45,1.1],rx:3.3,ry:2.6}),live:['rpm','load'],plot:g2('out'),
 school:'Each end of the coil joins its own ring, and brushes rub on the rings to carry current out. Every half turn the coil sides swap places, so the current reverses. This is alternating current, or AC.',
 college:'Slip rings pass the coil\'s emf on unchanged, so the output is a sine wave at the rotation frequency. The rms value is the DC voltage that would heat the lamp equally. Mains does this 50 or 60 times a second.',
 eq:'V<sub>rms</sub> = V<sub>peak</sub> / √2',
 read:()=>{const n=now(),k=S.V.load/(RC+S.V.load);return[['Lamp voltage',volt(n.out)],['RMS voltage',volt(n.peak*k/Math.SQRT2)],['Frequency',(n.w/TAU).toFixed(2)+' Hz']]},
 q:{ask:'Why does the current from slip rings alternate?',opts:['The magnets swap poles','The brushes change places','Each side of the coil moves up, then down, through the field'],ans:2,why:'Reversing the direction of motion through the field reverses the induced current in that side.'}},
{id:'dc',simp:"A single coil gives this bumpy output. Real machines use many coils, and their brushes wear out.",
 task:{ask:"The current now flows one way. Does the voltage still drop to zero?",opts:["Yes, twice every turn", "No, it is steady", "Only when the coil stops"],ans:0,test:"Watch the graph and the lamp voltage for a few turns.",run:null,hold:false,why:"The commutator flips the negative half, but the voltage still passes through zero each time the coil faces the magnets."},
 name:'DC, commutator',shot:shot([.75,.42,1],{t:[.25,-.45,1.1],rx:3.3,ry:2.6}),live:['rpm','load'],plot:g2('out'),
 school:'Swap the two rings for one ring split in half. Each half turn, the brushes switch to the other half just as the current reverses. The lamp now gets current in one direction only: direct current, or DC.',
 college:'The commutator is a mechanical rectifier that switches when the emf is zero. The output is the magnitude of the sine, with mean 2/π of the peak. Real machines use many coils and segments to smooth out the ripple.',
 eq:'V<sub>mean</sub> = 2V<sub>peak</sub> / π',
 read:()=>{const n=now(),k=S.V.load/(RC+S.V.load);return[['Lamp voltage',volt(n.out)],['Mean voltage',volt(n.peak*k*2/PI)],['Coil current',amp(n.I)]]},
 q:{ask:'What does a split-ring commutator do in a generator?',opts:['Keeps the output flowing one way','Makes the coil spin faster','Strengthens the magnets'],ans:0,why:'It swaps the connections every half turn, so the outside circuit always sees the same direction.'}},
{id:'motor',simp:"With one coil, the speed surges twice a turn. Real motors use many coils to run smoothly.",
 task:{ask:"Raise the load from 0.20 to 0.60 N m. What happens to the average current?",opts:["It falls", "It stays the same", "It rises"],ans:2,test:"Slide the load to 0.60 and wait a few seconds for it to settle.",run:{drag:.6},hold:false,why:"The motor slows, so its back emf falls and more current flows. That extra current gives the extra turning force."},
 name:'Motor',shot:shot([.55,.42,1],{t:[.1,-.35,.8],rx:3.6,ry:2.7}),live:['supply','drag'],plot:g2('motor'),enter:()=>{m.w=0;if(Math.abs(Math.sin(m.th))<.35)m.th=1.2;hist.length=0},
 school:'Run it backwards. Put a battery on the brushes and the magnets push one side of the coil up and the other down, so it turns. The commutator flips the current every half turn to keep the push going the same way.',
 college:'The force on each side is BIL per turn, and the couple is NBAI sin θ. As the motor speeds up, its own induced voltage opposes the supply and cuts the current. Add load and it slows, so it draws more.',
 eq:'F = BIL, and I = (V − ε<sub>back</sub>) / R',
 read:()=>[['Speed',Math.round(m.w*60/TAU)+' rpm'],['Average current',amp(avg())],['Back emf',volt(m.back)]],
 q:{ask:'What happens to the current when a motor is slowed by a heavy load?',opts:['It falls','It rises','It stays the same'],ans:1,why:'Less speed means less back emf to oppose the supply, so more current flows. This is why stalled motors overheat.'}},
{id:'three',simp:"The wiring between coils is not drawn. In power stations the magnet usually spins and the coils stay still.",
 task:{ask:"Add the three voltages together at any moment. What do you get?",opts:["Zero", "The peak voltage", "It keeps changing"],ans:0,test:"Press Pause and add up the three readings, minding the minus signs.",run:()=>{},hold:true,why:"They always cancel, give or take 0.01 V of rounding. That is why a balanced three-phase supply needs no return current."},
 name:'Three phase',shot:shot([.6,.45,1]),live:['rpm'],plot:g2('three'),
 school:'Power stations use three coils set a third of a turn apart. Each makes its own wave, and one is always near its peak, so the power is smooth. That is why power lines often carry wires in groups of three.',
 college:'Three emfs 120° apart sum to zero at every instant, so a balanced load needs no return current in the neutral. Total power is constant, not pulsing at twice the frequency as it is in single phase.',
 eq:'ε<sub>1</sub> + ε<sub>2</sub> + ε<sub>3</sub> = 0, and V<sub>line</sub> = √3 V<sub>phase</sub>',
 read:()=>[0,1,2].map(i=>['Coil '+(i+1),volt(emf(S.V.turns,S.V.field,S.V.rpm*TAU/60,m.th-i*TAU/3))]),
 q:{ask:'How far apart are the coils in a three-phase generator?',opts:['90°','120°','180°'],ans:1,why:'A full turn of 360° split evenly between three coils gives 120°.'}}
];

const S=createShell({title:'Generator and motor',aria:'3D model of an electric generator. Drag to orbit, scroll or pinch to zoom.',bg:'#0c0f10',env:.42,bloom:.3,threshold:1.1,min:2,max:30,
 sources:'The coil has an area of 200 cm² and a resistance of 2 Ω, and turns in a uniform field. All voltages, currents and the motor\'s speed are calculated live from those values and the sliders. The coil is drawn with a few turns whatever number you set, and the lamp\'s resistance is treated as constant. Friction, inductance and field bending by the coil\'s own current are left out of the generator. The three-phase connections are not drawn. The motor gets a small flick if it stops at its dead point. Current is conventional, positive to negative. Charges are shown moving far faster than their real drift.',
 chapters,
 controls:[
  {id:'rpm',label:'Speed',min:0,max:180,step:1,value:40,fmt:v=>v+' rpm',only:['parts','induction','ac','dc','three']},
  {id:'angle',label:'Coil angle',min:0,max:360,step:1,value:40,fmt:v=>v+'°',on:(v,user)=>{if(user){m.th=v*PI/180;if(S.playing){S.auto=true;S.play(false)}}},only:['flux']},
  {id:'supply',label:'Battery',min:0,max:12,step:.5,value:6,fmt:v=>v.toFixed(1)+' V',only:['motor']},
  {id:'drag',label:'Load on shaft',min:0,max:1.2,step:.05,value:.2,fmt:v=>v.toFixed(2)+' N m',only:['motor']},
  {id:'field',label:'Magnet strength',min:.1,max:1,step:.05,value:.5,fmt:v=>v.toFixed(2)+' T'},
  {id:'turns',label:'Turns of wire',min:10,max:200,step:10,value:100,fmt:v=>String(v)},
  {id:'load',label:'Lamp resistance',min:2,max:50,step:1,value:10,fmt:v=>v+' Ω',only:['parts','induction','ac','dc']},
  {id:'lines',label:'Field lines',type:'tick',value:true},
  {id:'arrows',label:'Motion, current and force arrows',type:'tick',value:true}
 ],frame,onChapter:()=>{hist.length=0;if(S.auto){S.auto=false;S.play(true)}},save:()=>({th:m.th}),restore:x=>{m.th=+x.th||m.th}});
const {scene,renderer}=S;
renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;
// ---- room
scene.fog=new THREE.Fog('#0c0f10',26,60);
const spot=new THREE.SpotLight('#ffeeda',115,30,.62,.7,1.8);spot.position.set(3.5,8,5);spot.castShadow=true;spot.shadow.mapSize.set(2048,2048);spot.shadow.bias=-.0004;spot.shadow.normalBias=.02;spot.target.position.set(0,-.5,.3);scene.add(spot,spot.target);
const rim=new THREE.DirectionalLight('#7fb6c8',1.5);rim.position.set(-5,4,-6);scene.add(rim);
const std=(color,metalness,roughness,o={})=>new THREE.MeshPhysicalMaterial({color,metalness,roughness,...o});
const canvasTex=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t};
const wood=canvasTex(1024,512,(g,w,h)=>{g.fillStyle='#5a3620';g.fillRect(0,0,w,h);for(let i=0;i<260;i++){const y=(i*97.3)%h,a=.05+((i*31)%10)/70;g.strokeStyle=i%3?`rgba(30,14,6,${a})`:`rgba(170,110,66,${a})`;g.lineWidth=1+(i%4);g.beginPath();for(let x=0;x<=w;x+=16)g.lineTo(x,y+Math.sin(x*.006+i)*5+Math.sin(x*.02+i*2)*1.6);g.stroke()}});
const M={steel:std('#9aa3a6',1,.32),dark:std('#33393b',.85,.45),copper:std('#d9763f',1,.26),brass:std('#c99a48',1,.36),red:std('#c4261d',.1,.35,{clearcoat:.7,clearcoatRoughness:.2}),blue:std('#1f4fae',.1,.35,{clearcoat:.7,clearcoatRoughness:.2}),wood:std('#ffffff',0,.5,{map:wood}),carbon:std('#24262a',.2,.7),black:std('#17191b',.1,.55)};
const add=(g,mt,p=[0,0,0],parent=scene)=>{const o=new THREE.Mesh(g,mt);o.position.set(...p);o.castShadow=o.receiveShadow=true;parent.add(o);return o};
const rbox=(w,h,d,r=.06)=>{const s=new THREE.Shape(),x=w/2-r,y=h/2-r;s.absarc(x,y,r,0,PI/2);s.absarc(-x,y,r,PI/2,PI);s.absarc(-x,-y,r,PI,PI*1.5);s.absarc(x,-y,r,PI*1.5,TAU);const e=Math.min(r*.5,.03);return new THREE.ExtrudeGeometry(s,{depth:d-2*e,bevelEnabled:true,bevelSize:e,bevelThickness:e,bevelSegments:3,curveSegments:8}).translate(0,0,-d/2+e)};
const cyl=(r,l,s=40)=>new THREE.CylinderGeometry(r,r,l,s).rotateX(PI/2);
const floor=add(new THREE.CircleGeometry(40,64).rotateX(-PI/2),std('#1c2224',0,.8),[0,-2.25,0]);floor.castShadow=false;
add(rbox(6.6,.28,5.4,.1),M.wood,[0,-2.1,.7]);
// ---- magnets and yoke, open front and back
const mag=(x,mt,t)=>{add(rbox(1.0,2.5,2.5,.08),mt,[x,0,0]);const tx=canvasTex(256,256,g=>{g.clearRect(0,0,256,256);g.fillStyle='#fff';g.font='500 190px Jost,Futura,sans-serif';g.textAlign='center';g.textBaseline='middle';g.fillText(t,128,140)});const p=new THREE.Mesh(new THREE.PlaneGeometry(.8,.8),new THREE.MeshStandardMaterial({map:tx,transparent:true,roughness:.6}));p.position.set(x,.55,1.29);scene.add(p)};
mag(-2.12,M.red,'N');mag(2.12,M.blue,'S');
for(const x of [-2.78,2.78])add(rbox(.32,3.0,2.5,.06),M.dark,[x,-.35,0]);add(rbox(5.88,.32,2.5,.06),M.dark,[0,-1.78,0]);
// ---- shaft, stands, crank
const rotor=new THREE.Group();scene.add(rotor);
add(cyl(.075,5.1),M.steel,[0,0,.55],rotor);add(cyl(.62,.12,64),M.dark,[0,0,-1.75],rotor);add(new THREE.TorusGeometry(.62,.07,16,64),M.steel,[0,0,-1.75],rotor);for(let i=0;i<3;i++){const h=add(cyl(.12,.16,24),M.brass,[Math.cos(i*TAU/3)*.38,Math.sin(i*TAU/3)*.38,-1.75],rotor)}
for(const z of [-1.45,3.0]){add(rbox(.34,1.9,.2,.06),M.dark,[0,-1.03,z]);add(cyl(.19,.26),M.brass,[0,0,z])}
// ---- coils
const HW=1.02,HL=1.0,coilG=new THREE.Group();rotor.add(coilG);
class Loop extends THREE.Curve{constructor(o,sz){super();const w=HW+o,l=HL+sz,r=.16,p=[];const c=(x,z,a)=>{for(let i=0;i<=5;i++){const b=a+i/5*PI/2;p.push(V3(x+Math.cos(b)*r,0,z+Math.sin(b)*r))}};c(w-r,l-r,0);c(-w+r,l-r,PI/2);c(-w+r,-l+r,PI);c(w-r,-l+r,1.5*PI);this.c=new THREE.CurvePath();for(let i=0;i<p.length;i++)this.c.add(new THREE.LineCurve3(p[i],p[(i+1)%p.length]))}getPoint(t,o){const q=this.c.getPoint(t);return o?o.copy(q):q}}
// coil frame: local x runs along u (side 1 at +x), local y is the normal n, local z is the shaft
const wound=(mt,k=1)=>{const g=new THREE.Group();for(let a=0;a<3;a++)for(let b=0;b<4;b++){const o=new THREE.Mesh(new THREE.TubeGeometry(new Loop((a-1)*.075*k,(a-1)*.075*k),260,.036*k,8,true),mt);o.position.y=(b-1.5)*.075*k;o.castShadow=true;g.add(o)}return g};
const coil=wound(M.copper);coilG.add(coil);
const phases=[0,1,2].map(i=>{const g=wound(std(PH[i],.75,.3),.72);g.rotation.z=-i*TAU/3;g.scale.setScalar(1-i*.055);rotor.add(g);return g});
const sheet=new THREE.Mesh(new THREE.PlaneGeometry(2*HW-.2,2*HL-.2).rotateX(-PI/2),new THREE.MeshBasicMaterial({color:'#58b7ff',transparent:true,opacity:.3,side:THREE.DoubleSide,depthWrite:false}));coilG.add(sheet);
const normal=arrow('#58b7ff',.035);coilG.add(normal);
// leads from side 1 and side 2 to the rings
const leads=(z1,z2)=>{const g=new THREE.Group();for(const[s,z]of[[1,z1],[-1,z2]]){const pts=[V3(s*.14,0,HL+.02),V3(s*.14,0,HL+.35),V3(s*.16,0,HL+.6),V3(s*.16,0,z)];g.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts),40,.035,8),M.copper))}coilG.add(g);return g};
const Z1=2.0,Z2=2.45,ZC=2.2;
const slip=new THREE.Group();rotor.add(slip);for(const z of [Z1,Z2])add(new THREE.LatheGeometry([[.2,-.12],[.34,-.12],[.34,-.09],[.31,-.08],[.31,.08],[.34,.09],[.34,.12],[.2,.12]].map(p=>new THREE.Vector2(...p)),64).rotateX(PI/2),M.brass,[0,0,z],slip);add(cyl(.2,.9),M.black,[0,0,2.22],slip);
const comm=new THREE.Group();coilG.add(comm);for(const s of [0,1]){const sh=new THREE.Shape(),g=.12;sh.absarc(0,0,.33,-PI/2+g,PI/2-g,false);sh.absarc(0,0,.2,PI/2-g,-PI/2+g,true);const o=add(new THREE.ExtrudeGeometry(sh,{depth:.5,bevelEnabled:true,bevelSize:.012,bevelThickness:.012,curveSegments:32}),M.brass,[0,0,ZC-.25],comm);o.rotation.z=s*PI}add(cyl(.19,.62),M.black,[0,0,ZC],comm);
const leadAC=leads(Z1,Z2),leadDC=leads(ZC-.1,ZC-.1);
// ---- brushes, lamp, battery and wires
const ext=new THREE.Group();scene.add(ext);
const brush=(x,z)=>{const g=new THREE.Group();const s=Math.sign(x);add(rbox(.26,.16,.18,.03),M.carbon,[s*.47,0,z],g);add(rbox(.5,.24,.26,.04),M.brass,[s*.8,0,z],g);add(rbox(.12,1.95,.18,.03),M.black,[s*1.0,-.98,z],g);ext.add(g);return g};
const bAC=[brush(-1,Z1),brush(1,Z2)],bDC=[brush(-1,ZC),brush(1,ZC)];
const LAMP=V3(1.95,-1.95,2.6),BAT=V3(-.0,-1.62,3.05);
const lamp=new THREE.Group();lamp.position.copy(LAMP);scene.add(lamp);add(new THREE.CylinderGeometry(.42,.48,.16,48),M.black,[0,.06,0],lamp);add(new THREE.CylinderGeometry(.2,.24,.3,32),M.brass,[0,.28,0],lamp);
const glassM=new THREE.MeshPhysicalMaterial({color:'#fff',roughness:.03,metalness:0,transparent:true,opacity:.2,clearcoat:1,depthWrite:false});const bulb=add(new THREE.LatheGeometry([[.16,0],[.18,.12],[.3,.3],[.4,.5],[.4,.68],[.3,.88],[.14,.98],[0,1]].map(p=>new THREE.Vector2(...p)),48),glassM,[0,.42,0],lamp);bulb.castShadow=false;
const fil=new THREE.MeshBasicMaterial({color:'#000'}),FC=new THREE.CatmullRomCurve3(Array.from({length:70},(_,i)=>{const t=i/69;return V3(lerp(-.2,.2,t),.98+.045*Math.sin(i*1.6)+.06*Math.sin(t*PI),.045*Math.cos(i*1.6))}));lamp.add(new THREE.Mesh(new THREE.TubeGeometry(FC,260,.012,6),fil));for(const s of [-1,1])add(new THREE.CylinderGeometry(.012,.012,.56,8),M.steel,[s*.2,.7,0],lamp);
const glow=new THREE.PointLight('#ffb765',0,9,1.8);glow.position.set(0,1,0);lamp.add(glow);
const halo=new THREE.Sprite(new THREE.SpriteMaterial({map:canvasTex(128,128,g=>{const q=g.createRadialGradient(64,64,0,64,64,64);q.addColorStop(0,'rgba(255,215,150,1)');q.addColorStop(.25,'rgba(255,180,90,.45)');q.addColorStop(1,'rgba(255,150,60,0)');g.fillStyle=q;g.fillRect(0,0,128,128)}),blending:THREE.AdditiveBlending,transparent:true,depthWrite:false}));halo.position.set(0,1,0);halo.scale.setScalar(2.4);lamp.add(halo);
const bat=new THREE.Group();bat.position.copy(LAMP).add(V3(-.05,.42,0));scene.add(bat);add(new THREE.CylinderGeometry(.34,.34,1.1,48),M.black,[0,0,0],bat);add(new THREE.CylinderGeometry(.345,.345,.34,48),M.copper,[0,.36,0],bat);add(new THREE.CylinderGeometry(.12,.12,.1,24),M.steel,[0,.6,0],bat);
const wire=(pts,c)=>{const cv=new THREE.CatmullRomCurve3(pts.map(p=>V3(...p)),false,'centripetal');const o=add(new THREE.TubeGeometry(cv,90,.04,8),std(c,0,.4,{clearcoat:.5}),[0,0,0],ext);o.curve=cv;return o};
const wires=z=>[wire([[-1.0,-1.9,z[0]],[-1.0,-1.92,z[0]+.7],[-.4,-1.92,3.15],[.9,-1.92,3.2],[1.55,-1.92,2.85],[1.75,-1.88,2.72]],'#b3271f'),wire([[1.0,-1.9,z[1]],[1.3,-1.92,z[1]+.12],[1.6,-1.88,2.6]],'#22262a')];
const wAC=wires([Z1,Z2]),wDC=wires([ZC,ZC]);
// ---- field lines with drifting arrowheads
const lines=new THREE.Group();scene.add(lines);
const lineM=new THREE.MeshBasicMaterial({color:'#62bdf5',transparent:true,opacity:.42,depthWrite:false}),headM=new THREE.MeshBasicMaterial({color:'#9adcff',transparent:true,opacity:.95}),GY=[-.95,-.475,0,.475,.95],GZ=[-.8,-.27,.27,.8];
const heads=new THREE.InstancedMesh(new THREE.ConeGeometry(.045,.15,12).rotateZ(-PI/2),headM,GY.length*GZ.length*2);heads.frustumCulled=false;lines.add(heads);
for(const y of GY)for(const z of GZ){const o=new THREE.Mesh(new THREE.CylinderGeometry(.009,.009,3.2,6).rotateZ(PI/2),lineM);o.position.set(0,y,z);lines.add(o)}
// ---- moving charge beads and arrows
const beads=new THREE.InstancedMesh(new THREE.SphereGeometry(.052,14,10),new THREE.MeshBasicMaterial({color:'#fff3a8'}),120);beads.frustumCulled=false;scene.add(beads);let drift=0;
function arrow(color,r=.05){const g=new THREE.Group(),mt=new THREE.MeshBasicMaterial({color,toneMapped:true});g.shaft=new THREE.Mesh(new THREE.CylinderGeometry(r,r,1,16),mt);g.tip=new THREE.Mesh(new THREE.ConeGeometry(r*2.6,r*6,20),mt);g.add(g.shaft,g.tip);g.r=r;g.set=(o,d,l)=>{g.visible=l>.06;if(!g.visible)return;g.position.copy(o);g.quaternion.setFromUnitVectors(V3(0,1,0),d);const t=Math.min(l*.6,r*6),b=l-t;g.shaft.scale.y=Math.max(b,.001);g.shaft.position.y=b/2;g.tip.scale.setScalar(t/(r*6));g.tip.position.y=b+t/2};return g}
const vel=[arrow('#8fe39a'),arrow('#8fe39a')],force=[arrow('#ff6a8a',.06),arrow('#ff6a8a',.06)],cur=[arrow('#fff3a8',.045),arrow('#fff3a8',.045)];scene.add(...vel,...force,...cur);
// ---- graphs
function g2(kind){return(g,w,h)=>{
  const top=20,bot=h-6,mid=(top+bot)/2,V=S.V,A=(bot-top)/2,line=(f,c,dash)=>{g.strokeStyle=c;g.lineWidth=1.8;g.setLineDash(dash||[]);g.beginPath();for(let x=0;x<=w;x+=1.5)g[x?'lineTo':'moveTo'](x,mid-clamp(f(x/w),-1.05,1.05)*A*.94);g.stroke();g.setLineDash([])};
  const text=(t,x,y,c)=>{g.fillStyle=c;g.fillText(t,x,y);return x+g.measureText(t).width+14};g.textAlign='left';g.strokeStyle='#ffffff35';g.lineWidth=1;g.beginPath();
  if(kind==='motor'){ // recorded history
    const z=bot-14;g.moveTo(0,z);g.lineTo(w,z);g.stroke();let x=text('Speed, rpm',0,12,'#8fe39a');x=text('Current, A',x,12,'#fff3a8');text('last 12 s',x,12,'#bdb6ae');
    const mw=Math.max(60,...hist.map(p=>p.w)),mi=Math.max(.5,...hist.map(p=>p.i));for(const[k,mx,c]of[['w',mw,'#8fe39a'],['i',mi,'#fff3a8']]){g.strokeStyle=c;g.lineWidth=1.8;g.beginPath();hist.forEach((p,i)=>g[i?'lineTo':'moveTo'](w-(HT-p.t)/12*w,z-p[k]/mx*(z-top-8)));g.stroke()}
    g.textAlign='right';g.fillStyle='#8fe39a';g.fillText(Math.round(mw)+' rpm',w,top+8);return}
  g.moveTo(0,mid);g.lineTo(w,mid);g.stroke();
  // the graph shows two turns, with now fixed in the middle
  const a=x=>m.th+(x-.5)*2*TAU,ref=V.turns*V.field*AREA*V.rpm*TAU/60,full=Math.max(1,Math.ceil(ref)),k=V.load/(RC+V.load);
  if(kind==='flux'){text('Flux through the coil, two turns',0,12,'#58b7ff');line(x=>Math.cos(a(x))*V.field,'#58b7ff')}
  if(kind==='both'){let x=text('Voltage',0,12,'#fff3a8');x=text('Flux',x,12,'#58b7ff');text(`Scale ±${full} V, two turns`,x,12,'#bdb6ae');line(x=>Math.cos(a(x))*.8,'#58b7ff',[5,4]);line(x=>Math.sin(a(x))*ref/full,'#fff3a8')}
  if(kind==='out'){let x=text('Voltage at the lamp',0,12,'#fff3a8');text(`Scale ±${full} V, two turns`,x,12,'#bdb6ae');line(x=>{const s=Math.sin(a(x));return(isDC()?Math.abs(s):s)*ref*k/full},'#fff3a8')}
  if(kind==='three'){let x=0;for(let i=0;i<3;i++){x=text('Coil '+(i+1),x,12,PH[i]);line(x=>Math.sin(a(x)-i*TAU/3)*ref/full,PH[i])}text(`Scale ±${full} V`,x,12,'#bdb6ae')}
  g.fillStyle='#fff9';g.fillRect(w/2-.5,top,1,bot-top);
}}
// ---- labels
const is=(...a)=>()=>a.includes(S.ch.id),L=(t,p,s,c)=>S.addLabel(t,v=>{const q=typeof p==='function'?p():p;return q&&v.copy(q)},s,c);
const u=V3(),n=V3(),side=s=>V3(u.x*HW*s,u.y*HW*s,.1);
L('Coil',()=>V3(u.x*HW,u.y*HW,.95),is('parts'),'#f0a06a');L('Magnet',V3(-2.1,1.3,.4),is('parts'),'#ff6b57');L('Lamp',V3(1.95,-.4,2.6),is('parts','ac','dc'),'#ffcf8a');L('Shaft',V3(0,.1,3.05),is('parts'));L('Brush',V3(-.5,.12,Z1),is('parts','ac'));L('Slip rings',V3(.1,.36,Z2),is('parts','ac'),'#e0b25a');L('Split-ring commutator',V3(0,.36,ZC+.2),is('dc','motor'),'#e0b25a');L('Brush',V3(-.55,.1,ZC),is('dc','motor'));L('Battery',V3(1.9,-.85,2.6),is('motor'),'#d9763f');
L('Field, north to south',V3(-.4,1.0,.8),()=>is('flux','induction')()&&S.V.lines,'#62bdf5');L('Coil normal',()=>V3(n.x*1.35,n.y*1.35,0),is('flux'),'#58b7ff');
L('Motion',()=>vel[0].visible&&vel[0].end,()=>is('induction','ac','dc')()&&S.V.arrows,'#8fe39a');L('Force',()=>force[0].visible&&force[0].end,()=>is('motor')()&&S.V.arrows,'#ff6a8a');L('Current',()=>cur[0].visible&&cur[0].end,()=>is('induction','motor')()&&S.V.arrows,'#fff3a8');
PH.forEach((c,i)=>L('Coil '+(i+1),()=>{const a=m.th-PI/2-i*TAU/3;return V3(Math.cos(a)*HW,Math.sin(a)*HW,.9)},is('three'),c));

const O=new THREE.Object3D();let beadPath=null;
{ // one round of the coil, starting at side 1 and following positive current: along -z in side 1, back along +z in side 2
  const p=[V3(.14,0,HL),V3(HW,0,HL),V3(HW,0,-HL),V3(-HW,0,-HL),V3(-HW,0,HL),V3(-.14,0,HL)];beadPath=new THREE.CurvePath();for(let i=0;i<p.length-1;i++)beadPath.add(new THREE.LineCurve3(p[i],p[i+1]))}
let lampT=0;
function frame(dt){
  if(!boot)return;const id=S.ch.id,V=S.V,motor=isMotor(),dc=isDC(),three=id==='three';
  if(motor){for(let i=0;i<8;i++)motorStep(m,V.supply,V.turns,V.field,V.drag,dt/8);if(dt){HT+=dt;hist.push({t:HT,w:m.w*60/TAU,i:m.Is});while(hist.length&&HT-hist[0].t>12)hist.shift()}}
  else m.th+=dt*(id==='flux'?18:V.rpm)*TAU/60;
  if(m.th>1e4*TAU)m.th%=TAU;if(id==='flux')S.set('angle',Math.round((m.th*180/PI%360+360)%360),true);
  const q=now(),c=Math.cos(m.th),s=Math.sin(m.th);n.set(c,s,0);u.set(s,-c,0);
  rotor.rotation.z=m.th-PI/2; // local x lands on u, local y on n
  coilG.visible=!three;phases.forEach(p=>p.visible=three);slip.visible=!dc;comm.visible=dc;leadAC.visible=!dc;leadDC.visible=dc;
  bAC.forEach(b=>b.visible=!dc);bDC.forEach(b=>b.visible=dc);wAC.forEach(w=>w.visible=!dc);wDC.forEach(w=>w.visible=dc);lamp.visible=!motor&&!three;bat.visible=motor;if(three){wAC.forEach(w=>w.visible=false)}
  const showFlux=id==='flux'||id==='induction';sheet.visible=showFlux;sheet.material.opacity=.05+.5*Math.abs(c)*Math.min(1,V.field*1.4);sheet.material.color.set(c>=0?'#58b7ff':'#8f7bff');normal.visible=id==='flux';if(normal.visible)normal.set(V3(),V3(0,1,0),1.3);
  // field
  lines.visible=V.lines;lineM.opacity=.14+.5*V.field;let i=0;for(const y of GY)for(const z of GZ)for(let k=0;k<2;k++){const f=((S.time*.22+k*.5+(y+z)*.13)%1+1)%1;O.position.set(-1.6+f*3.2,y,z);O.rotation.set(0,0,0);O.scale.setScalar(Math.min(1,f*8,(1-f)*8)*(.6+.6*V.field));O.updateMatrix();heads.setMatrixAt(i++,O.matrix)}heads.instanceMatrix.needsUpdate=true;
  // charges: speed and direction follow the current
  const flow=three?0:q.I;drift+=dt*flow*.55;i=0;const put=(p,k=1)=>{O.position.copy(p);O.scale.setScalar(k);O.updateMatrix();beads.setMatrixAt(i++,O.matrix)};
  if(id!=='flux'&&!three&&Math.abs(flow)>.004){const k=clamp(Math.abs(flow)*5,.25,1),R=rotor.matrixWorld;rotor.updateMatrixWorld();for(let j=0;j<26;j++){const f=((j/26+drift*.2)%1+1)%1;put(beadPath.getPoint(f).setY(.17).applyMatrix4(R),k)}
    // outside, positive current leaves the coil at side 2, whose end is slip ring 2 (right) or whichever brush it touches
    const W=dc?wDC:wAC,dir=dc?commutate(m.th):-1;S.od=(S.od||0)+dt*flow*dir*.55;for(let j=0;j<14;j++)put(W[0].curve.getPoint(((j/14+S.od*.25)%1+1)%1).add(V3(0,.06,0)),k);for(let j=0;j<4;j++)put(W[1].curve.getPoint(((j/4-S.od*.8)%1+1)%1).add(V3(0,.06,0)),k)}
  beads.count=i;beads.instanceMatrix.needsUpdate=true;
  // arrows on the two long sides
  [1,-1].forEach((g,j)=>{const o=side(g),v=V3(-u.y,u.x,0).multiplyScalar(g),show=V.arrows&&!three;
    const vl=show&&(id==='induction'||id==='ac'||id==='dc')?Math.min(1.1,q.w*.16):0;vel[j].set(o,v,vl);vel[j].end=o.clone().addScaledVector(v,vl+.05);
    const I=q.I*-g; // current along +z in this side
    const cl=show&&(id==='induction'||motor)?clamp(Math.abs(I)*.9,0,.9):0,cd=V3(0,0,Math.sign(I)||1),co=o.clone().add(V3(u.x*g*.2,u.y*g*.2,-cd.z*cl/2-.1));cur[j].set(co,cd,cl);cur[j].end=co.clone().addScaledVector(cd,cl);
    const F=V3(0,0,I).cross(V3(1,0,0)),fl=show&&motor?clamp(F.length()*.75,0,1.35):0;if(F.length()>1e-5)F.normalize();else F.set(0,1,0);force[j].set(o,F,fl);force[j].end=o.clone().addScaledVector(F,fl+.05)});
  // lamp
  const P=q.I*q.I*V.load;lampT+=((lamp.visible?P:0)-lampT)*(1-Math.exp(-dt*9));const b=clamp(Math.sqrt(lampT/3),0,1.6);fil.color.setRGB(.05+5*b,.03+2.7*b*b**.3,.02+1.1*b*b);glow.intensity=16*b*b;halo.material.opacity=clamp(b*.75);
}
var boot=true;
S.bar(1);S.start();
