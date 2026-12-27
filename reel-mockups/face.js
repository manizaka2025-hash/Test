/* FACE: the client's 3D head rides along with every broadcast reel. The head itself is never altered: it is the client's own GLB, rendered live;
   eyes, brows and mouth are drawn on top as cartoon stickers. Beats -10..0: the supplied clip, sped up; then the reel starts. */
(()=>{const PRE_B=10,INK='#120B08',CR='#FFF3D6',CX=299,CY=379,HD=677;let po=[],intro=[],last;
const load=s=>new Promise((r,j)=>{const i=new Image;i.onload=()=>r(i);i.onerror=j;i.src=s});
PRE.push(async()=>{if(!String(window.K).startsWith('face_'))return;await new Promise((r,j)=>{const s=document.createElement('script');s.src=K.endsWith('_clean')?'face_data_slow.js':'face_data.js';s.onload=r;s.onerror=j;document.head.append(s)});
 await new Promise((r,j)=>{const s=document.createElement('script');s.src='face3d.js';s.onload=()=>{const m=document.createElement('script');m.src='face_model.js';m.onload=r;m.onerror=j;document.head.append(m)};s.onerror=j;document.head.append(s)});await HEAD3D.init(FACE_GLB);
 intro=FACE.intro;last=await load('data:image/jpeg;base64,'+FACE.last);
 for(const p of FACE.poses){const im=await load('data:image/webp;base64,'+p.s),mk=c=>{const a=document.createElement('canvas');a.width=700;a.height=920;const x=a.getContext('2d');x.drawImage(im,50,50);x.globalCompositeOperation='source-in';x.fillStyle=c;x.fillRect(0,0,700,920);return a},ring=(c,r)=>{const o=mk(c),a=document.createElement('canvas');a.width=700;a.height=920;const x=a.getContext('2d');for(let q=0;q<32;q++)x.drawImage(o,Math.cos(q*.19635)*r,Math.sin(q*.19635)*r);x.drawImage(o,0,0);return a};
  po.push({im,e:p.e,out:ring(CR,15),dk:ring(INK,22),sh:mk('#000')})}});
// ---------- expressions: lidL lidR lidTilt pupil browL browR browTilt lowerLid eyeSize | mouth, pupil type ----------
const X={cool:[.34,.34,0,1,0,0,.05,0,1,'smirk'],neutral:[.12,.12,0,1,-6,-6,0,0,1],joy:[0,0,0,1.15,-26,-26,-.12,.32,1.05,'grin'],wow:[0,0,0,.8,-46,-46,-.1,0,1.18,'o'],shock:[0,0,0,.42,-60,-60,-.25,0,1.28,'O'],sus:[.52,.1,0,.95,12,-44,.05,.12,1,'flat'],smug:[.45,.45,-.12,1,-10,-30,0,.15,1,'smirk'],calm:[.92,.92,0,1,-14,-14,-.1,.0,1,'smile'],grit:[.22,.22,.42,.6,22,22,.42,.2,1.05,'grit'],worry:[.05,.05,-.3,.65,-26,-26,-.38,.0,1.08,'wavy'],think:[.2,.2,0,1,-34,4,0,.1,1,'flat'],sleep:[1,1,0,1,8,8,-.1,0,1,'smile'],wink:[1,0,0,1.2,6,-40,-.1,.25,1.05,'grin']};
const num=e=>X[e].slice(0,9);
const star=(r,c)=>{g.beginPath();for(let q=0;q<10;q++){const a=-Math.PI/2+q*Math.PI/5,R=q%2?r*.45:r;g.lineTo(Math.cos(a)*R,Math.sin(a)*R)}g.closePath();g.fillStyle=c;g.fill()};
const ell=(rx,ry)=>{g.beginPath();g.ellipse(0,0,rx,ry,0,0,Math.PI*2)};
const eye=(x,y,n,side,gz,o)=>{const[lidL,lidR,tilt,pu,,,,low,sz]=n,lid=clamp(Math.max(side<0?lidL:lidR,o.bl)),R=62*sz;at(x,y,0,1,1,()=>{ell(R+9,R*1.08+9);g.fillStyle=INK;g.fill();g.save();ell(R,R*1.08);g.fillStyle='#FFFDF4';g.fill();g.clip();
  const pr=30*pu,mx=R-pr*.75;at(gz[0]*mx,gz[1]*mx,0,o.fl,1,()=>{if(o.pt=='$'){g.font='170px VT';g.textAlign='center';g.textBaseline='middle';g.fillStyle='#17803D';g.fillText('$',0,6)}else if(o.pt=='star')star(48,'#FF3A20');else if(o.pt=='spiral'){g.rotate(o.t*9*side);g.beginPath();for(let q=0;q<60;q++){const a=q*.33;g.lineTo(Math.cos(a)*q*.95,Math.sin(a)*q*.95)}g.strokeStyle=INK;g.lineWidth=9;g.stroke()}else{circ(0,0,pr,INK);circ(-pr*.32*o.fl,-pr*.36,pr*.3,'#fff');circ(pr*.36*o.fl,pr*.34,pr*.13,'#fff')}});
  const skin='#D98C62',dl='#B06A45';const ly=lerp(-R*1.25,R*1.16,lid);g.save();g.rotate(tilt*side*-1);g.fillStyle=skin;g.fillRect(-R*2,-R*3,R*4,R*3+ly);g.fillStyle=INK;g.fillRect(-R*2,ly-4,R*4,9);g.restore();if(low>.02){const by=lerp(R*1.2,R*.3,low);g.fillStyle=skin;g.beginPath();g.moveTo(-R*1.5,R*2);g.lineTo(-R*1.5,by+18);g.quadraticCurveTo(0,by-26,R*1.5,by+18);g.lineTo(R*1.5,R*2);g.fill();g.strokeStyle=INK;g.lineWidth=7;g.stroke()}
  g.restore()})};
const brow=(x,y,a,side)=>at(x,y,a*side*1,1,1,()=>{g.beginPath();g.moveTo(-66,10);g.quadraticCurveTo(0,-30,66,6);g.lineTo(62,28);g.quadraticCurveTo(0,0,-62,32);g.closePath();g.fillStyle=INK;g.fill();g.strokeStyle=CR;g.lineWidth=5;g.lineJoin='round';g.stroke()});
const mouth=(x,y,m,t,L)=>{if(!m)return;at(x,y,0,1,1,()=>{g.lineJoin=g.lineCap='round';let F0;const pth=f=>{F0=f;g.beginPath();f();g.closePath();g.fillStyle='#5A1410';g.fill();g.save();g.clip()},end=()=>{g.restore();g.beginPath();F0();g.closePath();g.strokeStyle=INK;g.lineWidth=9;g.stroke()};
  if(m=='o'||m=='O'){const r=(m=='O'?46:32)+L*14;pth(()=>g.ellipse(0,6,r*.86,r*1.15,0,0,Math.PI*2));circ(0,r+8,r*.7,'#E0533F');end()}
  else if(m=='grin'){pth(()=>{g.moveTo(-86,-26);g.quadraticCurveTo(0,-4,86,-26);g.quadraticCurveTo(66,66+L*20,0,68+L*20);g.quadraticCurveTo(-66,66+L*20,-86,-26)});g.fillStyle='#FFFDF4';g.fillRect(-100,-40,200,48);circ(0,76,40,'#E0533F');end()}
  else if(m=='grit'){pth(()=>g.roundRect(-74,-26,148,54,20));g.fillStyle='#FFFDF4';g.fillRect(-90,-40,180,90);g.strokeStyle=INK;g.lineWidth=6;for(let q=-2;q<3;q++){g.beginPath();g.moveTo(q*28,-30);g.lineTo(q*28,30);g.stroke()}g.beginPath();g.moveTo(-80,1);g.lineTo(80,1);g.stroke();end()}
  else{const c=()=>{g.beginPath();if(m=='smirk'){g.moveTo(-50,8);g.quadraticCurveTo(18,26,60,-20)}if(m=='smile'){g.moveTo(-58,-10);g.quadraticCurveTo(0,38,58,-10)}if(m=='flat'){g.moveTo(-48,4);g.lineTo(48,-2)}if(m=='wavy')for(let q=0;q<=12;q++)g.lineTo(-54+q*9,Math.sin(q*1.05+t*14)*10)};c();g.strokeStyle=CR;g.lineWidth=26;g.stroke();c();g.strokeStyle=INK;g.lineWidth=13;g.stroke()}})};
const fxd=(k,b,t,x,y,h,lb)=>{const s=h/520,p=spring(clamp(lb/.5)),put=(c,X_,Y_,z,col,r=0)=>at(x+X_*h,y+Y_*h,r,p,p,()=>{g.font=`${z*s}px VT`;g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';g.lineWidth=20*s;g.strokeStyle=INK;g.strokeText(c,0,0);g.fillStyle=col;g.fillText(c,0,0)});
 if(k=='!')put('!',.40,-.42,300,'#FF3A20',.15);if(k=='?'){put('?',.42,-.40,280,'#FFB21A',.18+Math.sin(t*5)*.1);put('?',-.42,-.30,190,CR,-.25)}
 if(k=='sweat')for(let q=0;q<3;q++){const u=(b*1.5+q*.33)%1,X_=x+(q%2?1:-1)*h*(.27+u*.10),Y_=y-h*.30+u*u*h*.35;at(X_,Y_,0,s,s,()=>{g.globalAlpha=1-u;g.beginPath();g.moveTo(0,-34);g.quadraticCurveTo(26,8,0,22);g.quadraticCurveTo(-26,8,0,-34);g.fillStyle='#6FD3FF';g.fill();g.strokeStyle=INK;g.lineWidth=6;g.stroke()});g.globalAlpha=1}
 if(k=='spark')for(let q=0;q<4;q++){const u=(b+q*.25)%1;at(x+[-.40,.42,-.34,.36][q]*h,y+[-.34,-.22,.20,.32][q]*h,u*2,s*Math.sin(u*Math.PI)*.9,undefined,()=>{star(50,INK);star(36,'#FFD23C')})}
 if(k=='$')for(let q=0;q<5;q++){const u=(b*.6+q*.2)%1;at(x+(q-2)*h*.2,y-h*.3-u*h*.5,0,s,s,()=>{g.globalAlpha=1-u;g.font='130px VT';g.textAlign='center';g.lineWidth=14;g.strokeStyle=INK;g.strokeText('$',0,0);g.fillStyle='#4BD37B';g.fillText('$',0,0)});g.globalAlpha=1}
 if(k=='bulb')at(x+h*.36,y-h*.50,.2,s*p,undefined,()=>{for(let q=0;q<7;q++){const a=-Math.PI+q*Math.PI/6;line(Math.cos(a)*82,Math.sin(a)*82-10,Math.cos(a)*112,Math.sin(a)*112-10,INK,16);line(Math.cos(a)*84,Math.sin(a)*84-10,Math.cos(a)*110,Math.sin(a)*110-10,'#fff',7)}circ(0,-10,64,INK);circ(0,-10,54,'#FFD23C');rr(-34,44,68,50,10,INK);rr(-25,50,50,34,6,CR)});
 if(k=='z')for(let q=0;q<3;q++){const u=(b*.7+q*.33)%1;put('Z',.28+u*.22,-.36-u*.3,90+u*90,CR,u*.4)}
 if(k=='note')for(let q=0;q<3;q++){const u=(b*.5+q*.33)%1;at(x+(q%2?1:-1)*h*(.32+u*.12),y-h*(.1+u*.45),Math.sin(b*3+q)*.3,s,s,()=>{g.globalAlpha=1-u;for(const[c,w]of[[INK,12],['#35D6C0',0]]){circ(0,0,20+w/2,c);line(17,0,17,-74,c,9+w);line(17,-72,46,-56,c,14+w)}});g.globalAlpha=1}};
const head2d=(a,b,t,L)=>{const{x,y,h,rot=0,qx=1,qy=1,flip=1,yaw=0,n,m,pt,gz,bl=0,edge=1,cart=1}=a,s=h/HD,p=po[0],[lx,ly,rx,ry,mx]=p.e;
 if(edge>0){g.globalAlpha=.32*edge;at(x+16,y+22,rot,s*qx*flip,s*qy,()=>g.drawImage(p.sh,-CX-50,-CY-50));g.globalAlpha=1}
 at(x,y,rot,s*qx*flip,s*qy,()=>{if(edge>0){g.globalAlpha=edge;g.drawImage(p.dk,-CX-50,-CY-50);g.drawImage(p.out,-CX-50,-CY-50);g.globalAlpha=1}g.drawImage(p.im,-CX,-CY);
  if(cart>0){const fl=Math.sign(flip)||1,G=[gz[0]*fl,gz[1]],f=(X_,Y_,q)=>at(X_-CX,Y_-CY,0,cart,cart,q);f(mx,588,()=>mouth(0,0,m,t,L));f(lx,ly,()=>eye(0,0,n,-1,G,{bl,pt,t,fl}));f(rx,ry,()=>eye(0,0,n,1,G,{bl,pt,t,fl}));f(lx,ly-92+n[4]*.8,()=>brow(0,0,n[6],1));f(rx,ry-92+n[5]*.8,()=>brow(0,0,-n[6],1))}})};
const sil=document.createElement('canvas'),ring=document.createElement('canvas');for(const c of[sil,ring])c.width=c.height=450;const six=sil.getContext('2d'),rix=ring.getContext('2d');
const tint=(src,c)=>{six.globalCompositeOperation='copy';six.drawImage(src,0,0,450,450);six.globalCompositeOperation='source-in';six.fillStyle=c;six.fillRect(0,0,450,450)};
const head=(a,b,t,L,pod)=>{const{x,y,h,rot=0,qx=1,qy=1,yaw=0,pit=0,n,m,pt,gz,bl=0}=a,S=HEAD3D.S,im=HEAD3D.render(yaw,pit,pod),s=h/HEAD3D.hp,fs=HEAD3D.hp/HD,halo=(c,r,al,dx=0,dy=0)=>{tint(im,c);rix.clearRect(0,0,450,450);for(let q=0;q<24;q++)rix.drawImage(sil,Math.cos(q*.2618)*r,Math.sin(q*.2618)*r);g.globalAlpha=al;at(x+dx,y+dy,rot,s*qx,s*qy,()=>g.drawImage(ring,-S/2,-S/2,S,S));g.globalAlpha=1};
 halo('#000',6,.3,16,22);halo(INK,10,1);halo(CR,7,1);
 at(x,y,rot,s*qx,s*qy,()=>{g.drawImage(im,-S/2,-S/2);tint(im,'#000');for(let q=0;q<450;q+=4)six.clearRect(0,q,450,2);g.globalAlpha=.16;g.drawImage(sil,-S/2,-S/2,S,S);g.globalAlpha=1;const F={l:HEAD3D.at('l'),r:HEAD3D.at('r'),m:HEAD3D.at('m')},pin=(k,f)=>{const p=F[k];if(p.f>.1)at(p.x,p.y,0,fs*Math.min(1,p.f*1.12),fs,f)};
  pin('m',()=>mouth(0,0,m,t,L));for(const k of F.l.f<F.r.f?['l','r']:['r','l']){const u=k=='l'?-1:1;pin(k,()=>{eye(0,0,n,u,gz,{bl,pt,t,fl:1});brow(0,-92+n[u<0?4:5]*.8,u<0?n[6]:-n[6],1)})}})};
// ---------- where the head lives. One list per script line: [beats in, x, y, height, expression, gaze, extras] ----------
const BL=[270,1310],BC=[540,1310],BR=[810,1310];
const TV=[[[0,...BC,560,'smug','read']],[[0,...BR,460,'shock','read',{fx:'!'}]],[[0,...BL,460,'cool','read']],[[0,...BR,470,'joy','read',{pt:'star',fx:'spark'}]],
 [[0,...BC,460,'worry','jit',{pt:'spiral'}],[2,...BL,470,'calm','cam',{fx:'spark'}],[3,...BL,470,'joy','cam']],[[0,740,760,600,'sus','read']],[[0,540,365,345,'wow','read']],[[0,150,1010,330,'joy','path',{ride:1}]],[[0,...BR,460,'smug','read']],[[0,...BC,470,'joy','lr']],
 [[0,800,1320,520,'shock','cam',{still:1}],[2.2,800,1320,520,'sus','roll'],[3.6,560,1320,500,'smug','read']],[[0,...BC,610,'joy','cam',{fx:'spark'}]],[[0,...BR,480,'think','read',{fx:'?'}],[1.5,...BL,480,'smug','read']],[[0,...BL,470,'cool','roll']],[[0,810,1365,440,'joy','read',{pt:'star'}],[1.6,810,1365,440,'cool','roll']],
 [[0,...BC,480,'wow','read',{morph:1}],[2,...BL,470,'smug','read']],[[0,190,1350,390,'joy','roll'],[1.3,540,1400,400,'wow','roll'],[2.5,880,1350,390,'joy','read']],[[0,...BC,500,'wow','cam',{pt:'spiral'}],[2.4,...BR,480,'sus','read']],
 [[0,810,1390,380,'sleep','cam',{fx:'z'}],[1,810,1390,400,'shock','cam',{fx:'!'}],[2.4,300,1390,380,'joy','read']],[[0,250,1400,360,'think','bars'],[1.3,250,1400,380,'worry','bars',{fx:'sweat'}]],[[0,...BC,460,'grit','cam',{fx:'sweat',shake:1}]],null,
 [[0,540,1400,400,'joy','cam',{pt:'$',fx:'$'}],[2.6,250,1400,390,'joy','read',{pt:'$'}],[4.4,830,1400,390,'smug','roll']],[[0,...BR,480,'think','roll',{fx:'?'}],[1.8,...BR,480,'joy','read',{fx:'bulb'}]],[[0,270,1365,410,'think','read'],[2.2,810,1365,410,'sus','roll',{fx:'?'}],[4.2,540,1375,410,'joy','cam']],
 [[0,540,1370,480,'sus','up'],[1.5,540,1370,520,'wow','up',{fx:'!'}],[2.6,810,1370,480,'joy','read'],[4,540,1440,410,'joy','roll'],[5.4,540,1440,410,'wink','cam',{fx:'spark'}]]];
const cuts=[0,.5,1,1.5,2,2.25,2.5,2.75,3,3.25,3.5,3.75],me=['joy','shock','sus','wow','grit','joy','shock','smug','wow','sus','joy','shock'];
const MONT=cuts.map((c,q)=>[c,[540,800,280,540][q%4],[900,330,1100,1330][q%4],[760,420,560,460][q%4],me[q],q%3==1?'roll':'cam',{snap:1,pt:q%4==2?'star':q%5==4?'spiral':undefined,dark:q==11}]);
const pods=TV.map((L,i)=>L&&L.map(k=>{let[a,x,y,h,e,gz,o]=k;if(i==5)y=1010,h=470;else if(i==7)x=540,y=1430,h=330,o={fx:'note'};else if(i==6)x=800,y=1400,h=400,gz='up';else if(i==0||i==11)y=1405,h=Math.min(h,420);else y=1442,h=i==25?355:335;return[a,x,y,h,e,gz,i==13||i==10?{...o,fx:o?.fx||'note'}:o]}));
const flat=(SCR,TB)=>{const K=[];SCR.forEach(([s,e],i)=>{for(const k of TB[i]||MONT)if(k[0]<e-s-.01)K.push([s+k[0],...k.slice(1),i])});return K.map(k=>k.length==7?[...k.slice(0,6),{},k[6]]:k[6]===undefined?[...k.slice(0,6),{},k[7]]:k)};
const mock=()=>[[0,540,270,360,'wow','num'],[1,540,270,360,'worry','num'],[2,540,270,370,'shock','num',{fx:'!'}],[3,680,1130,680,'smug','up'],[4,760,1250,520,'joy','read'],[5,840,1345,380,'cool','read'],[6,925,1285,310,'joy','read',{pt:'star'}],[7,540,610,440,'joy','down',{fx:'spark'}],[8,820,560,420,'wow','eq',{fx:'note'}],[9,540,605,330,'joy','roll'],[10,540,600,310,'shock','cam',{fx:'!'}],
 ...[0,1,2,3,4,5,6,7].map(q=>[11+q/4,...MONT[q].slice(1)]),[13,905,1150,300,'wow','read'],[14,905,1150,300,'joy','down'],[15.2,905,1150,300,'smug','roll'],[16.1,905,1150,310,'wink','cam',{fx:'spark'}]].map((k,i)=>[...k.slice(0,6),k[6]||{},i]);
const gaze=(md,x,y,h,b,lb,t,i)=>{const cir=(a,r=.95)=>[Math.cos(a)*r,Math.sin(a)*r],to=(X_,Y_)=>{const dx=X_-x,dy=Y_-(y-h*.05),d=Math.hypot(dx,dy)||1,k=Math.min(1,d/260);return[dx/d*k,dy/d*k]};
 const ex=2.6,ph=lb%ex;if(md!='cam'&&md!='roll'&&md!='jit'&&lb>1.5&&ph>ex-.75)return cir(-Math.PI/2+(ph-ex+.75)/.75*Math.PI*2);     // a full roll of the eyes every few beats
 if(md=='roll')return cir(-Math.PI/2+lb*Math.PI*1.5);if(md=='cam')return[Math.sin(t*2.1)*.05,Math.cos(t*1.7)*.04];if(md=='jit')return[(rnd(Math.floor(t*20))-.5)*1.6,(rnd(Math.floor(t*20)+7)-.5)*1.6];if(md=='lr')return[Math.sin(b*Math.PI)>0?.95:-.95,-.25];if(md=='up')return to(540+Math.sin(b*3)*300,560);if(md=='down')return to(540+Math.sin(b*3)*300,1200);if(md=='num')return to(540,900);if(md=='eq')return to(540,790-lvl(t)*400);if(md=='bars')return to(lerp(150,1000,clamp(lb/1.6)),lerp(1150,650,clamp(lb/1.6)));if(md=='path')return[.9,.2];
 const u=(lb*.9)%1;return to(lerp(80,1010,u<.85?u/.85:1-(u-.85)/.15),760)};                                              // reading: left to right, then snap back
const md_nod=['joy','smug','cool'];
const state=(K,b,t,END,L)=>{let i=0;while(i<K.length-1&&b>=K[i+1][0]-1e-6)i++;const k=K[i],o=K[Math.max(0,i-1)],lb=b-k[0],op=k[6],gap=(K[i+1]?.[0]??END)-k[0],d=op.snap||i==0?0:Math.min(.6,gap*.6),p=d?clamp(lb/d):1,q=io(p);
 let x=lerp(o[1],k[1],q),y=lerp(o[2],k[2],q),h=lerp(o[3],k[3],q),dist=Math.hypot(o[1]-k[1],o[2]-k[2]),rot=0,qx=1,qy=1;if(d&&dist>60){y-=Math.sin(p*Math.PI)*Math.min(90,dist*.18);rot=Math.sin(p*Math.PI)*.22*Math.sign(k[1]-o[1]||1)}
 const ld=d?lb-d*.92:lb,sq=ld>0&&!op.still?Math.exp(-ld*5)*Math.cos(ld*14)*.13:0;qy=1-sq;qx=1+sq*.8;y+=sq*h*.3;if(op.snap){const z=1+.16*Math.exp(-lb*9);h*=z;rot=(rnd(k[0]*7)-.5)*.5}
 if(!op.still&&!op.snap){y+=Math.sin(b*Math.PI*2)*h*.012-L*h*.03;rot+=Math.sin(b*Math.PI*.5+i)*.045+(x-540)*.00009}if(op.morph){const z=Math.sin(lb*Math.PI*2)*.14;qx*=1+z;qy*=1-z}if(op.shake){x+=(rnd(t*61)-.5)*26*(.3+lb);y+=(rnd(t*67)-.5)*20*(.3+lb)}
 if(op.ride&&!K.pod){const u=clamp(lb/1.7),X_=lerp(110,970,u),tp=1180-Math.max(0,Math.sin((X_-82)/918*Math.PI))*24*32;const j=out(clamp(lb/.25));x=lerp(o[1],X_,j);y=lerp(o[2],Math.max(200,tp-120),j);h=lerp(o[3],300,j);rot=lerp(-.35,.35,u)*j;qx=qy=1}
 const look=z=>{const c=z[5]=='cam'?.3:1;return[clamp((540-z[1])/300,-1,1)*.62*c+(z[1]>535&&z[1]<545&&c==1?.22*Math.sin(b*.9):0),(z[5]=='down'||z[2]<500?.22:z[5]=='cam'?-.02:-.2)]},[y0,p0]=look(o),[y1,p1]=look(k);let yaw=lerp(y0,y1,q),pit=lerp(p0,p1,q);
 const turn=d&&dist>60&&(op.spin||i%4==2);if(turn)yaw+=(k[1]>o[1]?-1:1)*Math.PI*2*(1-io(p));if(op.snap)yaw=(k[1]<540?.38:k[1]>540?-.38:0)+(rnd(k[0]*3)-.5)*.4+(k[0]*4%3==0?1.6*Math.exp(-lb*12):0);
 if(md_nod.includes(k[4])&&!op.still)pit+=Math.sin(b*Math.PI*2)*.07;if(k[4]=='worry'||k[5]=='jit')yaw+=Math.sin(b*Math.PI*4)*.16;if(!op.still&&!op.snap)yaw+=Math.sin(t*1.3+i)*.05;
 const pe=clamp(lb/.22),n0=num(o[4]),n1=num(k[4]),n=op.snap?n1:n0.map((v,j)=>lerp(v,n1[j],out(pe)));const bp=(b*1+.3)%2.7,bl=op.still||op.snap?0:bp<.16?Math.sin(bp/.16*Math.PI)*1.05:0;
 return{x,y,h,rot,qx,qy,yaw,pit,n,m:X[k[4]][9],pt:op.pt,gz:gaze(k[5],x,y,h,b,lb,t,i),bl,fx:op.fx,lb,dark:op.dark}};
const HOME={x:553,y:929,h:1015};                                                        // exactly where the head sits in the supplied clip (1.5x)
const mk=(name,base,END,SCR,TB,pod)=>{let K0;SC['face_'+name]=(bb,tt)=>{const b=bb-PRE_B,t=tt-PRE_B*B;if(!K0){K0=SCR?flat(SCR,TB):mock();K0.pod=pod;window.FACE_KEYS=K0}const L=b<0?0:lvl(t);
 const nx=()=>state(K0,Math.max(0,b),Math.max(0,t),END,L);
 if(b<0){const f=Math.floor((tt+1e-4)*60);if(f<intro.length){g.drawImage(window._cur,0,0,W,H);return}g.drawImage(last,0,0,W,H);
  const u=b+2,st=P(b,-.55,.5);                                                         // the eyes pop on, look round, then the channel changes behind the head
  if(st>0){for(let y=0;y<H;y+=16)if(rnd(y*.7+Math.floor(t*30))<st*1.6)for(let x=0;x<W;x+=16)rect(x,y,16,16,rnd(x*.37+y*1.13+Math.floor(t*30))>.5?'#D8D3C6':'#1A130E')}
  const n=num('shock').map((v,j)=>lerp(v,num('joy')[j],io(P(u,.9,.3)))),z=1+.05*Math.exp(-u*4)*Math.cos(u*16);
  (b>-.32?head:head2d)({...HOME,h:HOME.h*z,yaw:0,pit:0,n,m:u<.95?'O':'grin',gz:u<.25?[0,0]:u<1.15?[Math.cos(-Math.PI/2+(u-.25)*7)*.95,Math.sin(-Math.PI/2+(u-.25)*7)*.95]:[0,-.1],bl:0,edge:P(b,-1.1,.4),cart:spring(P(u,.02,.55))||.001,flip:1},b,t,0,pod);return}
 base(b,t);const a=nx(),j=io(P(b,0,.45));
 if(j<1){a.x=lerp(HOME.x,a.x,j);a.y=lerp(HOME.y,a.y,j)-Math.sin(j*Math.PI)*90;a.h=lerp(HOME.h,a.h,j);a.rot+=Math.sin(j*Math.PI)*-.2;a.yaw*=j}
 const off=P(b,END-(SCR?.8:1),.45);if(off>=1)return;if(off>0){a.yaw+=off*7;const z=1-inn(off);a.h*=Math.max(.001,z);a.y-=off*200;a.rot+=off*off*4}
 if(a.dark){g.globalAlpha=1;rect(0,0,W,H,'#000')}
 g.save();head(a,b,t,L,pod);if(a.fx&&off==0)fxd(a.fx,b,t,a.x,a.y,a.h,a.lb);g.restore();}};
mk('broadcast',(b,t)=>SC.broadcast(b,t),18,null,null,false);mk('broadcast_full',(b,t)=>SC.broadcast_full(b,t),60,SCRIPT,TV,false);mk('broadcast_v2',(b,t)=>SC.broadcast_v2(b,t),76,SCRIPT2,TV,false);
mk('podcast_full',(b,t)=>SC.podcast_full(b,t),60,SCRIPT,pods,true);mk('podcast_v2',(b,t)=>SC.podcast_v2(b,t),76,SCRIPT2,pods,true);
// CLEAN: just the client's own head, no cartoon features. Clip -> film leader -> "I'm <name>" screen, then the untouched reel.
const hb=document.createElement('canvas');hb.width=W;hb.height=H;const hx=hb.getContext('2d');
SC.face_broadcast_clean=(bb,tt)=>{const PB=21,b=bb-PB,t=tt-PB*B,S=HEAD3D.S,ease=(a,d)=>io(P(b,a,d)),fr=Math.floor(t*30),im=b<0?intro.length*FACE.rep:0;window.HEADSHOT=b<7;
 const st=P(b,-.55,.5),draw=(x,y,h,yaw,pit,rim)=>{HEAD3D.rim(rim);const s=h/HEAD3D.hp;g.drawImage(HEAD3D.render(yaw,pit),x-S*s/2,y-S*s/2,S*s,S*s)};
 if(b<0){const f=Math.floor((tt+1e-4)*60);g.drawImage(f<im?window._cur:last,0,0,W,H);if(st>0){for(let y=0;y<H;y+=16)if(rnd(y*.7+fr)<st*1.6)for(let x=0;x<W;x+=16)rect(x,y,16,16,rnd(x*.37+y*1.13+fr)>.5?'#D8D3C6':'#1A130E');draw(HOME.x,HOME.y,HOME.h,0,0,0)}return}
 SC.broadcast(b,t);if(b>=7)return;
 const j=ease(0,.6),m=ease(3,.7),drift=Math.sin(t*1.1),x=lerp(lerp(HOME.x,540,j),660,m),y=lerp(lerp(HOME.y,905,j),555,m)+drift*5,h=lerp(lerp(HOME.h,640,j),530,m)*(1+.03*P(b,3.7,3.3));
 const yaw=-.5*ease(.1,.5)+1.0*ease(1,.45)-.5*ease(2,.45)-.34*m+.62*ease(4.6,2.2)+drift*.03,pit=.1*m;                      // one slow look per count, then a slow turn while the name types on
 const o=g;g=hx;g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,W,H);
 if(b>=3){const q=g.createRadialGradient(x,y,60,x,y,h*.85);q.addColorStop(0,`rgba(255,178,26,${.26*m})`);q.addColorStop(1,'rgba(255,178,26,0)');rect(0,0,W,H,q)}draw(x,y,h,yaw,pit,b<3?.6:lerp(.6,3.2,m));g=o;
 const s0=Math.floor(b),gl=Math.max(0,1-P(b,s0,.28))*(s0==0||s0==3?.8:.25);                                                                          // same tracking tear as the tube, so the head belongs to the broadcast
 for(let y=0;y<H;y+=40)g.drawImage(hb,0,y,W,40,gl>.02?(rnd(y+fr)-.5)*220*gl*gl*(rnd(y*3+fr)>.45?1:0):0,y,W,40);
 if(b>=3){g.fillStyle='rgba(0,0,0,.13)';for(let q=0;q<H;q+=6)if(q>y-h*.6&&q<y+h*.6)g.fillRect(x-h*.5,q,h,3)}};
const fr0=window.frame;window.frame=async(i,fps)=>{if(String(K).startsWith('face_')){const f=Math.floor((i+.06)*60/fps);const q=Math.floor(f/(FACE.rep||1));if(q<intro.length)window._cur=await load('data:image/jpeg;base64,'+intro[q])}return fr0(i,fps)};
})();
