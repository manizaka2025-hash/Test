const [N1,N2,N3]=ME.name, NAME=ME.name.join(' ');
/* 1 — TIMELINE: the edit is visible while you watch it */
SC.timeline=(b,t)=>{
 const ink='#131417',lime='#D6F53C',vio='#7B5CFF',cor='#FF6B4A',bone='#EFEEE9',A='Archivo';
 const cl=[[0,1,'Press',ink,bone],[1,3,'play.',lime,ink],[3,4,"I'm",bone,ink],[4,5,N1,vio,bone],[5,6,N2,cor,ink],[6,7,N3,lime,ink],
  [7,8,ME.roles[0],ink,lime],[8,9,ME.roles[1],vio,bone],[9,10,ME.roles[2],cor,ink],[10,11,'On the beat.',bone,ink],
  ...Array.from({length:8},(_,k)=>[11+k/4,11.25+k/4,'#'+k,[lime,ink,cor,bone,vio,lime,ink,cor][k],[ink,lime,ink,vio,bone,vio,cor,bone][k]]),[13,18,NAME,ink,bone]];
 const c=cl.find(c=>b>=c[0]&&b<c[1])||cl.at(-1),full=out(P(b,13,.7)),VH=lerp(1240,H,full),lb=b-c[0];
 clip(0,0,W,VH,()=>{ rect(0,0,W,VH,c[3]); const cy=lerp(700,860,full),f=c[4];
  if(c[2][0]=='#'){const k=+c[2][1],p=lb*4;
   if(k==0){fit(NAME,2600,A,800,-.04,'expanded');T(NAME,W/2-p*260+200,cy,f,'center','middle')}
   if(k==1)for(let i=0;i<27;i++){const h=60+620*Math.abs(Math.sin(i*1.7+p*2))*rnd(i+2);rr(60+i*36,cy-h/2,20,h,10,f)}
   if(k==2){g.strokeStyle=f;g.lineWidth=14;g.beginPath();g.moveTo(140,1050);g.bezierCurveTo(140+600*p,1050,340,330,940,330);g.stroke();for(const[x,y]of[[140,1050],[940,330]])at(x,y,.785,1,1,()=>rect(-34,-34,68,68,f))}
   if(k==3)for(let i=0;i<9;i++){fit(NAME,900,A,800,-.03,'expanded');T(NAME,W/2+(i%2?-1:1)*(80*p),270+i*110,i==4?f:ink,'center','middle')}
   if(k==4)for(let i=5;i>0;i--)circ(W/2,cy,i*95+p*40,i%2?f:c[3])
   if(k==5){g.save();g.translate(W/2,cy);g.beginPath();g.moveTo(-190,-300);g.lineTo(330,0);g.lineTo(-190,300);g.closePath();g.fillStyle=f;g.fill();g.restore()}
   if(k==6){setF(560,A,800,-.06,'expanded');T(N1[0]+N2[0]+N3[0],W/2,cy,f,'center','middle')}
   if(k==7)for(let i=0;i<14;i++)rect(0,i*100-p*100,W,50,f);
  }else if(b>=13){const p=out(P(b,13,1));ME.name.forEach((n,i)=>{const z=fit(n,900,A,800,-.045,'expanded',210);T(n,90,cy-190+i*205+(1-out(P(b,13+i*.12,.9)))*260,i==2?lime:f,'left','middle')});
   const q=out(P(b,14,.8));rect(90,cy+345,900*q,6,lime);fit(ME.line.length>ME.handle.length?ME.line:ME.handle,890,'Mono',400,-.03,'normal',78);g.globalAlpha=P(b,14.2,.3);T(ME.line,90,cy+445,f,'left');T(ME.handle,90,cy+545,lime,'left');g.globalAlpha=1;
  }else{const p=out(P(lb,0,.55)),words=c[2].split(' '),n=words.length;
   words.forEach((w,i)=>{const z=fit(w,900,A,800,-.045,'expanded',330),y=cy+(i-(n-1)/2)*(n>1?235:0),pi=out(P(lb,i*.14,.5));
    clip(0,y-190,W,380,()=>T(w,90,y+(1-pi)*330,f,'left','middle'))});
   if(c[2]=='play.'){const s=spring(P(lb,.5,1.1));at(840,1010,0,s,s,()=>{circ(0,0,92,ink);g.beginPath();g.moveTo(-26,-42);g.lineTo(46,0);g.lineTo(-26,42);g.fillStyle=lime;g.fill()})}
  }
  if(lb<.09&&b>.1&&b<13){g.globalAlpha=.55;rect(0,0,W,VH,'#fff');g.globalAlpha=1}
 });
 if(full<1){g.save();g.translate(0,full*760);rect(0,1240,W,H,'#0B0C0E');rect(0,1240,W,4,'#2b2d33');const px=240,X=v=>W/2+(v-b)*px;
  for(let v=-4;v<20;v+=.25){const x=X(v);if(x>-20&&x<1100)line(x,1262,x,v%1?1274:1290,'#5b5e68',2)}
  setF(30,'Mono');const fr=Math.floor(t*30);T(`00:00:${String(Math.floor(fr/30)).padStart(2,'0')}:${String(fr%30).padStart(2,'0')}`,40,1335,lime,'left');
  cl.forEach((c,i)=>{const x=X(c[0]),w=(c[1]-c[0])*px;if(x>W||x+w<0)return;const on=b>=c[0]&&b<c[1],col=c[3]==ink?'#33363f':c[3];
   rr(x+2,1365,w-4,112,10,col);if(on){g.lineWidth=5;g.strokeStyle='#fff';g.stroke()}
   if(w>100)clip(x+2,1365,w-10,112,()=>{setF(28,A,700);T(c[2],x+18,1402,c[3]==ink?bone:ink,'left')});
   if(w>100)clip(x+2,1365,w-10,112,()=>{for(let j=0;j<w/64;j++)rect(x+18+j*64,1424,54,36,'rgba(0,0,0,.22)')})});
  for(let r=0;r<2;r++){const y=1492+r*104;rr(X(0),y,18*px,94,10,r?'#2A2150':'#22301b');g.fillStyle=r?vio:lime;for(let x=Math.max(0,X(0));x<W;x+=6){const v=b+(x-W/2)/px,a=v<18?lvl((v+r*.02)*B)*(r?.6:1):0;g.fillRect(x,y+47-a*44,4,Math.max(3,a*88))}}
  line(W/2,1250,W/2,1700,'#fff',5);g.beginPath();g.moveTo(W/2-22,1246);g.lineTo(W/2+22,1246);g.lineTo(W/2,1282);g.fillStyle='#fff';g.fill();g.restore()}
};
/* 2 — WAVEFORM: type behaves like a signal */
const wb=buf();
SC.waveform=(b,t)=>{const red='#E6331F',blk='#160807',cr='#FFE9D6',L=lvl(t);const F='Anton';
 const mont=b>=11&&b<13,k=Math.floor((b-11)*4);let bg=red,fg=blk;
 if(b>=3&&b<7){bg=blk;fg=red} if(b>=7&&b<11){[bg,fg]=[[red,cr],[cr,red],[blk,cr],[red,blk]][Math.floor(b-7)]} if(mont)[bg,fg]=[[cr,red],[blk,cr],[red,blk]][k%3]; if(b>=13){bg=red;fg=cr}
 rect(0,0,W,H,bg);
 const bars=(cy,amp,c,n=54,sp=.012,w=11)=>{for(let i=0;i<n;i++){const d=Math.abs(i-(n-1)/2),a=lvl(Math.max(0,t-d*sp))*(.35+.65*rnd(i*3+Math.floor(t*15)*.01));const h=8+a*amp;rr(W/2+(i-(n-1)/2)*W/n-w/2,cy-h/2,w,h,w/2,c)}};
 const wavy=(draw,amt,freq=.02)=>{into(wb,draw);for(let y=0;y<H;y+=6){const e=lvl(Math.max(0,t-Math.abs(y-900)/5200));g.drawImage(wb,0,y,W,6,Math.sin(y*freq+t*22)*amt*e,y,W,6)}};
 const three=(c,top,bot,bias)=>{const w=ME.name.map((_,i)=>.28+bias(i)),s=w.reduce((a,x)=>a+x);let y=top;ME.name.forEach((n,i)=>{const h=(bot-top)*w[i]/s;n=n.toUpperCase();setF(300,F);g.textAlign='left';g.textBaseline='alphabetic';const m=g.measureText(n),ah=m.actualBoundingBoxAscent,mw=m.actualBoundingBoxRight+m.actualBoundingBoxLeft;at(70,y+h-14,0,940/mw,Math.max(.01,(h-28)/ah),()=>T(n,m.actualBoundingBoxLeft,0,c,'left'));y+=h})};
 if(b<3){const p=io(P(b,.1,2.5)),a0=2.4,a=a0+p*4.5,R=lerp(210,330,p);
  for(let i=0;i<=30;i++){const q=i/30,an=a0+q*4.5;line(W/2+Math.cos(an)*(R+50),1080+Math.sin(an)*(R+50),W/2+Math.cos(an)*(R+(i%5?85:110)),1080+Math.sin(an)*(R+(i%5?85:110)),q<=p?cr:blk,10)}
  circ(W/2,1080,R*(1+L*.1),blk);line(W/2+Math.cos(a)*R*.45,1080+Math.sin(a)*R*.45,W/2+Math.cos(a)*R*.86,1080+Math.sin(a)*R*.86,cr,26);
  setF(170,F);T(String(Math.round(p*11)),W/2,1085,red,'center','middle');
  wavy(()=>{setF(lerp(150,215,p),F);T('TURN IT UP',W/2,520,blk)},20+100*p);
 }else if(b<7){const f=Math.floor(b-3);if(f<1){const p=out(P(b,3,.4));bars(960,1500*p,fg);into(wb,()=>{setF(520,F);T("I'M",W/2,1150,cr)});g.drawImage(wb,0,0)}
  else wavy(()=>three(cr,270,1530,i=>{const s=out(P(b,4+i,.3)),e=P(b,5+i,.45);return s*(1.9-1.2*out(e)*(i<2?1:0))+(b>=4+i?L*.9*(i==f-1?1:.2):-.27)}),34,.012);
 }else if(b<11){const i=Math.floor(b-7),lb=b-7-i,s=(ME.roles[i]||'All in sync').toUpperCase().split(' ');bars(960,1750,fg,40,.008,15);
  const o=1+.35*(1-out(P(lb,0,.4)));const hh=290;rect(0,960-s.length*hh/2-40,W,s.length*hh+80,bg);wavy(()=>s.forEach((w,j)=>{const z=fit(w,900,F,400,0,'normal',340);at(W/2,960+(j-(s.length-1)/2)*hh,0,o,o,()=>T(w,0,8,fg,'center','middle'))}),60*(1-P(lb,0,.7))+10);
 }else if(mont){const p=(b-11)*4-k;
  if(k%4==0)three(fg,250,1550,i=>i==(k/4)%3?3:.1);
  if(k%4==1)for(let i=9;i>0;i--)circ(W/2,960,i*110*(1+p*.2),i%2?fg:bg);
  if(k%4==2)bars(960,2600,fg,18,.004,40);
  if(k%4==3){setF(1300,F);T((k<4?N1:N3)[0],W/2,960,fg,'center','middle')}
 }else{const p=out(P(b,13,.6));g.globalAlpha=1;for(let i=0;i<6;i++){const q=P(b,13+i*.12,2.6);if(q>0&&q<1){g.globalAlpha=1-q;circ(W/2,820,out(q)*1100,blk,26*(1-q)+2)}}g.globalAlpha=1;
  wavy(()=>three(cr,lerp(100,400,p),lerp(1800,1280,p),i=>1+L*.7*Math.sin(t*9+i*2)),18,.012);
  g.globalAlpha=P(b,14,.4);fit(ME.handle,920,'Mono',400,-.03,'normal',76);T(ME.line,W/2,1390,blk);T(ME.handle,W/2,1490,cr);g.globalAlpha=1;}
};
/* 3 — KEYFRAME: easing is the character */
SC.keyframe=(b,t)=>{const mint='#CDE9D6',fo='#0E3329',pk='#FF4D97',ye='#FFD84A',wh='#fff',F='Bric';
 const mont=b>=11&&b<13,k=Math.floor((b-11)*4);let bg=mint,fg=fo;if(b>=7&&b<11)[bg,fg]=[[fo,mint],[pk,fo],[ye,fo],[mint,pk]][Math.floor(b-7)];if(mont)[bg,fg]=[[pk,wh],[fo,ye],[mint,pk],[ye,fo]][k%4];if(b>=13)[bg,fg]=[fo,mint];
 rect(0,0,W,H,bg);const dia=(x,y,s,c)=>at(x,y,Math.PI/4,1,1,()=>rr(-s/2,-s/2,s,s,s*.12,c));
 const grid=c=>{g.globalAlpha=.14;for(let x=0;x<=W;x+=108)line(x,0,x,H,c,2);for(let y=0;y<=H;y+=108)line(0,y,W,y,c,2);g.globalAlpha=1};
 const track=(c,s,e,n)=>{line(120,1500,960,1500,c,4);for(let i=0;i<=n;i++)dia(lerp(120,960,i/n),1500,(b>=s+(e-s)*i/n)?40:24,b>=s+(e-s)*i/n?pk==bg?wh:pk:c);const x=lerp(120,960,P(b,s,e-s));line(x,1440,x,1560,c,5)};
 if(b<3){grid(fo);const p=P(b,.15,2.3),x0=150,y0=1300,x1=930,y1=720,bz=u=>[x0*(1-u)**3+3*(x0+520)*u*(1-u)**2+3*(x1-520)*u*u*(1-u)+x1*u**3,y0*(1-u)**3+3*y0*u*(1-u)**2+3*y1*u*u*(1-u)+y1*u**3];
  const h=out(P(b,0,.8));line(x0,y0,x0+520*h,y0,pk,5);line(x1,y1,x1-520*h,y1,pk,5);circ(x0+520*h,y0,18,pk);circ(x1-520*h,y1,18,pk);
  const u=io(p);g.strokeStyle=fo;g.lineWidth=16;g.lineCap='round';g.beginPath();for(let i=0;i<=80;i++){const[x,y]=bz(u*i/80);i?g.lineTo(x,y):g.moveTo(x,y)}g.stroke();g.lineCap='butt';dia(x0,y0,52,fo);if(p>=1)dia(x1,y1,52*spring(P(b,2.4,.6)),fo);
  const[bx,by]=bz(u),[cx,cy]=bz(clamp(u+.01)),[ax,ay]=bz(clamp(u-.01)),v=(p<1&&p>0)?clamp(p<.5?p*2:2-2*p):0;at(bx,by-10,Math.atan2(cy-ay,cx-ax),1+v*.8,1-v*.4,()=>circ(0,0,58,pk));
  setF(230,F,800,-.05);[...'Ease'].reduce((x,ch,i)=>{T(ch,x,400+(1-spring(P(b,.05+i*.12,1)))*-300*(b<2?1:1),fo,'left');return x+g.measureText(ch).width},130);
  if(b>1)at(130,610,0,1,1,()=>{const s=spring(P(b,1.2,1));clip(-20,-220,900,290,()=>T('in.',-(1-s)*500,0,pk,'left'))});
 }else if(b<7){grid(fo);const im=spring(P(b,3,.9));at(130,430,0,im,im,()=>{setF(150,F,400,-.04);T("I'm",0,0,fo,'left')});
  ME.name.forEach((n,r)=>{const z=fit(n,840,F,800,-.05,'normal',290);let x=130;[...n].forEach((ch,i)=>{const s=4+r+i*.07;for(let q=3;q>=0;q--){const p=P(b-q*.07,s,.95);if(p<=0||(q&&P(b,s,.95)>.75))continue;const y=700+r*255-(1-spring(p))*520;g.globalAlpha=q?.16:1;const w=g.measureText(ch).width,sq=q?0:(1-p)*Math.sin(p*18)*.22;at(x+w/2,y,0,1+sq,1-sq,()=>T(ch,-w/2,0,q||r==1?pk:fo,'left'));g.globalAlpha=1}x+=g.measureText(ch).width})});track(fo,3,7,4);
 }else if(b<11){const i=Math.floor(b-7),lb=b-7-i,s=(ME.roles[i]||'Smooth, always').split(' '),dir=i%2?-1:1;
  const pos=u=>(1-out(P(u,0,.55)))*1300*-dir+inn(P(u,.72,.28))*1500*dir;
  s.forEach((w,j)=>{const z=fit(w,880,F,800,-.05,'normal',300);for(let q=5;q>=0;q--){const u=lb-q*.035-j*.05,x=pos(u),v=pos(u)-pos(u-.03);g.globalAlpha=q?.12:1;g.save();g.translate(W/2+x,800+j*270);g.transform(1+Math.min(.5,Math.abs(v)/900),0,clamp(-v/500,-.6,.6),1,0,0);T(w,0,0,fg);g.restore()}g.globalAlpha=1});
  g.strokeStyle=fg;g.lineWidth=6;g.strokeRect(390,1230,300,230);g.lineWidth=9;g.beginPath();for(let q=0;q<=40;q++){const u=q/40,y=u<.55?out(u/.55)*.5:u<.72?.5:.5+.5*inn((u-.72)/.28);g.lineTo(390+300*u,1460-230*y)}g.stroke();const u=lb,y=u<.55?out(u/.55)*.5:u<.72?.5:.5+.5*inn((u-.72)/.28);circ(390+300*u,1460-230*y,20,bg==ye||bg==fo?pk:wh);
 }else if(mont){const p=(b-11)*4-k,ch=(N1+N2+N3);
  if(k%4==0){for(let q=0;q<12;q++)at(W/2,900,q*.13+p*.3,1.1-q*.08,undefined,()=>{g.lineWidth=16;g.strokeStyle=q%2?fg:fo;g.strokeRect(-430,-430,860,860)})}
  if(k%4==1)for(let q=0;q<35;q++)dia(108+216*(q%5),250+216*Math.floor(q/5),60+100*Math.abs(Math.sin(q+p*2)),fg);
  if(k%4==2){const z=fit(k<4?N1:N3,980,F,800,-.05,'normal',430);for(let q=0;q<7;q++)T(k<4?N1:N3,W/2,440+q*220+p*30,q==3?fg:fo)}
  if(k%4==3)for(let q=0;q<7;q++){const a=q/6;circ(lerp(150,930,a),1250-Math.sin(a*Math.PI)*800,110,q==Math.floor(p*7)?pk:fg)}
 }else{const f=spring(P(b,13,1.4));for(let i=0;i<14;i++){const a=i/14*6.283,r=out(P(b,13,1.2))*900;dia(W/2+Math.cos(a)*r,820+Math.sin(a)*r,70*(1-P(b,13,1.2)),i%2?pk:ye)}
  ME.name.forEach((n,r)=>{fit(n,840,F,800,-.05,'normal',290);const p=spring(P(b,13+r*.1,1.3));at(120,640+r*245,0,1,Math.max(.01,p),()=>T(n,0,0,r==1?pk:mint,'left'))});
  const q=out(P(b,14,1));line(130,1230,130+820*q,1230,mint,5);dia(130,1230,36,ye);dia(130+820*q,1230,36,ye);g.globalAlpha=P(b,14.4,.4);setF(70,F,400);T(ME.line,120,1345,mint,'left');setF(76,F,800,-.02);T(ME.handle,120,1445,ye,'left');g.globalAlpha=1}
};
/* 4 — CUT & PASTE: stop-motion on a cutting mat, stepped at 12 fps */
SC.cutpaste=(b0,t0)=>{const mat='#0F5B4E',wh='#FBFAF5',ye='#FFC933',re='#E5412D',pk='#F8B9CB',ink='#191512';const st=Math.floor(t0*12+.02)/12,b=b0>=11&&b0<13?b0:Math.max(Math.floor(b0)*(b0-Math.floor(b0)<.05?1:0),st/B),boil=Math.floor(t0*6);
 const fo=['Archivo','InstSerif','Marker','Anton','Mono'],pal=[[wh,ink],[ye,ink],[re,wh],[pk,re],[ink,wh]];
 const mont=b>=11&&b<13,k=Math.floor((b-11)*4);const bg=mont?[ye,re,pk,wh][k%4]:mat;rect(0,0,W,H,bg);
 if(!mont){for(let x=0;x<=W;x+=60)line(x,0,x,H,x%300?'rgba(255,255,255,.07)':'rgba(255,255,255,.2)',2);for(let y=0;y<=H;y+=60)line(0,y,W,y,y%300?'rgba(255,255,255,.07)':'rgba(255,255,255,.2)',2)}
 const paper=(x,y,w,h,r,c,seed,f,sc=1)=>at(x,y,r+(rnd(seed+boil)-.5)*.025,sc,sc,()=>{g.beginPath();const pts=[];const N=7;for(let i=0;i<N;i++)pts.push([-w/2+w*i/N,-h/2]);for(let i=0;i<N;i++)pts.push([w/2,-h/2+h*i/N]);for(let i=0;i<N;i++)pts.push([w/2-w*i/N,h/2]);for(let i=0;i<N;i++)pts.push([-w/2,h/2-h*i/N]);pts.forEach(([a,d],i)=>g.lineTo(a+(rnd(seed*9+i)-.5)*w*.035,d+(rnd(seed*7+i)-.5)*Math.min(18,h*.07)));g.closePath();g.shadowColor='rgba(0,0,0,.38)';g.shadowBlur=16;g.shadowOffsetY=10;g.fillStyle=c;g.fill();g.shadowColor='transparent';f&&f()});
 const tape=(x,y,r)=>at(x,y,r,1,1,()=>rect(-85,-22,170,44,'rgba(255,236,170,.72)'));
 const ransom=(s,cy,maxW,start,step,seed,hmax=300)=>{const n=s.length,cw=Math.min(maxW/n,hmax*.72),h=Math.min(hmax,cw*1.42);[...s].forEach((c,i)=>{const bb=start+i*step;if(b<bb||c==' ')return;const e=seed*13+i*5,q=pal[Math.floor(rnd(e)*5)],f=fo[Math.floor(rnd(e+1)*4)],x=W/2+(i-(n-1)/2)*cw,y=cy+(rnd(e+2)-.5)*h*.16,ne=b-bb<.17;paper(x,y,cw*1.04,h*(.86+rnd(e+4)*.2),(rnd(e+3)-.5)*.22,q[0],e,()=>{const ch=rnd(e+6)>.45?c.toUpperCase():c;fit(ch,cw*.78,f,800,0,'normal',h*.78);T(ch,0,h*.03,q[1],'center','middle')},ne?1.35:1)})};
 const dots=(x,y,R,c)=>{for(let i=-R;i<=R;i+=26)for(let j=-R;j<=R;j+=26){const d=Math.hypot(i,j)/R;if(d<1)circ(x+i+((j/26)&1)*13,y+j,13*(1-d)+2,c)}};
 if(b<3){dots(820,1330,330,'rgba(255,201,51,.9)');ransom('Cut',560,820,.05,.22,3,420);ransom('it',930,500,1,.25,8,380);ransom('out.',1300,860,1.5,.25,5,380);
  const p=P(b,.3,2.4);g.setLineDash([26,18]);line(0,1560,W*p,1560-60*p,wh,6);g.setLineDash([]);
  at(W*p,1560-60*p,-.05,1.5,1.5,()=>{const o=(Math.floor(st*12)%2)?.5:.12;for(const s of[-1,1])at(0,0,s*o,1,1,()=>{g.beginPath();g.moveTo(0,-9*s);g.lineTo(120,0);g.lineTo(0,9*s);g.fillStyle='#DDE3E6';g.fill();circ(-62,s*26,26,re,14);line(-38,s*14,0,0,re,14)});circ(0,0,7,ink)});
 }else if(b<7){dots(230,1330,400,'rgba(248,185,203,.55)');paper(360,400,540,240,-.08,wh,41,()=>{setF(190,'InstSerif');T("hi, I'm",0,55,ink)},b<3.2?1.3:1);if(b>=3.2)tape(190,310,-.6);ransom(N1,700,960,4,.1,11,330);ransom(N2,1010,980,5,.09,23,330);ransom(N3,1320,900,6,.11,37,360);
 }else if(b<11){for(let i=0;i<=Math.floor(b-7);i++){const lb=b-7-i,s=(ME.roles[i]||'by hand').split(' '),q=[[ye,ink],[re,wh],[pk,re],[wh,ink]][i];paper(W/2+(i-1.5)*20,900+(i-1.5)*24,860,930,[-.07,.05,-.03,.04][i],q[0],60+i,()=>{
   if(i==0){for(const y of[-420,370])for(let x=-380;x<400;x+=82)rr(x,y,48,46,6,mat)}if(i==1)for(let x=0;x<26;x++){const h=30+rnd(x+Math.floor(st*12))*150;rect(-370+x*29,300-h/2,16,h,wh)}if(i==2)for(let r=0;r<5;r++)circ(-250+r*125,310-Math.abs(Math.sin(r*.9+st*4))*110,46,r==2?ye:re);
   s.forEach((w,j)=>{fit(w,730,j?'InstSerif':'Archivo',800,-.03,'normal',300);T(w,0,-170+j*230,q[1],'center','middle')})},lb<.17?1.18:1);if(lb>.17)tape(W/2+(i-1.5)*20,435+(i-1.5)*24,.05*(i-1.5))}
 }else if(mont){const c=(N1+N2+N3)[k],q=pal[(k+2)%5];if(k%2)dots(W/2,900,620,ink);paper(W/2,900,820,1080,(rnd(k)-.5)*.5,q[0]==bg?ink:q[0],90+k,()=>{setF(900,fo[k%4],800);T(c.toUpperCase(),0,20,q[0]==bg?bg:q[1],'center','middle')});
 }else{const s=b<13.17?1.25:1;dots(W/2,860,640,'rgba(255,201,51,.45)');paper(W/2,860,900,1010,-.02,wh,120,null,s);ransom(N1,560,740,13,0,11,250);ransom(N2,790,770,13,0,23,250);ransom(N3,1030,640,13,0,37,270);tape(170,390,-.6);tape(910,375,.6);
  if(b>14)paper(W/2,1255,780,100,.02,ye,130,()=>{setF(54,'Archivo',800);T(ME.line,0,19,ink)},b<14.17?1.3:1);if(b>15)paper(W/2+30,1400,700,110,-.035,re,131,()=>{fit(ME.handle,620,'Mono');T(ME.handle,0,18,wh)},b<15.17?1.3:1)}
};
/* 5 — BROADCAST: film leader into a late-night CRT channel */
const cb=buf(),sb=document.createElement('canvas');sb.width=270;sb.height=480;const sx=sb.getContext('2d');
SC.broadcast=(b,t)=>{const am='#FFB21A',bk='#0C0704',F='VT',fr=Math.floor(t*30),seg=[0,1,2,3,4,5,6,7,8,9,10,13];let s0=0;for(const s of seg)if(b>=s)s0=s;const mont=b>=11&&b<13,k=Math.floor((b-11)*4);const gl=Math.max(mont?.5:0,1-P(b,s0,.28));
 const bars=['#D8D3C6','#D9C21A','#1CB5B0','#25A83A','#B52AA0','#C7301F','#2433B0'];
 const osd=(tl,tr)=>{setF(64,F);T(tl,90,300,am,'left');T(tr,990,300,am,'right');const f=fr%30;T(`00:0${Math.floor(t)}:${String(f).padStart(2,'0')}`,90,1540,am,'left')};
 into(cb,()=>{rect(0,0,W,H,bk);
  if(b<3){const n=3-Math.floor(b),p=b%1;rect(0,0,W,H,'#CFC6B2');g.fillStyle='rgba(12,7,4,.42)';g.beginPath();g.moveTo(W/2,900);g.arc(W/2,900,1500,-Math.PI/2,-Math.PI/2+p*6.283);g.fill();line(0,900,W,900,bk,6);line(W/2,0,W/2,H,bk,6);circ(W/2,900,430,bk,10);circ(W/2,900,380,bk,10);if(window.HEADSHOT){setF(300,F);for(const x of[190,900])T(n,x,430,bk,'center','middle')}else{setF(900,F);T(n,W/2+20,900,bk,'center','middle')}
   if(b>2){setF(96,F);T('STAND BY',W/2,1480,bk)}
  }else if(b<7){osd('▶ PLAY','CH 03');ME.name.forEach((n,i)=>{if(b<4+i)return;const cnt=Math.floor((b-4-i)*18)+1,s=n.toUpperCase();if(window.HEADSHOT){setF(330,F);T(s.slice(0,cnt),90,1062+i*202,i==2?'#FFE7B8':am,'left');return}fit(s,900,F,400,0,'normal',430);T(s.slice(0,cnt),90,810+i*290,am,'left')});setF(150,F);T("I'M"+(fr%16<8?'_':''),90,520,'#FFE7B8','left');
  }else if(b<11){const i=Math.floor(b-7),s=(ME.roles[i]||'On air').toUpperCase().split(' ');osd('INPUT '+(i+1),'CH 0'+(i+4));
   if(i==0){bars.forEach((c,j)=>rect(90+j*900/7,380,900/7+1,430,c))}
   if(i==1)for(let j=0;j<18;j++){const a=Math.ceil(lvl(Math.max(0,t-j*.012))*(.5+.6*rnd(j+fr%5))*16);for(let q=0;q<a&&q<16;q++)rect(90+j*50.5,790-q*26,40,18,q>12?'#FF4A2A':q>9?'#FFE7B8':am)}
   if(i==2){g.strokeStyle=am;g.lineWidth=6;for(const dx of[-1,1]){const pts=[];for(let q=0;q<4;q++){const a=t*4+q*1.571,r=200;pts.push([W/2+Math.cos(a)*r+dx*55,600+dx*75+Math.sin(a)*70])}g.beginPath();pts.forEach(p=>g.lineTo(...p));g.closePath();g.stroke();if(dx<0)var A=pts;else pts.forEach((p,q)=>line(...A[q],...p,am,6))}}
   if(i==3){circ(W/2,600,150+lvl(t)*50,'#FF3A20');for(let q=1;q<4;q++){g.globalAlpha=1-q*.25;circ(W/2,600,150+q*65,'#FF3A20',10)}g.globalAlpha=1}
   s.forEach((w,j)=>{fit(w,900,F,400,0,'normal',400);T(w,90,1080+j*260,j?'#FFE7B8':am,'left')});
  }else if(mont){if(k%4==0)bars.forEach((c,j)=>rect(j*W/7,0,W/7+1,H,c));if(k%4==1){rect(0,0,W,H,am);setF(1500,F);T((k<4?N1:N3)[0],W/2+30,900,bk,'center','middle')}if(k%4==2){for(let y=0;y<H;y+=16)for(let x=0;x<W;x+=16)if(rnd(x*.37+y*1.13+fr)>.5)rect(x,y,16,16,'#D8D3C6')}if(k%4==3){rect(0,0,W,H,k<4?'#2433B0':'#C7301F');for(let j=0;j<8;j++){fit(NAME.toUpperCase(),960,F);T(NAME.toUpperCase(),W/2,300+j*170,'#fff')}}
  }else{ME.name.forEach((n,i)=>{const s=n.toUpperCase();fit(s,900,F,400,0,'normal',430);T(s,90,650+i*290,i==2?'#FFE7B8':am,'left')});if(fr%24<14||b<13.5)circ(110,300,20,'#FF3A20');setF(64,F);T('ON AIR',150,320,am,'left');const a=Math.floor(P(b,14,1.4)*ME.line.length),h=Math.floor(P(b,15,1)*ME.handle.length);setF(84,F);T(ME.line.slice(0,a),90,1390,am,'left');T(ME.handle.slice(0,h),90,1475,'#FFE7B8','left')}
 });
 // tube pass: channel split, tracking tear, bloom, scanlines, vignette
 rect(0,0,W,H,'#000');g.save();const off=P(b,17,.3);if(off>0){g.translate(W/2,900);g.scale(off<.6?1:Math.max(.004,1-(off-.6)/.4),Math.max(.004,1-out(clamp(off/.6))));g.translate(-W/2,-900)}
 if(off<1){for(let y=0;y<H;y+=40){const tear=gl>.02?(rnd(y+fr)-.5)*220*gl*gl*(rnd(y*3+fr)>.45?1:0):0,tr=Math.abs(y-((t*420)%2400))<40?14:0;g.drawImage(cb,0,y,W,40,tear+tr,y,W,40)}
 const d=5+gl*26;sx.globalCompositeOperation='copy';sx.filter='blur(5px)';sx.drawImage(cb,0,0,270,480);g.globalCompositeOperation='screen';g.globalAlpha=.6;g.drawImage(sb,0,0,W,H);g.globalAlpha=.28;g.drawImage(cb,-d,0);g.drawImage(cb,d,0);g.globalAlpha=1;g.globalCompositeOperation='source-over';if(off>.05)rect(0,0,W,H,`rgba(255,240,210,${off})`)}
 g.restore();g.fillStyle='rgba(0,0,0,.17)';for(let y=0;y<H;y+=6)g.fillRect(0,y,W,3);const v=g.createRadialGradient(W/2,900,500,W/2,960,1250);v.addColorStop(0,'rgba(0,0,0,0)');v.addColorStop(1,'rgba(0,0,0,.5)');rect(0,0,W,H,v)
};
