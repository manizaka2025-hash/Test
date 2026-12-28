/* FULL REEL: "A story arc makes people stay." 60 beats. [start,end,lines,bg,fg,accent,special] */
(()=>{const ink='#131417',lime='#D6F53C',vio='#7B5CFF',cor='#FF6B4A',bone='#EFEEE9',A='Archivo';
const C=[[0,1,['Clean'],bone,ink],[1,2,['cuts'],ink,bone,,'cut'],[2,3,['make a'],bone,ink],[3,4,['video'],ink,bone],[4,8,['tidy.'],bone,ink,,'tidy'],
[8,9,['A'],ink,lime],[9,11,['story'],vio,bone],[11,13,['arc'],lime,ink,,'arc'],[13,14,['makes'],ink,bone],[14,15,['people'],cor,ink],[15,20,['stay.'],lime,ink,,'stay'],
[20,21,["I’m a"],ink,bone],[21,23,['content','strategist'],vio,bone],[23,24,['and'],ink,bone],[24,26,['video','editor'],cor,ink],
[26,28,['who shapes','footage'],bone,ink,vio],[28,30,['around','narrative','arcs'],ink,bone,lime],[30,32,['and viewer','psychology:'],vio,bone,lime],
[32,35,['how to','open,'],lime,ink,,'open'],[35,37,['when','to build'],ink,bone,,'build'],[37,38,['tension'],cor,ink,,'tension'],
...Array.from({length:4},(_,k)=>[38+k/2,38.5+k/2,['#'+k],...[[ink,lime],[bone,ink],[vio,bone],[cor,ink]][k]]),
...Array.from({length:8},(_,k)=>[40+k/4,40.25+k/4,['#'+(k==7?9:[4,5,0,6,1,8,3][k])],...[[lime,ink],[ink,cor],[bone,vio],[cor,ink],[ink,lime],[vio,lime],[bone,cor],['#000','#000']][k]]),
[42,46,['and where','to pay','it off.'],lime,ink,,'pay'],[46,49,['Would','you like a','few ideas'],bone,ink,vio],[49,52,['on how I’d','approach','one of your','videos?'],vio,bone,lime],[52,60,['DM now'],ink,bone,,'dm']];
const pts=[[0,.04],[8,.1],[15,.42],[20,.24],[32,.42],[35,.5],[42,1],[46,.72],[52,.4],[60,.2]];
const ten=v=>{v=clamp(v,0,60);let i=0;while(i<pts.length-2&&v>pts[i+1][0])i++;const[a,x]=pts[i],[b,y]=pts[i+1],u=(v-a)/(b-a);return x+(y-x)*u*u*(3-2*u)};
const face=(s,z)=>setF(z,A,800,-.045,'expanded');
const big=(s,max=330,w=900)=>fit(s,w,A,800,-.045,'expanded',max);
const lines=(L,lb,f,acc,cy=720,gap=.13)=>{const n=L.length,zs=L.map(s=>big(s,n>3?185:n>2?215:n>1?250:330)),z0=Math.min(...zs.map((z,i)=>z)),h=zs.map(z=>z*.98),tot=h.reduce((a,x)=>a+x);let y=cy-tot/2;
 L.forEach((s,i)=>{const p=out(P(lb,i*gap,.5));setF(zs[i],A,800,-.045,'expanded');clip(0,y-zs[i]*.08,W,h[i]+zs[i]*.14,()=>T(s,90,y+h[i]*.5+(1-p)*h[i]*1.15,acc&&i==n-1?acc:f,'left','middle'));y+=h[i]})};
const mont=(k,p,bg,f,cy)=>{
 if(k==0){big(NAME,999,2600);T(NAME,W/2-p*260+200,cy,f,'center','middle')}
 if(k==1)for(let i=0;i<27;i++){const h=60+620*Math.abs(Math.sin(i*1.7+p*2))*rnd(i+2);rr(60+i*36,cy-h/2,20,h,10,f)}
 if(k==2){g.strokeStyle=f;g.lineWidth=18;g.beginPath();for(let i=0;i<=60;i++){const v=i;g.lineTo(90+i*15,1060-ten(v)*720)}g.stroke();const v=42*Math.min(1,p*1.3);circ(90+v*15,1060-ten(v)*720,44,lime)}
 if(k==3)for(let i=0;i<9;i++){big(NAME,999,900);T(NAME,W/2+(i%2?-1:1)*80*p,270+i*110,f,'center','middle')}
 if(k==4)for(let i=5;i>0;i--)circ(W/2,cy,i*95+p*40,i%2?f:bg)
 if(k==5){g.beginPath();g.moveTo(350,cy-300);g.lineTo(870,cy);g.lineTo(350,cy+300);g.fillStyle=f;g.fill()}
 if(k==6){setF(560,A,800,-.06,'expanded');T(N1[0]+N2[0]+N3[0],W/2,cy,f,'center','middle')}
 if(k==8)for(let i=0;i<14;i++)rect(0,i*100-p*100,W,50,f)};
SC.arc=(b,t)=>{const c=C.find(c=>b>=c[0]&&b<c[1])||C.at(-1),[s,e,L,bg,f,acc,sp]=c,lb=b-s,full=out(P(b,52,.8)),VH=lerp(1240,H,full),cy=720;
 clip(0,0,W,VH,()=>{rect(0,0,W,VH,bg);
  if(L[0][0]=='#')mont(+L[0][1],lb/(e-s),bg,f,cy);
  else if(sp=='cut'){const o=lb<.12?0:(1-io(P(lb,.42,.4)))*85,z=big('cuts');for(const u of[-1,1]){g.save();g.beginPath();g.moveTo(-200,cy+90);g.lineTo(1300,cy-110);g.lineTo(1300,cy+u*900);g.lineTo(-200,cy+u*900);g.clip();T('cuts',90+u*o*.8,cy+u*o*.35,f,'left','middle');g.restore()}const q=P(lb,.04,.14);if(lb<.5)line(-20,cy+66,lerp(-20,1100,q),lerp(cy+66,cy-83,q),lime,8*(1-P(lb,.2,.3))+.01)}
  else if(sp=='tidy'){big('tidy.');const ws=[...'tidy.'];let x=90;const q=out(P(lb,1,.8));g.globalAlpha=.3*q;for(const y of[cy-150,cy+105])line(0,y,W*q,y,ink,3);g.globalAlpha=1;ws.forEach((h,i)=>{const w=g.measureText(h).width,p=io(P(lb,.15+i*.22,.45));at(x+w/2+(1-p)*(rnd(i+3)-.5)*320,cy+(1-p)*(rnd(i+9)-.5)*640,(1-p)*(rnd(i+5)-.5)*2.2,1,1,()=>T(h,-w/2,0,f,'left','middle'));line(x,cy-150-46,x,cy-150-46+34*P(lb,1.2+i*.1,.2)+.1,cor,5);x+=w})
  }else if(sp=='arc'){const p=out(P(lb,0,1.1));g.lineCap='round';g.strokeStyle=ink;g.lineWidth=22;g.beginPath();for(let i=0;i<=60;i++){const a=Math.PI*(1-i/60*p);g.lineTo(W/2+Math.cos(a)*400,1010-Math.sin(a)*330)}g.stroke();g.lineCap='butt';setF(290,A,800,-.02,'expanded');[...'arc'].forEach((h,i)=>{const q=spring(P(lb,.15+i*.18,1)),a=[-.42,0,.42][i];at(W/2+Math.sin(a)*(i==1?0:760),1420-Math.cos(a)*(i==1?775:770)+(1-q)*400,a,q,q,()=>T(h,0,0,ink,'center'))});const a=Math.PI*(1-p);circ(W/2+Math.cos(a)*400,1010-Math.sin(a)*330,40,cor)}
  else if(sp=='stay'){const z=1+.1*lb/5,p=out(P(lb,0,.4));at(W/2,cy,0,z,z,()=>{big('stay.',330,880);T('stay.',0,(1-p)*250,f,'center','middle')})}
  else if(sp=='open'){const p=out(P(lb,1,.9));rect(0,0,W,VH,ink);const h=VH/2*(1-p*.35);if(lb>.9){big('open,',330);T('open,',90,cy-90,lime,'left','middle')}rect(0,0,W,h,lime);rect(0,VH-h,W,h,lime);big('how to',lerp(250,170,p));const y=lb<1?cy:lerp(cy,h-110,p);clip(0,0,W,lb<1?VH:h,()=>T('how to',90,y+(1-out(P(lb,0,.5)))*300,ink,'left','middle'))}
  else if(sp=='build'){for(let i=0;i<9;i++){const p=out(P(lb,i*.2,.35));rect(i*120,VH-VH*.1*(i+1)*p,120,VH,i%2?'#2A2150':'#3A2C78')}lines(L,lb,f,lime,cy)}
  else if(sp=='tension'){const p=lb,sh=9*p;setF(300,A,800,-.03,'expanded');const w0=g.measureText('tension').width;for(const u of[-1,1])line(u<0?-10:1090,cy,W/2+u*lerp(130,440,p),cy,ink,14);at(W/2+(rnd(Math.floor(t*30))-.5)*sh*2,cy+(rnd(Math.floor(t*30)+9)-.5)*sh*2,0,lerp(280,900,out(p))/w0,lerp(2.1,.95,out(p)),()=>{rect(-w0/2-30,-140,w0+60,280,cor);T('tension',0,0,ink,'center','middle')})}
  else if(sp=='pay'){const cs=[vio,cor,bone,vio];for(let i=0;i<34;i++){const a=rnd(i)*6.283,q=out(P(b,42,2.4)),r=430+(200+rnd(i+50)*800)*q;at(W/2+Math.cos(a)*r,cy+Math.sin(a)*r+q*q*160,a+q*5*(rnd(i+7)-.5),1,1,()=>rr(-60-rnd(i)*50,-24,120+rnd(i)*100,48,9,cs[i%4]))}const k=1+.16*(1-out(P(lb,0,.5)));at(W/2,cy,0,k,k,()=>{g.translate(-W/2,-cy);lines(L,lb+.4,f,null,cy,.1)})}
  else if(sp=='dm'){const y0=700,p=spring(P(lb,0,1.3));at(90,y0+150,0,p,p,()=>{rr(0,-330,900,330,70,lime);g.beginPath();g.moveTo(80,-20);g.lineTo(60,78);g.lineTo(210,-20);g.fillStyle=lime;g.fill();if(lb<1.5&&lb>.35)for(let i=0;i<3;i++)circ(330+i*120,-165-Math.max(0,Math.sin(lb*9-i))*45,34,ink);else if(lb>=1.5){const q=spring(P(lb,1.5,.9));at(450,-160,0,q,q,()=>{fit('DM now',780,A,800,-.045,'expanded');T('DM now',0,0,ink,'center','middle')})}});
   if(lb>2.4){const h=ME.handle.slice(0,Math.floor(P(lb,2.4,1.7)*ME.handle.length));fit(ME.handle,900,'Mono',400,-.03,'normal',84);T(h+(lb%1<.5?'▏':''),90,1060,lime,'left')}
   ME.name.forEach((n,i)=>{const q=out(P(lb,4+i*.12,.6));setF(112,A,800,-.045,'expanded');clip(0,1150+i*112,W,118,()=>T(n,90,1250+i*112+(1-q)*130,bone,'left'))})}
  else lines(L,lb,f,acc);
  if(lb<.07&&b>.1&&b<41.7){g.globalAlpha=.4;rect(0,0,W,VH,'#fff');g.globalAlpha=1}
 });
 if(full<1){g.save();g.translate(0,full*760);rect(0,1240,W,H,'#0B0C0E');rect(0,1240,W,4,'#2b2d33');
  const z=io(P(b,11,2))*(1-io(P(b,19,1.6))),px=lerp(200,17,z),ctr=lerp(b,30,z),X=v=>W/2+(v-ctr)*px,bend=out(P(b,11,2)),base=lerp(1410,1530,bend),Y=v=>base-ten(v)*190*bend;
  for(let v=0;v<=60;v+=z>.5?2:.5){const x=X(v);if(x>-9&&x<W)line(x,1258,x,v%1?1268:1280,'#5b5e68',2)}
  C.forEach(c=>{if(c[3]=='#000')return;const x=X(c[0]),w=(c[1]-c[0])*px;if(x>W||x+w<0)return;const on=b>=c[0]&&b<c[1],y=Y((c[0]+c[1])/2),col=c[3]==ink?'#3a3d47':c[3];const h=lerp(104,64,z);at(x+w/2,y+52,Math.atan2(Y(c[1])-Y(c[0]),w)*.7*bend,1,1,()=>{rr(-w/2+1.5,-h/2,Math.max(2,w-3),h,Math.min(10,w/4),col);if(on){g.strokeStyle='#fff';g.lineWidth=5;g.stroke()}if(w>90)clip(-w/2,-h/2,w-8,h,()=>{setF(28,A,700);const d=c[3]==ink?bone:ink;T(L===c[2]||c[2][0][0]!='#'?c[2].join(' '):'',-w/2+16,-12,d,'left');for(let j=0;j<w/62;j++)rect(-w/2+16+j*62,8,52,28,'rgba(0,0,0,.2)')})})});
  if(bend>0){g.strokeStyle=lime;g.lineWidth=5;g.beginPath();const v0=Math.max(0,ctr-W/2/px),v1=Math.min(60,ctr+W/2/px),end=lerp(v0,v1,bend);for(let i=0;i<=90;i++){const v=lerp(v0,end,i/90);g.lineTo(X(v),Y(v)-20)}g.stroke();circ(X(b),Y(b)-20,13,'#fff')}
  const wy=1690;rr(X(0),wy-46,60*px,92,10,'#2A2150');for(let x=Math.max(0,X(0));x<Math.min(W,X(60));x+=6){const a=lvl((ctr+(x-W/2)/px)*B);rect(x,wy-a*42,4,Math.max(3,a*84),vio)}
  const xp=X(b);line(xp,1250,xp,1745,'#fff',5);g.beginPath();g.moveTo(xp-20,1246);g.lineTo(xp+20,1246);g.lineTo(xp,1278);g.fillStyle='#fff';g.fill();g.restore()}
};})();
