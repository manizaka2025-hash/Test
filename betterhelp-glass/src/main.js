import * as T from 'three'
import {SVGLoader} from 'three/examples/jsm/loaders/SVGLoader.js'
import * as S from './shaders.js'
import {film,DUR} from './film.js'
const W=1080,H=1920,NO=S.N_OCC
let R,cam,main,grab,acc,scene={},slabs=[],beads=[],leafs=[],texts=[],tx={},quad,qs,qc,bgM,copyM,accM,outM
const shared={uCam:{value:new T.Vector3()},uLight:{value:new T.Vector3(-.42,.8,1)},uT:{value:0},uOI:{value:[...Array(NO)].map(()=>new T.Matrix4())},uOS:{value:[...Array(NO)].map(()=>new T.Vector4())},uOA:{value:Array(NO).fill(0)}}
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
  main=new T.WebGLRenderTarget(W,H,{samples:4,depthBuffer:true});grab=new T.WebGLRenderTarget(W/2,H/2,{generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter,depthBuffer:false})
  acc=new T.WebGLRenderTarget(W,H,{type:T.HalfFloatType,depthBuffer:false})
  const L=new T.TextureLoader();await Promise.all(Object.entries(window.TEX).map(async([k,u])=>{const t=await L.loadAsync(u);t.colorSpace=T.NoColorSpace;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.anisotropy=8;t.premultiplyAlpha=true;tx[k]=t}))
  tx.none=new T.DataTexture(new Uint8Array(4),1,1);tx.none.needsUpdate=true
  quad=new T.Mesh(new T.PlaneGeometry(2,2));quad.frustumCulled=false;qs=new T.Scene();qs.add(quad);qc=new T.OrthographicCamera(-1,1,1,-1,0,1)
  const m=(f,u,o={})=>new T.ShaderMaterial({vertexShader:S.quadV,fragmentShader:f,uniforms:u,depthTest:false,depthWrite:false,...o})
  bgM=m(S.bgF,{uA:{value:0},uB:{value:0},uC:{value:0},uD:{value:0},uT:shared.uT,uFold:{value:1},uAsp:{value:W/H},uPan:{value:new T.Vector2()}})
  copyM=m(S.copyF,{uM:{value:main.texture}});accM=m(S.accF,{uM:{value:main.texture},uK:{value:1}},{...blend,blendDst:T.OneFactor});outM=m(S.copyF,{uM:{value:acc.texture}})
  const sg=slabGeo()
  for(let i=0;i<NO;i++){const u={...shared,uS:{value:new T.Vector4()},uBev:{value:.1},uSelf:{value:i},uO:{value:1},uGlow:{value:0},uFrost:{value:4},uCA:{value:0},uCB:{value:0},uTop:{value:0},uBot:{value:0},uGlowC:{value:0},uTint:{value:new T.Vector2()},uG:{value:grab.texture},uTA:{value:tx.none},uTB:{value:tx.none},uRA:{value:new T.Vector4(1,1,0,0)},uRB:{value:new T.Vector4(1,1,0,0)},uSh:{value:new T.Vector2()}}
    slabs.push(mk(sg,new T.ShaderMaterial({vertexShader:S.slabV,fragmentShader:lod(S.slabF),uniforms:u,...blend})))}
  const svg=new SVGLoader().parse(window.ICON),shapes=svg.paths.flatMap(p=>SVGLoader.createShapes(p));const lg=new T.ExtrudeGeometry(shapes,{depth:3.2,bevelEnabled:true,bevelThickness:.7,bevelSize:.32,bevelOffset:-.3,bevelSegments:4,curveSegments:16});lg.computeBoundingBox();const c=lg.boundingBox.getCenter(new T.Vector3());lg.translate(-c.x,-c.y,-c.z);lg.scale(1/33,-1/33,1/33)
  {const i=lg.attributes.position,nn=lg.attributes.normal;for(let k=0;k<i.count;k+=3)for(const a of [i,nn]){const x=[0,1,2].map(q=>a.getComponent(k+1,q));for(const q of [0,1,2]){a.setComponent(k+1,q,a.getComponent(k+2,q));a.setComponent(k+2,q,x[q])}}lg.computeVertexNormals()}
  for(let i=0;i<2;i++)leafs.push(mk(lg,new T.ShaderMaterial({vertexShader:S.solidV,fragmentShader:S.solidF,uniforms:{...shared,uTop:{value:0},uBot:{value:0},uSelf:{value:-1},uO:{value:1}},...blend})))
  beads.push(mk(new T.SphereGeometry(1,64,48),new T.ShaderMaterial({vertexShader:S.solidV,fragmentShader:lod(S.beadF),uniforms:{...shared,uG:{value:grab.texture},uC2:{value:new T.Vector2()},uR2:{value:new T.Vector2()},uO:{value:1},uTint:{value:0}},...blend})))
  for(let i=0;i<4;i++)texts.push(new T.ShaderMaterial({vertexShader:S.txtV,fragmentShader:S.txtF,uniforms:{uM:{value:tx.none},uP:{value:0},uO:{value:1},uL:{value:1},uR:{value:new T.Vector4()}},depthTest:false,depthWrite:false,...blend}))
}
function mk(g,m){const o=new T.Mesh(g,m);o.frustumCulled=false;o.matrixAutoUpdate=false;const s=new T.Scene();s.add(o);s.matrixWorldAutoUpdate=false;o.userData.s=s;return o}
const ps=(mat,rt)=>{quad.material=mat;R.setRenderTarget(rt);R.render(qs,qc)}
const mat4=(o,parent)=>{const m=new T.Matrix4().compose(new T.Vector3(...o.p),new T.Quaternion().setFromEuler(new T.Euler(...(o.q||[0,0,0]),'YXZ')),new T.Vector3(1,1,1).multiplyScalar(o.s??1));return parent?parent.clone().multiply(m):m}
function draw(t,lens){const f=film(t);shared.uT.value=t
  const cp=new T.Vector3(...f.cam.p),tg=new T.Vector3(...f.cam.t);cam.fov=f.cam.fov||30;cam.up.set(Math.sin(f.cam.roll||0),Math.cos(f.cam.roll||0),0);cam.position.copy(cp);cam.lookAt(tg);cam.updateMatrixWorld()
  if(lens){const r=new T.Vector3().setFromMatrixColumn(cam.matrixWorld,0),u=new T.Vector3().setFromMatrixColumn(cam.matrixWorld,1),a=f.cam.ap??.12;cp.addScaledVector(r,lens[0]*a).addScaledVector(u,lens[1]*a);cam.position.copy(cp);cam.lookAt(tg);cam.updateMatrixWorld()}
  cam.updateProjectionMatrix();shared.uCam.value.copy(cp)
  const list=[];const named={}
  f.slabs.forEach((o,i)=>{if(o.o<=0)return;const m=slabs[i],u=m.material.uniforms;const M=mat4(o,o.in&&named[o.in]);named[o.id]=M;m.matrixWorld.copy(M);m.matrix.copy(M)
    u.uS.value.set(o.w,o.h,o.r,o.d??.36);u.uBev.value=o.bev??.13;u.uO.value=o.o??1;u.uGlow.value=o.glow??0;u.uFrost.value=o.frost??4.2;u.uTop.value=hex(o.top??0xffffff);u.uBot.value=hex(o.bot??0xffffff);if(o.mix){u.uTop.value.lerp(hex(o.mix[0]),o.mix[2]);u.uBot.value.lerp(hex(o.mix[1]),o.mix[2])}u.uGlowC.value=hex(o.gc??0xfbe572);u.uTint.value.set(...(o.tint??[.92,.62]));u.uSh.value.set(...(o.sh??[9,0]))
    for(const [k,c] of [['A',o.a],['B',o.b]]){u['uC'+k].value=c?c[1]:0;if(c){u['uT'+k].value=tx[c[0]];const im=tx[c[0]].image,s=(c[2]??1)/200;u['uR'+k].value.set(im.width*s,im.height*s,c[3]??0,c[4]??0)}}
    list.push([m,o,M])})
  for(let i=0;i<NO;i++){const o=f.slabs[i];const on=o&&o.o!==0&&!(o.o<=0);shared.uOA.value[i]=on?(o.o??1)*(o.cast??1):0;if(on){shared.uOI.value[i].copy(named[o.id]).invert();shared.uOS.value[i].set(o.w,o.h,o.r,1)}}
  f.leafs.forEach((o,i)=>{if(o.o<=0)return;const m=leafs[i],u=m.material.uniforms,M=mat4(o,o.in&&named[o.in]);m.matrixWorld.copy(M);u.uTop.value=hex(o.top);u.uBot.value=hex(o.bot);u.uO.value=o.o??1;u.uSelf.value=f.slabs.findIndex(s=>s.id==o.in);list.push([m,o,M])})
  if(f.bead&&f.bead.o>0){const o=f.bead,m=beads[0],u=m.material.uniforms,M=mat4(o,o.in&&named[o.in]);m.matrixWorld.copy(M);const c=new T.Vector3().setFromMatrixPosition(M),v=c.clone().applyMatrix4(cam.matrixWorldInverse),n=c.clone().project(cam);u.uC2.value.set(n.x*.5+.5,n.y*.5+.5);const r=(o.s??1)*new T.Vector3().setFromMatrixColumn(M,0).length()/(o.s??1)/(-v.z*Math.tan(cam.fov*Math.PI/360))*.5;u.uR2.value.set(r*H/W,r);u.uO.value=o.o;u.uTint.value=hex(o.tint??0xfff3b0);list.push([m,o,M])}
  const key=([,o,M])=>{const v=new T.Vector3().setFromMatrixPosition(M).applyMatrix4(cam.matrixWorldInverse);return -v.z-(o.z??0)};list.sort((a,b)=>key(b)-key(a))
  const b=f.bg;bgM.uniforms.uA.value=b.c[0];bgM.uniforms.uB.value=b.c[1];bgM.uniforms.uC.value=b.c[2];bgM.uniforms.uD.value=b.c[3];bgM.uniforms.uFold.value=b.fold;bgM.uniforms.uPan.value.set(...b.pan)
  R.setRenderTarget(main);R.clear();ps(bgM,main)
  let pack=0;for(const [m,o] of list){if(!o.leaf){ps(copyM,grab)}m.material.depthTest=!!o.leaf||m===beads[0];m.material.depthWrite=(o.o??1)>.99;m.material.depthTest=false;if(o.leaf){m.material.depthTest=true;R.setRenderTarget(main);R.clearDepth()}R.setRenderTarget(main);R.render(m.userData.s,cam)}
  f.texts.forEach((o,i)=>{if(!(o.p>0)||o.o<=0)return;const m=texts[i],im=tx[o.id].image,k=o.k??1;m.uniforms.uM.value=tx[o.id];m.uniforms.uP.value=o.p;m.uniforms.uO.value=o.o??1;m.uniforms.uL.value=o.id=='wm'?0:1;m.uniforms.uR.value.set(0,1-2*o.y/H,im.width/2*k/W,im.height/2*k/H);ps(m,main)})
}
const halton=(i,b)=>{let f=1,r=0;while(i>0){f/=b;r+=f*(i%b);i=Math.floor(i/b)}return r}
export function seek(t,n=1){ // n sub-frames give real shutter blur and lens blur together
  R.setRenderTarget(acc);R.setClearColor(0,1);R.clear();accM.uniforms.uK.value=1/n
  for(let i=0;i<n;i++){const a=halton(i+1,3)*6.283,r=Math.sqrt(halton(i+1,2));draw(t+(n>1?((i+.5)/n-.5)*.5/60:0),n>1?[Math.cos(a)*r,Math.sin(a)*r]:null);ps(accM,acc)}
  ps(outM,null);R.getContext().finish()}
window.initFilm=init;window.seek=seek;window.F={dur:DUR}
