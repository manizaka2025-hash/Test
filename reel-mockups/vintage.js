/* OFF AIR: photo cutouts (photos.js) on flat 70s colour, seen through a badly tuned television. Beats as in styles.js: name 0-3, roles 6/8, line one 10, line two 13.5, DM 18, handle 19 */
const PI_={},SIL={};PRE.push(async()=>{if(!K.startsWith('v_'))return;for(const k in PHO){const i=new Image();i.src=PHO[k][2];await i.decode();PI_[k]=i}
 for(const k in PHO){SIL[k]={};for(const c of['#D8432B','#E3A72F','#1E6E6A','#F1E4C4','#17120F']){const n=document.createElement('canvas');n.width=PHO[k][0];n.height=PHO[k][1];const x=n.getContext('2d');x.drawImage(PI_[k],0,0);if(k=='tv'){x.fillStyle=c;x.fillRect(90,160,496,392)}x.globalCompositeOperation='source-in';x.fillStyle=c;x.fillRect(0,0,n.width,n.height);SIL[k][c]=n}}});
/* --- the television: WebGL pass over the finished frame --- */
let GLX;const tvInit=()=>{const c=document.createElement('canvas');c.width=W;c.height=H;const x=c.getContext('webgl',{preserveDrawingBuffer:true,antialias:false});const sh=(t,s)=>{const q=x.createShader(t);x.shaderSource(q,s);x.compileShader(q);if(!x.getShaderParameter(q,x.COMPILE_STATUS))throw Error(x.getShaderInfoLog(q));return q};
 const p=x.createProgram();x.attachShader(p,sh(x.VERTEX_SHADER,'attribute vec2 a;varying vec2 v;void main(){v=a*.5+.5;v.y=1.-v.y;gl_Position=vec4(a,0.,1.);}'));x.attachShader(p,sh(x.FRAGMENT_SHADER,`precision highp float;varying vec2 v;uniform sampler2D s;uniform float t,wob,roll,snow,pw,band;
 float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
 vec3 yiq(vec3 c){return vec3(dot(c,vec3(.299,.587,.114)),dot(c,vec3(.596,-.274,-.322)),dot(c,vec3(.211,-.523,.312)));}
 vec3 rgb(vec3 c){return vec3(c.x+.956*c.y+.621*c.z,c.x-.272*c.y-.647*c.z,c.x-1.106*c.y+1.703*c.z);}
 vec3 S(vec2 u){return texture2D(s,clamp(u,vec2(.001),vec2(.999))).rgb;}
 void main(){vec2 q=v*2.-1.;q*=1.+vec2(.030,.022)*q.yx*q.yx;q*=vec2(1.004,1.003);vec2 e=abs(q);float edge=smoothstep(1.,.985,max(e.x,e.y))*(1.-smoothstep(.0,.02,length(max(e-vec2(.93,.96),0.)/vec2(.07,.04))-1.));
 if(pw<1.){float k=max(pw,.0025);q.y/=k;q.x/=mix(.25,1.,clamp(pw*3.,0.,1.));edge*=step(abs(q.y),1.)*step(abs(q.x),1.);}
 vec2 u=q*.5+.5;float ln=floor(u.y*480.);float y=ln/480.;
 float o=sin(y*15.+t*6.3)*.55+sin(y*41.-t*11.)*.28+sin(y*4.+t*2.1)*.5+(h(vec2(ln,floor(t*60.)))-.5)*.55;
 float bp=fract(band),bd=exp(-pow((y-bp)*17.,2.));                                   // tracking band drifting down the picture
 u.x+=wob*o+bd*(.010*sin(y*160.+t*40.)+.012*(h(vec2(ln,floor(t*30.)))-.5));
 float tp=exp(-y*26.);u.x+=tp*.05*sin(t*3.1)*(.35+wob*22.);                            // flagging at the top edge
 float yy=u.y+roll;float w=fract(yy);float bar=roll==0.?0.:smoothstep(.045,.03,abs(w-.0))+smoothstep(.955,.97,w);u.y=w;
 vec3 c=yiq(S(u));float l1=yiq(S(u+vec2(.0022,0.))).x,l2=yiq(S(u-vec2(.0022,0.))).x;c.x+=.55*(c.x-.5*(l1+l2));                     // peaking
 vec2 iq=vec2(0.);for(int i=0;i<7;i++){float d=float(i)-3.;iq+=yiq(S(u+vec2(d*.0036-.0062-wob*.16*o,.0012))).yz;}iq/=7.;             // colour bleeds sideways and sits late
 float hu=.05*sin(t*1.7+y*3.)+bd*.22;iq=mat2(cos(hu),-sin(hu),sin(hu),cos(hu))*iq*1.16;
 c.x+=.085*(yiq(S(u-vec2(.030,0.))).x-.45);                                             // ghost from the next hill
 float b=0.;for(int i=0;i<6;i++){float a=float(i)*1.047;b+=max(0.,yiq(S(u+vec2(cos(a)*.011,sin(a)*.0062))).x-.55);}c.x+=b*.055;
 float n=h(vec2(floor(u.x*540.)+floor(t*60.)*7.,ln+floor(t*60.)*13.));c.x+=(n-.5)*(.085+snow*.9+bd*.34);c.x=mix(c.x,n,snow*.55);iq*=1.-snow*.7;
 vec3 r=rgb(vec3(c.x,iq));r=mix(r,vec3(.02),clamp(bar,0.,1.));
 r*=.80+.20*cos((q.y*.5+.5)*480.*6.2832)+.10*r;                                         // 480 scan lines
 float m=mod(gl_FragCoord.x,3.);r*=m<1.?vec3(1.08,.95,.95):m<2.?vec3(.95,1.07,.95):vec3(.95,.95,1.09);
 r*=1.+.055*sin(y*5.-t*5.2);                                                            // hum bar
 r=pow(max(r,0.),vec3(.96,1.,1.05))*1.13+vec3(.022,.016,.012);
 r*=1.-.42*pow(length(q*vec2(.72,.78)),2.6);
 if(pw<1.)r=mix(vec3(1.,.97,.9)*1.1,r,clamp(pw*2.4,0.,1.));
 gl_FragColor=vec4(r*edge+vec3(.012,.010,.010)*(1.-edge),1.);}`));x.linkProgram(p);x.useProgram(p);
 x.bindBuffer(x.ARRAY_BUFFER,x.createBuffer());x.bufferData(x.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]),x.STATIC_DRAW);const a=x.getAttribLocation(p,'a');x.enableVertexAttribArray(a);x.vertexAttribPointer(a,2,x.FLOAT,false,0,0);x.bindTexture(x.TEXTURE_2D,x.createTexture());for(const[k,z]of[[x.TEXTURE_MIN_FILTER,x.LINEAR],[x.TEXTURE_MAG_FILTER,x.LINEAR],[x.TEXTURE_WRAP_S,x.CLAMP_TO_EDGE],[x.TEXTURE_WRAP_T,x.CLAMP_TO_EDGE]])x.texParameteri(x.TEXTURE_2D,k,z);
 GLX={c,x,U:n=>x.getUniformLocation(p,n)}};
const throughTV=(src,o)=>{if(!GLX)tvInit();const{x,U,c}=GLX;x.texImage2D(x.TEXTURE_2D,0,x.RGB,x.RGB,x.UNSIGNED_BYTE,src);for(const k in o)x.uniform1f(U(k),o[k]);x.drawArrays(x.TRIANGLE_STRIP,0,4);g.drawImage(c,0,0)};
const vb=buf(),ob=buf(),RD='#D8432B',MU='#E3A72F',TE='#1E6E6A',CR='#F1E4C4',IK='#17120F',CUTB=[1,2,3,6,8,10,12.5,13.5,16,18];
/* a picture that swings in on a sine wave and settles: amplitude a px, slices of 4 lines */
const osc=(draw,a,f,ph,y0=0,y1=H)=>{if(a<.6){draw();return}into(ob,draw);for(let y=y0;y<y1;y+=4)g.drawImage(ob,0,y,W,4,Math.sin(y*f+ph)*a,y,W,4)};
const tune=(b,s,draw,t,A=230)=>{if(b<s)return;const u=b-s,a=A*Math.exp(-u*7.5);osc(draw,a,.021+.02*Math.exp(-u*5),t*38)};
const pic=(k,x,y,w,r=0,echo,ea=0,t=0)=>{const z=w/PHO[k][0],h=PHO[k][1]*z;if(echo)echo.forEach((c,i)=>{const d=echo.length-i;at(x+Math.sin(t*4.2+i*1.1)*ea*d,y+Math.cos(t*3.1+i)*ea*.35*d,r,1,1,()=>g.drawImage(SIL[k][c],-w/2,-h/2,w,h))});at(x,y,r,1,1,()=>{g.shadowColor='rgba(10,5,0,.45)';g.shadowBlur=30;g.shadowOffsetX=14;g.shadowOffsetY=26;g.drawImage(PI_[k],-w/2,-h/2,w,h)})};
const trace=(y,amp,f,ph,c,w=10,x0=0,x1=W)=>{g.save();g.lineJoin='round';for(const[k,a]of[[3.4,.16],[1.8,.35],[1,1]]){g.globalAlpha=a;g.strokeStyle=c;g.lineWidth=w*k;g.beginPath();for(let x=x0;x<=x1;x+=6){const e=Math.sin(Math.PI*clamp((x-x0)/(x1-x0)));const v=y+Math.sin(x*f+ph)*amp*e*(.7+.3*Math.sin(x*f*2.7-ph*1.4));x==x0?g.moveTo(x,v):g.lineTo(x,v)}g.stroke()}g.restore()};
const rings=(x,y,cs,w,t)=>{for(let i=cs.length*4;i>0;i--){circ(x,y,i*w+((t*70)%(w*cs.length)),cs[i%cs.length])}};
const big=(s,x,y,mw,mx,c,sh,al='left',fam='Anton')=>{fit(s,mw,fam,400,fam=='Anton'?-.005:-.02,'normal',mx);if(sh)for(let i=12;i>0;i-=3)T(s,x+i,y+i,sh,al);T(s,x,y,c,al)};
const TVS=[[97,182],[130,172],[330,160],[480,161],[565,165],[580,175],[585,350],[584,535],[572,543],[340,552],[150,540],[112,532],[103,520],[91,355]];
const telly=(x,y,w,r,f,echo,t)=>{const z=w/PHO.tv[0];if(echo)echo.forEach((c,i)=>at(x+Math.sin(t*4.2+i*1.1)*22*(echo.length-i),y,r,1,1,()=>g.drawImage(SIL.tv[c],-w/2,-PHO.tv[1]*z/2,w,PHO.tv[1]*z)));at(x,y,r,z,z,()=>{g.translate(-PHO.tv[0]/2,-PHO.tv[1]/2);g.save();g.beginPath();TVS.forEach(([a,d],i)=>i?g.lineTo(a+(a<340?-4:4),d+(d<350?-4:4)):g.moveTo(a-4,d-4));g.closePath();g.clip();rect(80,150,520,410,'#0b0f10');g.translate(338,356);f(494,388);g.restore();g.shadowColor='rgba(10,5,0,.5)';g.shadowBlur=30;g.shadowOffsetY=26;g.drawImage(PI_.tv,0,0);g.shadowColor='transparent';const q=g.createLinearGradient(97,170,420,540);q.addColorStop(0,'rgba(255,255,255,.16)');q.addColorStop(.35,'rgba(255,255,255,.03)');q.addColorStop(.36,'rgba(255,255,255,0)');g.beginPath();TVS.forEach(([a,d],i)=>i?g.lineTo(a,d):g.moveTo(a,d));g.fillStyle=q;g.fill()})};
const snowf=(w,h,t,a)=>{const c=once('snowt',(W_,H_)=>{const d=g.createImageData(W_,H_);for(let i=0;i<d.data.length;i+=4){const v=Math.random()*255;d.data[i]=d.data[i+1]=d.data[i+2]=v;d.data[i+3]=255}g.putImageData(d,0,0)},400,320);g.save();g.globalAlpha=a;g.imageSmoothingEnabled=false;const s=Math.floor(t*30);g.drawImage(c,rnd(s)*150,rnd(s+5)*100,250,200,-w/2-6,-h/2-6,w+12,h+12);g.restore()};
SC.v_offair=(b,t)=>{const L=lvl(t),main=g;
 into(vb,()=>{
 if(b<1){rings(W/2,960,[MU,'#D9992A'],150,t);trace(960,430+L*160,.0125,t*9,CR,12);telly(W/2,960,1010+b*30,-.015,(w,h)=>{rect(-w/2-9,-h/2-9,w+18,h+18,TE);for(let i=0;i<8;i++)rect(-w/2-9,-h/2+((i*62+t*90)%(h+60))-40,w+18,26,'rgba(241,228,196,.10)');osc(()=>{},0,0,0);big("I'M",0,112,w*.86,300,CR,IK,'center');snowf(w,h,t,.12+.4*Math.exp(-b*7))},[RD,TE],t)}
 else if(b<2){rings(W/2,1160,[RD,'#C93A24'],170,t);trace(1120,360+L*180,.0105,t*10,MU,12);tune(b,1,()=>pic('kodak',560,1170,930+(b-1)*40,-.06,[TE,MU],20,t),t,170);tune(b,1,()=>big('ABDUL',W/2,700,960,430,CR,IK,'center'),t+1)}
 else if(b<3){rings(W/2,1100,[TE,'#1A625E'],170,t);trace(1060,360+L*180,.014,t*11,RD,12);tune(b,2,()=>pic('mic2',545,1290,500+(b-2)*24,.05,[RD,MU],22,t),t,170);tune(b,2,()=>big('REHMAN',W/2,640,980,400,CR,IK,'center'),t+1)}
 else if(b<6){rect(0,0,W,H,CR);g.save();g.globalAlpha=1;for(let i=0;i<4;i++)rect(0,1270+i*62,W,62,[RD,MU,TE,IK][i]);g.restore();
  big("I'M",70,440,300,190,IK);big('ABDUL',66,700,700,270,RD);big('REHMAN',66,960,800,270,TE);tune(b,3,()=>big('ZAKA',66,1220,700,270,IK),t,260);
  const p=out(P(b,3.15,.6));telly(lerp(1700,690,p),1430,740,.035*(1-p)+.02,(w,h)=>{rect(-w/2-9,-h/2-9,w+18,h+18,'#0F2B26');for(let i=-4;i<5;i++){line(-w/2,i*48,w/2,i*48,'rgba(150,255,190,.16)',2);line(i*60,-h/2,i*60,h/2,'rgba(150,255,190,.16)',2)}trace(0,50+L*150,.035,t*13,'#9BFFB8',7,-w/2-8,w/2+8);snowf(w,h,t,.07)},[MU,RD],t)}
 else if(b<8){rings(W/2,1250,[MU,'#D9992A'],170,t);trace(1180,300+L*160,.011,t*9,CR,12);tune(b,6,()=>pic('under',W/2,1290,960,-.02,[RD,TE],18,t),t,170);
  if(b>=7){const p=spring(P(b,7,.9)),on=P(b,7.35,.12);const q=g.createRadialGradient(905,800,20,905,800,430);q.addColorStop(0,`rgba(255,246,200,${.95*on})`);q.addColorStop(1,'rgba(255,240,180,0)');rect(0,0,W,H,q);pic('lamp',905,lerp(1300,850,p),185,.16,[RD],10*on,t)}
  tune(b,6,()=>big('CONTENT',66,520,780,260,IK),t+1);tune(b,6.4,()=>big('STRATEGIST',66,745,640,230,RD),t+2,180)}
 else if(b<10){rect(0,0,W,H,IK);const fl=.86+.14*Math.sin(t*75);g.save();g.globalCompositeOperation='screen';const q=g.createLinearGradient(560,1180,300,300);q.addColorStop(0,`rgba(255,233,180,${.9*fl})`);q.addColorStop(1,`rgba(255,220,150,${.22*fl})`);g.fillStyle=q;g.beginPath();g.moveTo(640,1210);g.lineTo(-420,240);g.lineTo(1500,240);g.closePath();g.fill();for(let i=0;i<50;i++){const y=300+rnd(i)*800,s=(y-240)/950,x=lerp(540,640,s)+(rnd(i+9)-.5)*1100*(1-s)+Math.sin(t*2+i)*12;circ(x,y,2+rnd(i)*3,`rgba(255,240,205,${.25+.3*rnd(i+4)})`)}g.restore();
  tune(b,8,()=>pic('vita',640,1330,560,.0+Math.sin(t*60)*.002,[RD,TE],14,t),t,170);tune(b,8,()=>big('VIDEO',W/2,590,860,330,RD,null,'center'),t+1);tune(b,8.4,()=>big('EDITOR',W/2,890,860,330,CR,IK,'center'),t+2,180)}
 else if(b<13.5){rings(W/2,1080,[TE,'#1A625E'],180,t);const fix=out(P(b,12.45,.22)),n=9,k='victor',w=880,z=w/PHO[k][0],h=PHO[k][1]*z,cy=1130,sw=Math.max(0,1-fix);
  // the picture arrives in badly aligned strips; the last cut lines them up
  for(let i=0;i<n;i++){const o=(Math.sin(i*2.1+t*5.2)*110+(i%2?70:-70))*sw*out(P(b,10+i*.05,.3)),sy=i*PHO[k][1]/n;at(W/2+o,cy-h/2+i*h/n+(i-(n-1)/2)*9*sw,0,1,1,()=>{for(const[c,d]of[[RD,26],[MU,13]])g.drawImage(SIL[k][c],0,sy,PHO[k][0],PHO[k][1]/n,-w/2+Math.sin(t*4+i*.7)*d*(sw*1.6+.35),0,w,h/n+1);g.drawImage(PI_[k],0,sy,PHO[k][0],PHO[k][1]/n,-w/2,0,w,h/n+1)})}
  tune(b,10,()=>big('CLEAN CUTS',W/2,490,900,250,CR,IK,'center'),t+1);tune(b,11,()=>big('MAKE A VIDEO',W/2,690,900,190,MU,IK,'center'),t+2,160);
  const sp=(b-10)/2.5,sx2=lerp(1350,140,clamp((b-10)/2.45)),chop=Math.abs(Math.sin((b-10)*Math.PI*2))*.12;if(b<12.75)pic('scis',sx2+260,cy+Math.sin(b*3)*150,820,chop-.06,[CR],9,t);
  if(b>=12.5)tune(b,12.5,()=>big('TIDY.',W/2,1690,860,340,CR,RD,'center'),t,150)}
 else if(b<18){rect(0,0,W,H,IK);const A=u=>[90+900*u,1110-Math.sin(Math.PI*Math.pow(u,1.35))*300],e=io(P(b,13.7,2.1));g.save();g.lineCap='round';for(const[w,c,d]of[[150,TE,96],[104,MU,48],[58,RD,0]]){g.strokeStyle=c;g.lineWidth=50;g.beginPath();for(let i=0;i<=70*e;i++){const u=i/70,[x,y]=A(u),a=9*(1+L*2)*Math.sin(u*30+t*11);i?g.lineTo(x,y+d+a):g.moveTo(x,y+d+a)}g.stroke()}g.restore();
  [[.10,'kodak',300,-.1],[.56,'hour',150,.08],[.93,'lamp',175,-.06]].forEach(([u,k,w,r],i)=>{if(e<u)return;const[x,y]=A(u),v=spring(P(b,[13.95,14.78,15.55][i],.8));if(k=='lamp'){const q=g.createRadialGradient(x,y-60,10,x,y-60,330);q.addColorStop(0,`rgba(255,240,180,${.8*v})`);q.addColorStop(1,'rgba(255,230,150,0)');rect(0,0,W,H,q)}at(x,y-40,0,Math.max(.01,v),undefined,()=>pic(k,0,0,w,r+Math.sin(t*3+i)*.04,[CR],7,t))});
  tune(b,13.5,()=>big('A STORY ARC',W/2,480,900,230,CR,null,'center'),t+1,170);tune(b,15,()=>big('MAKES PEOPLE',W/2,1360,900,200,CR,null,'center'),t+2,170);tune(b,16,()=>big('STAY.',W/2,1680,800,360,MU,RD,'center'),t,260)}
 else{rings(W/2,1150,[RD,'#C93A24'],170,t);trace(1130,320+L*170,.0125,t*10,MU,12);const rg=Math.floor(b*2)%2==0?1:0,j=rg*Math.sin(t*150)*.018;
  tune(b,18,()=>pic('bell',W/2,1100,960,j,[TE,MU],18,t),t,170);tune(b,18,()=>big('DM NOW',W/2,700,960,430,CR,IK,'center'),t+1);
  if(b>=19)tune(b,19,()=>{rect(0,1440,W,190,IK);rect(0,1452,W,6,MU);rect(0,1612,W,6,MU);fit(ME.handle,930,'Archivo',800,-.02,'normal',120);T(ME.handle,W/2,1538,CR,'center','middle')},t+3,200)}
 // station line, burned into the picture
 if(b>=1&&b<21.5){setF(46,'VT');const c=b>=8&&b<10||b>=13.5&&b<18?CR:b>=3&&b<6?IK:CR;T('CH 0'+[1,2,3,4,5,6,7,8,9,9][CUTB.filter(q=>b>=q).length-1],990,252,c,'right')}
 });
 const near=CUTB.reduce((a,q)=>b>=q?q:a,-9),u=b-near,sec=[3,6,8,10,13.5,18].includes(near),k=near<0?Math.exp(-b*4)*.8:Math.exp(-u*6.5);
 const roll=sec&&u<.42?(1-out(u/.42))*1.0:0,pw=b>21.45?Math.max(0,1-out(P(b,21.45,.22))*1)*1:1,pre=[6,8,10,13.5,18].reduce((a,q)=>b<q&&b>q-.18?(b-q+.18)/.18:a,0);
 throughTV(vb,{t,wob:.0022+.030*k+.012*pre,roll,snow:clamp(.55*Math.exp(-(near<0?b*6:u*9))+.12*pre),band:t*.115+.1,pw:pw<.004?.0025:pw});
 if(b>21.72){g.globalAlpha=P(b,21.72,.22);rect(0,0,W,H,'#030202');g.globalAlpha=1}
};
