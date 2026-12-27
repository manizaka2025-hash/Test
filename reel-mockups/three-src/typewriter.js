/* A working typewriter, modelled in code. The view rides with the paper, so the machine slides past one step per key. */
import * as K from './kit.js';const{THREE,M,mesh,grp,RB,cy,sp,to,ext}=K;const PI=Math.PI,YT=-1,V=(x,y,z)=>new THREE.Vector3(x,y,z);
const INK='#1A1512',RED='#C32A1C',BODY='#1F7F78',DK='#15302F',S={};
const PW=6.7,SU=7.4,SD=1.5,PX=230,TH=.36,R=.88;
const ch=b=>{let r=null;for(const h of TW.hits)if(h[0]<=b+1e-6)r=h;else break;return r};
const colX=(l,j)=>(l.k=='art'?-(l.t.length*l.p)/2:-2.42)+(j+.5)*l.p;
const cap=p=>p*1.2;
// where the machine is (x) and how far the sheet has rolled, at beat b
const lineAt=b=>{let i=0;TW.L.forEach((l,k)=>{if(b>=l.b-lead(k))i=k});return i};
const lead=k=>k==0?9:TW.L[k].k=='art'?(TW.L[k-1].k=='art'?.03:.42):TW.L[k].k=='slam'?.12:.42;
const roll=b=>{const i=lineAt(b);if(!i)return 0;const l=TW.L[i],pr=TW.L[i-1].y,p=P(b,l.b-lead(i),lead(i)*.72);return lerp(pr,l.y,l.k=='art'&&TW.L[i-1].k=='art'?p:io(p))};
const machX=b=>{const i=lineAt(b),l=TW.L[i];if(l.k=='slam')return 0;const n=l.t.length,j=l.dt?clamp((b-l.b)/l.dt,-1,n-1):0,f=Math.floor(j),e=clamp((j-f)*4-.6),x=b<l.b?colX(l,0):colX(l,Math.min(n-1,f))+l.p*(f<n-1?e:0);if(b>=l.b||!i)return x;const o=TW.L[i-1];return lerp(o.k=='slam'?0:colX(o,o.t.length-1),x,io(P(b,l.b-lead(i),lead(i)*.8)))};
const keyRows=['1234567890','QWERTYUIOP',"ASDFGHJKL'",'@ZXCVBNM._'];
const find=c=>{c=c.toUpperCase();for(let r=0;r<4;r++){const k=keyRows[r].indexOf(c);if(k>=0)return[r,k]}return[2,4]};
const lab=c=>{const e=document.createElement('canvas');e.width=e.height=128;const x=e.getContext('2d');x.fillStyle='#F3E9D2';x.fillRect(0,0,128,128);x.fillStyle=INK;x.font='76px Elite';x.textAlign='center';x.textBaseline='middle';x.fillText(c,64,72);const t=new THREE.CanvasTexture(e);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return new THREE.MeshPhysicalMaterial({map:t,roughness:.3,clearcoat:1})};
const build=()=>{const k=K.setup();Object.assign(S,k);S.s.environmentIntensity=.36;S.l.intensity=1.55;S.l.color.set('#FFEBD0');S.l.position.set(-6,9,9);
 S.pc=document.createElement('canvas');S.pc.width=PW*PX;S.pc.height=(SU+SD)*PX;S.pt=new THREE.CanvasTexture(S.pc);S.pt.colorSpace=THREE.SRGBColorSpace;S.pt.anisotropy=8;S.pt.generateMipmaps=true;
 S.fib=document.createElement('canvas');S.fib.width=S.pc.width;S.fib.height=1024;{const x=S.fib.getContext('2d'),d=x.createImageData(S.fib.width,1024);let s=5;for(let i=0;i<d.data.length;i+=4){s=(s*16807)%2147483647;const n=s/2147483647;d.data[i]=d.data[i+1]=n>.5?255:70;d.data[i+2]=n>.5?240:30;d.data[i+3]=n>.5?n*26:n*30}x.putImageData(d,0,0);for(let i=0;i<500;i++){x.strokeStyle=rnd(i)>.5?'rgba(110,80,45,.13)':'rgba(255,255,255,.3)';x.lineWidth=1.2;const X=rnd(i+3)*S.fib.width,Y=rnd(i+9)*1024,a=rnd(i+5)*6;x.beginPath();x.moveTo(X,Y);x.quadraticCurveTo(X+Math.cos(a)*14,Y+Math.sin(a)*14,X+Math.cos(a+.8)*28,Y+Math.sin(a+.8)*28);x.stroke()}}
 const N=90,g=new THREE.PlaneGeometry(PW,1,1,N),q=g.attributes.position,uv=g.attributes.uv;for(let i=0;i<=N;i++){const s=lerp(SU,-SD,i/N),t=clamp(s/R,-1.6,TH),ex=Math.max(0,s-TH*R);const y=YT+Math.sin(t)*R+ex*Math.cos(TH),z=-R+Math.cos(t)*(R+.012)-ex*Math.sin(TH)+ex*ex*.012;for(const j of[0,1]){q.setXYZ(i*2+j,(j-.5)*PW,y,z);uv.setXY(i*2+j,j,1-i/N)}}g.computeVertexNormals();
 S.paper=mesh(g,new THREE.MeshStandardMaterial({map:S.pt,roughness:.88,side:THREE.DoubleSide,envMapIntensity:.5}));S.s.add(S.paper);
 // carriage
 const car=grp(mesh(cy(R-.01,R-.01,7.6,64),M('#1B1A1D','matte'),0,YT,-R,0,0,PI/2));for(const u of[-1,1]){const kn=grp(mesh(cy(.62,.62,.42,28),M('#141316'),0,0,0,0,0,PI/2));for(let i=0;i<20;i++)kn.add(mesh(RB(.4,.08,.08,.02),M('#26242A'),0,Math.cos(i*.314)*.62,Math.sin(i*.314)*.62));kn.position.set(u*4.15,YT,-R);car.add(kn);S['kn'+u]=kn}S.s.add(car);S.car=car;
 // machine
 const m=S.m=grp();S.s.add(m);const en=new THREE.MeshPhysicalMaterial({color:BODY,roughness:.3,clearcoat:1,clearcoatRoughness:.12});S.en=en;
 m.add(mesh(RB(13,.34,1.0,.12),en,0,YT-1.0,.55),mesh(RB(13,2.6,.6,.2),M(DK),0,YT-2.9,.1),mesh(RB(4.6,2.4,2.6,.35),en,-4.7,YT-2.4,1.9),mesh(RB(4.6,2.4,2.6,.35),en,4.7,YT-2.4,1.9),mesh(RB(13.6,1.0,1.1,.3),en,0,YT-3.3,3.0));
 const br=K.word('ZAKA',K.C.cream,K.C.yel,1.15,.4);br.position.set(0,YT-3.35,3.62);br.userData.L.forEach(o=>o.material=M('','gold'));m.add(br);
 const seg=mesh(to(.95,.2,PI),M('','chrome'),0,YT-2.35,1.15,PI/2+.25,0,0);seg.rotation.set(PI/2,0,0);m.add(seg);
 for(const u of[-1,1]){m.add(mesh(RB(.09,.75,.07,.03),M('','chrome'),u*.42,YT-.42,.2,0,0,u*-.16));const sl=grp(mesh(cy(.92,.92,.09,48),M('','chrome')),mesh(cy(.76,.76,.3,48),M(INK,'matte'),0,-.12),mesh(cy(.13,.13,.4),M('','chrome')));for(let i=0;i<5;i++)sl.add(mesh(cy(.12,.12,.12),M(DK),Math.cos(i*1.257)*.52,.01,Math.sin(i*1.257)*.52));sl.position.set(u*3.05,YT-.98,1.75);m.add(sl);S['sp'+u]=sl}
 m.add(mesh(RB(.95,.12,.06,.03),M('','chrome'),0,YT-.72,.24));
 const rb=S.rb=grp(mesh(new THREE.BoxGeometry(1.5,.17,.012),M('#161214','matte'),0,.09),mesh(new THREE.BoxGeometry(1.5,.17,.012),M('#A32018','matte'),0,-.08));for(const u of[-1,1])for(const[c,o]of[['#161214',.09],['#A32018',-.08]]){const a=V(u*.75,o,0),b=V(u*3.75,o-.52,1.5),d=b.clone().sub(a),h=mesh(new THREE.BoxGeometry(d.length(),.17,.012),M(c,'matte'));h.position.copy(a.clone().add(b).multiplyScalar(.5));h.rotation.y=-Math.atan2(d.z,d.x);if(u<0)h.rotation.y=-Math.atan2(-d.z,-d.x);rb.add(h)}m.add(rb);
 // type bars: one per key, fanned in the basket
 S.bars=[];const all=keyRows.join('');[...all].forEach((c,i)=>{const n=all.length,o=(i*17)%n,a=(o/(n-1)-.5)*2.5,pv=V(Math.sin(a)*.95,YT-2.35,1.15+Math.cos(a)*.95-.2),tip=V(0,YT+.18,.16),len=tip.distanceTo(pv),g=grp(mesh(RB(.055,len,.1,.02),M('','chrome'),0,len/2),mesh(RB(.15,.34,.2,.03),M('','chrome'),0,len-.05,.02)),rest=V(Math.sin(a)*1,.3,Math.cos(a)*1.0).normalize(),up=V(0,1,0);g.position.copy(pv);const qr=new THREE.Quaternion().setFromUnitVectors(up,rest),qs=new THREE.Quaternion().setFromUnitVectors(up,tip.clone().sub(pv).normalize());m.add(g);S.bars.push({c,g,qr,qs})});
 S.keys={};keyRows.forEach((r,y)=>[...r].forEach((c,x)=>{const g=grp(mesh(cy(.27,.27,.1,40),[M(INK),lab(c),M(INK)]),mesh(to(.275,.045),M('','chrome'),0,.04,0,PI/2),mesh(cy(.045,.045,.7),M('','chrome'),0,-.4));g.children[0].rotation.y=PI/2;const X=(x-4.5)*.68+[-.12,.05,.2,.36][y],Y=YT-2.5-y*.24,Z=4.2+y*.64;g.position.set(X,Y,Z);g.rotation.x=.2;g.userData.y=Y;m.add(g);S.keys[c]=g}));
 S.bell=grp(mesh(K.THREE&&new THREE.SphereGeometry(.8,40,20,0,PI*2,0,PI/2),M('','gold')),mesh(sp(.12),M('','chrome'),0,.82));S.bell.position.set(-5.2,YT+.2,1.6);S.s.add(S.bell);
 S.lamp=new THREE.PointLight('#FFB878',12,16);S.lamp.position.set(3.5,3.2,4.5);S.s.add(S.lamp);
 S.bg=document.createElement('canvas');S.bg.width=108;S.bg.height=192;S.bt=new THREE.CanvasTexture(S.bg);S.bt.colorSpace=THREE.SRGBColorSpace;S.s.background=S.bt};
const setBg=(a,b)=>{const x=S.bg.getContext('2d'),q=x.createRadialGradient(40,50,5,54,90,130);q.addColorStop(0,a);q.addColorStop(1,b);x.fillStyle=q;x.fillRect(0,0,108,192);S.bt.needsUpdate=true};
// ink: uneven pressure, a soft bleed edge and a light emboss
const stamp=(x,c,X,Y,p,red,sd,f=1)=>{x.save();x.translate(X+(rnd(sd)-.5)*p*7,Y+(rnd(sd+2)-.5)*p*11);x.rotate((rnd(sd+4)-.5)*.035);x.font=`${p*PX*1.62}px Elite`;x.textAlign='center';x.textBaseline='alphabetic';x.globalAlpha=.55*f;x.fillStyle='#fff';x.fillText(c,p*4,p*5);x.fillStyle=red?RED:INK;x.globalAlpha=.16*f;x.fillText(c,-p*3,p*3);x.globalAlpha=(.84+rnd(sd+6)*.14)*f;x.fillText(c,0,0);x.restore()};
// ---------- living symbols: (row, column, beats since typed) -> [character, red?] ----------
const beat=u=>Math.exp(-(u-Math.floor(u))*3.2);
const cube=u=>{const f=Math.floor(u),e=spring?io(clamp((u-f)/.62)):0,ya=.62+(f+e)*PI/2,xa=.62+Math.sin(u*.8)*.12,s=1+.10*Math.sin(PI*e),cy_=Math.cos(ya),sy=Math.sin(ya),cx_=Math.cos(xa),sx=Math.sin(xa);
 return(X,Y)=>{X/=s;Y/=s;const o=[X,Y,-9],d=[0,0,1];const inv=v=>{const y=v[1]*cx_+v[2]*sx,z=-v[1]*sx+v[2]*cx_;return[v[0]*cy_-z*sy,y,v[0]*sy+z*cy_]};const O=inv(o),D=inv(d);let t0=-1e9,t1=1e9,ax=0;for(let i=0;i<3;i++){const q=Math.abs(D[i])<1e-6?1e-6:D[i];let a=(-1-O[i])/q,c=(1-O[i])/q;if(a>c)[a,c]=[c,a];if(a>t0){t0=a;ax=i}t1=Math.min(t1,c)}if(t0>t1)return null;const h=O.map((v,i)=>v+D[i]*t0);const m=h.map(Math.abs).filter((_,i)=>i!=ax);return[ax,Math.max(...m),h]}};
const ART={
 video:(r,c,u)=>{const f=Math.floor(u),off=Math.round(24*(f+io(clamp((u-f)/.45)))),x=(c+off+23)%24;           // film pulled through the gate, a frame a beat
  if(r==0||r==10)return x%4<2?['#']:null;if(r==1||r==9)return['=']; if(x==0)return['|'];const k=Math.abs(r-5),w=Math.round((4-k)*2.6+beat(u)*1.2);return k<4&&x>=7&&x<7+w?['#',1]:null},
 audio:(r,c,u)=>{const k=Math.abs(r-5),e=Math.sin(PI*(c+.5)/27)**.7,h=e*(.22+.42*Math.abs(Math.sin(c*.83+u*2.9)*Math.cos(c*.37-u*2.1))+.62*beat(u*2)*(.35+.65*rnd(c*7+Math.floor(u*2)*31)))*5.6,ph=Math.floor((u*27/4)%27);
  if(k==0)return[c==ph?'O':h>.7?'|':'-',c==ph];return k<=h?['|',c==ph]:c==ph?[':',1]:null},
 motion:(r,c,u)=>{const q=S.cu&&S.cu.u===u?S.cu.f:(S.cu={u,f:cube(u)}).f,h=q((c-13)*.15/.62,(5-r)*.2/.62);if(!h)return null;const[ax,m]=h;return m>.80?['#']:ax==1?['.']:ax==0?['+',1]:[':']},
 air:(r,c,u)=>{const d=Math.hypot((c-13)*.15,(5-r)*.2),R=.52+.12*beat(u);if(d<R)return['O',1];const w=.6+((u*1)%1)*1.25;return Math.abs(d-w)<.10?[(u%1)<.55?'o':'.',1]:null}};
const sheet=(b,o)=>{const x=S.pc.getContext('2d'),w=S.pc.width,h=S.pc.height,Rl=o.roll??roll(b);x.globalAlpha=1;x.fillStyle=o.pap||'#EFE3C8';x.fillRect(0,0,w,h);const fo=((Rl*PX)%1024+1024)%1024;for(let y=-fo;y<h;y+=1024)x.drawImage(S.fib,0,y+0);
 const CY=d=>(SU-d)*PX,cx=X=>(X+PW/2)*PX;if(o.fn){o.fn(x,CY,cx);S.pt.needsUpdate=true;return}
 x.strokeStyle='rgba(195,42,28,.32)';x.lineWidth=3;x.beginPath();x.moveTo(cx(-2.75),0);x.lineTo(cx(-2.75),h);x.stroke();
 TW.L.forEach((l,i)=>{const d=Rl-l.y;if(d<-1.3||d>SU+.5||b<l.b-1e-6)return;if(l.a){const u=Math.floor((b-l.s)*14)/14;for(let j=0;j<l.t.length;j++){if(b<l.b+j*l.dt-1e-6)break;const q=ART[l.a](l.n,j,u);if(q)stamp(x,q[0],cx(colX(l,j)),CY(d),l.p*1.12,q[1],l.n*37+j)}return}[...l.t].forEach((c,j)=>{const tb=l.b+j*l.dt;if(c==' '||b<tb-1e-6)return;stamp(x,c,cx(colX(l,j)),CY(d),l.p,l.r,i*37+j)})});S.pt.needsUpdate=true};
const strikeV=(b,t0)=>{const u=(b-t0)*B;return u<-.075||u>.13?0:u<0?Math.pow((u+.075)/.075,2.2):1-out(u/.13)};
const pose=(b,hits)=>{const mx=machX(b);S.m.position.x=mx;let lift=0,sh=0;const on={};for(const h of hits){const d=(b-h[0])*B;if(d<-.09||d>.3)continue;const v=strikeV(b,h[0]);for(const c of h[3]=='*'?'ABDULREHMNZK':h[3]){const k=c.toUpperCase();on[k]=Math.max(on[k]||0,v)}lift=Math.max(lift,d<0?P(d,-.07,.05):1-P(d,.05,.09));if(d>=0)sh=Math.max(sh,Math.exp(-d*26))}
 S.bars.forEach(q=>{const v=on[q.c]||0;q.g.quaternion.copy(q.qr).slerp(q.qs,v)});for(const c in S.keys)S.keys[c].position.y=S.keys[c].userData.y-.2*Math.min(1,(on[c]||0)*1.5);
 S.rb.position.set(0,YT-.3+lift*.58,.13);S['sp1'].rotation.y=S['sp-1'].rotation.y=-b*.9;const r=roll(b);S['kn1'].rotation.x=S['kn-1'].rotation.x=-r/R;return{mx,sh}};
const blur=(y0,y1,px)=>{const c=S.dof||(S.dof=buf()),x=c.getContext('2d');x.globalCompositeOperation='source-over';x.clearRect(0,0,W,H);x.filter=`blur(${px}px)`;x.drawImage(cv,0,0);x.filter='none';x.globalCompositeOperation='destination-in';const q=x.createLinearGradient(0,y0,0,y1);q.addColorStop(0,'rgba(0,0,0,0)');q.addColorStop(1,'#000');x.fillStyle=q;x.fillRect(0,0,W,H);g.drawImage(c,0,0)};
const cam=(px,py,pz,tx,ty,tz,f=28)=>{S.cam.fov=f;S.cam.updateProjectionMatrix();S.cam.position.set(px,py,pz);S.cam.lookAt(tx,ty,tz)};
// montage angles; each has its own paper
const page=(txt,red)=>(x,CY,cx)=>{for(let r=-4;r<28;r++)[...txt].forEach((c,j)=>c!=' '&&stamp(x,c,cx(-1.7+(j+.5)*.2),CY(r*.28-.1),.2,red,r*31+j))};
const big=(c,red,p=4.2)=>(x,CY,cx)=>stamp(x,c,cx(0),CY(-.2),p,red,3);
const SH=[
 {c:e=>cam(2.6-e,-.6,9.6,.1,YT-2.9,5,34)},                                   // keys, low and close
 {p:'#F2C230',f:()=>page(NAME.toUpperCase(),0),c:e=>cam(-1.2,1.5,15.4-e*.6,0,1.5,0,26)},
 {c:e=>cam(5.4,2.4+e*.5,8.2,0,YT-1.1,1.6,32)},                                    // type bars from the side
 {p:'#D8402B',f:()=>big('A',0),c:e=>cam(0,1.6,17-e*1.5,0,1.35,0,26)},
 {c:e=>cam(-3.6,2.6,7,-3.0,YT-1,1.6,30)},                                       // ribbon spool
 {f:()=>big('R',1),c:e=>cam(.6,1.6,16.4,0,1.35,0,26)},
 {bell:1,c:e=>cam(-3.6,.6,7.5,-5.2,YT+.6,1.6,28)},
 {p:'#1F7F78',f:()=>page(NAME.toUpperCase(),0),c:e=>cam(1.6,-.8,13.4,0,1.3,0,30)},
 {c:e=>cam(0,8,5.4,0,YT-1.2,2,36)},                                             // straight down
 {p:'#F2C230',f:()=>big('Z',0),c:e=>cam(-.6,1.6,16,0,1.35,0,26)},
 {f:()=>page(NAME.toUpperCase(),1),c:e=>cam(-1.4,3.4,14.4,0,1.2,0,28)}];
SC.typewriter=(b,t)=>{if(!S.r)build();const o={},ci=TW.cuts.filter(c=>b>=c-1e-6).length-1,mon=b>=TW.cuts[0]-1e-6&&b<33-1e-6;if(b>=TW.gap-1e-6&&b<33-1e-6){rect(0,0,W,H,'#080504');return}
 S.bell.visible=false;S.paper.position.set(0,0,0);setBg('#5A2E1B','#140A07');let sh=0;
 if(mon){const s=SH[ci],e=(b-TW.cuts[ci])/((TW.cuts[ci+1]??TW.gap)-TW.cuts[ci]);if(s.f){o.fn=s.f()}o.pap=s.p;const hs=[];for(let q=29;q<33;q+=.125)hs.push([q,0,0,"ABDULREHMANZAKA"[Math.round((q-29)*8)%15]+'QWERTYUIOP'[Math.round((q-29)*8)%10]]);sheet(b,o);const r=pose(b,hs);S.m.position.x=s.f?-6+0:(Math.floor(b*8)%6-2.5)*.1;if(s.f){S.m.position.x=0;S.rb.position.y=YT-.3}sh=r.sh;if(s.bell){S.bell.visible=true;S.bell.rotation.z=Math.sin((b-TW.cuts[ci])*90)*.12;S.m.position.x=1.2}s.c(e);setBg(['#7A3A1E','#8A6A1A','#1E4E4A'][ci%3],'#120907')}
 else{sheet(b,o);const r=pose(b,TW.hits);sh=r.sh;const i=lineAt(b),l=TW.L[i];
  // framing: wide on the words, a slow push while a line holds, tight on the countdown
  const cd=1-io(P(b,2.55,.45)),fx=r.mx*.12;let px=fx+Math.sin(b*.21)*.7,py=1.5+Math.sin(b*.17)*.3,pz=19.8,ty=-.12;const secs=[3,10,15.5,20.75,26.25,33],s0=secs.filter(q=>q<=b).pop()??0,s1=secs.find(q=>q>b)??TW.end;pz-=1.0*io((b-s0)/(s1-s0));px=lerp(px,r.mx*.55+.9,cd);py=lerp(py,.4,cd);pz=lerp(pz,11.6,cd);ty=lerp(ty,-.35,cd);const tx=lerp(fx*.6,r.mx*.6,cd);
  if(b>=33){const k=Math.exp(-(b-Math.min(34,Math.floor(b*2)/2))*7)*(b<34.8?1:0);pz-=k*.9;sh=Math.max(sh,k)}
  const pull=inn(P(b,41.75,.8));S.paper.position.y=pull*11;S.paper.position.z=-pull*1.5;
  cam(px+(rnd(b*99)-.5)*sh*.05,py+sh*.035,pz-sh*.07,tx,ty,0)}
 S.r.render(S.s,S.cam);g.drawImage(S.r.domElement,0,0);
 if(!mon)blur(1330,1850,9);
 g.globalCompositeOperation='multiply';const v=g.createRadialGradient(W*.44,H*.40,150,W/2,H*.48,1330);v.addColorStop(0,'rgba(255,252,246,1)');v.addColorStop(1,'rgba(70,38,22,1)');rect(0,0,W,H,v);g.globalCompositeOperation='source-over';
 const gr=S.gr||(S.gr=[0,1,2,3].map(z=>{const c=document.createElement('canvas');c.width=540;c.height=960;const y=c.getContext('2d'),e=y.createImageData(540,960);let s=z*977+3;for(let i=0;i<e.data.length;i+=4){s=(s*16807)%2147483647;const n=128+(s/2147483647-.5)*110;e.data[i]=e.data[i+1]=e.data[i+2]=n;e.data[i+3]=255}y.putImageData(e,0,0);return c}));g.globalCompositeOperation='soft-light';g.globalAlpha=.16;g.drawImage(gr[Math.floor(t*24)%4],0,0,W,H);g.globalAlpha=1;g.globalCompositeOperation='source-over';
 const f=P(b,TW.end-.55,.45);if(f>0)rect(0,0,W,H,`rgba(8,5,4,${f})`)};
