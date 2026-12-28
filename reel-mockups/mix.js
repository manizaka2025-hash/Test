/* MIX: mix-and-match collage. Each word wears its own medium and changes it on the beat; 12 fps stop motion. */
(()=>{const ink='#1B1719',crm='#F6EFDF',red='#E5432A',yel='#F7BC25',blu='#2C55DB',pnk='#F79DB9',grn='#178A5E',sky='#93CDEB',PAL=[red,yel,blu,pnk,grn,sky];
const mk=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;const o=g;g=c.getContext('2d');f();g=o;return c};
const IMG={},memo={},once=(k,f)=>memo[k]||(memo[k]=f());
window.PRE.push(async()=>{for(const k in CUTS)IMG[k]=await Promise.all(CUTS[k].slice(2).map(async u=>{const i=new Image();i.src=u;await i.decode();return i}))});
const cutC=(k,c)=>once('cut'+k+c,()=>{const[w,h]=CUTS[k],[bw,dots,sil]=IMG[k];if(!c)return bw;const tint=mk(w,h,()=>{g.drawImage(sil,0,0);g.globalCompositeOperation='source-in';rect(0,0,w,h,c)});return mk(w,h,()=>{g.drawImage(bw,0,0);g.drawImage(tint,0,0);g.drawImage(dots,0,0)})});
const shC=k=>once('sh'+k,()=>{const[w,h]=CUTS[k];return mk(w,h,()=>{g.drawImage(IMG[k][0],0,0);g.globalCompositeOperation='source-in';rect(0,0,w,h,'#120A08')})});
let F=0;                                                                                  // stop-motion frame number (12 fps)
const J=(s,a)=>(rnd(s*7.3+Math.floor(F/2)*13.7)-.5)*a;
const cut=(k,x,y,size,r=0,c=null,s=1,fx=1)=>{const[w,h]=CUTS[k],z=size/Math.max(w,h);at(x+J(size+x,5),y+J(size+y,5),r+J(x+y,.03),z*s*fx,z*s,()=>{g.globalAlpha=.32;g.drawImage(shC(k),-w/2+13/z,-h/2+17/z);g.globalAlpha=1;g.drawImage(cutC(k,c),-w/2,-h/2)})};
const jag=(w,h,s,a=9)=>{g.beginPath();const st=(x0,y0,x1,y1,q)=>{const n=Math.max(3,Math.round(Math.hypot(x1-x0,y1-y0)/20));for(let i=0;i<n;i++){const p=i/n;g.lineTo(lerp(x0,x1,p)+(rnd(s+q+i*1.7)-.5)*a,lerp(y0,y1,p)+(rnd(s+q+i*2.9+40)-.5)*a)}};st(-w/2,-h/2,w/2,-h/2,1);st(w/2,-h/2,w/2,h/2,90);st(w/2,h/2,-w/2,h/2,190);st(-w/2,h/2,-w/2,-h/2,290);g.closePath()};
const scrap=(w,h,s,c,torn=true)=>{g.globalAlpha=.3;g.fillStyle='#120A08';g.save();g.translate(11,14);jag(w+(torn?16:0),h+(torn?16:0),s,torn?12:2);g.fill();g.restore();g.globalAlpha=1;if(torn){jag(w+18,h+18,s,13);g.fillStyle='#FFFBF1';g.fill()}jag(w,h,s+3,torn?11:2);g.fillStyle=c;g.fill()};
const tape=(x,y,r,w=150)=>at(x,y,r,1,1,()=>{g.globalAlpha=.72;jag(w,46,w+x,5);g.fillStyle='#F3E2A4';g.fill();g.globalAlpha=.25;rect(-w/2,-12,w,3,'#fff');g.globalAlpha=1});
const ph=()=>{const v={};return v};
const box=(s,fam,wt=400,ls=0,st='normal')=>{setF(200,fam,wt,ls,st);g.textAlign='left';g.textBaseline='alphabetic';const m=g.measureText(s);return{l:m.actualBoundingBoxLeft,w:m.actualBoundingBoxLeft+m.actualBoundingBoxRight,a:m.actualBoundingBoxAscent,h:m.actualBoundingBoxAscent+m.actualBoundingBoxDescent}};
// put a string in a box, letting it stretch a little (that is half the fun)
const put=(s,w,h,fam,o,f)=>{const m=box(s,fam,o.wt,o.ls,o.st);let sx=w/m.w,sy=h/m.h;const mx=o.mx||1.35;sx=Math.min(sx,sy*mx);sy=Math.min(sy,sx*mx);g.save();g.scale(sx,sy);f(m.l-m.w/2,m.a-m.h/2,m,sx,sy);g.restore();return[m.w*sx,m.h*sy]};
const size=(s,w,h,fam,o)=>{const m=box(s,fam,o.wt,o.ls,o.st);let sx=w/m.w,sy=h/m.h;const mx=o.mx||1.35;sx=Math.min(sx,sy*mx);sy=Math.min(sy,sx*mx);return[m.w*sx,m.h*sy]};
const tx=(s,c)=>(x,y)=>{g.fillStyle=c;g.fillText(s,x,y)};
const die=(s,c,lw=34,oc=crm)=>(x,y)=>{g.lineJoin='round';g.strokeStyle='rgba(18,10,8,.3)';g.lineWidth=lw;g.strokeText(s,x+10,y+13);g.strokeStyle=oc;g.strokeText(s,x,y);g.fillStyle=c;g.fillText(s,x,y)};
const FT=[['Anton',400],['Capra',400],['Elite',400],['InstSerif',400],['Archivo',900],['Marker',400],['Bric',800],['VT',400]];
const STY={
 torn(s,w,h,q){s=s.toUpperCase();const o={mx:1.7},[a,b]=size(s,w-60,h-54,'Anton',o),c=[[crm,ink],[yel,ink],[red,crm],[ink,yel],[sky,ink]][q%5];scrap(a+60,b+54,q,c[0]);put(s,w-60,h-54,'Anton',o,tx(s,c[1]));tape(-a/2+10,-b/2-22,-.5)},
 fat(s,w,h,q){const c=[red,blu,grn][q%3];put(s,w-30,h-24,'Capra',{},(x,y)=>{die(s,yel,46)(x+14,y+14);tx(s,yel)(x+9,y+9);tx(s,c)(x,y)})},
 marker(s,w,h,q){put(s,w-20,h-34,'Marker',{},die(s,[ink,blu,red][q%3],36));const p=Math.min(w-30,size(s,w-20,h-34,'Marker',{})[0]);squig(-p/2,h/2-2,p/2,h/2-6,[red,yel,ink][q%3],13)},
 crt(s,w,h,q){s=s.toUpperCase();const[a,b]=size(s,w-90,h-76,'VT',{mx:1.6});g.globalAlpha=.3;rr(-a/2-34,-b/2-22,a+90,b+76,34,'#120A08');g.globalAlpha=1;rr(-a/2-45,-b/2-38,a+90,b+76,34,'#2B2A30');rr(-a/2-30,-b/2-24,a+60,b+48,22,'#07140F');put(s,w-90,h-76,'VT',{mx:1.6},(x,y)=>{tx(s,'rgba(255,60,80,.8)')(x-5+J(3,6),y);tx(s,'rgba(60,170,255,.8)')(x+5,y);tx(s,'#C9FFD8')(x,y)});for(let i=0;i<(b+48)/9;i++)rect(-a/2-30,-b/2-24+i*9,a+60,3,'rgba(0,0,0,.28)')},
 type(s,w,h,q){const[a,b]=size(s,w-64,h-60,'Elite',{});scrap(a+64,b+60,q+5,[crm,'#EAD9B4',pnk][q%3],false);g.fillStyle='rgba(44,85,219,.28)';for(let i=1;i<4;i++)g.fillRect(-a/2-32,-b/2-30+i*(b+60)/4,a+64,3);put(s,w-64,h-60,'Elite',{},(x,y)=>{g.globalAlpha=.3;tx(s,ink)(x+4,y+3);g.globalAlpha=1;tx(s,ink)(x,y)})},
 dymo(s,w,h,q){s=s.toUpperCase();const o={wt:800,ls:.12,st:'expanded',mx:1.8},[a,b]=size(s,w-70,Math.min(h-60,150),'Archivo',o);scrap(a+70,b+64,q,[blu,red,ink,grn][q%4],false);rect(-a/2-35,-b/2-26,a+70,4,'rgba(255,255,255,.35)');put(s,w-70,Math.min(h-60,150),'Archivo',o,(x,y)=>{tx(s,'rgba(0,0,0,.35)')(x+5,y+7);tx(s,'#FFFFFF')(x,y)})},
 serif(s,w,h,q){const o={mx:1.5},[a,b]=size(s,w-70,h-60,'InstSerif',o),c=[[ink,crm],[pnk,ink],[crm,red]][q%3];scrap(a+70,b+60,q+9,c[0],q%2>0);put(s,w-70,h-60,'InstSerif',o,tx(s,c[1]))},
 outline(s,w,h,q){s=s.toUpperCase();put(s,w-50,h-50,'Anton',{mx:1.6},(x,y)=>{g.lineJoin='round';const c=[red,yel,blu];for(let i=3;i>0;i--){g.strokeStyle=ink;g.lineWidth=16;g.strokeText(s,x+i*9,y+i*9);tx(s,c[i-1])(x+i*9,y+i*9)}g.strokeStyle=ink;g.lineWidth=16;g.strokeText(s,x,y);tx(s,crm)(x,y)})},
 sticker(s,w,h,q){put(s,w-50,h-50,'Bric',{wt:800,ls:-.03},(x,y)=>{die(s,[blu,red,ink][q%3],62,'#FFFFFF')(x,y);g.save();g.globalAlpha=.9;g.restore()})},
 film(s,w,h,q){s=s.toUpperCase();const o={wt:800,mx:1.7},[a,b]=size(s,w-50,h-118,'Archivo',o);scrap(a+54,b+118,q,ink,false);for(let x=-a/2-14;x<a/2+10;x+=44)for(const y of[-b/2-46,b/2+20])rr(x+(F%4)*-0,y,24,26,6,crm);rect(-a/2-27,-b/2-14,a+54,b+28,yel);put(s,w-50,h-118,'Archivo',o,tx(s,ink))},
 ransom(s,w,h,q,b=9){const L=[...s],n=L.length,ws=L.map(c=>c==' '?.5:/[.,:'?!ilI]/.test(c)?.56:/[mwMW]/.test(c)?1.3:1),tot=ws.reduce((a,c)=>a+c,0),u=Math.min(w/tot,h*.95);let X=-tot*u/2;L.forEach((c,i)=>{if(c==' '){X+=ws[i]*u;return}const r=q*3+i*5+i*i,cw=ws[i]*u,big=Math.min(h,u*2.1),[f,wt]=FT[(r+i)%8],up=rnd(r)>.45&&f!='VT'?c.toUpperCase():c,pr=[[red,crm],[crm,ink],[blu,crm],[yel,ink],[ink,crm],[pnk,ink],[grn,crm],['#fff',red]][(r+i*3)%8];
   at(X+cw/2,(rnd(r+3)-.5)*big*.12,(rnd(r+1)-.5)*.2+J(r,.03),1,1,()=>{if(/[.,]/.test(c)){g.translate(0,big*.27);scrap(cw,cw*1.05,r,pr[0],false);put(c,cw*.42,cw*.5,'Anton',{},tx(c,pr[1]));return}scrap(cw*1.02,big*(.84+rnd(r+6)*.14),r,pr[0],rnd(r+8)>.5);const small=/[:']/.test(c);if(small)put(c,cw*.4,big*(c==':'?.45:.24),f=='VT'?'Anton':f,{wt},(x,y)=>{g.translate(0,/[.,]/.test(c)?80:c=="'"?-80:0);tx(up,pr[1])(x,y)});else put(up,cw*.74,big*.6,f,{wt,mx:1.5},tx(up,pr[1]))});X+=cw})}};
const squig=(x,y,X,Y,c,w=12,p=1,seed=1)=>{const n=Math.max(4,Math.round(Math.hypot(X-x,Y-y)/34));g.strokeStyle=c;g.lineWidth=w;g.lineCap='round';g.lineJoin='round';g.beginPath();for(let i=0;i<=n*p;i++)g.lineTo(lerp(x,X,i/n)+J(i+seed,5),lerp(y,Y,i/n)+(i%2?9:-9)+J(i*3+seed,7));g.stroke();g.lineCap='butt'};
const poly=(pts,c,w,p=1)=>{g.strokeStyle=c;g.lineWidth=w;g.lineCap='round';g.lineJoin='round';g.beginPath();pts.forEach((q,i)=>{if(i<=pts.length*p)g.lineTo(q[0]+J(i*3+w,7),q[1]+J(i*5+w,7))});g.stroke();g.lineCap='butt'};
const ring=(x,y,a,b,c,p=1,w=13)=>poly(Array.from({length:44},(_,i)=>{const u=-2.2+i/43*7.2;return[x+Math.cos(u)*(a+i*.5),y+Math.sin(u)*(b+i*.3)]}),c,w,p);
const arrow=(x,y,X,Y,c,p=1,w=14)=>{const n=12,mx=(x+X)/2+(Y-y)*.25,my=(y+Y)/2-(X-x)*.25,q=Array.from({length:n+1},(_,i)=>{const t=i/n;return[(1-t)**2*x+2*t*(1-t)*mx+t*t*X,(1-t)**2*y+2*t*(1-t)*my+t*t*Y]});poly(q,c,w,p);if(p>=1){const a=Math.atan2(Y-my,X-mx);poly([[X-Math.cos(a-.5)*60,Y-Math.sin(a-.5)*60],[X,Y],[X-Math.cos(a+.5)*60,Y-Math.sin(a+.5)*60]],c,w)}};
const star=(x,y,r,c,a=0)=>at(x+J(x,5),y+J(y,5),a,1,1,()=>{g.beginPath();for(let i=0;i<24;i++){const q=i%2?r*.74:r;g.lineTo(Math.cos(i*.2618)*q,Math.sin(i*.2618)*q)}g.closePath();g.fillStyle=c;g.fill()});
// ---------- papers and backdrops, painted once ----------
const dots=(c,cell,f)=>{g.fillStyle=c;for(let y=0,j=0;y<H+cell;y+=cell*.5,j++)for(let x=(j%2)*cell/2;x<W+cell;x+=cell){const r=f(x/W,y/H)*cell*.62;if(r>.8){g.beginPath();g.arc(x,y,r,0,7);g.fill()}}};
const rays=(n,a,b)=>{rect(0,0,W,H,a);g.fillStyle=b;for(let i=0;i<n;i+=2){g.beginPath();g.moveTo(W/2,800);g.arc(W/2,800,1500,i*6.2832/n,(i+1)*6.2832/n);g.fill()}};
const BGS=[
 ()=>{rect(0,0,W,H,crm);for(let i=0;i<W;i+=54)rect(i,0,i%270?2:4,H,'rgba(44,85,219,.28)');for(let i=0;i<H;i+=54)rect(0,i,W,i%270?2:4,'rgba(44,85,219,.28)')},
 ()=>{rect(0,0,W,H,yel);dots(red,38,(x,y)=>Math.max(0,(y-.52)*1.5+x*.2-.05))},
 ()=>{rect(0,0,W,H,'#E9E0CB');setF(30,'InstSerif');const w='a story arc makes people stay clean cuts make a video tidy when to build tension and where to pay it off footage shaped around narrative arcs and viewer psychology '.split(' ');let k=0;g.globalAlpha=.42;for(let c=0;c<3;c++)for(let y=60;y<H;y+=38){let l='';while(l.length<21)l+=w[(k++*7)%w.length]+' ';T(l.slice(0,25),36+c*350,y,ink,'left')}g.globalAlpha=1;setF(150,'Anton');at(W/2,1700,0,1,1,()=>T('EXTRA! EXTRA!',0,0,'rgba(27,23,25,.55)'))},
 ()=>{rect(0,0,W,H,red);dots('#B62B18',30,(x,y)=>Math.max(0,.75-y*1.5));at(W/2,1930,0,1,1,()=>scrap(W+120,560,4,ink))},
 ()=>{rect(0,0,W,H,blu);for(let i=0;i<W;i+=60)rect(i,0,2,H,'rgba(255,255,255,.22)');for(let i=0;i<H;i+=60)rect(0,i,W,2,'rgba(255,255,255,.22)');circ(W/2,800,470,'rgba(255,255,255,.35)',4);line(W/2,200,W/2,1400,'rgba(255,255,255,.35)',3);line(0,800,W,800,'rgba(255,255,255,.35)',3)},
 ()=>{rect(0,0,W,H,pnk);for(let y=0;y<16;y++)for(let x=0;x<9;x++)if((x+y)%2)rect(x*120,y*120,120,120,'#FBD3DD')},
 ()=>{rect(0,0,W,H,'#201C22');dots('#3A333D',26,(x,y)=>.55-Math.abs(y-.42));for(let y=20;y<H;y+=104)for(const x of[18,W-68])rr(x,y,50,66,12,crm)},
 ()=>rays(28,yel,'#F2992B'),
 ()=>{rect(0,0,W,H,sky);dots('#FFFFFF',34,(x,y)=>Math.max(0,.62-y*1.4));at(W/2,1720,-.03,1,1,()=>scrap(W+200,1000,8,grn))},
 ()=>{rect(0,0,W,H,'#FBF6E8');for(let y=170;y<H;y+=74)rect(0,y,W,3,'rgba(60,130,210,.4)');rect(52,0,4,H,'rgba(229,67,42,.6)');for(let y=140;y<H;y+=560)circ(24,y,17,'#C9BFA8')},
 ()=>{['#D9D4C5','#D6B52E','#3FA9B5','#3C9A58','#B9489A','#C43A2E','#3150B0'].forEach((c,i)=>rect(i*W/7,0,W/7+1,H,c));rect(0,1500,W,H,'#201C22');for(let y=0;y<H;y+=10)rect(0,y,W,4,'rgba(0,0,0,.16)')}];
const crumple=()=>once('cr',()=>mk(W,H,()=>{rect(0,0,W,H,'#808080');for(let i=0;i<70;i++){const x=rnd(i)*W,y=rnd(i+99)*H,a=rnd(i+7)*6.28,l=300+rnd(i+3)*700,G=g.createLinearGradient(x,y,x+Math.cos(a+1.57)*90,y+Math.sin(a+1.57)*90),d=rnd(i+5)>.5;G.addColorStop(0,d?'rgba(255,255,255,.30)':'rgba(0,0,0,.26)');G.addColorStop(1,'rgba(128,128,128,0)');g.fillStyle=G;at(0,0,0,1,1,()=>{g.beginPath();const c=Math.cos(a),s=Math.sin(a);g.moveTo(x-c*l/2,y-s*l/2);g.lineTo(x+c*l/2,y+s*l/2);g.lineTo(x+c*l/3-s*160,y+s*l/3+c*160);g.lineTo(x-c*l/3-s*160,y-s*l/3+c*160);g.fill()})}
 const d=g.getImageData(0,0,W,H),a=d.data;let s=11;for(let i=0;i<a.length;i+=4){s=(s*16807)%2147483647;const n=(s/2147483647-.5)*44;a[i]+=n;a[i+1]+=n;a[i+2]+=n}g.putImageData(d,0,0)}));
const back=(k,s)=>{const c=once('bg'+k,()=>mk(W,H,BGS[k])),v=Math.floor(F/3);at(W/2+(rnd(v+s)-.5)*14,H/2+(rnd(v+s+5)-.5)*14,(rnd(v+s+9)-.5)*.008,(s%2?-1:1)*(k==2||k==9?(s%2?-1:1):1)*1.03,1.03,()=>g.drawImage(c,-W/2,-H/2))};
const pop=p=>p<=0?0:p<.34?1.1:p<.67?.96:1;                                              // three-pose stop-motion landing
// where text sits per phrase: [top, bottom]; the rest belongs to the pictures
const ZONE={0:[870,1230],1:[860,1230],2:[880,1230],3:[880,1230],4:[930,1260],5:[420,1200],6:[880,1250],7:[850,1200],8:[880,1220],9:[960,1260],10:[900,1290],11:[900,1220],12:[790,1280],13:[480,1080],14:[780,1280],15:[770,1270],16:[640,1290],17:[770,1290],18:[330,1240],19:[720,1270],20:[800,1290],22:[560,1250],23:[620,1280],24:[330,1290]};
const words=(i,lb)=>{const p=PLAN[i];if(!p.words.length)return;const z=ZONE[i],rows=Math.max(...p.words.map(w=>w[1]))+1,rh=(z[1]-z[0])/rows,bt=Math.floor(lb+1e-4);
 const st=p.words.map((w,j)=>{let s=w[2],at0=p.enter[j];for(const q of p.swaps)if(q[1]==j&&lb>=q[0]){s=q[2];at0=q[0]}return[s,at0]});
 for(let y=0;y<rows;y++){const ix=p.words.map((w,j)=>j).filter(j=>p.words[j][1]==y),ws=ix.map(j=>p.words[j][0].length+1.1),tot=ws.reduce((a,c)=>a+c,0);let X=62;ix.forEach((j,q)=>{const bw=956*ws[q]/tot,cx=X+bw/2;X+=bw;const[s,a0]=st[j],age=lb-a0;if(age<0)return;const e=pop(age/.42+.01),sd=j*3+i+(a0>p.enter[j]?Math.floor(a0):0);at(cx+J(sd,4),z[0]+rh*(y+.5)+J(sd+4,4),(rnd(sd+i)-.5)*.075+(e>1?.05:0),e,e,()=>STY[s](p.words[j][0],bw-10,rh-6,sd))})}};
const stay=['fat'];
// ---------- pictures for each phrase ----------
const face=(x,y,k,s=1)=>{star(x,y,300*s,PAL[k%6],k);cut('ear',x-270*s,y,230*s,.1,PAL[(k+2)%6],1,-1);cut('ear',x+270*s,y,230*s,-.1,PAL[(k+2)%6]);if(k%3==0)cut('eyes',x,y-70*s,340*s,0,crm);else{cut('eye',x-110*s,y-80*s,230*s,0,k%2?sky:null);cut(k%3==1?'eye':'gem',x+115*s,y-70*s,210*s,.1,PAL[(k+4)%6])}cut('mouth',x,y+150*s,270*s,0,red)};
const PIC={
 0(lb){const a=Math.sin(Math.floor(lb*8)*1.57)*.32;cut('broom',W/2+a*330,560,620,a,yel);for(let i=0;i<7;i++)star(170+i*125+J(i,30),815+J(i+9,30),18+rnd(i)*16,[ink,red,blu][i%3])},
 1(lb){const o=Math.floor(lb*8)%2;cut('scis',W/2,560,560,3.14+(o?.12:-.1),sky,1,o?.72:1.05)},
 2(lb){cut('point',W/2-40+Math.floor(lb*4)%2*40,560,600,.35,pnk);squig(120,300,420,270,ink,14)},
 3(lb){cut('vcam',W/2,560,680,-.06,red);if(Math.floor(lb*4)%2)circ(230,330,34,red)},
 4(lb){const k=['mic','film','disc','scis','vhs','clap','phones','gem','tv','bulb','radio','cam'];k.forEach((n,i)=>{const p=lb<.35+i*.13?0:1,X=165+i%4*250,Y=330+(i/4|0)*205;cut(n,p?X:W/2+(rnd(i+2)-.5)*900,p?Y:560+(rnd(i+7)-.5)*640,p?190:290,p?0:(rnd(i)-.5)*2.6,PAL[(i*5+(lb>2?Math.floor(lb*2):0))%6],lb<.5+i*.13&&p?1.2:1)});if(lb>2.4)poly([[80,1300],[1000,1296]],red,16,P(lb,2.4,.5))},
 5(){star(W/2,800,520,red,F*.02)},
 6(lb){cut('book',W/2,590,700,-.05,crm);['rocket','eye','wave','flower'].forEach((k,i)=>{if(lb>.3+i*.3)cut(k,215+i*216,330+(i%2)*70,230,(i-1.5)*.16,PAL[i],pop((lb-.3-i*.3)/.4))})},
 7(lb){[red,yel,crm,pnk].forEach((c,i)=>{g.lineWidth=52;g.strokeStyle=c;g.beginPath();g.arc(W/2,1230,840-i*52,Math.PI*1.16,Math.PI*(1.16+.68*clamp(Math.floor(lb*10)/8)));g.stroke()});const a=Math.PI*(1.2+.6*clamp(Math.floor(lb*10)/14));cut('rocket',W/2+Math.cos(a)*760,1230+Math.sin(a)*760,300,a+Math.PI*.75,yel)},
 8(lb){const s=lb>.45?0:120;cut('puzzle',W/2-150-s,560,440,0,blu);cut('puzzle',W/2+150+s,560,440,1.57,yel)},
 9(lb){face(W/2,600,Math.floor(lb*4),1.12)},
 10(lb){const k=Math.floor(lb);star(W/2,570,330,PAL[(k*2+1)%6],k);cut('dog',W/2,570,600,[0,-.16,.16,0,-.1][k],k==0?yel:PAL[(k*2+4)%6]);if(lb>.6)ring(W/2,1095,470,205,ink,P(lb,.6,1.2),15);if(lb>3.3)arrow(180,800,250,905,red,P(lb,3.3,.5))},
 11(lb){cut('moai',W/2-20,560,560,0,crm);cut('phones',W/2+30,480,520,0,yel);at(W/2,1318,-.02,1,1,()=>STY.dymo(NAME,900,120,0))},
 12(lb){cut('brain',360,530,480,-.08,pnk);cut('target',760,540,420,.08,lb>2?yel:red,pop((lb-.4)/.4));if(lb>1.2)arrow(560,330,700,360,ink,P(lb,1.2,.5))},
 13(){star(W/2,780,470,yel,F*.03);cut('pin',830,420,260,.2,red)},
 14(lb){cut('film',W/2,520,760,-.1,Math.floor(lb)%2?yel:null);cut('clap',360,560,400,lb%1<.25?-.18:.02,sky);if(lb>.6)cut('scis',780,560,390,2.6+(Math.floor(lb*4)%2)*.2,red,pop((lb-.6)/.4))},
 15(lb){const k=Math.floor(lb*2);cut('cam',330,520,460,0,yel);for(let q=0;q<3;q++)cut('slider',620+q*150,520+Math.sin(k+q*2)*60,330,0,[red,pnk,crm][q]);if(lb>2)squig(90,745,990,745,yel,14,P(lb,2,.6))},
 16(lb){const n=26,pt=i=>[110+i*860/n,600-Math.sin(i/n*Math.PI)*300];for(let i=0;i<=n;i++){if(i/n<=lb/2.6){const q=pt(i);circ(q[0]+J(i,5),q[1]+J(i+5,5),13,ink)}}const u=Math.min(n,Math.floor(lb*10)),q=pt(u);cut('ladder',190,560,250,0,crm);cut('gem',900,570,210,0,pnk);cut('rocket',q[0],q[1]-20,300,.2+u/n*1.5,red)},
 17(lb){const k=Math.floor(lb*2);cut('brain',W/2,520,640,0,pnk);cut('eye',W/2+Math.sin(k)*14,520,300,0,[null,sky,yel][k%3],k%4==3?.5:1);if(lb>1)ring(W/2,520,400,265,red,P(lb,1,.8));for(let q=0;q<8;q++)if(lb>1.8+q*.08)poly([[W/2+Math.cos(q*.785)*440,520+Math.sin(q*.785)*280],[W/2+Math.cos(q*.785)*510,520+Math.sin(q*.785)*330]],ink,13)},
 19(lb){for(let q=0;q<5;q++)if(lb>q*.25)cut(['tv','radio','vhs','clap','book'][q],300+q*122,640-q*78,270,(q%2?-1:1)*.06,PAL[(q+4)%6],pop((lb-q*.25)/.35));cut('ladder',165,480,440,-.04,crm)},
 20(lb){const v=lb*lb*30;cut('bomb',W/2+J(1,v*2),540+J(2,v*2),600*(1+lb*.12),J(3,.12),null);star(735+J(5,20),330+J(6,20),70+J(7,50),yel,F);for(let q=0;q<Math.floor(lb*8);q++)poly([[90,300+q*58],[230+rnd(q)*90,320+q*58]],yel,14)},
 22(lb){const k=['gem','bag','target','flower','pop','clap','bulb','mic','fire','disc','rocket','film'],p=out(P(lb,0,1.1));k.forEach((n,i)=>{const a=i/12*6.283+lb*.05+.26,R=lerp(120,1,0)+p*690,X=W/2+Math.cos(a)*R*.72,Y=830+Math.sin(a)*R*.98;if(Math.abs(Y-900)>330||p<.8)cut(n,X,Y,270,a+Math.floor(lb*2)*.12,PAL[(i+Math.floor(lb))%6])});if(lb>3.4)squig(110,1290,970,1285,ink,17,P(lb,3.4,.6))},
 23(lb){const k=Math.floor(lb*2);star(W/2,430,230+k%2*16,yel,k);['bulb','bulb','bulb'].forEach((n,i)=>cut(n,W/2+(i-1)*285,440+Math.abs(i-1)*40,(i==1?390:270),(i-1)*.2,(k+i)%3?crm:yel,pop((lb-i*.25)/.4)))},
 24(lb){const k=Math.floor(lb);cut('tv',215,1500,320,-.1,PAL[k%6]);cut('eyes',W/2,1490,290,0,crm);cut('phone',850,1500,320,.12,PAL[(k+3)%6]);cut('scis',930,235,200,2.4+(Math.floor(lb*4)%2)*.2,red)}};
const MONT=['mic','eye','vhs','mouth','scis','phones','gem','cam','brain','rocket','bomb'],MB=[1,8,5,4,1,8,3,5,4,1,3];
SC.mix_v2=(b,t)=>{F=Math.floor(t*12+1e-4);const i=Math.max(0,b>=76?25:PLAN.findIndex(p=>b>=p.s&&b<p.e)),p=PLAN[i],lb=b-p.s,beat=b%1;
 if(i==21){const k=Math.min(11,Math.floor(lb<2?lb*2:4+(lb-2)*4));if(k==11){rect(0,0,W,H,'#0C0A0B');return}back(MB[k],k);star(W/2,860,500,PAL[(k*5+1)%6],k);const z=lb<2?(lb*2)%1:((lb-2)*4)%1;cut(MONT[k],W/2,860,900*(z<.3?1.14:1),(rnd(k)-.5)*.3,PAL[(k*5+3)%6]);at(W/2,1400,(rnd(k+4)-.5)*.12,1,1,()=>STY[['dymo','type','torn'][k%3]](['listen','look','rewind','talk','cut','hear','shine','roll','think','launch','boom'][k],620,210,k));grade(t);return}
 const bi=Math.min(p.bg.length-1,Math.floor(i==10?lb:lb/2)),punch=beat<.09?1.022:1,z=(1+.035*lb/(p.e-p.s))*punch;
 g.save();g.translate(W/2+(rnd(F)-.5)*5,H/2+(rnd(F+70)-.5)*5);g.scale(z,z);g.translate(-W/2,-H/2);
 if(i==18){back(lb<1.5?9:7,i);const q=lb<1.5?0:Math.floor(P(lb,1.5,.7)*7)/7;if(lb>=1.5){star(W/2,790,470,red,F*.03);cut('door',W/2,1440,340,.06,sky)}
  if(q<1)for(const u of[-1,1]){const c=once('pg'+u,()=>mk(W+200,H,()=>{at(u<0?W/2-40:W/2+240,H/2,0,1,1,()=>{for(const[o,c]of[[0,'#FFFFFF'],[1,'x']]){g.beginPath();g.moveTo(u*900,-H);for(let y=-H/2;y<=H/2;y+=26)g.lineTo(-u*0+(rnd(y+7)-.5)*44+u*(o?16+rnd(y)*14:0),y);g.lineTo(u*900,H);g.closePath();if(!o){g.fillStyle=c;g.fill()}else{g.save();g.clip();const im=once('bg9',()=>mk(W,H,BGS[9]));g.drawImage(im,-W/2,-H/2);g.restore()}}})}));if(lb<1.5&&u>0)continue;if(lb>=1.5){at(W/2+u*q*760,H/2,u*q*.22,1,1,()=>g.drawImage(c,u<0?-(W/2-40):-(W/2+240),-H/2))}}
  if(lb<1.5)cut('letter',W/2,1010,520,-.05+Math.floor(lb*4)%2*.06,pnk);words(i,lb)}
 else if(i==25){back([5,8,1,0][Math.min(3,Math.floor(lb/2))],i);const rg=lb<1.5&&(lb%.7)<.42;cut('tel',W/2,480,590,rg?(F%2?.09:-.09):0,lb<1.5?red:PAL[(Math.floor(lb)*5)%6]);if(rg)for(const u of[-1,1])for(let q=0;q<3;q++)poly([[W/2+u*330,360+q*90],[W/2+u*420,330+q*110]],ink,15);
  if(lb>.3)at(W/2,905,-.03,pop((lb-.3)/.4),pop((lb-.3)/.4),()=>{const k=Math.floor(Math.max(0,lb-1.5)),n=lb<1.5?'ransom':['torn','outline','crt','fat'][Math.min(3,k)];STY[n]('DM now',930,330,3+k)});
  if(lb>2.4){const n=Math.floor(P(lb,2.4,1.5)*ME.handle.length+.01);at(W/2,1165,.012,1,1,()=>{scrap(930,140,6,crm,false);const z=fit(ME.handle,850,'Elite',400,0,'normal',92);T(ME.handle.slice(0,n),-425,z*.3,ink,'left');tape(-440,-60,-.6,120);tape(440,60,-.6,120)})}
  if(lb>4){at(W/2,1310,-.025,1,1,()=>{fit(NAME,760,'Hand',400,0,'normal',84);const w=g.measureText(NAME).width;clip(-w/2-20,-120,(w+40)*P(lb,4,.9),220,()=>{g.lineJoin='round';g.lineWidth=24;g.strokeStyle=crm;g.textAlign='center';g.strokeText(NAME,0,20);T(NAME,0,20,ink)})})}
  if(lb>5)cut('letter',890,1480,270,.12,pnk,pop((lb-5)/.4));if(lb>5.25)cut('point',220,1480,270,-1.2,yel,pop((lb-5.25)/.4))}
 else{back(p.bg[bi],i+bi);PIC[i]&&PIC[i](lb);words(i,lb)}
 g.restore();
 // torn paper flies off the lens on the bigger turns
 if([4,10,12,16,24].includes(i)&&lb<.36){const q=Math.floor(lb*10)/3.6,c=PAL[(i+1)%6];at(W/2+(i%4?1:-1)*q*1500,H/2,(i%4?1:-1)*(.08+q*.2),1,1,()=>scrap(W+260,H+300,i,c))}
 grade(t);if(b>75.4)rect(0,0,W,H,`rgba(12,10,11,${P(b,75.4,.5)})`)};
const grade=t=>{g.save();g.globalCompositeOperation='soft-light';g.globalAlpha=.62;const v=Math.floor(t*12+1e-4)%4;g.translate(v%2?W:0,v>1?H:0);g.scale(v%2?-1:1,v>1?-1:1);g.drawImage(crumple(),0,0);g.restore()};
})();
