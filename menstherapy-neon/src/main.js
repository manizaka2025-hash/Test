import * as T from 'three'
import {SVGLoader} from 'three/examples/jsm/loaders/SVGLoader.js'
import * as S from './shaders.js'
import {film,DUR} from './film.js'
const W=1920,H=1080,NO=14,NR=22
let R,cam,main,grab,acc,scene={},slabs=[],rings=[],leafs=[],texts=[],dust,num,numT,b1,b2,b3,b4,brM,blM,tx={},quad,qs,qc,bgM,copyM,accM,outM
const shared={uCam:{value:new T.Vector3()},uT:{value:0}}
const hex=h=>new T.Vector3((h>>16&255)/255,(h>>8&255)/255,(h&255)/255)
const blend={transparent:true,premultipliedAlpha:true,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor,blendEquation:T.AddEquation}
function slabGeo(){const nc=14,nb=9,P=[],D=[],B=[],pos=[],idx=[];const ring=[]
  for(const [sx,sy,a0] of [[1,1,0],[-1,1,90],[-1,-1,180],[1,-1,270]])for(let i=0;i<=nc;i++){const a=(a0+90*i/nc)*Math.PI/180;ring.push([sx,sy,Math.cos(a),Math.sin(a)])}
  const n=ring.length,push=(s,d,b)=>{P.push(...s);D.push(...d);B.push(...b);pos.push(0,0,0);return pos.length/3-1}
  const cf=push([0,0],[0,0],[0,1]);const rows=[]
  for(let j=0;j<=nb;j++)for(const half of [0,1]){}
  const prof=[];for(let j=0;j<=nb;j++){const a=j/nb*Math.PI/2;prof.push([Math.sin(a),Math.cos(a)])}for(let j=0;j<=nb;j++){const a=j/nb*Math.PI/2;prof.push([Math.cos(a),-Math.sin(a)-(j==0?1e-4:0)])}
  for(const b of prof)rows.push(ring.map(r=>push([r[0],r[1]],[r[2],r[3]],b)))
  const cb=push([0,0],[0,0],[0,-1])
  for(let i=0;i<n;i++){const k=(i+1)%n;idx.push(cf,rows[0][i],rows[0][k]);for(let j=0;j<rows.length-1;j++)idx.push(rows[j][i],rows[j+1][i],rows[j+1][k],rows[j][i],rows[j+1][k],rows[j][k]);const l=rows.at(-1);idx.push(cb,l[k],l[i])}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('aSign',new T.Float32BufferAttribute(P,2));g.setAttribute('aDir',new T.Float32BufferAttribute(D,2));g.setAttribute('aBev',new T.Float32BufferAttribute(B,2));g.setIndex(idx);return g}
const lod=s=>s.replaceAll('texture2DLodEXT','textureLod')
export async function init(){
  R=new T.WebGLRenderer({antialias:false,preserveDrawingBuffer:true});R.setPixelRatio(1);R.setSize(W,H);R.autoClear=false;R.outputColorSpace=T.LinearSRGBColorSpace;document.body.appendChild(R.domElement)
  cam=new T.PerspectiveCamera(30,W/H,1,200)
  main=new T.WebGLRenderTarget(W,H,{samples:4,depthBuffer:true,type:T.HalfFloatType});grab=new T.WebGLRenderTarget(W/2,H/2,{generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter,depthBuffer:false,type:T.HalfFloatType})
  acc=new T.WebGLRenderTarget(W,H,{type:T.HalfFloatType,depthBuffer:false});[b1,b2]=[0,1].map(()=>new T.WebGLRenderTarget(W/4,H/4,{type:T.HalfFloatType,depthBuffer:false}));[b3,b4]=[0,1].map(()=>new T.WebGLRenderTarget(W/16,H/16,{type:T.HalfFloatType,depthBuffer:false}))
  const L=new T.TextureLoader();await Promise.all(Object.entries(window.TEX).map(async([k,u])=>{const t=await L.loadAsync(u);t.colorSpace=T.NoColorSpace;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.anisotropy=8;t.premultiplyAlpha=true;tx[k]=t}))
  tx.none=new T.DataTexture(new Uint8Array(4),1,1);tx.none.needsUpdate=true
  quad=new T.Mesh(new T.PlaneGeometry(2,2));quad.frustumCulled=false;qs=new T.Scene();qs.add(quad);qc=new T.OrthographicCamera(-1,1,1,-1,0,1)
  const m=(f,u,o={})=>new T.ShaderMaterial({vertexShader:S.quadV,fragmentShader:f,uniforms:u,depthTest:false,depthWrite:false,...o})
  bgM=m(S.bgF,{uK:{value:0},uL:{value:0},uT:shared.uT,uBeam:{value:1},uGrid:{value:0},uPool:{value:new T.Vector4()},uPan:{value:new T.Vector2()}})
  copyM=m(S.copyF,{uM:{value:main.texture}});accM=m(S.accF,{uM:{value:main.texture},uK:{value:1}},{...blend,blendDst:T.OneFactor});outM=m(S.outF,{uM:{value:acc.texture},uB1:{value:b1.texture},uB2:{value:b3.texture},uFl:{value:0},uBl:{value:1},uFc:{value:0}});brM=m(S.brightF,{uM:{value:acc.texture}});blM=m(S.blurF,{uM:{value:null},uD:{value:new T.Vector2()}})
  const sg=slabGeo()
  for(let i=0;i<NO;i++){const u={...shared,uS:{value:new T.Vector4()},uBev:{value:.1},uEdge:{value:1},uEa:{value:0},uO:{value:1},uGlow:{value:0},uFrost:{value:4},uCA:{value:0},uCB:{value:0},uTop:{value:0},uBot:{value:0},uGlowC:{value:0},uTint:{value:new T.Vector2()},uG:{value:grab.texture},uTA:{value:tx.none},uTB:{value:tx.none},uRA:{value:new T.Vector4(1,1,0,0)},uRB:{value:new T.Vector4(1,1,0,0)},uSh:{value:new T.Vector2()}}
    slabs.push(mk(sg,new T.ShaderMaterial({vertexShader:S.slabV,fragmentShader:S.slabF,uniforms:u,...blend})))}
  const svg=new SVGLoader().parse(window.LOGO),fillOf=p=>(p.userData.style.fill||'').toLowerCase(),paths=svg.paths.filter(p=>{const b=new T.Box2();p.subPaths.forEach(q=>q.getPoints().forEach(v=>b.expandByPoint(v)));return b.min.x>858&&b.max.x<939})
  for(const col of ['#fff','#f47920']){const lg=new T.ExtrudeGeometry(paths.filter(p=>fillOf(p)==col).flatMap(p=>SVGLoader.createShapes(p)),{depth:5,bevelEnabled:true,bevelThickness:.7,bevelSize:.22,bevelOffset:-.2,bevelSegments:3,curveSegments:20});lg.translate(-898.4,-38.6,-2.5);lg.scale(1/38,-1/38,1/38)
    const i=lg.attributes.position;for(let k=0;k<i.count;k+=3){const x=[0,1,2].map(q=>i.getComponent(k+1,q));for(const q of [0,1,2]){i.setComponent(k+1,q,i.getComponent(k+2,q));i.setComponent(k+2,q,x[q])}}lg.computeVertexNormals()
    leafs.push(mk(lg,new T.ShaderMaterial({vertexShader:S.solidV,fragmentShader:S.solidF,uniforms:{...shared,uTop:{value:0},uBot:{value:0},uRim:{value:0},uHot:{value:0},uO:{value:1}},...blend})))}
  const pg=new T.PlaneGeometry(2,2);for(let i=0;i<NR;i++)rings.push(mk(pg,new T.ShaderMaterial({vertexShader:S.ringV,fragmentShader:S.ringF,uniforms:Object.fromEntries('uX uR uWd uG uO uA0 uKp uArc uFa uC uFt uFb'.split(' ').map(k=>[k,{value:0}])),...blend,side:T.DoubleSide,depthTest:false,depthWrite:false})))
  {let sd=7;const rnd=()=>(sd=(sd*16807)%2147483647)/2147483647,n=420,P=[],Q=[];for(let i=0;i<n;i++){P.push((rnd()-.5)*46,(rnd()-.5)*28,-16+rnd()*28);Q.push(.12+rnd()*.35,.2+rnd()*.7,rnd()*6,.022+.075*rnd()**4)}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('aS',new T.Float32BufferAttribute(Q,4));dust=new T.Points(g,new T.ShaderMaterial({vertexShader:S.dustV,fragmentShader:S.dustF,uniforms:{uT:shared.uT,uPx:{value:H/2/Math.tan(15*Math.PI/180)},uSp:{value:1},uC:{value:0},uO:{value:1}},...blend,depthTest:false,depthWrite:false}));dust.frustumCulled=false;const s=new T.Scene();s.add(dust);dust.userData.s=s}
  await Promise.all(['300 34px K'].map(f=>document.fonts.load(f,'0123')));num=document.createElement('canvas');num.width=1640;num.height=1440;numT=new T.CanvasTexture(num);numT.colorSpace=T.NoColorSpace;numT.premultiplyAlpha=true;numT.generateMipmaps=true;numT.minFilter=T.LinearMipmapLinearFilter;tx.num=numT
  for(let i=0;i<12;i++)texts.push(new T.ShaderMaterial({vertexShader:S.txtV,fragmentShader:S.txtF,uniforms:{uM:{value:tx.none},uP:{value:0},uW:{value:.7},uO:{value:1},uRc:{value:new T.Vector4()}},depthTest:false,depthWrite:false,...blend}))
}
function mk(g,m){const o=new T.Mesh(g,m);o.frustumCulled=false;o.matrixAutoUpdate=false;const s=new T.Scene();s.add(o);s.matrixWorldAutoUpdate=false;o.userData.s=s;return o}
const ps=(mat,rt)=>{quad.material=mat;R.setRenderTarget(rt);R.render(qs,qc)}
const mat4=(o,parent)=>{const m=new T.Matrix4().compose(new T.Vector3(...o.p),new T.Quaternion().setFromEuler(new T.Euler(...(o.q||[0,0,0]),'YXZ')),new T.Vector3(1,1,1).multiplyScalar(o.s??1));return parent?parent.clone().multiply(m):m}
function draw(t,lens){const f=film(t);shared.uT.value=t
  const cp=new T.Vector3(...f.cam.p),tg=new T.Vector3(...f.cam.t);cam.fov=f.cam.fov||30;cam.up.set(Math.sin(f.cam.roll||0),Math.cos(f.cam.roll||0),0);cam.position.copy(cp);cam.lookAt(tg);cam.updateMatrixWorld()
  if(lens){const r=new T.Vector3().setFromMatrixColumn(cam.matrixWorld,0),u=new T.Vector3().setFromMatrixColumn(cam.matrixWorld,1),a=f.cam.ap??.07;cp.addScaledVector(r,lens[0]*a).addScaledVector(u,lens[1]*a);cam.position.copy(cp);cam.lookAt(tg);cam.updateMatrixWorld()}
  cam.updateProjectionMatrix();shared.uCam.value.copy(cp)
  const list=[];const named={}
  f.slabs.forEach((o,i)=>{if(o.o<=0)return;const m=slabs[i],u=m.material.uniforms;const M=mat4(o,o.in&&named[o.in]);named[o.id]=M;m.matrixWorld.copy(M);m.matrix.copy(M)
    u.uS.value.set(o.w,o.h,o.r,o.d??.24);u.uBev.value=o.bev??.1;u.uEdge.value=o.edge??1;u.uEa.value=o.ea??0;u.uO.value=o.o??1;u.uGlow.value=o.glow??0;u.uFrost.value=o.frost??4.2;u.uTop.value=hex(o.top??0x33180a);u.uBot.value=hex(o.bot??0x100704);if(o.mix){u.uTop.value.lerp(hex(o.mix[0]),o.mix[2]);u.uBot.value.lerp(hex(o.mix[1]),o.mix[2])}u.uGlowC.value=hex(o.gc??0xff8a3a);u.uTint.value.set(...(o.tint??[.72,.55]));u.uSh.value.set(...(o.sh??[9,0]))
    for(const [k,c] of [['A',o.a],['B',o.b]]){u['uC'+k].value=c?c[1]:0;if(c){u['uT'+k].value=tx[c[0]];const im=tx[c[0]].image,s=(c[2]??1)/200;u['uR'+k].value.set(im.width*s,im.height*s,c[3]??0,c[4]??0)}}
    list.push([m,o,M])})
  f.leafs.forEach((o,i)=>{if(o.o<=0)return;const m=leafs[i],u=m.material.uniforms,M=mat4(o,o.in&&named[o.in]);m.matrixWorld.copy(M);u.uTop.value=hex(o.top);u.uBot.value=hex(o.bot);u.uO.value=o.o??1;u.uRim.value=hex(o.rim??0xffb066);u.uHot.value=o.hot??0;list.push([m,o,M])})
  f.rings.forEach((o,i)=>{if(o.o<=0||o.R<=0)return;const m=rings[i],u=m.material.uniforms,M=mat4(o,o.in&&named[o.in]);m.matrixWorld.copy(M);u.uR.value=o.R;u.uWd.value=o.w??.03;u.uG.value=o.g??.22;u.uX.value=o.R+(o.g??.22)*14+.3;u.uO.value=o.o??1;u.uA0.value=o.a0??0;u.uKp.value=o.k??1;u.uArc.value=o.arc??1;u.uFa.value=o.fa??0;u.uC.value=hex(o.c??0xff8a3a);u.uFt.value=hex(o.ft??0xffc794);u.uFb.value=hex(o.fb??0x52230a);list.push([m,o,M])})
  const key=([,o,M])=>{const v=new T.Vector3().setFromMatrixPosition(M).applyMatrix4(cam.matrixWorldInverse);return -v.z-(o.z??0)};list.sort((a,b)=>key(b)-key(a))
  const b=f.bg,bu=bgM.uniforms;bu.uK.value=b.k;bu.uL.value=b.l;bu.uBeam.value=b.beam;bu.uGrid.value=b.grid;bu.uPool.value.set(...b.pool);bu.uPan.value.set(...b.pan)
  if(f.dyn){const x=num.getContext('2d');x.setTransform(2,0,0,2,0,0);x.clearRect(0,0,820,720);f.dyn(x);numT.needsUpdate=true}
  R.setRenderTarget(main);R.clear();ps(bgM,main)
  dust.material.uniforms.uC.value=b.l;dust.material.uniforms.uO.value=b.dust;let dd=false;const dr=()=>{R.setRenderTarget(main);R.render(dust.userData.s,cam);dd=true}
  for(const [m,o,M] of list){const isS=slabs.includes(m);if(!dd&&key([m,o,M])<20)dr();if(isS)ps(copyM,grab);R.setRenderTarget(main);m.material.depthTest=!!o.leaf;m.material.depthWrite=!!o.leaf;if(o.leaf)R.clearDepth();R.render(m.userData.s,cam)}if(!dd)dr()
  f.texts.forEach((o,i)=>{if(!(o.p>0)||o.o<=0)return;const m=texts[i],im=tx[o.id].image;let k=o.k??1,X=(o.x??960),Y=o.y;if(o.at){const c=new T.Vector3(...o.at),z=-c.clone().applyMatrix4(cam.matrixWorldInverse).z;c.project(cam);X=(c.x*.5+.5)*W;Y=(.5-c.y*.5)*H;k*=H/2/Math.tan(cam.fov*Math.PI/360)/z/100}m.uniforms.uM.value=tx[o.id];m.uniforms.uP.value=o.p;m.uniforms.uW.value=o.w??.7;m.uniforms.uO.value=o.o??1;m.uniforms.uRc.value.set(X/W*2-1,1-2*Y/H,im.width/2*k/W,im.height/2*k/H);ps(m,main)})
}
const halton=(i,b)=>{let f=1,r=0;while(i>0){f/=b;r+=f*(i%b);i=Math.floor(i/b)}return r}
export function seek(t,n=1){ // n sub-frames give real shutter blur and lens blur together
  R.setRenderTarget(acc);R.setClearColor(0,1);R.clear();accM.uniforms.uK.value=1/n
  for(let i=0;i<n;i++){const a=halton(i+1,3)*6.283,r=Math.sqrt(halton(i+1,2));draw(t+(n>1?((i+.5)/n-.5)*.5/60:0),n>1?[Math.cos(a)*r,Math.sin(a)*r]:null);ps(accM,acc)}
  ps(Object.assign(brM),b1);const bl=(a,b,w,h,k)=>{blM.uniforms.uM.value=a.texture;blM.uniforms.uD.value.set(k/w,0);ps(blM,b);blM.uniforms.uM.value=b.texture;blM.uniforms.uD.value.set(0,k/h);ps(blM,a)};bl(b1,b2,W/4,H/4,1);blM.uniforms.uM.value=b1.texture;blM.uniforms.uD.value.set(0,0);ps(blM,b3);bl(b3,b4,W/16,H/16,1.3)
  const F_=film(t),fl=F_.flash||0;outM.uniforms.uBl.value=F_.bloom??1;outM.uniforms.uFl.value=fl;outM.uniforms.uFc.value=hex(0xffc794);ps(outM,null);R.getContext().finish()}
window.initFilm=init;window.seek=seek;window.F={dur:DUR}
