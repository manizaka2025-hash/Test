/* STUDIO LIGHTS: type sits in a dark studio and only exists where light lands.
   Each lamp keeps its own light map with its own cast shadow, so overlapping gels give true coloured shadows. */
(()=>{const mkc=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return[c,c.getContext('2d')]};
const[mk,mx]=mkc(W,H),[fc,fx]=mkc(W,H),[mb,mbx]=mkc(540,960),[la,lx]=mkc(540,960),[lp,px]=mkc(540,960),[lf,lfx]=mkc(540,960),[ry,rx]=mkc(270,480),[r2,r2x]=mkc(270,480);
const wrm=[255,212,150],cool=[140,190,255],day=[255,244,228],mag=[255,48,130],teal=[20,215,195],R_=[255,40,40],G_=[40,255,70],B_=[60,80,255];
const rgb=(c,i,a=1)=>`rgba(${c.map(v=>Math.min(255,v*i)|0).join()},${a})`;
const strike=l=>l<.05?1.25:l<.12?.12:l<.17?.8:l<.2?.4:1+.25*Math.exp(-(l-.2)*5);          // lamp ignition
const ST='condensed',FT='Archivo';
const block=(L,cy,c,o={})=>{const n=L.length,zs=L.map(w=>fit(w,o.w||900,FT,900,-.02,ST,o.z||[0,470,370,300,245][n])),hs=zs.map(z=>z*.84),tot=hs.reduce((a,x)=>a+x);let y=cy-tot/2;L.forEach((w,j)=>{setF(zs[j],FT,900,-.02,ST);T(w,W/2,y+hs[j]*.5+zs[j]*.345,c);y+=hs[j]})};
const stage=(draw,Ls,o={})=>{const wall=o.wall??1;
 {const s=g;g=mx;g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,W,H);draw('#fff');g=s}
 mbx.globalCompositeOperation='copy';mbx.drawImage(mk,0,0,540,960);mbx.globalCompositeOperation='source-in';mbx.fillStyle='#000';mbx.fillRect(0,0,540,960);
 lx.globalCompositeOperation=lfx.globalCompositeOperation='source-over';lx.fillStyle='#07070a';lx.fillRect(0,0,540,960);lfx.fillStyle=o.amb||'#0d0d11';lfx.fillRect(0,0,540,960);lx.globalCompositeOperation=lfx.globalCompositeOperation='lighter';
 for(const l of Ls){if(l.i<.01)continue;px.globalAlpha=1;px.globalCompositeOperation='source-over';px.fillStyle='#000';px.fillRect(0,0,540,960);
  px.save();px.translate(l.tx/2,l.ty/2);px.rotate(l.rot||0);px.scale(l.ex||1,l.ey||1);const gr=px.createRadialGradient(0,0,0,0,0,l.r/2),h=l.hard??.55;gr.addColorStop(0,rgb(l.c,l.i));gr.addColorStop(h,rgb(l.c,l.i*.82));gr.addColorStop(Math.min(.99,h+(1-h)*.55),rgb(l.c,l.i*.2));gr.addColorStop(1,'rgb(0,0,0)');px.fillStyle=gr;px.beginPath();px.arc(0,0,l.r/2,0,7);px.fill();px.restore();
  if(l.gobo){px.fillStyle='#000';px.save();l.gobo(px);px.restore()}
  lfx.drawImage(lp,0,0);
  const dx=l.tx-l.x,dy=l.ty-l.y,m=Math.hypot(dx,dy)||1,sh=(l.sh??90)/2;px.globalAlpha=.3;for(let q=1;q<=12;q++)px.drawImage(mb,dx/m*sh*q/12,dy/m*sh*q/12);px.globalAlpha=1;lx.drawImage(lp,0,0)}
 const wg=g.createLinearGradient(0,0,0,H);wg.addColorStop(0,'#4d494f');wg.addColorStop(.66,'#5e5a5f');wg.addColorStop(.7,'#413e43');wg.addColorStop(1,'#2c2a2e');rect(0,0,W,H,wg);g.globalAlpha=.05;for(let q=0;q<9;q++)rect(q*135,0,2,1290,'#000');g.globalAlpha=1;
 g.globalCompositeOperation='multiply';g.drawImage(la,0,0,W,H);if(wall<1)rect(0,0,W,H,`rgba(0,0,0,${1-wall})`);g.globalCompositeOperation='source-over';
 if(o.back)glow(o.back.x,o.back.y,o.back.r||900,o.back.c,o.back.i);
 // beams
 g.globalCompositeOperation='screen';for(const l of Ls){if(l.i<.01||l.beam===0)continue;const a=Math.atan2(l.ty-l.y,l.tx-l.x),d=Math.hypot(l.tx-l.x,l.ty-l.y),w=l.r*(l.ey||1)*.62;g.save();g.translate(l.x,l.y);g.rotate(a);const gr=g.createLinearGradient(0,0,d,0);const k=(l.beam??.2)*l.i;gr.addColorStop(0,rgb(l.c,1,k));gr.addColorStop(.5,rgb(l.c,1,k*.4));gr.addColorStop(1,rgb(l.c,1,0));g.fillStyle=gr;for(const f of[1,.8,.6]){g.globalAlpha=.5;g.beginPath();g.moveTo(0,-26);g.lineTo(d,-w*f);g.lineTo(d,w*f);g.lineTo(0,26);g.fill()}g.restore()}g.globalAlpha=1;g.globalCompositeOperation='source-over';
 // solid letters: dark sides, then the lit face
 fx.globalCompositeOperation='copy';fx.drawImage(lf,0,0,W,H);fx.globalCompositeOperation='destination-in';fx.drawImage(mk,0,0);
 if(o.back){g.save();draw('#050507');g.restore();g.globalAlpha=o.face??.25;g.drawImage(fc,0,0);g.globalAlpha=1;rays(o.back);g.globalAlpha=.68;draw('#060608');g.globalAlpha=1}
 else{g.save();for(let q=7;q>0;q--){g.save();g.translate(q*1.1,q*2);if(q==7)draw('#040405');g.globalAlpha=.16;g.drawImage(fc,0,0);g.restore()}g.restore();draw('#0b0b0e');g.drawImage(fc,0,0)}
};
const glow=(x,y,r,c,i)=>{g.globalCompositeOperation='screen';const gr=g.createRadialGradient(x,y,0,x,y,r);gr.addColorStop(0,rgb([255,250,240],1,Math.min(1,i)));gr.addColorStop(.25,rgb(c,1,.75*i));gr.addColorStop(.6,rgb(c,.8,.22*i));gr.addColorStop(1,rgb(c,1,0));g.fillStyle=gr;g.fillRect(0,0,W,H);g.globalCompositeOperation='source-over'};
const rays=({x,y,c,i,r=900})=>{rx.globalCompositeOperation='source-over';rx.fillStyle='#000';rx.fillRect(0,0,270,480);const gr=rx.createRadialGradient(x/4,y/4,0,x/4,y/4,r/5);gr.addColorStop(0,rgb([255,250,240],i));gr.addColorStop(.5,rgb(c,.7*i));gr.addColorStop(1,'rgb(0,0,0)');rx.fillStyle=gr;rx.fillRect(0,0,270,480);rx.drawImage(mb,0,0,270,480);
 r2x.globalCompositeOperation='copy';r2x.globalAlpha=1;r2x.fillStyle='#000';r2x.fillRect(0,0,270,480);r2x.globalCompositeOperation='lighter';for(let q=0;q<30;q++){const s=1+q*.045;r2x.globalAlpha=(1-q/30)*.085;r2x.drawImage(ry,x/4*(1-s),y/4*(1-s),270*s,480*s)}g.globalCompositeOperation='screen';g.drawImage(r2,0,0,W,H);g.globalCompositeOperation='source-over'};
const lamp=(x,y,tx,ty,c,i,s=1)=>{at(x,y,Math.atan2(ty-y,tx-x),s,s,()=>{rr(-120,-52,120,104,18,'#101013');rect(-120,-52,120,5,'#2c2c33');for(const u of[-1,1]){g.beginPath();g.moveTo(-6,u*50);g.lineTo(52,u*84);g.lineTo(52,u*92);g.lineTo(-10,u*58);g.fillStyle='#1b1b20';g.fill()}g.beginPath();g.ellipse(0,0,14,46,0,0,7);g.fillStyle=i>.02?rgb(c.map(v=>v*.4+153),Math.min(1.1,i)):'#26262c';g.fill()});if(i>.02)glow(x,y,230*s,c,.55*Math.min(1.2,i))};
const dust=(t,x,y,r,a)=>{g.globalCompositeOperation='screen';for(let q=0;q<46;q++){const X=(rnd(q)*W+t*18*(rnd(q+90)-.3)+W)%W,Y=(rnd(q+200)*1300+t*-14*(rnd(q+9)+.3)+2600)%1300+100,d=Math.hypot(X-x,Y-y)/r;if(d<1){g.globalAlpha=(1-d)*a*(.4+.6*Math.sin(t*2+q)**2);circ(X,Y,1.5+rnd(q+5)*3.5,'#FFE9C8')}}g.globalAlpha=1;g.globalCompositeOperation='source-over'};
SC.studio_full=(b,t)=>{const i=segAt(b),[s,e,ln,sp]=SCRIPT[i],lb=b-s,U=ln.map(x=>x.toUpperCase()),CY=760,L=lvl(t),k=sp=='mont'?cutAt(b):0,mp=cutP(b),z=1+.02*lb/(e-s);
 if(k==11){rect(0,0,W,H,'#000');return}rect(0,0,W,H,'#000');
 const dr=c=>{at(W/2,CY,0,z,z,()=>{g.translate(-W/2,-CY);block(U,CY,c)})},st=strike(lb),key=(x,y,tx,ty,r,c,q=1,o={})=>({x,y,tx,ty,r,c,i:q,...o});
 const show=(Ls,o={},d=dr)=>{stage(d,Ls,o);Ls.forEach(l=>{if(l.fix!==0)lamp(l.x,l.y,l.tx,l.ty,l.c,l.i,l.fs||1)})};
 if(sp=='cut'){const a=-.2,q=io(P(lb,.05,.55)),w=lerp(8,520,io(P(lb,.5,.4)));show([key(1130,260,W/2,CY,1300,day,1.15,{sh:60,beam:.1,gobo:p=>{p.translate(270,380);p.rotate(a);const c=lerp(-420,0,q)*(lb<.6?1:0);p.fillRect(-900,-900,1800,900-w/2+c*.5);p.fillRect(-900,w/2+c*.5,1800,900)}})]);g.globalCompositeOperation='screen';if(lb<.6)at(W/2,CY+lerp(-420,0,q),a,1,1,()=>rect(-900,-4,1800,8,'rgba(255,240,215,.85)'));g.globalCompositeOperation='source-over'}
 else if(sp=='tidy'){const xs=[150,345,540,735,930];show(xs.map((x,j)=>{const p=io(P(lb,.3+j*.18,1.1));return key(x,190,lerp(W/2+Math.sin(t*3+j*2.1)*470,x,p),lerp(CY+Math.cos(t*2.6+j*1.7)*420,CY,p),lerp(330,430,p),j%2?cool.map((v,q)=>lerp(v,wrm[q],p)):wrm,.95,{ey:1,sh:50,beam:.16,fs:.62,hard:.7})}))}
 else if(sp=='arc'){const p=io(P(lb,0,1.8)),a=Math.PI*(1-p),lx_=W/2+Math.cos(a)*430,ly=880-Math.sin(a)*560;const d=c=>{[...'ARC'].forEach((h,j)=>{setF(400,FT,900,-.02,ST);at(W/2+(j-1)*265,j==1?850:960,(j-1)*.28,1,1,()=>T(h,0,140,c))})};stage(d,[key(lx_,ly,W/2,930,1150,wrm,1.1,{sh:260,beam:0})]);g.setLineDash([3,22]);g.lineCap='round';g.strokeStyle='rgba(255,220,170,.5)';g.lineWidth=6;g.beginPath();for(let q=0;q<=50;q++){const u=Math.PI*(1-q/50);g.lineTo(W/2+Math.cos(u)*430,880-Math.sin(u)*560)}g.stroke();g.setLineDash([]);g.lineCap='butt';glow(lx_,ly,330,wrm,1);circ(lx_,ly,30,'#FFF6E4')}
 else if(sp=='stay'){const p=P(lb,0,4.6);show([key(W/2,170,W/2,CY,lerp(1250,860,io(p)),wrm,1.08*Math.min(1,st),{hard:.72,ey:.8,sh:90,beam:.3})]);dust(t,W/2,560,620,.9)}
 else if(sp=='open'){const p=lb<1?.07+.05*out(P(lb,0,.4)):lerp(.12,1,out(P(lb,1,.9))),w=1000*p,d=c=>{block(['HOW TO'],lb<1?CY:lerp(CY,560,out(P(lb,1,.6))),c,{z:330});if(lb>=1)block(['OPEN,'],930,c,{z:470})};stage(d,[key(W/2,150,W/2,CY,1500,day,1.15,{sh:70,beam:0,gobo:q=>{q.fillRect(0,0,270-w*.27,960);q.fillRect(270+w*.27,0,540,960)}}),key(W/2,150,W/2,560,800,cool,lb<1?1.0*out(P(lb,0,.3)):.2,{beam:0,sh:20})]);const wd=w*.54;for(const u of[-1,1]){const x=W/2+u*wd;rect(u<0?-20:x,0,u<0?x+20:W-x+20,1290,'rgba(6,6,8,.62)');line(x,0,x,1290,'rgba(255,240,215,.75)',5)}}
 else if(sp=='build'){const n=6;show(Array.from({length:n},(_,j)=>key(90+j*180,1240,90+j*180,CY,520,j%2?cool:wrm,P(lb,j*.24,.05)?.85*Math.min(1.2,strike(lb-j*.24)):0,{ex:.6,ey:1.5,sh:110,beam:.2,fs:.7})))}
 else if(sp=='tension'){const f=.75+.4*(rnd(Math.floor(t*30))>.3*lb+.15?1:.25),r=lerp(1300,560,out(lb));show([key(-20,240,lerp(300,W/2,lb),CY,r,mag,f,{hard:.8,sh:180}),key(1100,240,lerp(780,W/2,lb),CY,r,[255,120,40],f,{hard:.8,sh:180})]);g.globalAlpha=1}
 else if(sp=='mont'){const m=k%4,n=[N1,N2,N3][k/4|0].toUpperCase(),d1=c=>block([n],880,c,{z:620,w:980}),dl=c=>block([n[0]],880,c,{z:1250,w:980}),none=()=>{},f=1.15-.5*mp;
  if(m==0)stage(d1,[],{back:{x:W/2,y:lerp(700,1000,mp),c:[wrm,cool,mag][k/4|0],i:f,r:1100},face:0,wall:.7});
  if(m==1)stage(none,[key(300,0,390,700,760,R_,1,{hard:.93,beam:.1}),key(780,0,690,700,760,G_,1,{hard:.93,beam:.1}),key(540,1900,540,960+mp*40,760,B_,1,{hard:.93,beam:.1})]);
  if(m==2){const q=Math.floor(mp*4+.01);show(Array.from({length:4},(_,j)=>key(-10,400+j*330,900,400+j*330,560,[wrm,teal,mag,cool][j],j<=q?1:.0,{fs:1.1,beam:.45,sh:10})),{},none)}
  if(m==3)show([key(k%8==3?-20:1100,300,W/2,880,1500,[teal,wrm,mag][k/4|0],f,{sh:320,hard:.7})],{},dl)}
 else if(sp=='pay'){const p=out(P(lb,0,.5));stage(c=>{const q=1+.1*(1-p);at(W/2,CY,0,q,q,()=>{g.translate(-W/2,-CY);block(U,CY,c,{z:330})})},[key(60,140,W/2,CY,1500,wrm,.95,{sh:0,beam:0}),key(1020,140,W/2,CY,1500,day,.5,{sh:0,beam:0})],{back:{x:W/2+Math.sin(lb*1.2)*160,y:CY-40,c:wrm,i:1.15+L*.35,r:1350},face:.0,wall:.9});[90,315,540,765,990].forEach((x,j)=>{const q=P(lb,j*.1,.05);lamp(x,190,W/2,CY,wrm,q*1.1,.75)});dust(t,W/2,CY,900,.9)}
 else if(sp=='dm'){const on=lb>1.5?strike(lb-1.5):.16+.1*Math.max(0,Math.sin(lb*9)),bx=90,by=410,bw=900,bh=470;stage(()=>{},[key(W/2,by+bh/2,W/2,by+bh/2,1700,day,.75*Math.min(1.1,on),{beam:0,fix:0})]);
   const bub=()=>{const r=70;g.beginPath();g.moveTo(bx+r,by);g.arcTo(bx+bw,by,bx+bw,by+bh,r);g.arcTo(bx+bw,by+bh,bx,by+bh,r);g.lineTo(bx+270,by+bh);g.lineTo(bx+75,by+bh+110);g.lineTo(bx+115,by+bh);g.arcTo(bx,by+bh,bx,by,r);g.arcTo(bx,by,bx+bw,by,r);g.closePath();g.lineJoin='round'};bub();g.fillStyle=rgb([255,240,214],clamp(on,.14,1));g.fill();g.save();bub();g.clip();const gr=g.createRadialGradient(W/2,by+bh/2,80,W/2,by+bh/2,620);gr.addColorStop(0,`rgba(255,255,255,${.7*Math.min(1,on)})`);gr.addColorStop(1,'rgba(214,150,70,.35)');g.fillStyle=gr;g.fillRect(0,by-20,W,bh+160);g.restore();bub();g.strokeStyle='#08080a';g.lineWidth=16;g.stroke();
   if(lb<1.5)for(let q=0;q<3;q++){const a=Math.max(0,Math.sin(lb*9-q));circ(330+q*210,by+bh/2,48,rgb(wrm,.25+a*.9));if(a>.1)glow(330+q*210,by+bh/2,200,wrm,a*.6)}else{fit('DM NOW',800,FT,900,-.02,ST);const zz=fit('DM NOW',800,FT,900,-.02,ST,400);T('DM NOW',W/2,by+bh/2+zz*.35,'#0a0a0c')}
   glow(W/2,by+bh/2,900,wrm,.26*Math.min(1.1,on));
   if(lb>2.4){const p=P(lb,2.4,1.5),zz=fit(ME.handle,880,FT,800,-.02,'normal',104);const x=lerp(-200,1280,p);const w=g.createLinearGradient(x-260,0,x+30,0);w.addColorStop(0,'rgba(255,226,180,1)');w.addColorStop(1,'rgba(255,226,180,.06)');T(ME.handle,W/2,1130,p>=1?'rgb(255,226,180)':w);if(p<1)glow(x,1100,240,wrm,.5)}if(lb>4){g.globalAlpha=P(lb,4,.6);nameLine(1240,'#C9CBD6',FT,600,74,-.01,'normal');g.globalAlpha=1}dust(t,W/2,640,800,.6)}
 else{const V={0:()=>show([key(150,170,W/2,CY,1200,day,1.1*st,{sh:130})]),
  2:()=>{stage(dr,[key(W/2,1300,W/2,CY,1500,cool,.5,{beam:0,sh:0})],{back:{x:W/2,y:CY,c:cool,i:1.05*st,r:1050},face:0})},
  3:()=>show([key(200,190,W/2-20,CY,1250,R_,1*st,{sh:120,beam:.12}),key(540,150,W/2,CY,1250,G_,1*st,{sh:120,beam:.12}),key(880,190,W/2+20,CY,1250,B_,1.1*st,{sh:120,beam:.12})]),
  5:()=>show([key(W/2,160,W/2,CY+60,760,wrm,1.1*st,{hard:.85,sh:70,beam:.35})]),
  6:()=>show([key(1110,200,W/2,CY,1350,wrm,1.15,{sh:90,beam:.1,gobo:p=>{p.translate(270,380);p.rotate(-.16);for(let q=-9;q<10;q++)p.fillRect(-700,q*62+((lb*22)%62),1400,24)}})]),
  8:()=>show([key(-30,CY-120,W/2,CY,1350,[255,120,40],1.1*st,{sh:240})]),
  9:()=>show([key(120,180,330,CY,640,wrm,1.05*st,{hard:.8}),key(960,180,750,CY,640,cool,P(lb,.3,.05)*1.1,{hard:.8})]),
  11:()=>show([key(930,170,W/2,CY,1200,day,1.1*st,{sh:130})]),
  12:()=>show([key(100,180,W/2,CY-90,1150,teal,1*st,{sh:120}),key(980,180,W/2,CY+90,1150,mag,P(lb,.5,.05)*1.0,{sh:120})]),
  13:()=>show([key(W/2,160,W/2,CY,900,wrm,1.05*st,{hard:.8,beam:.3})]),
  14:()=>stage(dr,[key(W/2,1300,W/2,CY,1500,wrm,.4,{beam:0,sh:0})],{back:{x:lerp(250,830,io(P(lb,0,2))),y:CY,c:[255,140,60],i:1.15*st,r:1050},face:0}),
  15:()=>{const x=lerp(150,930,io(P(lb,0,1.3)));show([key(W/2,150,x,CY,lerp(560,1300,io(P(lb,1,.6))),wrm,1.1,{hard:.75,beam:.3})])},
  16:()=>{const a=Math.PI*(1-P(lb,0,1.8));show([key(W/2+Math.cos(a)*470,560-Math.sin(a)*380,W/2,CY,1350,day,1.05,{sh:220})])},
  17:()=>{stage(dr,[key(W/2,CY,W/2,CY,1250,[200,130,255],.95*st,{beam:0,sh:0}),key(60,160,W/2,CY,1300,cool,.4,{sh:100})]);g.globalCompositeOperation='screen';for(const[w,a]of[[46,.12],[22,.35],[9,.95]]){g.globalAlpha=a*Math.min(1,st);g.lineWidth=w;g.strokeStyle='#D9B8FF';g.beginPath();g.ellipse(W/2,CY,505,470,0,0,7);g.stroke()}g.globalAlpha=1;g.globalCompositeOperation='source-over'},
  23:()=>show([key(120,170,W/2,CY,1500,wrm,1*st,{sh:110}),key(960,170,W/2,CY,1500,day,.45,{sh:110})]),
  24:()=>show([key(960,170,W/2,CY,1500,cool,1*st,{sh:110}),key(120,170,W/2,CY,1500,day,.5,{sh:110})])};V[i]()}
 if(sp!='mont'&&sp!='dm'){const bd=bendAt(b),Y=v=>1580-lerp(.3,ten(v),bd)*210,X=v=>90+v*15;g.strokeStyle='#000';g.lineWidth=7;g.beginPath();for(let v=0;v<=60;v++)g.lineTo(X(v),Y(v));g.stroke();g.strokeStyle='#3a3a42';g.lineWidth=3;g.stroke();for(let v=0;v<=60;v+=2){const on=clamp((b-v)*3),y=Y(v)+15;if(on>0){glowS(X(v),y,26+ten(v)*46,on*(.35+.5*ten(v)))}circ(X(v),y,8,on>0?'#FFF0D2':'#2b2b32')}}
 const v=g.createRadialGradient(W/2,820,560,W/2,900,1300);v.addColorStop(0,'rgba(0,0,0,0)');v.addColorStop(1,'rgba(0,0,0,.6)');rect(0,0,W,H,v)};
const glowS=(x,y,r,a)=>{g.globalCompositeOperation='screen';const gr=g.createRadialGradient(x,y,0,x,y,r);gr.addColorStop(0,`rgba(255,205,130,${a})`);gr.addColorStop(1,'rgba(255,180,90,0)');g.fillStyle=gr;g.fillRect(x-r,y-r,2*r,2*r);g.globalCompositeOperation='source-over'};
})();
