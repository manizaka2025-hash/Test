// Five one-take drone films: film.html?v=1..5. Each has its own place, light, flight path and paint. renderAt(t) is deterministic.
{
const A=demo.api,{S,R,cam,M,key,open,openT}=A,VID=+new URLSearchParams(location.search).get('v')||1;
document.querySelectorAll('body>*:not(#stage):not(script)').forEach(e=>e.style.display='none');document.getElementById('stage').style.cssText='position:fixed;inset:0;width:100vw;height:100vh';
const W=innerWidth,H=innerHeight;R.setPixelRatio(1);R.setSize(W,H);cam.clearViewOffset();cam.aspect=W/H;A.floor.visible=false;
window.WHEEL={f:1.33,r:-1.342,y:.365};
const ev=(t,a,b,c=1e6,d=1e6+1)=>smooth((t-a)/(b-a))*(1-smooth((t-c)/(d-c)));
const NOISE=`float h1(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x*43.7);}
float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*n2(p);p=p*2.03+7.1;a*=.5;}return s;}`;
const U={off:{value:0},t:{value:0},refl:{value:null},rm:{value:new THREE.Matrix4()}};
const world=new THREE.Group();S.add(world);
let sd=11;const rnd=()=>(sd=(sd*16807)%2147483647)/2147483647;
const col=(h,k=1)=>new THREE.Color(h).multiplyScalar(k);

/* ---------- the five films ---------- */
const doorsAll=(t,a,b,c,d)=>({fl:ev(t,a,b,c,d),fr:ev(t,a+.4,b+.4,c+.2,d+.2),rl:ev(t,a+.8,b+.8,c+.4,d+.4),rr:ev(t,a+1.2,b+1.2,c+.6,d+.6)});
const F={
1:{name:'coast',T:44,paint:['#d9d5c6',.12],sun:[.52,.24,.82],sunC:0xffdcb4,sunI:2.7,exp:.92,fog:[0xd3c3b4,45,150],
  sky:{hor:[.98,.76,.58],mid:[.60,.72,.84],top:[.20,.40,.66],sunc:[1.,.72,.42],cloud:.75,ridge:0},road:1,
  off:t=>{const v=9,a=20,b=25.5;if(t<a)return v*t;const u=Math.min(1,(t-a)/(b-a)),h=b-a;return v*a+v*h*(u-u*u*u+u*u*u*u/2)},
  K:[[0,[-11,3.4,-5.0],[0,.9,.4],46],[4,[-6.4,2.5,-4.8],[.2,.8,.2],46],[8,[-.4,1.7,-5.2],[.2,.8,.2],50],[12,[5.4,.95,-3.4],[.8,.8,0],46],[15.2,[7.2,1.5,.6],[.2,.95,0],42],[18.4,[5.4,3.0,8.0],[.2,.9,0],44],[21.8,[-1.4,4.6,12.2],[0,.9,.2],44],[25,[-6.8,3.5,5.0],[-.3,.9,.1],46],[28,[-4.9,1.95,.3],[-1.3,1.0,0],48],[31,[-3.4,3.05,.1],[-.8,1.3,0],52],[33.6,[-.95,2.75,.02],[.15,1.25,0],60],[35.8,[-.3,1.43,0],[.4,1.05,.03],72],[37.6,[-.27,1.44,0],[.7,1.22,.10],72],[39.4,[-.33,2.35,0],[1.2,1.25,.1],64],[41.6,[-3.0,4.4,-2.6],[.5,.9,.5],54],[44,[-7.6,6.2,-7.2],[.3,.8,2.2],48]],
  open:t=>({boot:ev(t,25.6,28.4,31,33.4),roof:ev(t,29.6,32.6)}),x:t=>0,near:[33,40.2]},
2:{name:'city',T:44,paint:['#aeb3b6',.75],sun:[.25,.9,-.35],sunC:0x9fb8ff,sunI:.32,exp:1.18,fog:[0x0b1020,25,150],night:1,wet:1,
  sky:{hor:[.13,.10,.20],mid:[.035,.045,.10],top:[.008,.012,.035],sunc:[0,0,0],cloud:.25,ridge:0,star:0},road:1,
  off:t=>0,
  K:[[0,[-46,13,-3.5],[-28,7,0],62],[3.4,[-25,4.6,4.2],[-8,1.2,1.0],62],[6,[-10.5,1.1,3.7],[-1,.8,.6],60],[8,[-2.2,.62,3.2],[1.6,.7,1.0],60],[10,[4.4,.72,3.1],[1.6,.75,.2],56],[12.3,[6.4,1.0,-1.2],[.8,.8,0],52],[14.8,[3.0,1.35,-5.2],[.2,1.0,-.6],56],[17,[.35,1.22,-3.0],[.1,1.12,0],66],[18.9,[.03,1.17,-.75],[.03,1.08,1.6],78],[20.6,[.03,1.16,.62],[.6,1.08,3.0],78],[22.4,[.35,1.4,3.6],[2.2,.95,1.5],66],[24.6,[4.6,2.2,5.0],[1.2,.9,.4],56],[27,[4.3,2.35,1.4],[1.5,.85,.1],50],[29.4,[3.4,2.6,-2.0],[1.3,.85,0],50],[32,[1.4,4.0,-7.2],[0,1.4,0],58],[35,[-6.6,3.0,-6.6],[0,1.6,0],58],[38,[-9.4,1.7,.8],[0,1.2,0],54],[41,[-10.4,2.8,4.6],[0,1.0,0],50],[44,[-19,8.0,3.0],[2,1.4,0],52]],
  open:t=>({fl:ev(t,12.2,15.6,22.6,25),fr:ev(t,12.8,16.2,22.9,25.4),bonnet:ev(t,24,26.8,29.6,31.2)}),x:t=>ev(t,31,35,36.6,40.4),near:[16.5,22.6]},
3:{name:'snow',T:44,paint:['#14171a',.5],sun:[-.55,.42,.6],sunC:0xfff0da,sunI:2.1,exp:.73,fog:[0xb9c6d6,28,120],
  sky:{hor:[.86,.84,.86],mid:[.58,.70,.86],top:[.24,.42,.68],sunc:[1.,.86,.66],cloud:.8,ridge:2},road:1,
  off:t=>0,cyl:1,
  K:[[0,[.04,1.0,25],[0,.8,0],44],[5,[.24,2.4,19],[0,.8,0],44],[10,[.60,5.2,11.5],[0,.8,0],45],[14.5,[.98,7.0,4.6],[0,.85,0],45],[18.5,[1.30,6.3,1.5],[0,.85,0],44],[22.5,[1.62,5.3,.9],[0,.85,0],46],[26.5,[1.92,5.5,1.15],[0,.9,0],48],[30,[2.18,6.8,2.6],[0,1.2,0],50],[34,[2.50,10.8,6.4],[0,1.6,0],54],[37.5,[2.80,9.2,11],[0,1.3,0],50],[41,[3.08,5.2,15.5],[0,.9,0],48],[44,[3.28,2.4,22],[0,.8,0],46]],
  open:t=>({...doorsAll(t,18.2,21.6,27.4,29.6),roof:ev(t,3.5,7.5,26.5,29.4)}),x:t=>ev(t,30.2,34.4,37.4,42)},
4:{name:'forest',T:45,paint:['#4a4f45',.5],sun:[.62,.50,-.60],sunC:0xffe3b0,sunI:3.0,exp:1.08,fog:[0x9fae92,9,62],
  sky:{hor:[.80,.84,.68],mid:[.72,.80,.72],top:[.50,.66,.70],sunc:[1.,.90,.62],cloud:.3,ridge:0},road:2,
  off:t=>0,
  K:[[0,[-32,1.5,8.6],[-22,1.0,6.0],58],[3.6,[-23.5,.85,5.6],[-13,.9,4.0],58],[7.2,[-15,.65,8.2],[-4,.8,1.8],56],[10.4,[-8.2,.42,5.0],[-.8,.7,.2],54],[13.4,[-3.4,.30,2.7],[1.2,.62,.5],56],[16.4,[2.2,.30,2.9],[1.6,.60,.3],56],[19.2,[5.7,.62,.7],[.8,.80,0],50],[22.2,[4.0,1.4,-4.0],[.4,.85,0],48],[25.2,[-2.6,1.7,-5.0],[-.6,.9,0],50],[28.4,[-5.7,1.4,-.7],[-1.4,1.05,0],52],[31,[-3.7,1.24,.22],[-1.0,1.15,.20],58],[33.2,[-2.0,1.33,.23],[.0,1.22,.2],70],[34.4,[-1.32,1.43,.225],[.4,1.24,.15],74],[35.4,[-.86,1.455,.21],[.6,1.22,.1],76],[36.8,[-.40,1.50,.04],[.9,1.35,0],76],[38.3,[-.33,2.25,0],[1.2,1.5,0],66],[40.4,[-1.6,4.4,0],[.7,1.0,0],56],[45,[-6.4,9.4,.4],[.1,.6,0],50]],
  open:t=>({boot:ev(t,25.2,28.4,36.8,39.6),roof:ev(t,31,34.2)}),x:t=>0,near:[30,39]},
5:{name:'salt',T:45,paint:['#b2b6b8',.7],sun:[-.80,.085,-.52],sunC:0xffb48a,sunI:1.5,exp:1.05,fog:[0xb98f9c,70,170],wet:2,
  sky:{hor:[.99,.62,.46],mid:[.52,.44,.66],top:[.10,.14,.36],sunc:[1.,.60,.36],cloud:1.,ridge:1,star:1},road:0,
  off:t=>0,cyl:1,
  K:[[0,[-.02,17,.38],[0,1.4,0],40],[6,[.03,10.4,.36],[0,1.1,0],42],[11,[.12,7.2,.55],[0,.9,0],44],[16,[.27,6.2,1.1],[0,.85,0],44],[20.5,[.43,6.8,2.2],[0,.9,0],46],[25,[.58,10.4,2.6],[0,1.4,0],50],[30,[.78,12.2,.95],[0,1.35,0],52],[35,[1.00,11.8,.7],[0,1.3,0],52],[39.5,[1.17,7.4,.7],[0,.9,0],46],[45,[1.27,14.5,3.6],[0,1.5,0],42]],
  open:t=>({}),x:t=>ev(t,21.5,26.5,33.6,38.6)}
}[VID];
const T=F.T,K=F.K;

/* ---------- sky ---------- */
const SUN=V(...F.sun).normalize(),v3=a=>`vec3(${a.map(x=>x.toFixed(4)).join(',')})`,s=F.sky;
const sky=new THREE.Mesh(new THREE.SphereGeometry(160,48,32),new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,fog:false,uniforms:{sun:{value:SUN}},vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
fragmentShader:`varying vec3 d;uniform vec3 sun;${NOISE}
void main(){vec3 v=normalize(d);float y=v.y,s=max(dot(v,sun),0.);vec3 c=mix(${v3(s.hor)},${v3(s.mid)},smoothstep(0.,.30,y));c=mix(c,${v3(s.top)},smoothstep(.2,.95,y));
vec2 q=v.xz/(abs(y)+.13);float cl=smoothstep(.46,.80,fbm(q*.8+3.))*smoothstep(.01,.2,y)*${s.cloud.toFixed(2)};c=mix(c,mix(mix(${v3(s.hor)},vec3(dot(${v3(s.hor)},vec3(.33))),.4)*1.05,${v3(s.sunc)}*1.15,pow(s,3.)),cl*.62);
c+=${v3(s.sunc)}*(pow(s,8.)*${VID===1?'.13':'.30'}+pow(s,70.)*${VID===1?'.35':'.5'})+${v3(s.sunc)}*smoothstep(.9991,.9996,s)*4.;
${s.star?`c+=vec3(.9,.95,1.)*step(.9975,h1(floor(v.xz/(y+.35)*160.)))*smoothstep(.35,.8,y)*(1.-cl)*.6;`:''}
${s.ridge?`float a=atan(v.z,v.x);vec2 ci=vec2(cos(a),sin(a));float k=${s.ridge==2?'2.6':'.55'};
float r1=k*(.03+.11*fbm(ci*4.+2.)),r2=k*(.008+.085*fbm(ci*7.+9.));vec3 m1=mix(${v3(s.hor)},${v3(s.mid)},.65)*.86,m2=mix(${v3(s.hor)},${v3(s.mid)},.8)*.66;
${s.ridge==2?`float sn=smoothstep(.35,.62,fbm(ci*30.+y*26.)+(y/k-.05)*3.);m1=mix(m1*.75,vec3(.93,.94,.97),sn);m2=mix(m2*.62,vec3(.88,.90,.95),sn*.85);`:''}
c=mix(c,m1,smoothstep(r1+.0016,r1-.0016,y));c=mix(c,m2,smoothstep(r2+.0013,r2-.0013,y));`:''}
gl_FragColor=vec4(pow(max(c,0.),vec3(2.2)),1.);
#include <encodings_fragment>
}`}));sky.renderOrder=-10;sky.frustumCulled=false;world.add(sky);S.background=null;S.fog=new THREE.Fog(F.fog[0],F.fog[1],F.fog[2]);

/* ---------- terrain: vertices snap to the noise grid, so it does not swim while driving ---------- */
const HF={ // height by film, GLSL
1:'float hf(vec2 p){float edge=8.6+1.7*(n2(vec2(p.x*.11,3.))-.5)*2.;float in_=smoothstep(-6.,-26.,p.y);float y=in_*(2.+9.*fbm(p*.06))+smoothstep(5.2,6.5,abs(p.y))*(n2(p*.8)-.3)*.22;float c=smoothstep(edge,edge+2.6,p.y);return mix(y,-9.-1.2*n2(p*.5),c);}',
2:'float hf(vec2 p){return smoothstep(7.15,7.2,abs(p.y))*.14;}',
3:'float hf(vec2 p){float a=abs(p.y);return smoothstep(3.6,5.2,a)*(.18+.34*n2(p*.55))+smoothstep(6.,40.,length(p))*3.4*fbm(p*.07+4.)+smoothstep(3.6,4.4,a)*(1.-smoothstep(4.4,6.4,a))*.30;}',
4:'float hf(vec2 p){float a=abs(p.y);return smoothstep(2.6,4.6,a)*(.10+.38*n2(p*.42))+smoothstep(9.,40.,a)*4.*fbm(p*.06+2.)-.05*smoothstep(.45,.2,abs(a-.80))*smoothstep(3.2,5.,abs(p.x));}',
5:'float hf(vec2 p){return 0.;}'}[VID];
const GC={ // surface colour by film; p = world metres incl. distance driven, sets c and rough
1:`float road=1.-smoothstep(4.2,4.35,abs(p.y));vec3 dirt=mix(vec3(.23,.19,.10),vec3(.42,.35,.20),b);dirt=mix(dirt,vec3(.13,.19,.055),smoothstep(.42,.62,a)*smoothstep(5.,7.,abs(p.y))*(1.-smoothstep(-.4,-2.,wp.y)));dirt=mix(dirt,mix(vec3(.34,.25,.17),vec3(.17,.12,.09),n2(vec2(p.x*1.3,wp.y*4.))),smoothstep(-.35,-1.4,wp.y));
 vec3 as=vec3(.075,.075,.08)*(.8+.4*b)+.03*g;float ln=smoothstep(.075,.055,abs(abs(p.y)-3.8));float ds=smoothstep(.07,.05,abs(p.y+1.95))*step(.45,fract(p.x/6.));as=mix(as,vec3(.72,.70,.64),max(ln,ds)*.8);c=mix(dirt,as,road);`,
2:`float road=1.-smoothstep(7.1,7.15,abs(p.y));vec3 as=vec3(.020,.021,.024)*(.7+.6*b)+.010*g;float ds=smoothstep(.075,.055,abs(p.y-3.4))*step(.5,fract(p.x/5.))+smoothstep(.075,.055,abs(p.y+3.4))*step(.5,fract(p.x/5.));as=mix(as,vec3(.30,.30,.28),min(ds,1.)*.8);vec2 tl=abs(fract(p/.9)-.5);vec3 pv=vec3(.05,.05,.055)*(.8+.4*n2(floor(p/.9)*3.))*(1.-.5*smoothstep(.485,.495,max(tl.x,tl.y)));c=mix(pv,as,road);wet=road*smoothstep(.36,.60,fbm(p*.42+8.))*.85+.15*road;
 vec2 lp=vec2(mod(p.x+9.,18.)-9.,abs(p.y)-6.6);c+=c*vec3(1.,.62,.32)*5.*exp(-dot(lp,lp)*.075);c+=vec3(.75,.82,1.)*.10*smoothstep(2.4,3.6,p.x)*exp(-max(p.x-3.,0.)*.22)*exp(-pow(abs(abs(p.y)-.55)/(.35+.13*max(p.x-2.,0.)),2.));`,
3:`float a2=abs(p.y);vec3 sn=mix(vec3(.70,.76,.86),vec3(.90,.91,.93),smoothstep(.3,.7,a*.6+b*.5));sn*=.96+.06*g;float tr=smoothstep(.34,.20,abs(a2-.82))*.8;float rd=1.-smoothstep(3.3,4.3,a2+1.1*(b-.5));vec3 as=mix(vec3(.60,.64,.70),vec3(.16,.17,.19),tr*smoothstep(.2,.6,n2(p*vec2(.7,5.))+.25));c=mix(sn,as,rd);c+=step(.9975,h1(floor(p*70.)))*.5*(1.-smoothstep(1.,9.,length(wp-cameraPosition)));`,
4:`float a2=abs(p.y);float tr=1.-smoothstep(2.4,3.6,a2+1.6*(b-.5));vec3 mo=mix(vec3(.050,.085,.022),vec3(.13,.17,.05),b);mo=mix(mo,vec3(.17,.095,.04),smoothstep(.45,.62,a)*.8);mo*=.65+.7*g;vec3 mud=mix(vec3(.115,.078,.048),vec3(.20,.145,.092),b*.7+a*.4)*(.75+.5*g);mud*=1.-.45*smoothstep(.42,.22,abs(a2-.80));mud=mix(mud,mo,smoothstep(.36,.16,a2)*.75);c=mix(mo,mud,tr);float dap=smoothstep(.50,.66,fbm(p*.33+vec2(1.7,t*.02)));c*=(.62+.95*dap)*vec3(.40,.46,.40);`,
5:`vec2 q=p*.62;float e1=n2(q*1.5)*.5;vec2 ip=floor(q+e1),fp=fract(q+e1);float d1=9.,d2=9.;for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 o=vec2(x,y);vec2 r=o+vec2(h1(ip+o),h1(ip+o+17.))-fp;float dd=dot(r,r);if(dd<d1){d2=d1;d1=dd;}else if(dd<d2)d2=dd;}float cr=1.-smoothstep(.0,.075,sqrt(d2)-sqrt(d1));c=vec3(.40,.37,.40)*(.85+.25*b)+.03*g;c+=cr*.13;wet=(1.-cr*.6)*(.80+.2*smoothstep(.3,.6,a));`}[VID];
const cell=.8,gx=Math.round(230/cell),ground=(()=>{
 const flat=VID===5,g=flat?new THREE.CircleGeometry(159,96):new THREE.PlaneGeometry(gx*cell,VID===1?92:VID===2?60:190,gx,VID===2?100:VID===1?150:200);g.rotateX(-PI/2);
 if(VID===1)g.translate(0,0,-32);
 if(VID===2){const q=g.attributes.position;for(let i=0;i<q.count;i++){const z=q.getZ(i);if(Math.abs(Math.abs(z)-7.2)<.31)q.setZ(i,Math.sign(z)*(Math.abs(z)<7.2?7.15:7.2))}}
 const m=new THREE.MeshStandardMaterial({roughness:VID===5?.35:VID===2?.5:.95,metalness:0,flatShading:false});
 m.onBeforeCompile=sh=>{Object.assign(sh.uniforms,U,{cellx:{value:0}});sh.uniforms.off=U.off;
  sh.vertexShader=sh.vertexShader.replace('#include <common>',`#include <common>\nvarying vec3 wp;varying vec2 gp;uniform float off;${NOISE}\n${HF}`)
   .replace('#include <beginnormal_vertex>',`vec2 P0=vec2(position.x+floor(off/${cell.toFixed(2)})*${cell.toFixed(2)},position.z);float hh=hf(P0),e_=.35;vec3 objectNormal=normalize(vec3(hh-hf(P0+vec2(e_,0.)),e_,hh-hf(P0+vec2(0.,e_))));`)
   .replace('#include <begin_vertex>',`vec3 transformed=vec3(position.x-mod(off,${cell.toFixed(2)}),hh,position.z);wp=transformed;gp=P0;gp.x=transformed.x+off;`);
  sh.fragmentShader=sh.fragmentShader.replace('#include <common>',`#include <common>\nvarying vec3 wp;varying vec2 gp;uniform float t;uniform sampler2D refl;uniform mat4 rm;float wet;${NOISE}`)
   .replace('#include <color_fragment>',`vec2 p=gp;wet=0.;float fr_=1.-smoothstep(3.,26.,length(wp-cameraPosition));float a=fbm(p*.30),b=fbm(p*2.3),g=(n2(p*36.)*.6+n2(p*150.)*.4)*fr_+.5*(1.-fr_);vec3 c;${GC}diffuseColor.rgb=c;`)
   .replace('#include <roughnessmap_fragment>','float roughnessFactor=roughness;')
   .replace('#include <fog_fragment>',F.wet?`vec4 rc=rm*vec4(wp,1.);vec2 ruv=rc.xy/rc.w;float dC=length(wp-cameraPosition);vec3 V_=normalize(cameraPosition-wp);float fre=${VID===5?'.30+.70':'.14+.86'}*pow(1.-max(V_.y,0.),${VID===5?'3.':'3.5'});
    vec2 rip=${VID===5?'(vec2(fbm(p*3.1+t*.15),fbm(p*3.1+9.-t*.12))-.5)*.012':'(vec2(n2(p*9.),n2(p*9.+5.))-.5)*.022'};float bl=${VID===5?'.0016':'.0055'}*(1.+1.2*(1.-wet));vec3 r=vec3(0.);for(int i=0;i<6;i++){float f=float(i)-2.5;r+=texture2D(refl,ruv+rip/(1.+dC*.12)+vec2(f*bl*.35,f*bl*${VID===5?'1.':'2.2'})).rgb;}r/=6.;
    outgoingLight*=1.;gl_FragColor.rgb=mix(gl_FragColor.rgb,toneMapping(r),clamp(fre*wet,0.,1.));`.replace('toneMapping(r)','OUT(r)')+'\n#include <fog_fragment>':'#include <fog_fragment>');
  if(F.wet){ // blend the reflection in linear light, before tone mapping
   const k=sh.fragmentShader,i0=k.indexOf('vec4 rc=rm'),i1=k.indexOf('#include <fog_fragment>',i0);let blk=k.slice(i0,i1);sh.fragmentShader=k.slice(0,i0)+k.slice(i1);
   blk=blk.replace('OUT(r)','r');sh.fragmentShader=sh.fragmentShader.replace('#include <tonemapping_fragment>',blk+'\n#include <tonemapping_fragment>')}
 };
 const o=new THREE.Mesh(g,m);o.receiveShadow=true;o.frustumCulled=false;world.add(o);return o})();

/* the ground height again, for standing trees on it */
const JH=(()=>{const fr=x=>x-Math.floor(x),h1=(x,y)=>{let a=fr(x*.1031),b=fr(y*.1030);const d=a*(b+33.33)+b*(a+33.33);a+=d;b+=d;return fr((a+b)*a*43.7)},n2=(x,y)=>{const i=Math.floor(x),j=Math.floor(y);let f=x-i,g=y-j;f=f*f*(3-2*f);g=g*g*(3-2*g);return lerp(lerp(h1(i,j),h1(i+1,j),f),lerp(h1(i,j+1),h1(i+1,j+1),f),g)},fbm=(x,y)=>{let a=.5,s=0;for(let i=0;i<5;i++){s+=a*n2(x,y);x=x*2.03+7.1;y=y*2.03+7.1;a*=.5}return s},ss=(a,b,x)=>{const u=clamp((x-a)/(b-a));return u*u*(3-2*u)};
 return{3:(x,z)=>{const a=Math.abs(z);return ss(3.6,5.2,a)*(.18+.34*n2(x*.55,z*.55))+ss(6,40,Math.hypot(x,z))*3.4*fbm(x*.07+4,z*.07+4)},4:(x,z)=>{const a=Math.abs(z);return ss(2.6,4.6,a)*(.1+.38*n2(x*.42,z*.42))+ss(9,40,a)*4*fbm(x*.06+2,z*.06+2)},1:(x,z)=>-.05,2:()=>.14,5:()=>0}[VID]})();

/* ---------- instanced scatter that scrolls past while driving ---------- */
const scatter=[];
function scat(geo,mat,items,span=0,cast=true){const m=new THREE.InstancedMesh(geo,mat,items.length),o=new THREE.Object3D();m.frustumCulled=false;m.castShadow=cast;m.receiveShadow=true;world.add(m);
 const put=off=>{items.forEach((it,i)=>{let x=it.x;if(span){x=((x-off+span/2)%span+span)%span-span/2}o.position.set(x,it.y,it.z);o.rotation.set(it.rx||0,it.r||0,it.rz||0);o.scale.set(it.sx||it.s,it.sy||it.s,it.sz||it.s);o.updateMatrix();m.setMatrixAt(i,o.matrix);if(it.c)m.setColorAt(i,it.c)});m.instanceMatrix.needsUpdate=true};put(0);if(span)scatter.push(put);return m}
const rock=(()=>{const g=new THREE.IcosahedronGeometry(1,1),q=g.attributes.position;for(let i=0;i<q.count;i++){const s=.75+.4*Math.abs(Math.sin(q.getX(i)*9.1+q.getY(i)*5.7+q.getZ(i)*7.3));q.setXYZ(i,q.getX(i)*s,q.getY(i)*s*.7,q.getZ(i)*s)}g.computeVertexNormals();return g})();
const std=(c,r=.95,o={})=>new THREE.MeshStandardMaterial({color:c,roughness:r,metalness:0,...o});
const merge=gs=>{const P=[],N=[],C=[];for(const[g0,c]of gs){const g=g0.index?g0.toNonIndexed():g0;P.push(...g.attributes.position.array);N.push(...g.attributes.normal.array);const k=new THREE.Color(c);for(let i=0;i<g.attributes.position.count;i++)C.push(k.r,k.g,k.b)}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(N,3));g.setAttribute('color',new THREE.Float32BufferAttribute(C,3));return g};
/* path lookup, used to keep trees clear of the drone */
function tcb(i,j,t){const g=k=>Array.isArray(K[k][i])?K[k][i][j]:K[k][i];let k=0;while(k<K.length-2&&t>=K[k+1][0])k++;
 const v=q=>{if(q===0||q===K.length-1)return 0;const a=(g(q)-g(q-1))/(K[q][0]-K[q-1][0]),b=(g(q+1)-g(q))/(K[q+1][0]-K[q][0]),h0=K[q][0]-K[q-1][0],h1=K[q+1][0]-K[q][0];return(a*h1+b*h0)/(h0+h1)};
 const h=K[k+1][0]-K[k][0],u=clamp((t-K[k][0])/h),u2=u*u,u3=u2*u;return(2*u3-3*u2+1)*g(k)+(u3-2*u2+u)*h*v(k)+(-2*u3+3*u2)*g(k+1)+(u3-u2)*h*v(k+1)}
function eye(t,o){const a=tcb(1,0,t),b=tcb(1,1,t),c=tcb(1,2,t);return F.cyl?o.set(Math.cos(a*2*PI)*b,c,Math.sin(a*2*PI)*b):o.set(a,b,c)}
const trail=[];for(let t=0;t<=T;t+=.1)trail.push(eye(t,V()));
const sunLane=(x,z,len,w)=>{const L=Math.hypot(SUN.x,SUN.z),ux=SUN.x/L,uz=SUN.z/L,a=x*ux+z*uz;return a>0&&a<len&&Math.abs(x*uz-z*ux)<w};
const clearOf=(x,z,r,top=9)=>trail.every(p=>p.y>top||Math.hypot(p.x-x,p.z-z)>r);

if(VID===1){ // sea, guard posts, scrub
 const sea=new THREE.Mesh(new THREE.PlaneGeometry(320,170,1,1).rotateX(-PI/2),new THREE.ShaderMaterial({fog:false,uniforms:{...U,sun:{value:SUN}},vertexShader:'varying vec3 w;void main(){w=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}',
 fragmentShader:`varying vec3 w;uniform float t,off;uniform vec3 sun;${NOISE}
 float wv(vec2 p){return fbm(p*.32+vec2(t*.22,-t*.35))+.45*fbm(p*1.1-vec2(t*.5,t*.3))+.16*n2(p*4.+t);}
 void main(){vec2 p=vec2(w.x+off,w.z);vec3 V_=cameraPosition-w;float D=length(V_);V_/=D;float e=.12+D*.006,k=.55/(1.+D*.028);float a=wv(p),bx=wv(p+vec2(e,0.)),bz=wv(p+vec2(0.,e));vec3 n=normalize(vec3((a-bx)/e*k,1.,(a-bz)/e*k));
 vec3 r=reflect(-V_,n);r.y=abs(r.y);vec3 sk=mix(${v3(s.hor)},${v3(s.mid)},smoothstep(0.,.35,r.y));sk=mix(sk,${v3(s.top)},smoothstep(.3,.95,r.y));sk=pow(sk,vec3(2.2));float f=.03+.97*pow(1.-max(dot(n,V_),0.),5.);
 vec3 deep=mix(vec3(.010,.085,.115),vec3(.03,.26,.27),smoothstep(26.,9.,w.z+4.*n2(p*.1)));vec3 c=mix(deep,sk,f);c+=vec3(1.,.72,.42)*pow(max(dot(r,sun),0.),260.)*5.*(.4+.6*n2(p*2.));
 float ed=8.6+1.7*(n2(vec2(p.x*.11,3.))-.5)*2.+2.4;float su=w.z-ed;float fo=smoothstep(.50,.75,fbm(p*1.3+vec2(0.,t*.5))+.42*exp(-max(su-1.4*sin(t*.7+p.x*.2),0.)*.55));fo+=smoothstep(.70,.80,a/1.6+.12*n2(p*2.))*.5;c=mix(c,vec3(.80,.84,.84),clamp(fo,0.,1.)*.85);
 c=mix(c,pow(${v3(s.hor)},vec3(2.2)),smoothstep(80.,160.,D)*.42);gl_FragColor=vec4(c,1.);
 #include <tonemapping_fragment>
 #include <encodings_fragment>
 }`}));sea.position.set(0,-8.2,88);world.add(sea);
 const posts=[],it=[],bush=[];for(let i=0;i<58;i++)posts.push({x:i*4-116,y:.33,z:5.5,s:1});scat(new THREE.BoxGeometry(.11,.95,.13).toNonIndexed(),std(0xd8d6cf,.6),posts,232);
 const rail=new THREE.Mesh(new THREE.BoxGeometry(300,.26,.05),new THREE.MeshStandardMaterial({color:0xb9bdbf,roughness:.35,metalness:.8}));rail.position.set(0,.62,5.42);rail.castShadow=true;world.add(rail);
 for(let i=0;i<260;i++){const z=-5.8-Math.pow(rnd(),1.4)*24,s_=.12+Math.pow(rnd(),3)*.7;it.push({x:rnd()*232-116,y:z<-8?.4:.02,z:Math.max(z,-9),s:s_,r:rnd()*6,rx:rnd()*3})}scat(rock,std(0x8d7a63,.95,{flatShading:true}),it.filter(o=>o.z>-9.01),232);
 for(let i=0;i<420;i++){const s_=.15+rnd()*.32;bush.push({x:rnd()*232-116,y:s_*.35,z:rnd()<.35?6.1+rnd()*1.4:-5.7-rnd()*3.6,s:s_,sy:s_*(.7+rnd()*.7),r:rnd()*6,c:col([0x5c6b2c,0x7a7a3a,0x46582a,0x99894a][i%4])})}scat(rock,std(0xffffff,1,{flatShading:true}),bush,232)}
if(VID===2){ // street canyon
 const bm=new THREE.MeshStandardMaterial({color:0x14161b,roughness:.55});bm.onBeforeCompile=sh=>{sh.vertexShader=sh.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 wq;varying vec3 wn;varying float id;').replace('#include <begin_vertex>','#include <begin_vertex>\nwq=(modelMatrix*instanceMatrix*vec4(position,1.)).xyz;wn=normal;id=fract(instanceMatrix[3][0]*.137+instanceMatrix[3][2]*.31);');
  sh.fragmentShader=sh.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 wq;varying vec3 wn;varying float id;'+NOISE).replace('#include <emissivemap_fragment>',`if(abs(wn.y)<.5){vec2 u=vec2(abs(wn.x)>.5?wq.z:wq.x,wq.y);vec2 cs=vec2(1.05+id*.8,2.9);vec2 ce=floor(u/cs),f=fract(u/cs);float r=h1(ce+id*91.);float win=step(.20,f.x)*step(f.x,.80)*step(.26,f.y)*step(f.y,.78);float lit=step(.70-.12*id,r);vec3 wc=mix(vec3(1.,.66,.34),vec3(.62,.78,1.),step(.72,h1(ce*1.7+4.)));float dep=.55+.45*n2(u*3.+r*9.);
   if(u.y<4.2){float sh_=step(.03,fract(u.x/6.))*step(.5,u.y)*step(u.y,3.5);vec3 sc=mix(vec3(1.,.74,.46),mix(vec3(.25,.75,1.),vec3(1.,.25,.55),step(.5,h1(vec2(floor(u.x/6.),7.)))),step(.55,h1(vec2(floor(u.x/6.),3.))));totalEmissiveRadiance+=sc*sh_*(.07+.05*smoothstep(3.6,.4,u.y)+.42*step(.45,h1(floor(u*vec2(3.1,2.2))+id*9.))*step(.12,fract(u.x*3.1))*step(.22,fract(u.y*2.2))*step(u.y,2.9)*(.3+.7*h1(floor(u*vec2(3.1,2.2))+3.)))*step(.04,abs(fract(u.x/3.)-.5));}
   else totalEmissiveRadiance+=wc*win*lit*dep*.42*(.35+.65*h1(ce+3.))+vec3(.02,.025,.04)*win*(1.-lit);}`)};
 const b=[];for(const sd_ of[-1,1]){let x=-80;while(x<130){const w=9+rnd()*9,h=16+rnd()*38,d=12+rnd()*6;b.push({x:x+w/2,y:h/2,z:sd_*(11.2+d/2+rnd()*1.2),sx:w-.5,sy:h,sz:d,s:1});x+=w}}b.push({x:142,y:36,z:0,sx:14,sy:72,sz:26,s:1},{x:-98,y:28,z:0,sx:14,sy:56,sz:30,s:1});scat(new THREE.BoxGeometry(1,1,1),bm,b,0,false);
 const neon=[],NC=[0xff2f6d,0x22c7ff,0xffa030,0x7a5cff,0x2dffb0];for(const o of b.slice(0,-2)){const s_=Math.sign(o.z),face=o.z-s_*(o.sz/2+.12);if(rnd()<.75)neon.push({x:o.x-o.sx/2+.8,y:6+rnd()*5,z:face,sx:.22,sy:3+rnd()*6,sz:.16,s:1,c:col(NC[neon.length%5],2.2)});if(rnd()<.6)neon.push({x:o.x,y:4.5,z:face,sx:o.sx*.7,sy:.13,sz:.16,s:1,c:col(NC[(neon.length+2)%5],2.0)})}
 const nm=new THREE.MeshBasicMaterial({color:0xffffff});scat(new THREE.BoxGeometry(1,1,1),nm,neon,0,false);
 const pole=[],lamp=[];for(let x=-81;x<130;x+=18)for(const z of[-7.9,7.9]){pole.push({x,y:3.4,z,s:1});lamp.push({x,y:6.75,z:z*.86,sx:.42,sy:.07,sz:1.1,s:1,c:col(0xffc58a,5)})}scat(new THREE.CylinderGeometry(.06,.09,6.8,8),std(0x22252a,.5),pole);scat(new THREE.BoxGeometry(1,1,1),nm,lamp,0,false);
 for(const[x,z,c,i]of[[0,-6.6,0xffb878,1.5],[0,6.6,0xffb878,1.3],[-5.4,4.6,0x3a9cff,1.5],[6.2,-4.6,0xff3f7c,1.3]]){const l=new THREE.PointLight(c,i,22,1.6);l.position.set(x,c===0xffb878?6.4:3.2,z);S.add(l)}}
if(VID===3||VID===4){
 const pine=snow=>{const L=[[new THREE.CylinderGeometry(.10,.17,1.5,7).translate(0,.75,0),snow?0x4a3a30:0x3b2a1c]];for(let i=0;i<6;i++){const y=1.1+i*.92,r=1.55*(1-i/6.6)+.12;L.push([new THREE.ConeGeometry(r,1.5,9,1).rotateY(i*1.1).translate(0,y+.55,0),snow?0x2c4436:[0x1f3a1c,0x274521,0x2f5026][i%3]]);if(snow)L.push([new THREE.ConeGeometry(r*.97,1.22,9,1).rotateY(i*1.1+.2).translate(0,y+.76,0),0xe6ecf4])}return merge(L)};
 if(VID===3){const it=[];while(it.length<340){const a=rnd()*6.283,r=10+Math.pow(rnd(),.8)*75,x=Math.cos(a)*r,z=Math.sin(a)*r;if(Math.abs(z)<6.5||!clearOf(x,z,3,7)||sunLane(x,z,26,7))continue;const s_=.65+rnd()*.95;it.push({x,y:JH(x,z)-.1,z,s:s_,r:rnd()*6})}scat(pine(true),std(0xffffff,.95,{vertexColors:true,flatShading:true}),it);
  const rk=[];for(let i=0;i<120;i++){const x=rnd()*80-40,z=(rnd()<.5?-1:1)*(6+rnd()*22),s_=.2+Math.pow(rnd(),3)*.9;rk.push({x,y:JH(x,z),z,s:s_,r:rnd()*6,c:col(0xdfe5ee)})}scat(rock,std(0xffffff,.95,{flatShading:true}),rk)}
 else{
  const bark=std(0xffffff,1,{vertexColors:true,flatShading:true}),tg=new THREE.CylinderGeometry(.20,.34,17,9,7),q=tg.attributes.position;for(let i=0;i<q.count;i++){const k=1+.10*Math.sin(q.getY(i)*3.1+q.getX(i)*17);q.setX(i,q.getX(i)*k);q.setZ(i,q.getZ(i)*k)}tg.translate(0,8.2,0);
  const L=[[tg,0x4b3828]];for(let i=0;i<9;i++){const y=6.4+i*1.35,r=2.5*(1-i/10.5)+.2;L.push([new THREE.ConeGeometry(r,1.9,8,1).rotateY(i*1.3).translate(0,y,0),[0x223d1c,0x2b4a22,0x35582a][i%3]])}for(let i=0;i<7;i++)L.push([new THREE.CylinderGeometry(.015,.035,1.1,5).rotateZ(1.2).rotateY(i*2.1).translate(Math.cos(i*2.1)*.6,2.6+i*.5,-Math.sin(i*2.1)*.6),0x3a2b1f]);
  const it=[];let n=0;while(it.length<430&&n++<9000){const x=rnd()*150-75,z=(rnd()<.5?-1:1)*(4.7+Math.pow(rnd(),1.25)*52),s_=.75+rnd()*.7;if(!clearOf(x,z,1.35+s_*.35,16)||sunLane(x,z,15,3.2)||it.some(o=>Math.hypot(o.x-x,o.z-z)<1.7))continue;it.push({x,y:JH(x,z)-.2,z,s:s_,r:rnd()*6,rx:(rnd()-.5)*.05,rz:(rnd()-.5)*.05})}scat(merge(L),bark,it);
  const fern=(()=>{const L=[];for(let i=0;i<9;i++){const g=new THREE.PlaneGeometry(.13,.8,1,3);const p=g.attributes.position;for(let j=0;j<p.count;j++){const u=p.getY(j)/.8+.5;p.setXYZ(j,p.getX(j)*(1-u*.85),u*.5-u*u*.22,u*.55)}g.computeVertexNormals();L.push([g.rotateY(i*.698),[0x3f6b24,0x55802e,0x315a1e][i%3]])}return merge(L)})();
  const f=[];while(f.length<900){const x=rnd()*76-42,z=(rnd()<.5?-1:1)*(3.7+Math.pow(rnd(),1.6)*20),s_=.5+rnd()*.9;if(!clearOf(x,z,1.5,2.6))continue;f.push({x,y:JH(x,z)-.02,z,s:s_,r:rnd()*6})}scat(fern,std(0xffffff,.8,{vertexColors:true,side:THREE.DoubleSide}),f).userData.noenv=1;
  const rk=[];for(let i=0;i<150;i++){const x=rnd()*80-42,z=(rnd()<.5?-1:1)*(3.9+rnd()*16),s_=.1+Math.pow(rnd(),3)*.6;if(clearOf(x,z,1.4+s_,2.6))rk.push({x,y:JH(x,z),z,s:s_,r:rnd()*6,c:col([0x5f6650,0x6e6a5c][i%2])})}scat(rock,std(0xffffff,1,{flatShading:true}),rk);
  // sun shafts
  const sm=new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,side:THREE.DoubleSide,fog:false,vertexShader:'varying vec2 u;varying float D;void main(){u=uv;vec4 m=modelViewMatrix*vec4(position,1.);D=-m.z;gl_Position=projectionMatrix*m;}',fragmentShader:'varying vec2 u;varying float D;void main(){float a=smoothstep(0.,.5,u.x)*smoothstep(1.,.5,u.x)*smoothstep(0.,.35,u.y)*smoothstep(1.,.6,u.y)*smoothstep(1.5,7.,D);gl_FragColor=vec4(vec3(1.,.90,.62)*a*.10,1.);}'});
  for(let i=0;i<22;i++){const m=new THREE.Mesh(new THREE.PlaneGeometry(1+rnd()*1.8,24),sm);m.quaternion.setFromUnitVectors(V(0,1,0),SUN);m.rotateY(rnd()*3);m.position.set(rnd()*50-32,6,(rnd()-.5)*26);world.add(m)}}}
let flakes=null;if(VID===3){const n=2600,P=new Float32Array(n*3);for(let i=0;i<n*3;i++)P[i]=rnd();const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(P,3));flakes=new THREE.Points(g,new THREE.ShaderMaterial({transparent:true,depthWrite:false,fog:false,uniforms:{...U,ph:{value:H}},vertexShader:`uniform float t,ph;varying float a;void main(){vec3 B=vec3(22.,16.,22.);vec3 p=position*B+vec3(t*.55+sin(t*.8+position.x*40.)*.25,-t*(.9+position.z*.5),t*.25+cos(t*.7+position.y*40.)*.25);p=mod(p-cameraPosition,B)-B*.5+cameraPosition;vec4 m=viewMatrix*vec4(p,1.);gl_Position=projectionMatrix*m;gl_PointSize=clamp(ph*.030/max(-m.z,.3),1.5,20.)*(.5+position.x*.8);a=smoothstep(.6,2.5,-m.z)*smoothstep(12.,7.,-m.z)*.85;if(abs(p.x)<2.4&&abs(p.z)<1.1&&p.y<1.75)a=0.;}`,fragmentShader:'varying float a;void main(){float d=length(gl_PointCoord-.5);gl_FragColor=vec4(vec3(.95,.97,1.),a*smoothstep(.5,.12,d));}'}));flakes.frustumCulled=false;S.add(flakes)}

/* ---------- light, reflections of the real surroundings, paint ---------- */
const carG=A.parts.pano.root.parent;
{carG.visible=false;A.blob.visible=false;if(flakes)flakes.visible=false;const fill=new THREE.Group(),pl=(w,d,x,y,z,k,c=0xfff4e6)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(w,d),new THREE.MeshBasicMaterial({color:col(c,k),side:THREE.DoubleSide,fog:false}));m.position.set(x,y,z);m.lookAt(0,0,0);fill.add(m)};
 if(F.night){pl(30,2.4,0,13,0,1.7,0xcfe0ff);pl(30,1.2,0,9,-9,1.5,0xffc890);pl(30,1.2,0,9,9,1.5,0xffc890)}else if(VID===4){pl(26,6,0,18,0,2.4);pl(26,2,0,8,16,1.2)}else{pl(26,4,0,20,0,VID===5?1.6:2.4);if(VID===5)pl(26,2.2,0,9,20,1.4,0xffd0c0)}
 S.add(fill);const hid=[];world.traverse(o=>{if(o.isMesh&&(o.userData.noenv||o.material.blending===THREE.AdditiveBlending)){o.visible=false;hid.push(o)}});world.position.y=-1;world.updateMatrixWorld(true);U.refl.value=new THREE.DataTexture(new Uint8Array([90,90,100,255]),1,1);U.refl.value.needsUpdate=true;const fg=S.fog;S.fog=null;S.environment=null;
 const amb=new THREE.HemisphereLight(0xffffff,0x888888,F.night?.12:.7);S.add(amb);const env=new THREE.PMREMGenerator(R).fromScene(S,.008,.1,400).texture;S.remove(amb,fill);S.fog=fg;S.environment=env;world.position.y=0;hid.forEach(o=>o.visible=true);carG.visible=true;A.blob.visible=true;if(flakes)flakes.visible=true}
key.position.copy(SUN).multiplyScalar(18);if(key.position.y<3)key.position.y=3;key.color.set(F.sunC);key.intensity=F.sunI;key.shadow.mapSize.set(4096,4096);key.shadow.radius=3;Object.assign(key.shadow.camera,{left:-9,right:9,top:9,bottom:-9,near:1,far:VID===1?26:40});key.shadow.camera.updateProjectionMatrix();
M.paint.color.set(F.paint[0]);M.paint.metalness=F.paint[1];A.blob.material.opacity=VID===5?.55:.8;
if(F.night){M.ledW.emissiveIntensity=4;M.ledR.emissiveIntensity=2.6;for(const z of[-.62,.62]){const l=new THREE.SpotLight(0xe6eeff,4.5,26,.42,.6,1.3);l.position.set(2.35,.75,z);l.target.position.set(12,-.6,z*1.3);S.add(l,l.target)}}
if(VID===4)S.add(new THREE.HemisphereLight(0xdfeacb,0x5a4a30,.75));
if(VID===5){M.ledW.emissiveIntensity=3;M.ledR.emissiveIntensity=2.2}
const cab=new THREE.PointLight(0xffe2c0,0,3.2,1.6);cab.position.set(-.35,1.42,0);S.add(cab);const bl=new THREE.PointLight(0xfff0dc,0,2.2,1.5);bl.position.set(-1.75,.9,0);S.add(bl);const el=new THREE.PointLight(0xfff0dc,0,2.6,1.5);el.position.set(1.75,1.35,-.35);S.add(el);

/* ---------- wheels: split into four turning pairs ---------- */
const spin=[];{const root=A.parts.wheels.root,ms=[];root.traverse(o=>o.isMesh&&ms.push(o));const wy=window.WHEEL.y;
 for(const m of ms){const g=m.geometry.index?m.geometry.toNonIndexed():m.geometry,p=g.attributes.position,names=Object.keys(g.attributes),box=[[],[]];for(let i=0;i<p.count;i+=3)box[(p.getX(i)+p.getX(i+1)+p.getX(i+2))/3>0?0:1].push(i,i+1,i+2);
  box.forEach((ix,k)=>{if(!ix.length)return;const G=new THREE.BufferGeometry(),cx=k?window.WHEEL.r:window.WHEEL.f;for(const n of names){const a=g.attributes[n],o=new Float32Array(ix.length*a.itemSize);ix.forEach((v,i)=>{for(let c=0;c<a.itemSize;c++)o[i*a.itemSize+c]=a.array[v*a.itemSize+c]});if(n==='position')for(let i=0;i<o.length;i+=3){o[i]-=cx;o[i+1]-=wy}G.setAttribute(n,new THREE.BufferAttribute(o,a.itemSize))}
   const q=new THREE.Mesh(G,m.material);q.castShadow=m.castShadow;q.receiveShadow=true;q.position.set(cx,wy,0).add(m.position);m.parent.add(q);spin.push(q)});m.visible=false;m.userData.hid=1}}

/* ---------- planar reflection ---------- */
const RT=F.wet?new THREE.WebGLRenderTarget(Math.round(W*.6),Math.round(H*.6),{type:THREE.HalfFloatType}):null,vc=new THREE.PerspectiveCamera();if(RT)U.refl.value=RT.texture;
function mirror(){vc.fov=cam.fov;vc.aspect=cam.aspect;vc.near=cam.near;vc.far=cam.far;vc.updateProjectionMatrix();const f=V(0,0,-1).applyQuaternion(cam.quaternion),u=V(0,1,0).applyQuaternion(cam.quaternion);vc.position.copy(cam.position);vc.position.y*=-1;f.y*=-1;u.y*=-1;vc.up.copy(u);vc.lookAt(vc.position.clone().add(f));vc.updateMatrixWorld(true);
 U.rm.value.set(.5,0,0,.5,0,.5,0,.5,0,0,.5,.5,0,0,0,1).multiply(vc.projectionMatrix).multiply(vc.matrixWorldInverse);
 ground.visible=false;A.blob.visible=false;R.setRenderTarget(RT);R.clear();R.render(S,vc);R.setRenderTarget(null);ground.visible=true;A.blob.visible=true}

/* ---------- frame ---------- */
const wob=(t,s)=>Math.sin(t*.9+s)*.5+Math.sin(t*1.63+s*2.1)*.3+Math.sin(t*2.7+s*3.7)*.12,up=V(0,1,0),pos=V(),tgt=V();
const inside=t=>F.near?ev(t,F.near[0]-.6,F.near[0]+1.4,F.near[1]-1.6,F.near[1]+.2):0;
function pose(t){eye(t,pos);tgt.set(tcb(2,0,t),tcb(2,1,t),tcb(2,2,t));const k=.026*(1-inside(t))*Math.min(1,pos.length()/6)+.002;pos.x+=wob(t,1)*k;pos.y+=wob(t,4)*k*.6;pos.z+=wob(t,7)*k}
window.setAt=t=>{const O={fl:0,fr:0,rl:0,rr:0,boot:0,bonnet:0,roof:0,...F.open(t)};for(const k in O)open[k]=openT[k]=O[k];const x=F.x(t);A.setE(x);A.applyLook(1e12);A.place();A.hinges(0);A.parts.wheels.mesh.forEach(m=>{if(m.userData.hid)m.visible=false});
 const off=F.off(t),mov=F.off(t+.01)-off;U.off.value=off;U.t.value=t;for(const f of scatter)f(off);for(const q of spin)q.rotation.z=-off/window.WHEEL.y;carG.position.y=mov*(.05*Math.sin(t*7.1)+.04*Math.sin(t*11.3))*.6;
 const ck=inside(t);M.glass.opacity=lerp(.36,.10,ck);cab.intensity=(F.night?.8:.55)*Math.max(ck,F.night?Math.max(O.fl,O.fr)*.7:0);bl.intensity=(F.night?1.6:2.4)*O.boot;el.intensity=(F.night?1.1:.7)*O.bonnet;R.toneMappingExposure=F.exp*lerp(1,F.night?1.05:1.22,ck);
 A.blob.position.y=.004;return[O,x,off]};
window.poseAt=t=>{pose(t);cam.position.copy(pos);const a=pos.clone(),d=tgt.clone().sub(pos);pose(Math.min(T,t+.25));const side=pos.clone().sub(a).dot(d.clone().cross(up).normalize())/.25;cam.up.set(0,1,0);cam.lookAt(a.clone().add(d));cam.rotateZ(-clamp(side*(VID===2?.030:.014),-.22,.22)*(1-inside(t))*(F.cyl?.5:1));
 cam.near=F.near&&t>F.near[0]-1&&t<F.near[1]+1?.03:.12;cam.far=330;cam.fov=tcb(3,0,t);cam.updateProjectionMatrix();cam.updateMatrixWorld(true);sky.position.set(cam.position.x,0,cam.position.z)};
window.renderAt=t=>{const[O,x,off]=setAt(t);R.shadowMap.autoUpdate=false;const sig=Object.values(O).join()+x+'|'+off;R.shadowMap.needsUpdate=sig!==window._sig;window._sig=sig;poseAt(t);if(RT)mirror();R.render(S,cam)};
window.grab=(t,q=.95)=>{renderAt(t);return R.domElement.toDataURL('image/jpeg',q)};
/* nearest car surface to the lens, in metres, for checking fly-throughs */
window.clearance=t=>{setAt(t);poseAt(t);S.updateMatrixWorld(true);const rc=new THREE.Raycaster();let m=9,w='';for(let i=0;i<60;i++){const y=1-2*(i+.5)/60,r=Math.sqrt(1-y*y),a=i*2.39996;rc.set(cam.position,V(Math.cos(a)*r,y,Math.sin(a)*r));rc.far=.6;const h=rc.intersectObjects(A.meshes.filter(o=>o.visible),false)[0];if(h&&h.distance<m){m=h.distance;w=h.object.material.name}}return[+m.toFixed(3),w]};
window.DUR=T;window.ready=true;
}
