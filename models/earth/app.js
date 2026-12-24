import * as THREE from 'three';
import {createShell,lerp,clamp,smooth} from './shell.js';
import {R,density,vp,vs,pressure,temperature,layerAt,fanP,fanS,arrivals,shadow} from './prem.js';

const PI=Math.PI,D=PI/180,QUAKE=-48*D; // the quake sits this far round from the north pole on the cut face
const mmss=s=>{s=Math.round(s);return Math.floor(s/60)+':'+String(s%60).padStart(2,'0')};
const n0=x=>Math.round(x).toLocaleString('en');

const col={P:'#ffd27a',PKP:'#ff8f5a',PKIKP:'#ff5f8f',S:'#6fd0ff',Surface:'#b9f0a8'};
const waveName={P:'P',PKP:'P through the outer core',PKIKP:'P off the inner core',S:'S',Surface:'Surface waves'};
let clock=0;

const chapters=[
{id:'layers',simp:"Colours are artistic. The mantle is solid rock, not lava.",
 task:{ask:"How far out from the centre does the core reach?",opts:["About a quarter of the way", "A bit more than half way", "Almost to the surface"],ans:1,test:"Open the globe to 180° and compare the yellow core with the whole radius.",run:{cut:180},hold:false,why:"The core's radius is 3,480 km out of 6,371 km, about 55%. Even so, it fills only about 16% of the volume."},
 name:'Layers',set:{cut:100},live:['cut'],shot:{t:[0,0,0],d:[.35,.42,1],r:1.12},
 school:'Earth is built like a boiled egg. A thin rocky crust sits on a thick mantle of hot, solid rock. Below that is a core of iron and nickel, liquid on the outside and solid in the middle. Drag to look around.',
 college:'Layers are defined two ways. By chemistry: crust, silicate mantle, iron alloy core. By strength: rigid lithosphere, weak asthenosphere, stiff lower mantle, liquid outer core, solid inner core. The mantle holds about 84% of the volume.',
 eq:'M = 5.97 × 10<sup>24</sup> kg',
 q:{ask:'Which layer of the Earth is liquid?',opts:['The mantle','The outer core','The inner core'],ans:1,why:'S waves cannot cross the outer core, which shows it is liquid. The mantle is solid rock that creeps very slowly.'}},
{id:'plates',simp:"The plates stay still here. Real edges are often zones hundreds of kilometres wide, not thin lines.",
 task:{ask:"Where will you find most of the red subduction lines?",opts:["Around the Pacific", "Down the middle of the Atlantic", "Spread evenly"],ans:0,test:"Turn the globe right round and look for red lines.",run:{turn:3},hold:false,why:"They ring the Pacific, in the Ring of Fire. About 80% of the largest earthquakes happen there."},
 name:'Plates',set:{cut:0},shot:{t:[0,0,0],d:[0,.25,1],r:1.12},
 school:'The surface is broken into plates that move a few centimetres a year, about as fast as fingernails grow. Red lines mark where one plate dives beneath another. Most volcanoes and big earthquakes happen along these edges.',
 college:'Plates are slabs of lithosphere, roughly 100 km thick. Boundaries are divergent, convergent or transform. Red marks subduction, where cold dense slabs sink. That slab pull is thought to be the strongest force driving the plates.',
 eq:'Typical speed 2 to 10 cm per year',
 q:{ask:'What happens at a subduction zone?',opts:['Two plates slide past each other','New crust is made','One plate sinks beneath another'],ans:2,why:'Cold, dense oceanic plate sinks into the mantle, making trenches, volcanoes and the largest earthquakes.'}},
{id:'mantle',simp:"These neat loops are illustrative and hugely sped up. Real flow is irregular.",
 task:{ask:"Hot rock rises and reaches the top of the mantle. Where does it go next?",opts:["Sideways, then down", "Straight back down", "Out into space"],ans:0,test:"Follow one orange tracer as it nears the surface.",run:null,hold:false,why:"It spreads sideways, cools and sinks where it meets the next loop. Plates move as part of this same circulation."},
 name:'Mantle flow',set:{cut:150},shot:{t:[0,0,0],d:[.12,.2,1],r:1.12},
 school:'Mantle rock is solid, yet over millions of years it flows. Hot rock (orange) rises, cools near the top, then sinks (blue). This slow loop carries heat out of the Earth and goes hand in hand with moving plates.',
 college:'Convection starts when buoyancy beats viscosity and heat diffusion, measured by the Rayleigh number. The critical value is about 10<sup>3</sup>. The mantle is near 10<sup>7</sup>, so it convects vigorously even at 10<sup>21</sup> Pa s.',
 eq:'Ra = ραgΔT d<sup>3</sup> / κη',
 q:{ask:'How can solid mantle rock flow?',opts:['It is hot enough to creep over millions of years','It is completely molten','Water carries it along'],ans:0,why:'Close to its melting point, rock deforms by slow creep, a few centimetres a year.'}},
{id:'field',simp:"A simple bar-magnet field. Real field lines do not flow, and the solar wind squashes one side and stretches the other.",
 task:{ask:"Outside the Earth, which way does the magnetic field point?",opts:["From south to north", "From north to south", "Round the equator"],ans:0,test:"Follow a bright pulse along one line.",run:null,hold:false,why:"It runs from the southern hemisphere to the northern. So the pole in the Arctic is, strictly, the south pole of Earth's magnet."},
 name:'Magnetic field',set:{cut:110},shot:{t:[0,0,0],d:[.45,.22,1],rx:3.3,ry:1.75},
 school:'Liquid iron churning in the outer core works like a dynamo and makes Earth\'s magnetic field. The field reaches far into space and steers away much of the solar wind. A compass needle lines up with it.',
 college:'The geodynamo turns the motion of a conducting fluid into magnetic energy, organised by rotation. Outside the core the field is close to a dipole tilted about 9° from the spin axis. Lines leave near the south pole and enter near the north.',
 eq:'r = L sin<sup>2</sup>θ along a dipole field line',
 q:{ask:'Where is Earth\'s magnetic field made?',opts:['In the solid inner core','In iron deposits in the crust','In the moving liquid outer core'],ans:2,why:'Iron in the core is far too hot to be a permanent magnet. Moving liquid iron carries currents that make the field.'}},
{id:'probe',simp:"One average for the whole Earth. Deep temperatures are estimates.",
 task:{ask:"Where does density make its biggest jump?",opts:["Crust to mantle", "Mantle to outer core", "Outer core to inner core"],ans:1,test:"Slide slowly past 24 km, 2,891 km and 5,150 km, watching the density.",run:{depth:2891},hold:false,why:"At 2,891 km it leaps from 5.6 to 9.9 g/cm³, because rock gives way to iron."},
 name:'Dig down',set:{cut:120,depth:2891},live:['depth'],shot:{t:[0,0,0],d:[-.18,.28,1],r:1.12},
 school:'Slide to travel from the surface to the centre. It gets hotter and the squeeze gets stronger all the way. Notice the jump in density where rock meets iron. The deepest hole ever drilled is only 12 km.',
 college:'Density, pressure and wave speeds here come from the PREM model. At 2,891 km density leaps from 5.6 to 9.9 g/cm³ and S speed falls to zero. Temperatures are estimates, uncertain by several hundred degrees in the core.',
 eq:'dP/dr = −ρg',
 read:()=>{const d=S.V.depth,r=R-d;return[[layerAt(d),n0(d)+' km'],['Temperature, est.',n0(temperature(d))+' °C'],['Pressure',pressure(r)<10?pressure(r).toFixed(1)+' GPa':n0(pressure(r))+' GPa'],['Density',density(r).toFixed(1)+' g/cm³'],['P wave speed',vp(r).toFixed(1)+' km/s'],['S wave speed',vs(r)?vs(r).toFixed(1)+' km/s':'0, blocked']]},
 plot:profile,
 q:{ask:'Why is the inner core solid although it is as hot as the Sun\'s surface?',opts:['It is made of rock','The pressure there is enormous','It is shielded from heat'],ans:1,why:'Pressure above 330 GPa raises the melting point of iron beyond the temperature there.'}},
{id:'waves',simp:"Echoes and converted waves are left out. Real seismograms are messier.",
 task:{ask:"Move the station closer, from 60° to 30°. What happens to the gap between P and S?",opts:["It shrinks", "It stays the same", "It grows"],ans:0,test:"Note the S minus P gap at 60°, then slide the station to 30°.",run:{station:30},hold:false,why:"It falls from about 8 minutes to 5. The two waves have had less distance to drift apart, which is how the gap reveals distance."},
 name:'Earthquake waves',set:{cut:180,station:60},live:['clock','station'],shot:{t:[0,0,0],d:[0,0,1],r:1.16},enter:restart,
 school:'An earthquake sends waves right through the planet. P waves (gold) push and pull, and arrive first. S waves (blue) shake side to side and are slower. The gap between them tells scientists how far away the quake was.',
 college:'Speed rises with depth in the mantle, so rays curve back up. At each boundary they refract by Snell\'s law with the ray parameter p constant. The S minus P time fixes the distance, and three stations fix the epicentre.',
 eq:'p = r sin i / v = constant',read:waveRead,plot:seismogram,
 q:{ask:'Which waves reach a distant station first?',opts:['P waves','S waves','Surface waves'],ans:0,why:'P waves are the fastest, about 1.7 times the speed of S waves in the same rock.'}},
{id:'shadow',simp:"Waves that creep round the core's edge are left out, so this shadow is sharper than the real one.",
 task:{ask:"At which station will S waves still arrive?",opts:["90°", "120°", "150°"],ans:0,test:"Try each distance and read the S arrival.",run:{station:90},hold:false,why:"At 90° the S waves stay in the solid mantle. Past about 103° they would have to cross the liquid outer core, and they cannot."},
 name:'Shadow zone',set:{cut:180,station:120},live:['clock','station'],shot:{t:[0,0,0],d:[0,0,1],r:1.16},enter:()=>{restart();clock=1230;S.set('clock',clock/60,true)},
 school:'Far from the quake there is a ring where direct P waves never arrive. The core bends them away and leaves a shadow. S waves vanish across the whole far side, because they cannot travel through liquid. That is how we know the outer core is molten.',
 college:`Traced through PREM, direct P ends near ${Math.round(shadow.p0)}° and core P begins near ${Math.round(shadow.p1)}°. Textbooks quote 104° to 140°, since some energy diffracts round the core. In 1936 Inge Lehmann explained faint arrivals inside the shadow (pink) with a solid inner core.`,
 eq:'v<sub>S</sub> = √(μ/ρ), and μ = 0 in a liquid',read:waveRead,plot:seismogram,
 q:{ask:'What does the S wave shadow prove?',opts:['The mantle is hollow','The outer core is liquid','The crust is thin'],ans:1,why:'S waves need a material that resists shearing. Liquids do not, so S waves stop at the outer core.'}}
];

const S=createShell({title:'Inside the Earth',aria:'3D cutaway model of the Earth. Drag to orbit, scroll or pinch to zoom.',env:.35,bloom:.45,threshold:.9,min:1.25,max:14,
 sources:'Layer depths, density and wave speeds: PREM, Dziewonski and Anderson 1981, with the ocean replaced by rock. Wave paths and arrival times are computed from it for a quake at the surface. Reflections, converted waves and diffraction are left out, and surface waves are set to 3.8 km/s. Temperatures are approximate. The mantle flow pattern and field animation are illustrative, and hugely sped up. Earth image and relief: NASA, from three-globe. Plate boundaries: Peter Bird 2003 (PB2002), converted by Hugo Ahlenius, Nordpil, ODC-BY.',
 chapters,
 controls:[
  {id:'cut',label:'Open the globe',min:0,max:180,step:1,value:100,fmt:v=>v+'°'},
  {id:'depth',label:'Depth',min:0,max:6371,step:1,value:2891,fmt:v=>n0(v)+' km',only:['probe']},
  {id:'clock',label:'Time since quake',min:0,max:30,step:.05,value:0,fmt:v=>mmss(v*60),on:(v,user)=>{if(user)clock=v*60},only:['waves','shadow']},
  {id:'station',label:'Station distance',min:5,max:180,step:1,value:60,fmt:v=>v+'°',only:['waves','shadow']},
  {id:'rate',label:'Wave speed-up',min:15,max:240,step:15,value:75,fmt:v=>v+'×',only:['waves','shadow']},
  {id:'heat',label:'Core glow',min:.3,max:2,step:.05,value:1,fmt:v=>v.toFixed(2)},
  {id:'turn',label:'Globe spin',min:0,max:3,step:.1,value:1,fmt:v=>v.toFixed(1)+'×'},
  {id:'rays',label:'Ray paths',type:'tick',value:true,only:['waves','shadow']}
 ],
 frame,save:()=>({clock}),restore:x=>{clock=x.clock||0}});

const {scene}=S;
// ---- shared cut: discard anything whose longitude lies inside the open wedge facing +z
const U={uCut:{value:0},uTime:{value:0},uDim:{value:0},uHeat:{value:1},uClock:{value:0},uFlow:{value:0}};
const cutFn=`uniform float uCut;varying vec3 vW;void cutaway(){if(abs(atan(vW.x,vW.z))<uCut*.5-.0004)discard;}`;
function cuttable(m){m.onBeforeCompile=s=>{s.uniforms.uCut=U.uCut;
  s.vertexShader='varying vec3 vW;\n'+s.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\nvW=(modelMatrix*vec4(transformed,1.)).xyz;');
  s.fragmentShader=cutFn+'\n'+s.fragmentShader.replace('void main() {','void main() {\ncutaway();')};return m}
const VS=`varying vec3 vW;varying vec2 vP;void main(){vP=position.xy;vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`;

const sun=new THREE.DirectionalLight('#fff4e4',2.5);sun.position.set(2.5,2.2,4);scene.add(sun);
{ // stars
  const n=2600,p=new Float32Array(n*3),c=new Float32Array(n*3);let s=7;const rnd=()=>(s=(s*16807)%2147483647)/2147483647;
  for(let i=0;i<n;i++){const z=rnd()*2-1,a=rnd()*2*PI,q=Math.sqrt(1-z*z)*150,b=.25+.75*rnd()**5,w=rnd();p.set([q*Math.cos(a),z*150,q*Math.sin(a)],i*3);c.set([b*(.8+.2*w),b*.9,b*(1-.2*w)],i*3)}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(p,3));g.setAttribute('color',new THREE.BufferAttribute(c,3));
  scene.add(new THREE.Points(g,new THREE.PointsMaterial({size:1.7,sizeAttenuation:false,vertexColors:true})));
}
// ---- globe
const globe=new THREE.Group();scene.add(globe);
const load=u=>new THREE.TextureLoader().loadAsync(u);
S.bar(.15);
const [map,topo,plates]=await Promise.all([load('./tex/earth.jpg').then(t=>(S.bar(.7),t)),load('./tex/topo.jpg'),fetch('./plates.json').then(r=>r.json())]);
map.colorSpace=THREE.SRGBColorSpace;map.anisotropy=8;
const surface=new THREE.Mesh(new THREE.SphereGeometry(1,192,128),cuttable(new THREE.MeshStandardMaterial({map,bumpMap:topo,bumpScale:2.5,roughness:.82,metalness:0})));globe.add(surface);
const air=new THREE.Mesh(new THREE.SphereGeometry(1.022,128,64),new THREE.ShaderMaterial({uniforms:U,vertexShader:VS,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,
  fragmentShader:cutFn+`void main(){cutaway();vec3 n=normalize(vW),v=normalize(cameraPosition-vW);float f=pow(1.-max(dot(n,v),0.),3.2);gl_FragColor=vec4(vec3(.28,.55,1.)*f*1.1*smoothstep(-.5,.5,dot(n,normalize(vec3(2.5,2.2,4.)))),1.);}`}));scene.add(air);
const ll=(lat,lon,r=1)=>new THREE.Vector3(Math.cos(lat*D)*Math.cos(lon*D)*r,Math.sin(lat*D)*r,-Math.cos(lat*D)*Math.sin(lon*D)*r);
{ // plate edges as thin ribbons lying on the sphere
  const pos=[],c=[],q=new THREE.Vector3();
  for(const l of plates){const w=l[0]?.0085:.0045,k=l[0]?[1,.07,.04]:[1,.72,.3];
    for(let i=1;i<l.length-3;i+=2){if(Math.abs(l[i]-l[i+2])>180)continue;const a=ll(l[i+1],l[i],1.004),b=ll(l[i+3],l[i+2],1.004);
      q.subVectors(b,a).cross(a).normalize().multiplyScalar(w/2);const A=a.clone().add(q),B=a.clone().sub(q),C=b.clone().add(q),E=b.clone().sub(q);
      for(const v of [A,B,C,C,B,E]){pos.push(v.x,v.y,v.z);c.push(...k)}}}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('color',new THREE.Float32BufferAttribute(c,3));
  globe.edges=new THREE.Mesh(g,cuttable(new THREE.MeshBasicMaterial({vertexColors:true,side:THREE.DoubleSide,transparent:true})));globe.add(globe.edges);
}
// ---- cut faces
const faceMat=new THREE.ShaderMaterial({uniforms:U,vertexShader:VS,side:THREE.DoubleSide,fragmentShader:`
uniform float uTime,uDim,uHeat,uFlow;varying vec3 vW;varying vec2 vP;
float h(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h(i),h(i+vec3(1,0,0)),f.x),mix(h(i+vec3(0,1,0)),h(i+vec3(1,1,0)),f.x),f.y),mix(mix(h(i+vec3(0,0,1)),h(i+vec3(1,0,1)),f.x),mix(h(i+vec3(0,1,1)),h(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm(vec3 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*n(p);p=p*2.03+7.1;a*=.5;}return s;}
void main(){
  float r=length(vP),km=r*6371.;vec3 p=vW,c;float f=fbm(p*9.),g=fbm(p*34.),aa=fwidth(km);
  vec3 q=p*5.+vec3(0,0,uTime*.03);float flow=fbm(q+2.*vec3(fbm(q+uTime*.05),fbm(q+4.-uTime*.04),0.));
  vec3 um=mix(vec3(.075,.012,.008),vec3(.19,.032,.012),f)*(.75+.6*g);
  vec3 lm=mix(vec3(.17,.026,.008),vec3(.46,.095,.016),smoothstep(6000.,3480.,km)*.75+f*.35)*(.7+.65*g);
  vec3 oc=mix(vec3(.62,.15,.015),vec3(1.5,.68,.14),smoothstep(.25,.75,flow))*uHeat;
  vec3 ic=mix(vec3(1.3,.9,.5),vec3(1.5,1.2,.8),g)*uHeat;
  c=mix(ic,oc,smoothstep(1221.5-aa,1221.5+aa,km));
  c=mix(c,lm,smoothstep(3480.-aa,3480.+aa,km));
  c=mix(c,um,smoothstep(5701.-aa,5701.+aa,km));
  c=mix(c,vec3(.42,.33,.25)*(.6+.8*g),smoothstep(6336.-aa,6336.+aa,km));
  float glow=exp(-max(km-3480.,0.)/420.)*step(3480.,km);c+=vec3(.42,.09,.012)*glow*uHeat*.8;
  float ln=0.;ln+=1.-smoothstep(0.,1.6*aa,abs(km-3480.));ln+=.6*(1.-smoothstep(0.,1.3*aa,abs(km-5701.)));ln+=1.-smoothstep(0.,1.6*aa,abs(km-1221.5));
  c=mix(c,c*.35,clamp(ln,0.,1.)*.7);
  float lum=dot(c,vec3(.3,.5,.2));vec3 dimc=mix(vec3(lum),c,.6)*mix(.34,.2,smoothstep(3500.,3400.,km));
  c=mix(c,dimc,uDim);
  gl_FragColor=vec4(c,1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`});
const half=new THREE.CircleGeometry(1,128,-PI/2,PI),faces=[1,-1].map(s=>{const m=new THREE.Mesh(half,faceMat);scene.add(m);return m});
const inner=new THREE.Mesh(new THREE.SphereGeometry(1221.5/R,64,48),new THREE.ShaderMaterial({uniforms:U,vertexShader:VS,fragmentShader:`uniform float uHeat;varying vec3 vW;void main(){vec3 n=normalize(vW),v=normalize(cameraPosition-vW);float d=max(dot(n,v),0.);gl_FragColor=vec4(mix(vec3(.95,.35,.06),vec3(1.7,1.3,.8),pow(d,.8))*uHeat,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`}));scene.add(inner);
// a point on face A (side 1) or B (side -1), angle from north
const onFace=(ang,r,out,lift=.004)=>{const s=ang>=0?1:-1,a=U.uCut.value/2,x=Math.sin(Math.abs(ang))*r;const nx=-s*Math.cos(a),nz=Math.sin(a);return out.set(s*Math.sin(a)*x+nx*lift,Math.cos(ang)*r,Math.cos(a)*x+nz*lift)};

// ---- mantle flow tracers
const NP=520,TAIL=7,flowP=new THREE.Points(new THREE.BufferGeometry(),new THREE.PointsMaterial({size:.03,vertexColors:true,transparent:true,depthWrite:false,map:disc(),alphaTest:.02}));
function disc(){const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d'),q=g.createRadialGradient(32,32,0,32,32,32);q.addColorStop(0,'#fff');q.addColorStop(.45,'#fffc');q.addColorStop(1,'#fff0');g.fillStyle=q;g.fillRect(0,0,64,64);return new THREE.CanvasTexture(c)}
flowP.geometry.setAttribute('position',new THREE.BufferAttribute(new Float32Array(NP*TAIL*3),3));flowP.geometry.setAttribute('color',new THREE.BufferAttribute(new Float32Array(NP*TAIL*3),3));flowP.frustumCulled=false;scene.add(flowP);
const r0=3480/R,r1=6330/R,M=5,parts=Array.from({length:NP},(_,i)=>({a:(i*.6180339%1*2-1)*PI,r:Math.sqrt(lerp(r0*r0,r1*r1,i*.7548776%1)),h:[]}));
const speed=(a,r)=>{const k=PI*(r-r0)/(r1-r0),s=Math.sin(k),c=Math.cos(k);return[.030*s*M*Math.cos(M*a)/r/2,-.030*PI/(r1-r0)*c*Math.sin(M*a)/2]}; // radial, tangential
function stepFlow(dt){
  const p=flowP.geometry.attributes.position,c=flowP.geometry.attributes.color,v=new THREE.Vector3();
  parts.forEach((q,i)=>{const k=dt*1.6;let[u,w]=speed(q.a,q.r);const am=q.a+w/q.r*k/2,rm=q.r+u*k/2;[u,w]=speed(am,rm);q.a+=w/q.r*k;q.r=clamp(q.r+u*k,r0+.004,r1-.004);if(q.a>PI)q.a-=2*PI;if(q.a<-PI)q.a+=2*PI;
    q.c=(q.c||0)+dt;if(q.c>.12||q.h.length<TAIL){q.c=0;q.h.unshift([q.a,q.r]);q.h.length=Math.min(q.h.length,TAIL)}q.h[0]=[q.a,q.r];
    const hot=clamp(.5+u*6);for(let j=0;j<TAIL;j++){const h=q.h[Math.min(j,q.h.length-1)];onFace(h[0],h[1],v,.006);p.setXYZ(i*TAIL+j,v.x,v.y,v.z);const b=(1-j/TAIL)**1.3*1.3;c.setXYZ(i*TAIL+j,lerp(.12,1,hot)*b,lerp(.5,.42,hot)*b,lerp(1,.08,hot)*b)}});
  p.needsUpdate=c.needsUpdate=true;
}
// ---- dipole field
const field=new THREE.Group();field.rotation.z=9.2*D;scene.add(field);
{
  const mat=new THREE.ShaderMaterial({uniforms:U,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,vertexShader:`varying vec2 vUv;void main(){vUv=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fragmentShader:`uniform float uTime;varying vec2 vUv;void main(){float k=fract(vUv.x*5.-uTime*.35);float a=.16+.95*smoothstep(.72,1.,k);a*=smoothstep(0.,.05,vUv.x)*smoothstep(1.,.95,vUv.x);gl_FragColor=vec4(vec3(.32,.72,1.)*a*1.25,1.);}`});
  class Line extends THREE.Curve{constructor(l,ph){super();this.l=l;this.ph=ph}getPoint(t,o=new THREE.Vector3()){const a=Math.asin(Math.sqrt(.56/this.l)),th=PI-a-t*(PI-2*a),r=this.l*Math.sin(th)**2;return o.set(r*Math.sin(th)*Math.cos(this.ph),r*Math.cos(th),r*Math.sin(th)*Math.sin(this.ph))}}
  for(const l of [1.35,1.9,2.6,3.4])for(let i=0;i<10;i++)field.add(new THREE.Mesh(new THREE.TubeGeometry(new Line(l,i/10*2*PI+l),90,.0055+.0012*l,6),mat));
}
// ---- depth marker
const probe=new THREE.Group();scene.add(probe);
const bead=new THREE.Mesh(new THREE.SphereGeometry(.024,24,16),new THREE.MeshBasicMaterial({color:'#fff'})),stem=new THREE.Mesh(new THREE.CylinderGeometry(.0045,.0045,1,8),new THREE.MeshBasicMaterial({color:'#fff'}));probe.add(bead,stem);
const PA=62*D;
// ---- seismic rays: flat ribbons on the cut face, revealed as the clock passes each point
const seis=new THREE.Group();scene.add(seis);
const lin=c=>new THREE.Color(c),xy=(a,r)=>[Math.sin(QUAKE+a)*r/R,Math.cos(QUAKE+a)*r/R];
{
  const pos=[],tt=[],cc=[];
  const pick=(rays,pm,step,skip=0)=>{const out=[];for(let a=step/2+skip;a<90;a+=step){const p=pm*Math.sin(a*D);out.push(rays.reduce((b,r)=>Math.abs(r.p-p)<Math.abs(b.p-p)?r:b))}return out};
  const list=[...pick(fanP,786,5),...pick(fanP.filter(r=>r.cls==='PKIKP'),118,14),...pick(fanS,1416,5.6)];
  for(const ray of list)for(const s of [1,-1]){const c=lin(col[ray.cls==='stop'?'S':ray.cls]),w=.0028,n=ray.r.length;
    let prev=null;for(let i=0;i<n;i+=(i+3<n?3:Math.max(1,n-1-i))){const[x,y]=xy(s*ray.ang[i],ray.r[i]);if(prev){let dx=x-prev.x,dy=y-prev.y,l=Math.hypot(dx,dy);if(l<1e-6)continue;dx*=w/l;dy*=w/l;
      const q=[[prev.x-dy,prev.y+dx,prev.t],[prev.x+dy,prev.y-dx,prev.t],[x-dy,y+dx,ray.t[i]],[x+dy,y-dx,ray.t[i]]];for(const k of [0,1,2,2,1,3]){pos.push(q[k][0],q[k][1],0);tt.push(q[k][2]);cc.push(c.r,c.g,c.b)}}prev={x,y,t:ray.t[i]};if(i===n-1)break}}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('t',new THREE.Float32BufferAttribute(tt,1));g.setAttribute('color',new THREE.Float32BufferAttribute(cc,3));
  seis.rays=new THREE.Mesh(g,new THREE.ShaderMaterial({uniforms:U,transparent:true,depthWrite:false,side:THREE.DoubleSide,blending:THREE.AdditiveBlending,vertexShader:`attribute float t;attribute vec3 color;varying float vT;varying vec3 vC;void main(){vT=t;vC=color;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fragmentShader:`uniform float uClock;varying float vT;varying vec3 vC;void main(){float d=uClock-vT;if(d<0.)discard;gl_FragColor=vec4(vC*(.26+.7*exp(-d/70.)),1.);}`}));
  seis.rays.position.z=.004;seis.add(seis.rays);
}
const frontGeo=new THREE.BufferGeometry(),FN=(fanP.length+fanS.length)*2*6;frontGeo.setAttribute('position',new THREE.BufferAttribute(new Float32Array(FN*3),3));frontGeo.setAttribute('color',new THREE.BufferAttribute(new Float32Array(FN*3),3));
const front=new THREE.Mesh(frontGeo,new THREE.MeshBasicMaterial({vertexColors:true,side:THREE.DoubleSide,toneMapped:false}));front.position.z=.007;front.frustumCulled=false;seis.add(front);
const whereAt=(ray,t)=>{const T=ray.t;if(t>=T[T.length-1])return null;let a=0,b=T.length-1;while(b-a>1){const m=(a+b)>>1;T[m]<=t?a=m:b=m}const k=(t-T[a])/(T[b]-T[a]||1);return[ray.ang[a]+(ray.ang[b]-ray.ang[a])*k,ray.r[a]+(ray.r[b]-ray.r[a])*k]};
let drawnAt=-1;
function drawFront(){
  if(clock===drawnAt)return;drawnAt=clock;const p=frontGeo.attributes.position,c=frontGeo.attributes.color;let n=0;const w=.0062;
  for(const rays of [fanP,fanS]){let prev=null;for(const ray of rays){const q=whereAt(ray,clock);if(q){const inCore=q[1]<1221.5?'PKIKP':q[1]<3480?'PKP':ray.cls==='stop'?'S':ray.cls,e={q,cls:ray.cls,c:lin(col[inCore])};
      if(prev&&(prev.cls===e.cls||prev.cls!=='stop'&&e.cls!=='stop'&&Math.abs(prev.q[1]-q[1])<60||rays===fanS)){for(const s of [1,-1]){const[x0,y0]=xy(s*prev.q[0],prev.q[1]),[x1,y1]=xy(s*q[0],q[1]);let dx=x1-x0,dy=y1-y0;const l=Math.hypot(dx,dy);if(l>.12||l<1e-7)continue;dx*=w/l;dy*=w/l;const k=ray.cls==='PKIKP'?.8:1.5;
        for(const[x,y]of[[x0-dy,y0+dx],[x0+dy,y0-dx],[x1-dy,y1+dx],[x1-dy,y1+dx],[x0+dy,y0-dx],[x1+dy,y1-dx]]){p.setXYZ(n,x,y,0);c.setXYZ(n++,e.c.r*k,e.c.g*k,e.c.b*k)}}}
      prev=e}else prev=null}}
  frontGeo.setDrawRange(0,n);p.needsUpdate=c.needsUpdate=true;
}
const arc=(a0,a1,r,w,color)=>{const g=new THREE.RingGeometry(r,r+w,64,1,PI/2-QUAKE-a1*D,(a1-a0)*D);const m=new THREE.Mesh(g,new THREE.MeshBasicMaterial({color,side:THREE.DoubleSide,toneMapped:false}));m.position.z=.004;return m};
const arcs=new THREE.Group();seis.add(arcs);
for(const s of [1,-1]){const f=(a,b)=>s>0?[a,b]:[-b,-a];arcs.add(arc(...f(shadow.p0,shadow.p1),1.018,.018,'#ffd27a'),arc(...f(shadow.s0,180),1.045,.018,'#6fd0ff'))}
const star=new THREE.Mesh(new THREE.CircleGeometry(.024,32),new THREE.MeshBasicMaterial({color:'#ff5a3c',toneMapped:false}));star.position.set(...xy(0,R),.012);seis.add(star);
const ring=new THREE.Mesh(new THREE.RingGeometry(.9,1,48),new THREE.MeshBasicMaterial({color:'#ff5a3c',transparent:true,toneMapped:false}));ring.position.copy(star.position);seis.add(ring);
const post=new THREE.Mesh(new THREE.ConeGeometry(.026,.055,24),new THREE.MeshBasicMaterial({color:'#fff'}));seis.add(post);

function restart(){clock=0;S.set('clock',0,true);drawnAt=-1}
let arr={},arrFor=-1;const arrive=()=>{if(arrFor!==S.V.station){arrFor=S.V.station;arr=arrivals(arrFor)}return arr};
function waveRead(){const a=arrive(),t=Math.min(a.P??1e9,a.PKP??1e9,a.PKIKP??1e9),p=t<1e9?t:0,which=a.P?'P arrives':a.PKP?'P arrives, via the core':'Faint P, inner core';
  return[[p?which:'No P wave here',p?mmss(p):'none'],[a.S?'S arrives':'S blocked by the core',a.S?mmss(a.S):'none'],[a.S&&a.P?'S minus P gap':'Along the surface',a.S&&a.P?mmss(a.S-a.P):n0(S.V.station*D*R)+' km']]}
const wob=(t,f,s)=>Math.sin(t*f+s)*.6+Math.sin(t*f*1.73+s*2.1)*.4;
function seismogram(g,w,h){
  const a=arrive(),T=1800,mid=h*.6,x=t=>t/T*w;g.fillStyle='#bdb6ae';g.textAlign='left';
  g.fillText(`Seismogram at ${S.V.station}°, 0 to 30 minutes`,0,12);
  g.strokeStyle='#ffffff30';g.beginPath();for(let m=5;m<30;m+=5){g.moveTo(x(m*60),h-5);g.lineTo(x(m*60),h)}g.moveTo(0,h-.5);g.lineTo(w,h-.5);g.stroke();
  const amp={P:.42,PKP:.32,PKIKP:.13,S:.75,Surface:1},dec={P:90,PKP:80,PKIKP:60,S:150,Surface:420},fr={P:.5,PKP:.45,PKIKP:.55,S:.27,Surface:.11};
  g.strokeStyle='#f4efe8';g.lineWidth=1.3;g.beginPath();const end=Math.min(clock,T);
  for(let px=0;px<=x(end);px+=.5){const t=px/w*T;let y=wob(t,.9,1)*.018;for(const k in a){const d=t-a[k];if(d>0)y+=amp[k]*(1-Math.exp(-d/12))*Math.exp(-d/dec[k])*wob(t,fr[k],a[k])}g[px?'lineTo':'moveTo'](px,mid-y*h*.34)}g.stroke();
  let lastX=-99;for(const [k,t] of Object.entries(a).sort((p,q)=>p[1]-q[1]))if(t<=end){g.fillStyle=col[k];g.fillRect(x(t)-.75,24,1.5,h-32);const s=k==='PKP'?'core P':k==='PKIKP'?'faint P':k==='Surface'?'surface':k,tw=g.measureText(s).width;if(x(t)-lastX>4){const tx=Math.min(x(t)+4,w-tw);g.fillText(s,tx,h-10);lastX=tx+tw}}
  g.fillStyle='#ffffff90';g.fillRect(x(end),20,1,h-22);
}
const prof=[['Density, g/cm³',density,'#ffb45e'],['P, km/s',vp,'#ffd27a'],['S, km/s',vs,'#6fd0ff']];
function profile(g,w,h){
  const top=20,b=h-16,x=d=>d/R*w,y=v=>b-v/14*(b-top);g.textAlign='left';let tx=0;for(const[k,,c]of prof){g.fillStyle=c;g.fillText(k,tx,12);tx+=g.measureText(k).width+16}
  g.lineWidth=1.7;for(const[,f,c]of prof){g.strokeStyle=c;g.setLineDash(f===density?[]:f===vp?[5,3]:[]);g.beginPath();for(let d=0;d<=R;d+=20){g[d?'lineTo':'moveTo'](x(d),y(f(R-d)))}g.stroke()}g.setLineDash([]);
  g.strokeStyle='#ffffff30';g.beginPath();g.moveTo(0,b+.5);g.lineTo(w,b+.5);for(const d of[2891,5149.5]){g.moveTo(x(d),b);g.lineTo(x(d),b+4)}g.stroke();
  g.fillStyle='#bdb6ae';g.fillText('Surface',0,h-2);g.textAlign='right';g.fillText('Centre',w,h-2);g.textAlign='center';g.fillText('2,891 km',x(2891),h-2);
  g.fillStyle='#fff';g.fillRect(x(S.V.depth)-.75,top-2,1.5,b-top+2);
}
// ---- labels
const is=(...ids)=>()=>ids.includes(S.ch.id)&&U.uCut.value>.6;
const lab=(t,a,km,ids,c)=>S.addLabel(t,v=>onFace(a*D,km/R,v,.01),is(...ids),c);
lab('Crust, 5 to 70 km thick',52,6360,['layers'],'#c9a88a');lab('Upper mantle, to 660 km',72,6050,['layers'],'#a8472a');lab('Lower mantle, to 2,891 km',93,4700,['layers'],'#ff8a3c');lab('Outer core, liquid iron',116,2700,['layers','field'],'#ffc46b');
S.addLabel('Inner core, solid',v=>v.set(.02,.03,1221.5/R),is('layers'),'#fff');
S.addLabel('Hot rock rises',v=>onFace(PI*2/M+.02,.86,v),is('mantle'),'#ff8a3c');S.addLabel('Cold rock sinks',v=>onFace(PI*3/M,.8,v),is('mantle'),'#5fa8ff');S.addLabel('Core',v=>onFace(PI/2,.3,v),is('mantle'));
S.addLabel('Field lines enter',v=>v.set(.1,1.12,0),is('field'),'#6fc3ff');S.addLabel('Field lines leave',v=>v.set(-.1,-1.14,0),is('field'),'#6fc3ff');
const pl=S.addLabel('',v=>onFace(PA,1-S.V.depth/R,v,.02),is('probe'));
S.addLabel('Earthquake',v=>v.set(star.position.x,star.position.y+.045,.02),is('waves','shadow'),'#ff5a3c');
const stA=()=>QUAKE+S.V.station*D;S.addLabel('Station',v=>v.set(Math.sin(stA())*1.1,Math.cos(stA())*1.1,.02),is('waves','shadow'));
const sh=(s,a,r)=>v=>{const t=QUAKE+s*a*D;return v.set(Math.sin(t)*r,Math.cos(t)*r,.01)};
S.addLabel('P shadow',sh(1,(shadow.p0+shadow.p1)/2,1.07),is('shadow'),'#ffd27a');S.addLabel('S shadow',sh(1,163,1.1),is('shadow'),'#6fd0ff');
for(const[n,la,lo]of[['Pacific Plate',2,-150],['North American Plate',48,-100],['South American Plate',-16,-55],['African Plate',6,20],['Eurasian Plate',56,75],['Indian Plate',18,78],['Australian Plate',-26,134],['Antarctic Plate',-78,20],['Nazca Plate',-17,-90],['Philippine Sea Plate',18,133],['Arabian Plate',24,46],['Cocos Plate',9,-94]]){
  const base=ll(la,lo,1.01),w=new THREE.Vector3(),q=new THREE.Vector3();S.addLabel(n,v=>{w.copy(base).applyMatrix4(globe.matrixWorld);return w.dot(q.copy(S.camera.position).sub(w))>.35?v.copy(w):null},()=>S.ch.id==='plates'&&U.uCut.value<.3,'#ffb45e')}

function frame(dt){
  if(!globe.edges||!frameReady)return;
  const id=S.ch.id,V=S.V,quake=id==='waves'||id==='shadow',real=S.lastT?Math.min(.05,(performance.now()-S.lastT)/1000):0;S.lastT=performance.now();const k=1-Math.exp(-real*4.5);
  U.uCut.value+=(V.cut*D-U.uCut.value)*(S.first?1:k);U.uDim.value+=((quake?1:id==='mantle'?.6:0)-U.uDim.value)*(S.first?1:k);S.first=false;if(Math.abs(V.cut*D-U.uCut.value)<.01)U.uCut.value=V.cut*D;
  U.uTime.value=S.time;U.uHeat.value=V.heat;
  const a=U.uCut.value/2;faces[0].rotation.y=a-PI/2;faces[1].rotation.y=-PI/2-a;faces.forEach(f=>f.visible=a>.004);
  inner.visible=a>.02&&!quake&&id!=='mantle';
  globe.rotation.y+=dt*.06*V.turn;if(S.turnTo!=null){globe.rotation.y=S.turnTo;S.turnTo=null}
  globe.edges.material.opacity=id==='plates'?1:.0;globe.edges.visible=id==='plates';
  flowP.visible=id==='mantle';if(flowP.visible)stepFlow(dt);
  field.visible=id==='field';
  probe.visible=id==='probe';if(probe.visible){const r=1-V.depth/R,p=onFace(PA,r,new THREE.Vector3(),.012),q=onFace(PA,1.06,new THREE.Vector3(),.012);bead.position.copy(p);const l=q.distanceTo(p);stem.scale.y=l;stem.position.copy(p).add(q).multiplyScalar(.5);stem.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),q.clone().sub(p).normalize());pl.text(layerAt(V.depth))}
  seis.visible=quake&&U.uCut.value>3.05;
  if(quake){clock+=dt*V.rate;if(clock>1800)clock=0;if(dt)S.set('clock',clock/60,true);U.uClock.value=clock;drawFront();seis.rays.visible=V.rays;arcs.visible=id==='shadow';
    const u=(S.time*.6)%1;ring.scale.setScalar(.03+u*.09);ring.material.opacity=1-u;const s=stA();post.position.set(Math.sin(s)*1.03,Math.cos(s)*1.03,.01);post.rotation.z=-s+PI}
}
var frameReady=true;S.first=true;S.turnTo=-.4;
S.bar(1);S.start();
