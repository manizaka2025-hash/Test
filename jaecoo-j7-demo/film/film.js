// Deterministic one-take drone film. renderAt(t) draws the frame at t seconds.
{
const A=demo.api,{S,R,cam,M,key,open,openT}=A,DUR=85;
document.querySelectorAll('body>*:not(#stage):not(script)').forEach(e=>e.style.display='none');document.getElementById('stage').style.cssText='position:fixed;inset:0;width:100vw;height:100vh';
const W=innerWidth,H=innerHeight;R.setPixelRatio(1);R.setSize(W,H);cam.clearViewOffset();cam.aspect=W/H;
/* ---- golden-hour plateau ---- */
const SUN=V(.50,.33,-.76).normalize(),FOG=new THREE.Color(0xd9a88a);
const noise=`float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<6;i++){s+=a*n(p);p=p*2.03+7.1;a*=.5;}return s;}`;
const sky=new THREE.Mesh(new THREE.SphereGeometry(80,48,32),new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,fog:false,uniforms:{sun:{value:SUN}},vertexShader:'varying vec3 d;void main(){d=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:`varying vec3 d;uniform vec3 sun;${noise}
 float ridge(float a,float f,float s){return fbm(vec2(a*f+s,s*3.1));}
 void main(){vec3 v=normalize(d);float y=v.y,s=max(dot(v,sun),0.);vec3 c=mix(vec3(.93,.60,.40),vec3(.52,.55,.66),smoothstep(0.,.32,y));c=mix(c,vec3(.17,.27,.45),smoothstep(.22,.95,y));
 vec2 q=v.xz/(abs(y)+.12);float cl=smoothstep(.50,.78,fbm(q*.75+3.))*smoothstep(.02,.22,y);c=mix(c,mix(vec3(.98,.72,.55),vec3(1.,.90,.80),pow(s,3.)),cl*.55);
 c+=vec3(1.,.62,.30)*(pow(s,7.)*.32+pow(s,60.)*.5)+vec3(1.,.9,.7)*smoothstep(.9993,.9997,s)*4.;
 float a=atan(v.z,v.x);vec2 ci=vec2(cos(a),sin(a));
 float r1=.035+.10*fbm(ci*4.+2.),r2=.012+.085*fbm(ci*7.+9.),r3=.002+.05*fbm(ci*12.+17.);
 c=mix(c,vec3(.70,.52,.50)+.18*pow(s,3.),smoothstep(r1+.0015,r1-.0015,y));c=mix(c,vec3(.50,.36,.35)+.16*pow(s,3.),smoothstep(r2+.0012,r2-.0012,y));c=mix(c,vec3(.36,.25,.22)+.14*pow(s,3.),smoothstep(r3+.001,r3-.001,y));
 c=mix(c,vec3(.72,.47,.34),smoothstep(.03,-.004,y)*.55);gl_FragColor=vec4(pow(c,vec3(2.2)),1.);
 #include <encodings_fragment>
 }`}));sky.renderOrder=-10;S.add(sky);S.background=null;
/* ground with a road under the car */
const G_=new THREE.MeshStandardMaterial({roughness:.95,metalness:0,color:0xffffff});
G_.onBeforeCompile=sh=>{sh.vertexShader=sh.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 wp;').replace('#include <begin_vertex>','#include <begin_vertex>\nwp=(modelMatrix*vec4(position,1.)).xyz;');
 sh.fragmentShader=sh.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 wp;'+noise).replace('#include <color_fragment>',`
 vec2 p=wp.xz;float far=smoothstep(6.,45.,length(p));float a=fbm(p*.35),b=fbm(p*2.6),g=n(p*38.)*(1.-far);
 vec3 dirt=mix(vec3(.30,.175,.10),vec3(.50,.32,.20),a*.8+b*.3);dirt*=.82+.30*g;dirt*=1.-.35*smoothstep(.62,.75,fbm(p*1.4+5.));
 float e=abs(p.y)+.10*(fbm(p*1.7)-.5);float road=smoothstep(4.25,4.05,e);vec3 as=vec3(.060,.060,.063)*(.75+.45*b)+.030*g+.045*(n(p*170.)-.5)*(1.-smoothstep(1.,9.,length(wp-cameraPosition)));as*=1.-.25*smoothstep(.5,.75,fbm(p*vec2(.25,1.3)));
 float w=.055+.02*n(p*30.);float ln=smoothstep(.075,.06,abs(abs(p.y)-3.72))*step(.25,n(p*22.)+.45);float ds=smoothstep(.075,.06,abs(p.y+1.9))*step(.45,fract(p.x/6.));
 as=mix(as,vec3(.55,.53,.48),max(ln,ds)*.75);diffuseColor.rgb=mix(dirt,as,road);`)
 .replace('#include <dithering_fragment>',`#include <dithering_fragment>
 float fd=smoothstep(12.,74.,length(wp.xz));gl_FragColor.rgb=mix(gl_FragColor.rgb,vec3(.72,.47,.36),fd);`)};
const ground=new THREE.Mesh(new THREE.CircleGeometry(79,96),G_);ground.rotation.x=-PI/2;ground.position.y=-.002;ground.receiveShadow=true;S.add(ground);
/* scattered rocks for parallax */
{const g=new THREE.IcosahedronGeometry(1,1),q=g.attributes.position;for(let i=0;i<q.count;i++){const s=.75+.4*Math.abs(Math.sin(q.getX(i)*9.1+q.getY(i)*5.7+q.getZ(i)*7.3));q.setXYZ(i,q.getX(i)*s,q.getY(i)*s*.7,q.getZ(i)*s)}g.computeVertexNormals();
 let sd=7;const rnd=()=>(sd=(sd*16807)%2147483647)/2147483647;const m=new THREE.InstancedMesh(g,new THREE.MeshStandardMaterial({color:0x8a5f45,roughness:1,flatShading:true}),420),o=new THREE.Object3D();
 for(let i=0;i<420;i++){const a=rnd()*6.283,r=5.5+Math.pow(rnd(),1.5)*48;let x=Math.cos(a)*r*1.1,z=Math.sin(a)*r;if(Math.abs(z)<4.9)z=(z<0?-1:1)*(4.9+rnd()*6);const s=(.04+Math.pow(rnd(),5)*.75)*(1+r*.018);if(z<0&&Math.hypot(x,z)<17&&s>.22)z-=16;o.position.set(x,s*.15,z);o.rotation.set(rnd()*3,rnd()*6,rnd()*3);o.scale.setScalar(s);o.updateMatrix();m.setMatrixAt(i,o.matrix)}m.castShadow=true;m.receiveShadow=true;S.add(m)}
A.floor.visible=false;
/* reflections come from this sky, with one soft overhead fill */
{const e=new THREE.Scene(),s2=sky.clone();e.add(s2);const g=new THREE.Mesh(new THREE.CircleGeometry(60,40),new THREE.MeshBasicMaterial({color:0x5a4030}));g.rotation.x=-PI/2;g.position.y=-.6;e.add(g);
 const f=(w,d,x,y,z,k)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(w,d),new THREE.MeshBasicMaterial({color:new THREE.Color(1,.95,.88).multiplyScalar(k),side:THREE.DoubleSide}));m.position.set(x,y,z);m.lookAt(0,0,0);e.add(m)};f(26,5,0,20,0,3.2);f(26,3,0,10,-22,2.2);
 S.environment=new THREE.PMREMGenerator(R).fromScene(e,.01).texture}
key.position.copy(SUN).multiplyScalar(16);key.position.y+=1.5;key.color.set(0xffd2a0);key.intensity=2.5;key.shadow.mapSize.set(4096,4096);key.shadow.radius=3;key.shadow.camera.far=34;Object.assign(key.shadow.camera,{left:-7,right:7,top:7,bottom:-7});key.shadow.camera.updateProjectionMatrix();
R.toneMappingExposure=.98;M.paint.color.set('#2b4c60');M.paint.metalness=.6;
const cab=new THREE.PointLight(0xffe2c0,0,3.2,1.6);cab.position.set(-.35,1.42,0);S.add(cab);const bl=new THREE.PointLight(0xfff0dc,0,2.2,1.5);bl.position.set(-1.75,.90,0);S.add(bl);const el=new THREE.PointLight(0xfff0dc,0,2.6,1.5);el.position.set(1.75,1.35,-.35);S.add(el);

/* ---- timeline: [t, eye, look-at, fov] one continuous path ---- */
const K=[
 [0,  [19,9.0,-5],[0,1.2,0],40],
 [4,  [11.6,4.4,.6],[.2,1.0,0],40],
 [8,  [6.3,1.4,2.5],[1.0,.85,.1],42],
 [11, [4.75,.92,.35],[1.6,.78,0],46],
 [14, [4.0,.95,-2.2],[1.7,.75,-.5],46],
 [17, [2.1,1.1,-4.3],[.9,.78,-.7],50],
 [20, [-.7,1.2,-4.4],[-.25,.85,-.6],52],
 [23, [-3.6,1.45,-3.0],[-1.7,.95,-.3],48],
 [26, [-4.7,1.75,-.3],[-1.6,.95,0],48],
 [29, [-3.75,1.62,.45],[-1.2,.85,0],52],
 [32, [-3.9,3.0,.35],[-.9,1.3,0],52],
 [35, [-1.95,3.35,.08],[-.1,1.5,0],56],
 [37.5,[-.42,2.35,0],[.25,1.1,0],64],
 [39.5,[-.30,1.42,0],[.40,1.03,.02],72],
 [42, [-.22,1.22,-.02],[.34,1.00,.06],70],
 [45, [-.30,1.22,.22],[.36,1.00,.36],72],
 [47.6, [-.22,1.27,.12],[.0,1.10,.90],76],
 [50, [-.12,1.27,.0],[-1.1,.98,.04],80],
 [52.6, [-.22,1.27,-.10],[-.05,1.12,-.90],76],
 [55, [-.30,1.36,-.02],[.75,1.30,-.02],72],
 [57, [-.26,2.12,-.10],[1.2,1.15,-.02],64],
 [59.6, [1.0,2.75,-2.15],[1.5,.95,-.1],54],
 [62.6, [3.45,2.2,-1.0],[1.4,.8,0],48],
 [65.5, [7.6,3.0,-2.2],[.5,1.3,0],50],
 [69, [10.6,3.9,-8.6],[.35,1.9,0],55],
 [72.5, [2.6,3.9,-15.2],[.2,1.95,0],55],
 [76, [-4.2,2.9,-11.0],[0,1.5,0],50],
 [79.5, [2.4,1.45,-8.6],[.1,.95,0],44],
 [82, [6.6,1.9,-6.8],[.1,.95,0],42],
 [85, [10.2,3.7,-7.2],[0,1.25,0],42]];
function tcb(i,j,t){ // cubic Hermite in real time, so speed stays continuous
 const g=(k)=>Array.isArray(K[k][i])?K[k][i][j]:K[k][i];let k=0;while(k<K.length-2&&t>=K[k+1][0])k++;
 const v=q=>{if(q===0||q===K.length-1)return 0;const a=(g(q)-g(q-1))/(K[q][0]-K[q-1][0]),b=(g(q+1)-g(q))/(K[q+1][0]-K[q][0]),h0=K[q][0]-K[q-1][0],h1=K[q+1][0]-K[q][0];return (a*h1+b*h0)/(h0+h1)};
 const h=K[k+1][0]-K[k][0],u=clamp((t-K[k][0])/h),u2=u*u,u3=u2*u;return (2*u3-3*u2+1)*g(k)+(u3-2*u2+u)*h*v(k)+(-2*u3+3*u2)*g(k+1)+(u3-u2)*h*v(k+1)}
const ev=(t,a,b,c,d)=>smooth((t-a)/(b-a))*(1-smooth((t-c)/(d-c)));
const wob=(t,s)=>Math.sin(t*.9+s)*.5+Math.sin(t*1.63+s*2.1)*.3+Math.sin(t*2.7+s*3.7)*.12;
const up=V(0,1,0),pos=V(),tgt=V();
function pose(t){pos.set(tcb(1,0,t),tcb(1,1,t),tcb(1,2,t));tgt.set(tcb(2,0,t),tcb(2,1,t),tcb(2,2,t));
 const inside=ev(t,35,39,54,58),k=.028*(1-inside)+.003;pos.x+=wob(t,1)*k;pos.y+=wob(t,4)*k;pos.z+=wob(t,7)*k;}
window.renderAt=t=>{
 const O={boot:ev(t,23.5,27,31.5,34),roof:ev(t,31.5,35,58.6,61.6),fl:ev(t,14.2,17.6,24,27),bonnet:ev(t,55.8,59.4,63.6,65.6),fr:0,rr:0,rl:ev(t,16.2,19.6,25,28)};
 for(const k in O)open[k]=openT[k]=O[k];
 const x=ev(t,65,70.5,74,78.6);A.setE(x);A.applyLook(1e12);A.place();A.hinges(0);
 const cabk=ev(t,36,39.5,55.2,57.4);M.glass.opacity=lerp(.36,.10,cabk);cab.intensity=.55*cabk;R.toneMappingExposure=lerp(.98,1.22,cabk);
 bl.intensity=2.6*O.boot;el.intensity=.7*O.bonnet;
 const sig=Object.values(O).join()+x;R.shadowMap.autoUpdate=false;R.shadowMap.needsUpdate=sig!==window._sig;window._sig=sig;
 pose(t);cam.position.copy(pos);
 // gentle bank into turns, like a gimballed drone
 const a=pos.clone(),d=tgt.clone().sub(pos);pose(Math.min(DUR,t+.25));const vel=pos.clone().sub(a);const sidev=vel.dot(d.clone().cross(up).normalize())/.25;
 cam.up.set(0,1,0);cam.lookAt(a.clone().add(d));cam.rotateZ(-clamp(sidev*.016,-.07,.07)*(1-cabk));
 cam.near=t>36&&t<58?.03:.12;cam.far=170;cam.fov=tcb(3,0,t);cam.updateProjectionMatrix();sky.position.copy(cam.position).setY(0);
 R.render(S,cam)};
window.grab=(t,q=.95)=>{renderAt(t);return R.domElement.toDataURL('image/jpeg',q)};
window.DUR=DUR;window.ready=true;
}
