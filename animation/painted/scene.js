// Painted-poster style scene. Everything is a pure function of time t (seconds).
const W=1080,H=1920,cv=document.getElementById('c');
let c=cv.getContext('2d');
const {sin,cos,PI,abs,min,max,floor,pow}=Math;
const lerp=(a,b,k)=>a+(b-a)*k, clamp=(x,a=0,b=1)=>max(a,min(b,x));
const ss=(a,b,x)=>{x=clamp((x-a)/(b-a));return x*x*(3-2*x)};
const rng=s=>()=>{s=(s*16807)%2147483647;return s/2147483647};
const mix=(a,b,k)=>{const h=s=>[1,3,5].map(i=>parseInt(s.substr(i,2),16)),A=h(a),B=h(b);
  return '#'+A.map((v,i)=>Math.round(lerp(v,B[i],clamp(k))).toString(16).padStart(2,'0')).join('')};

// ---- EDIT ME: captions + shot timing -------------------------------------
const CAPS=[[.12,.75,'smart people'],[.78,1.4,'do not run'],[1.43,2.45,'for the train'],
 [2.6,3.15,'they read'],[3.18,4.35,'one page a day'],
 [4.6,5.15,'and somehow'],[5.18,5.75,'the train'],[5.78,7.4,'waits for them']];
const CUT1=2.5,CUT2=4.5,DUR=7.5,STEP=.5;           // STEP = seconds per footstep
window.META={DUR,CUT1,CUT2,STEP,CAPS};

// ---- drawing helpers ------------------------------------------------------
function path(f){c.beginPath();f(c)}
function poly(p){c.beginPath();p.forEach((q,i)=>i?c.lineTo(...q):c.moveTo(...q));c.closePath()}
// smooth closed curve through points
function blob(p){c.beginPath();const n=p.length;for(let i=0;i<n;i++){const a=p[(i+n-1)%n],b=p[i],d=p[(i+1)%n],e=p[(i+2)%n];
  if(!i)c.moveTo(...b);c.bezierCurveTo(b[0]+(d[0]-a[0])/6,b[1]+(d[1]-a[1])/6,d[0]-(e[0]-b[0])/6,d[1]-(e[1]-b[1])/6,d[0],d[1])}c.closePath()}
function lin(x0,y0,x1,y1,...s){const g=c.createLinearGradient(x0,y0,x1,y1);s.forEach((q,i)=>g.addColorStop(i/(s.length-1),q));return g}
function glow(x,y,r,col,a=1,sy=1){c.save();c.translate(x,y);c.scale(1,sy);const g=c.createRadialGradient(0,0,0,0,0,r);g.addColorStop(0,col);g.addColorStop(1,col.slice(0,7)+'00');
  c.globalAlpha*=a;c.fillStyle=g;c.fillRect(-r,-r,2*r,2*r);c.restore()}
function inside(fn){c.save();c.clip();fn();c.restore()}
// visible bristle strokes, seeded so they stick to the form
function hatch(seed,x,y,w,h,ang,n,cols,a=.25,lw=10,len=90){const r=rng(seed);c.save();c.lineCap='round';c.globalAlpha*=a;
  for(let i=0;i<n;i++){const X=x+r()*w,Y=y+r()*h,L=len*(.5+r()),A=ang+(r()-.5)*.35;c.strokeStyle=cols[floor(r()*cols.length)];c.lineWidth=lw*(.4+r());
   c.beginPath();c.moveTo(X,Y);c.quadraticCurveTo(X+cos(A)*L/2+6*r(),Y+sin(A)*L/2+6*r(),X+cos(A)*L,Y+sin(A)*L);c.stroke()}c.restore()}
function line(p,col,w,a=1){c.save();c.globalAlpha*=a;c.strokeStyle=col;c.lineWidth=w;c.lineCap=c.lineJoin='round';c.beginPath();c.moveTo(...p[0]);
  if(p.length==3)c.quadraticCurveTo(...p[1],...p[2]);else if(p.length==4)c.bezierCurveTo(...p[1],...p[2],...p[3]);else c.lineTo(...p[1]);c.stroke();c.restore()}
// tapered limb with lit and shadow edge
function limb(A,B,w0,w1,lit,base,dark,seed){const a=Math.atan2(B[1]-A[1],B[0]-A[0]),L=Math.hypot(B[0]-A[0],B[1]-A[1]);c.save();c.translate(...A);c.rotate(a);
  const flip=cos(a)>-.2&&sin(a)>-.99?1:-1;c.beginPath();c.arc(0,0,w0,PI/2,PI*1.5);c.lineTo(L,-w1);c.arc(L,0,w1,-PI/2,PI/2);c.closePath();
  c.fillStyle=sin(a)>0?lin(0,w0,0,-w0,lit,base,dark,dark):lin(0,-w0,0,w0,lit,base,dark,dark);c.fill();
  inside(()=>hatch(seed,-w0,-w0,L+w0,2*w0,.15,26,[lit,base,dark],.28,9,60));c.restore()}

// ---- hall (true perspective) ---------------------------------------------
const VX=540,VY=800,F=1150,P=(X,Y,Z)=>[VX+F*X/Z,VY-F*Y/Z];
const quad=(...q)=>poly(q.map(p=>P(...p)));
function hall(t){
  const HW=2.25,CE=2.75,FL=-1.55,FAR=26,N=1.1,fog='#efcf96';
  const fg=(col,z)=>mix(col,fog,pow(clamp((z-2)/26),.8)*.5);
  c.fillStyle='#c89f68';c.fillRect(-200,-200,W+400,H+400);
  quad([-HW,CE,N],[HW,CE,N],[HW,CE,FAR],[-HW,CE,FAR]);c.fillStyle=lin(0,-300,0,VY,'#6f4d2d','#a98050','#e0bb80');c.fill();
  quad([-HW,FL,N],[HW,FL,N],[HW,FL,FAR],[-HW,FL,FAR]);c.fillStyle=lin(0,VY,0,H,'#e8c68c','#a87443','#5e3a20');c.fill();
  quad([-HW,CE,N],[-HW,CE,FAR],[-HW,FL,FAR],[-HW,FL,N]);c.fillStyle=lin(-200,0,VX,0,'#94693d','#e3c08a');c.fill();
  quad([HW,CE,N],[HW,CE,FAR],[HW,FL,FAR],[HW,FL,N]);c.fillStyle=lin(W+200,0,VX,0,'#7d5531','#d9b27a');c.fill();
  quad([-HW,CE,FAR],[HW,CE,FAR],[HW,FL,FAR],[-HW,FL,FAR]);c.fillStyle='#f5dba6';c.fill();
  hatch(5,-100,-50,1250,700,.05,120,['#f0d09a','#8d6339','#d9b27a'],.13,22,220);
  hatch(6,-100,1050,1250,800,.02,120,['#f3cf93','#6b4224','#b9834c'],.16,18,260);
  // floor tiles
  const S=3,off=(t*1.35)%S;
  for(let z=FAR;z>N;z-=.75){const zz=z+(t*1.35)%.75;line([P(-HW,FL,zz),P(HW,FL,zz)],'#5b3820',clamp(9/zz,.6,5),.28)}
  for(let x=-2;x<=2;x++)line([P(x*.8,FL,FAR),P(x*.8,FL,N)],'#5b3820',2.5,.25);
  for(let i=8;i>=0;i--){const z=i*S+off+.9;if(z<1.0)continue;
    // windows on the left wall, dark doors on the right
    const zw=z+1.0,arch=(X,z0,z1,y0,y1)=>{const p=[P(X,y0,z0)];for(let k=0;k<=12;k++){const a=PI*k/12;p.push(P(X,y1+sin(a)*.45,lerp(z0,z1,(1-cos(a))/2)))}p.push(P(X,y0,z1));poly(p)};
    arch(-HW,zw-.12,zw+1.62,-.55,1.32);c.fillStyle=fg('#7c5430',z);c.fill();
    arch(-HW,zw,zw+1.5,-.45,1.3);c.fillStyle=fg('#fff0c4',z*.5);c.fill();
    [.33,.66].forEach(k=>line([P(-HW,-.45,zw+1.5*k),P(-HW,1.65,zw+1.5*k)],fg('#8a6038',z),16/z));
    [.2,.85].forEach(y=>line([P(-HW,y,zw),P(-HW,y,zw+1.5)],fg('#8a6038',z),16/z));
    arch(HW,zw-.1,zw+1.6,FL,.75);c.fillStyle=fg('#5a3119',z);c.fill();
    arch(HW,zw+.08,zw+1.42,FL,.7);c.fillStyle=fg('#8a4c26',z);c.fill();
    line([P(HW,FL,zw+.75),P(HW,1.1,zw+.75)],fg('#3a1e0f',z),14/z);
    // pilasters
    for(const s of[-1,1]){const a=s*HW,b=s*(HW-.36),front=s<0?'#a9794a':'#b98a57',inner=s<0?'#8f633a':'#f0cf98';
      quad([b,CE,z],[b,CE,z+.7],[b,FL,z+.7],[b,FL,z]);c.fillStyle=fg(inner,z);c.fill();
      quad([a,CE,z],[b,CE,z],[b,FL,z],[a,FL,z]);c.fillStyle=fg(front,z);c.fill();
      [.3,.7].forEach(k=>line([P(lerp(a,b,k),1.7,z),P(lerp(a,b,k),-1.2,z)],fg('#7a5230',z),20/z,.6));
      const cap=s*(HW-.46);[[2.0,2.12],[1.82,1.9]].forEach(([y0,y1])=>{quad([a,y1,z-.05],[cap,y1,z-.05],[cap,y0,z-.05],[a,y0,z-.05]);c.fillStyle=fg('#e8c488',z);c.fill();
        quad([cap,y1,z-.05],[cap,y1,z+.75],[cap,y0,z+.75],[cap,y0,z-.05]);c.fillStyle=fg(s<0?'#a87a4a':'#f7dba8',z);c.fill();
        line([P(a,y0,z-.05),P(cap,y0,z-.05)],fg('#6b4627',z),16/z,.8)})}
    // ceiling beam + lamp
    quad([-HW,CE,z],[HW,CE,z],[HW,CE-.25,z],[-HW,CE-.25,z]);c.fillStyle=fg('#9c7044',z);c.fill();
    line([P(-HW,CE-.25,z),P(HW,CE-.25,z)],fg('#5f3f22',z),14/z,.7);
    if(z>2.2){const k=F/z,[lx,ly]=P(0,1.62,z),br=fg('#8a5a22',z);line([P(0,CE,z),[lx,ly-.1*k]],br,.022*k);
      glow(lx,ly+.05*k,.75*k,'#ffe9b0',.55);
      c.fillStyle='#fff3d2';path(()=>c.ellipse(lx,ly,.27*k,.2*k,0,0,PI));c.fill();
      inside(()=>glow(lx+.15*k,ly+.13*k,.22*k,'#d59a4e',.7));
      c.fillStyle=br;path(()=>c.ellipse(lx,ly,.29*k,.045*k,0,0,2*PI));c.fill();c.fillRect(lx-.05*k,ly-.13*k,.1*k,.12*k);
      line([[lx-.27*k,ly-.01*k],[lx,ly-.03*k]],'#ffd98a',.018*k);
      path(()=>c.arc(lx,ly+.215*k,.028*k,0,7));c.fill()}
  }
  glow(VX,VY,430,'#ffe6ae',.75);
  // station clock on the end wall
  const [kx,ky]=P(0,.75,FAR);c.fillStyle='#5d3a1c';path(()=>c.arc(kx,ky,30,0,7));c.fill();c.fillStyle='#fff4d6';path(()=>c.arc(kx,ky,24,0,7));c.fill();
  line([[kx,ky],[kx,ky-16]],'#2b1a0e',4);line([[kx,ky],[kx+11,ky+5]],'#2b1a0e',4);
  // sun shafts
  c.save();c.globalCompositeOperation='screen';[[60,380],[210,560]].forEach(([x,y],i)=>{poly([[x,y],[x+60,y-20],[x+760,1700],[x+430,1750]]);c.fillStyle=lin(x,y,x+560,1600,'rgba(255,214,140,.36)','rgba(255,200,120,0)');c.fill()});c.restore();
}

// ---- shared face parts ----------------------------------------------------
function eye(x,y,w,h,o){ // o: open 0..1.6, look, col, lid
  const hh=h*max(o.open,.02);
  glow(x,y-2,w*1.35,'#6b2f18',.55,.75);
  const p=()=>{c.beginPath();c.moveTo(x-w,y+1);c.quadraticCurveTo(x-w*.1,y-hh*1.75,x+w,y-1);c.quadraticCurveTo(x+w*.1,y+hh*1.15,x-w,y+1);c.closePath()};
  p();c.fillStyle='#f6e6cf';c.fill();inside(()=>{const ix=x+o.look*w*.42,iy=y-hh*.22,r=o.r||h*.95;
    c.fillStyle=o.col;path(()=>c.arc(ix,iy,r,0,7));c.fill();c.fillStyle='#140b07';path(()=>c.arc(ix,iy,r*.52,0,7));c.fill();
    c.fillStyle='#fff';path(()=>c.arc(ix-r*.38,iy-r*.4,r*.26,0,7));c.fill();
    c.fillStyle='rgba(70,25,10,.35)';c.fillRect(x-w,y-hh*1.4,2*w,hh*.55)});
  line([[x-w-1,y+2],[x-w*.1,y-hh*1.85],[x+w+3,y-3]],'#24100a',6);
  line([[x-w*.8,y+4],[x,y+hh*1.25],[x+w*.9,y+1]],'#7a3a20',2.5,.7);
  line([[x-w,y-h*.75-6],[x,y-h*1.6-hh*.5-4],[x+w,y-h*.7-6]],'#8a4526',3.5,.75);
}

// ---- hero -----------------------------------------------------------------
const SU={l:'#3f7d78',b:'#1d4a4b',d:'#0b2327'};
function heroHead(e){ // e:{smile,blink,wink,brow,turn,look}
  const T=e.turn*16;
  // neck
  poly([[-62,70],[66,70],[70,116],[6,162],[-68,116]]);c.fillStyle=lin(-65,0,75,0,'#dc9562','#b5683d','#6f331c');c.fill();
  inside(()=>{blob([[-60,100],[0,150],[70,95],[80,150],[20,190],[-55,150]]);c.fillStyle='rgba(95,38,18,.65)';c.fill();});
  // ears
  for(const s of[-1,1]){const x=s*113-T*.35;blob([[x-s*12,-28],[x+s*12,-34],[x+s*18,-8],[x+s*8,28],[x-s*10,36]]);c.fillStyle=s<0?'#e08a5a':'#8d4327';c.fill();line([[x+s*8,-22],[x+s*10,0],[x,18]],'#7a3018',4,.7)}
  // face
  const face=()=>blob([[-104,-110],[-112,-40],[-107,30],[-92,84],[-52,132],[-20,150],[24,150],[56,131],[94,82],[107,30],[111,-40],[102,-112],[50,-168],[-52,-168]]);
  face();c.fillStyle=lin(-115,-60,118,30,'#ffd2a0','#f3b27e','#d98a58','#92492b');c.fill();
  inside(()=>{
    hatch(21,-110,-130,220,270,1.35,40,['#ffdcb0','#e39a68','#f0aa75'],.14,11,60);
    // shadow plane down the right side
    blob([[62+T*.3,-170],[76,-60],[66+T*.4,-10],[84,30],[58,76],[44,118],[30,160],[130,160],[130,-170]]);c.fillStyle='rgba(112,44,22,.42)';c.fill();
    glow(-62+T,34,50,'#e0563a',.5,.8);glow(62+T,36,42,'#b83a24',.45,.8);
    glow(-42+T*.6,-112,60,'#fff0cf',.65,.6);
    blob([[-34+T,54],[-62+T,40],[-74+T,72],[-50+T,96]]);c.fillStyle='rgba(255,226,180,.25)';c.fill();
    c.fillStyle='rgba(130,70,45,.13)';blob([[-96,70],[-50,92],[0,84],[50,92],[98,66],[60,140],[0,158],[-60,140]]);c.fill(); // beard shadow
    glow(-6+T*.8,124,30,'#ffd3a2',.6,.7);
    line([[-12+T,112],[2+T,120],[18+T,111]],'#8a4022',6,.55);
    // smile folds
    line([[-34+T,38],[-58+T,56],[-58+T-4*e.smile,82]],'#a04f2c',4,.2+.3*e.smile);line([[34+T,38],[56+T,56],[56+T+5*e.smile,80]],'#6b2a15',5,.2+.3*e.smile);
  });
  // nose
  blob([[8+T,-44],[24+T*1.2,14],[36+T*1.2,36],[14+T,46],[4+T,20]]);c.fillStyle='rgba(120,48,24,.6)';c.fill();
  line([[-3+T,-42],[-1+T*1.2,2],[-4+T*1.3,24]],'#ffe3b8',10,.75);
  blob([[-28+T*1.1,34],[-14+T*1.2,16],[14+T*1.2,18],[28+T*1.1,36],[14+T*1.1,46],[-12+T*1.1,46]]);c.fillStyle='rgba(222,120,76,.75)';c.fill();
  glow(-6+T*1.3,26,13,'#fff0d0',.95);
  line([[-24+T,42],[-14+T*1.1,38],[-6+T,46]],'#6b2512',5);line([[8+T,46],[18+T*1.1,38],[27+T,42]],'#4c180b',5);
  // eyes + brows
  const o={look:e.look,col:'#3f6b63'};
  eye(-46+T,-32,25,11,{...o,open:(1-e.blink)*.92});eye(48+T,-33,24,11,{...o,open:(1-e.blink)*(1-e.wink)*.92});
  const br=(s,l)=>{const x=s*46+T,y=-62-l;blob([[x-s*30,y+13],[x-s*27,y-3],[x+s*10,y-15],[x+s*42,y+3],[x+s*10,y-2]]);c.fillStyle='#4a1f10';c.fill();line([[x-s*22,y+3],[x+s*8,y-9]],'#8a4522',4,.7)};
  br(-1,e.brow*16);br(1,-e.wink*9+e.brow*5);
  // mouth: confident half-smile
  const m=e.smile,mx=T*1.05,L=[-36-8*m+mx,82-5*m],R=[36+14*m+mx,79-14*m];
  c.beginPath();c.moveTo(...L);c.quadraticCurveTo(-14+mx,70,0+mx,76);c.quadraticCurveTo(14+mx,69,...R);c.quadraticCurveTo(4+mx,92+6*m,...L);c.fillStyle='#a5392a';c.fill();
  c.beginPath();c.moveTo(L[0]+8,L[1]+3);c.quadraticCurveTo(4+mx,88+5*m,R[0]-8,R[1]+4);c.quadraticCurveTo(4+mx,112+4*m,L[0]+8,L[1]+3);c.fillStyle='#d2654c';c.fill();
  line([L,[4+mx,90+7*m],R],'#54160e',5);line([[-12+mx,96+3*m],[10+mx,98+3*m]],'#f5a98a',5,.7);
  line([[R[0]-2,R[1]-6],[R[0]+7,R[1]],[R[0]+3,R[1]+8]],'#5a2010',4,.7);
  // hair: swept side part
  const hair=()=>blob([[-116,-30],[-122,-100],[-110,-160],[-72,-200],[-10,-238],[66,-236],[116,-188],[128,-110],[116,-34],[103,-62],[98,-112],[62,-138],[10,-128],[-44,-146],[-84,-128],[-102,-86],[-106,-50]]);
  hair();c.fillStyle=lin(-110,-200,120,-60,'#a5572a','#6a2f14','#2b1008');c.fill();
  inside(()=>{const r=rng(77);for(let i=0;i<46;i++){const k=i/46,x=lerp(-60,-50,r()),y=-222+r()*70;
      line([[x+r()*20,y+20],[lerp(-20,60,r()),-250+80*r()],[lerp(60,130,r()),lerp(-190,-60,r())]],['#c97c40','#3b170a','#8a4520','#e09a58'][floor(r()*4)],3+6*r(),.5)}
    for(let i=0;i<14;i++)line([[-62,-205+i*3],[-100-r()*14,-170+i*5],[-112+r()*10,-40-r()*60]],['#c97c40','#3b170a','#8a4520'][i%3],4+4*r(),.55)});
}
function hand(x,y,rot,s,cols=['#ffcf9e','#d98655','#8a4024'],curl=1){c.save();c.translate(x,y);c.rotate(rot);c.scale(s,s);
  blob([[-34,-16],[30,-18],[40,24],[34,62],[4,76],[-30,64],[-40,22]]);c.fillStyle=lin(-40,0,42,20,...cols);c.fill();
  for(let i=0;i<4;i++){const X=-25+i*17;c.lineCap='round';line([[X,44],[X+2,82-abs(i-1.5)*5]],cols[2],20);line([[X-1,42],[X+1,80-abs(i-1.5)*5]],i<2?cols[0]:cols[1],15)}
  line([[-32,8],[-50,34],[-34,58]],cols[2],22);line([[-33,8],[-50,33],[-35,56]],cols[0],16);c.restore()}

function hero(t,e){
  const ph=t/STEP*PI,sw=sin(ph),bob=-abs(cos(ph))*16,sway=sw*11;
  c.save();c.translate(sway,bob);
  // legs: whichever leg swings forward is larger, lower and lighter
  const leg=(s,f)=>{const k=1+f*.1,x=s*78-sway*.7,kn=930+f*46,w=92*k;
    poly([[x-w-(s<0?14:-6),540],[x+w+(s>0?14:-6),540],[x+w*.9,kn],[x+w*.78,1500],[x-w*.78,1500],[x-w*.9,kn]]);
    c.fillStyle=lin(x-w,0,x+w,0,f>0?SU.l:SU.b,SU.b,SU.d,'#071517');c.fill();
    inside(()=>{hatch(31+s,x-w,560,2*w,900,1.5,46,[SU.l,SU.b,SU.d],.3,13,150);line([[x-8,600],[x-14,kn],[x-6,1500]],'#5c9a92',7,.55);
      line([[x-w*.7,kn+16],[x,kn-16-f*14],[x+w*.6,kn+24]],SU.d,14,.6);glow(x-20,kn-60,80,'#5c9a92',.35*max(f,0))})};
  if(sw>0){leg(1,-sw);leg(-1,sw)}else{leg(-1,sw);leg(1,-sw)}
  c.rotate(sw*.018);
  // far/right arm swinging
  const f=-sw,el=[272+8*f,330-24*f],wr=[262-34*f,560-70*max(f,0)];
  limb([184,104],el,58,52,SU.l,SU.b,SU.d,41);limb(el,wr,55,44,SU.l,SU.b,SU.d,42);
  {const a=Math.atan2(wr[1]-el[1],wr[0]-el[0])-PI/2,hs=1.02+.22*f;c.save();c.translate(...wr);c.rotate(a);c.fillStyle=lin(-42,0,42,0,'#fff6e0','#cdb48f');c.fillRect(-39,18,78,32);c.restore();
   hand(wr[0]-sin(a)*52,wr[1]+cos(a)*52,a,hs)}
  // jacket
  const jk=()=>blob([[-70,8],[-158,30],[-222,72],[-238,170],[-196,300],[-168,430],[-190,560],[-206,672],[-60,704],[60,706],[206,676],[190,560],[166,430],[200,300],[238,170],[224,72],[158,30],[70,8]]);
  jk();c.fillStyle=lin(-240,100,240,260,SU.l,'#2a5f5e',SU.b,SU.d);c.fill();
  inside(()=>{hatch(51,-240,10,480,700,1.4,130,[SU.l,SU.b,SU.d,'#4f8f88'],.26,15,120);
    blob([[90,120],[250,60],[250,720],[70,720],[120,470]]);c.fillStyle='rgba(5,18,22,.42)';c.fill();
    glow(-140,90,120,'#7fbdb0',.45);
    line([[-190,330],[-110,420],[-20,432]],SU.d,12,.6);line([[-182,360],[-100,450],[-20,462]],'#5c9a92',7,.45);line([[170,350],[90,440],[20,440]],'#051316',12,.6);
    line([[-150,560],[-95,566]],SU.d,12,.8);line([[90,566],[150,560]],'#051316',12,.8)});
  // shirt, tie
  poly([[-74,0],[74,0],[12,318]]);c.fillStyle=lin(-70,0,70,60,'#fff8e6','#efdcbb','#b59772');c.fill();
  inside(()=>{poly([[-16,44],[20,44],[38,200],[12,330],[-24,200]]);c.fillStyle=lin(-26,0,38,0,'#f6c14b','#d58f1f','#7a4508');c.fill();
    inside(()=>{for(let i=0;i<9;i++)line([[-40,90+i*32],[50,52+i*32]],'#8d2f1c',8,.75)});line([[-8,60],[-10,180]],'#ffe49a',6,.6)});
  poly([[-22,26],[26,26],[17,58],[-13,58]]);c.fillStyle=lin(-22,0,26,0,'#f8c552','#a8650f');c.fill();
  for(const s of[-1,1]){poly([[s*70,-26],[s*4,26],[s*42,78],[s*88,12]]);c.fillStyle=s<0?'#fffaea':'#d8bf98';c.fill();line([[s*4,26],[s*42,78]],'#8d6c48',4,.7)}
  // peak lapels
  for(const s of[-1,1]){const lp=()=>poly([[s*80,-8],[s*112,40],[s*176,112],[s*128,130],[s*150,150],[12+s*6,350],[s*34+4,200],[s*62,60]]);lp();
    c.fillStyle=s<0?lin(-170,40,0,330,'#4f918a','#2c6462',SU.b):lin(40,20,160,330,'#28595a',SU.d);c.fill();
    inside(()=>hatch(61+s,-180,0,360,340,s<0?1.05:2.1,40,[SU.l,SU.b,'#5fa198'],.25,9,90));
    line([[s*176,112],[s*128,130]],'#04110f',5,.8);line([[s*150,150],[s*92,270],[14,350]],'#04110f',6,.75);line([[s*106,40],[s*170,110]],'#8cc4b8',4,s<0?.7:.25)}
  // buttons + pocket square
  for(const[x,y]of[[-62,440],[64,440],[-58,530],[60,530]]){c.fillStyle='#071416';path(()=>c.arc(x+2,y+3,14,0,7));c.fill();c.fillStyle='#b98435';path(()=>c.arc(x,y,12,0,7));c.fill();glow(x-4,y-4,8,'#ffe6a0',.9)}
  poly([[118,212],[130,168],[146,192],[162,158],[182,206]]);c.fillStyle=lin(118,0,182,0,'#fffbe9','#c9ab80');c.fill();line([[112,214],[184,206]],'#04110f',7);
  // head sits on collar, slight counter-sway
  c.save();c.translate(4-sway*.35,-134);c.scale(1.04,1.04);c.rotate(-sw*.03+e.tilt);heroHead(e);c.restore();
  // book + near arm
  const by=e.book*-26+sin(ph*2)*4;
  c.save();c.translate(0,by);
  limb([-186,106],[-262,322],60,55,SU.l,SU.b,SU.d,43);
  c.save();c.translate(-62,300);c.rotate(-.1+sw*.02);
    c.fillStyle='rgba(4,14,16,.4)';blob([[-115,-60],[130,-70],[145,120],[-90,130]]);c.fill();
    poly([[-126,-112],[-4,-94],[118,-116],[118,-96],[-4,-74],[-126,-92]]);c.fillStyle='#fff3d0';c.fill();
    [0,1,2].forEach(i=>line([[-120,-107+i*6],[-4,-89+i*6]],'#b99a68',2,.7));
    poly([[-132,-104],[-10,-84],[-10,108],[-132,88]]);c.fillStyle=lin(-132,-90,-10,90,'#d8492f','#a92a1c','#7a1812');c.fill();
    inside(()=>hatch(71,-130,-100,120,190,1.4,26,['#ef7550','#7a1812','#c23a26'],.3,9,70));
    poly([[2,-84],[126,-106],[126,86],[2,108]]);c.fillStyle=lin(2,0,126,0,'#8a1f15','#b93222','#6b120d');c.fill();
    inside(()=>hatch(72,2,-100,124,190,1.7,26,['#d8492f','#5a0f0a','#a92a1c'],.3,9,70));
    poly([[-12,-84],[4,-84],[4,109],[-12,109]]);c.fillStyle='#560d09';c.fill();
    c.strokeStyle='#eebc58';c.lineWidth=4;poly([[16,-68],[112,-86],[112,72],[16,90]]);c.stroke();poly([[-118,-84],[-24,-68],[-24,88],[-118,72]]);c.stroke();
    path(()=>c.arc(64,2,20,0,7));c.stroke();line([[64,-10],[64,14]],'#eebc58',5);line([[52,2],[76,2]],'#eebc58',5);
  c.restore();
  limb([-262,322],[-140,420],57,43,SU.l,SU.b,SU.d,44);
  c.save();c.translate(-128,424);c.rotate(-.62);c.fillStyle=lin(0,-40,0,40,'#fff6e0','#cdb48f');c.fillRect(-6,-40,30,80);c.restore();
  c.save();c.translate(-84,392);c.rotate(-.35);blob([[-34,-22],[24,-34],[62,-18],[60,26],[14,40],[-30,34]]);c.fillStyle=lin(0,-34,0,42,'#ffcf9e','#d98655','#8a4024');c.fill();
   for(let i=0;i<4;i++){const y=-30+i*19;line([[24,y+4],[78-abs(i-1)*7,y-4]],'#7d3519',21);line([[24,y+2],[77-abs(i-1)*7,y-6]],i<3?'#f6b884':'#cf7d4d',15)}
   line([[-8,-22],[8,-58],[26,-72]],'#7d3519',24);line([[-8,-23],[7,-58],[25,-73]],'#ffcf9e',17);c.restore();
  c.restore();c.restore();
}

// ---- panicking conductor --------------------------------------------------
const NV={l:'#5a4a6b',b:'#2f2740',d:'#130f1e'};
function conductor(t,e){ // e.shock 0..1
  const j=sin(t*31)*2.2*e.shock,run=abs(sin(t/STEP*PI*1.35))*-20,k=e.shock;
  c.save();c.translate(j,run);
  for(const s of[-1,1]){const f=sin(t/STEP*PI*1.35)*s,y=1330+f*70,x=s*105;
    poly([[x-105,840],[x+105,840],[x+66,y],[x-66,y]]);c.fillStyle=lin(x-100,0,x+100,0,NV.l,NV.b,NV.d);c.fill();inside(()=>hatch(88+s,x-100,840,200,480,1.5,30,[NV.l,NV.b,NV.d],.3,13,110));
    blob([[x-64,y-10],[x+64,y-10],[x+82,y+44],[x,y+66],[x-82,y+44]]);c.fillStyle=lin(x-80,0,x+80,0,'#4a372a','#1a100b','#080403');c.fill();glow(x-30,y+16,26,'#d9b98a',.6)}
  // arms up, waving
  for(const s of[-1,1]){const w=sin(t*13+s)*.13,E=[s*(292+10*w*s),40-70*k],Hn=[s*(258+90*w),-150-90*k];
    limb([s*180,110],E,72,58,NV.l,NV.b,NV.d,81+s);limb(E,Hn,58,42,NV.l,NV.b,NV.d,83+s);
    c.save();c.translate(...Hn);c.rotate(s*(.12+w));c.fillStyle='#f4e2c0';c.fillRect(-40,-46,80,26);line([[-42,-14],[42,-14]],'#e0a63c',9);
    c.translate(0,-62);const F1=['#ffc79a','#dc8a5c','#8a3d22'];
    [[-.62,58],[-.24,76],[.08,80],[.4,70]].forEach(([a,L])=>{const q=a*s*1,dx=sin(q),dy=-cos(q),A=[dx*24,-14+dy*16],B=[dx*(24+L),-14+dy*(16+L)];line([A,B],F1[2],27);line([[A[0]-2,A[1]],[B[0]-2,B[1]]],F1[0],20)});
    line([[-s*22,10],[-s*62,-22]],F1[2],28);line([[-s*22,9],[-s*61,-24]],F1[0],20);
    blob([[-36,-22],[0,-34],[36,-22],[38,22],[20,44],[-20,44],[-38,22]]);c.fillStyle=lin(-38,0,40,20,...F1);c.fill();
    line([[-22,-2],[2,10],[26,-6]],F1[2],4,.6);line([[s*-20,12],[2,18],[4,38]],F1[2],4,.6);c.restore()}
  // coat, stout
  const ct=()=>blob([[-90,20],[-180,50],[-236,130],[-262,300],[-282,470],[-270,640],[-250,900],[0,930],[250,900],[270,640],[282,470],[262,300],[236,130],[180,50],[90,20]]);
  ct();c.fillStyle=lin(-280,100,280,300,NV.l,'#40355a',NV.b,NV.d);c.fill();
  inside(()=>{hatch(91,-280,20,560,900,1.45,130,[NV.l,NV.b,NV.d,'#7a688c'],.25,17,130);glow(-130,330,170,'#8c7aa0',.4);blob([[120,60],[300,60],[300,930],[90,930],[170,480]]);c.fillStyle='rgba(8,5,14,.45)';c.fill();
    line([[-6,120],[14,460],[0,920]],NV.d,8)});
  for(let i=0;i<5;i++)for(const s of[-1,1]){const x=s*62,y=190+i*105;c.fillStyle='#0d0a16';path(()=>c.arc(x+3,y+4,20,0,7));c.fill();c.fillStyle='#c98d2e';path(()=>c.arc(x,y,17,0,7));c.fill();glow(x-5,y-5,12,'#fff0b0',1)}
  line([[-60,215],[-20,330],[60,300]],'#d9a03a',7);
  for(const s of[-1,1]){poly([[s*30,60],[s*120,30],[s*138,96],[s*46,140]]);c.fillStyle=s<0?NV.l:NV.b;c.fill();line([[s*46,140],[s*138,96]],'#e0a63c',7);
   blob([[s*150,40],[s*226,86],[s*230,112],[s*146,70]]);c.fillStyle=s<0?'#e8b34a':'#99681f';c.fill()}
  // head
  c.save();c.translate(0,-110);c.rotate(sin(t*17)*.022*k);c.scale(1.08,1.08);
  const J=46*k; // jaw drop
  blob([[-100,60],[-112,120+J*.4],[-60,168+J*.6],[0,180+J*.6],[60,168+J*.6],[112,120+J*.4],[100,60]]);c.fillStyle=lin(-110,0,110,0,'#e8936a','#c2613f','#7a2e1b');c.fill();
  for(const s of[-1,1]){const x=s*130;blob([[x-s*14,-34],[x+s*14,-40],[x+s*20,-4],[x+s*4,34],[x-s*12,36]]);c.fillStyle=s<0?'#ee8d66':'#93402a';c.fill()}
  blob([[-118,-90],[-130,-20],[-136,50],[-116,104+J*.5],[-66,140+J],[0,150+J],[66,140+J],[116,104+J*.5],[136,50],[130,-20],[118,-90],[0,-140]]);c.fillStyle=lin(-136,-60,140,40,'#ffcaa0','#f0a077','#d57a52','#8d3d25');c.fill();
  inside(()=>{hatch(95,-136,-120,272,290,1.4,60,['#ffd9b4','#d56d48','#f0a077'],.22,13,60);
    glow(-84,40,66,'#e2432c',.75);glow(84,42,60,'#b92d1c',.65);glow(-50,-80,60,'#fff0d0',.5,.6);
    blob([[80,-140],[92,-30],[104,40],[80,170],[150,200],[150,-140]]);c.fillStyle='rgba(100,32,16,.42)';c.fill();
    [-1,1].forEach(s=>{line([[s*34,26],[s*78,62],[s*72,118+J]],'#8a3520',6,.6)});
    line([[-70,128+J],[0,146+J],[70,128+J]],'#8a3520',6,.5);
    for(let i=0;i<3;i++)line([[-60+i*6,-86+i*11-8*k],[0,-94+i*11-10*k],[60-i*6,-86+i*11-8*k]],'#a04a2c',4,.5*k)});
  // side whiskers
  for(const s of[-1,1]){blob([[s*112,-60],[s*138,-50],[s*146,20],[s*134,86],[s*100,96],[s*112,30]]);c.fillStyle=s<0?'#e2d3bd':'#93806c';c.fill();const r=rng(12);for(let i=0;i<12;i++)line([[s*(114+r()*20),-50+i*10],[s*(130+r()*14),-20+i*10]],['#fff6e6','#7c6a58'][i%2],4,.6)}
  // mouth
  if(1){const y=84,h=10+J*1.05,w=38+4*k;blob([[-w,y+h*.4],[-w*.6,y],[0,y-3],[w*.6,y],[w,y+h*.4],[w*.62,y+h],[0,y+h+5],[-w*.62,y+h]]);c.fillStyle='#3a0a08';c.fill();
   inside(()=>{blob([[-30,y+h+14],[-20,y+h*.66],[0,y+h*.6],[22,y+h*.66],[32,y+h+14]]);c.fillStyle='#b8473a';c.fill();c.fillStyle='#f3e6cc';c.fillRect(-26,y-6,52,13)});
   line([[-w*.7,y+h*.95],[0,y+h+12],[w*.7,y+h*.95]],'#d2654c',9)}
  // nose + walrus moustache
  blob([[-20,-24],[18,-24],[44,34],[22,58],[-22,58],[-42,34]]);c.fillStyle=lin(-42,0,46,0,'#ffb086','#df6f4a','#8f331e');c.fill();glow(-12,28,20,'#fff0d8',.95);
  for(const s of[-1,1]){blob([[0,56],[s*34,52],[s*76,72+4*k],[s*96,104+8*k],[s*58,102],[s*20,86],[0,80]]);c.fillStyle=s<0?'#efe2cc':'#ab9782';c.fill();const r=rng(40);for(let i=0;i<11;i++)line([[s*(4+i*4),60+r()*8],[s*(34+i*5),68+r()*10],[s*(56+i*4),92+r()*12]],['#fffaf0','#85725f','#cbb9a2'][i%3],4,.65)}
  // eyes
  const o={look:e.look,col:'#5b7f96',r:12};
  eye(-46,-30,29,17,{...o,open:.7+.75*k});eye(48,-30,28,17,{...o,open:.7+.75*k});
  for(const s of[-1,1]){const y=-72-20*k;blob([[s*16,y+2-8*k],[s*40,y-14],[s*82,y+12],[s*46,y+4],[s*18,y+14-8*k]]);c.fillStyle=s<0?'#e6d7bf':'#8f7d69';c.fill()}
  // sweat
  for(let i=0;i<3;i++){const q=(t*1.1+i*.37)%1,x=[-104,96,-74][i],y=-80+q*130;c.save();c.globalAlpha=k*sin(q*PI);blob([[x,y-16],[x+8,y+2],[x,y+11],[x-8,y+2]]);c.fillStyle='#d9f1f5';c.fill();glow(x-2,y,6,'#ffffff',1);c.restore()}
  // cap (hops with fright)
  c.save();c.translate(0,-24*k-8*k*sin(t*15));c.rotate(.05*sin(t*11)*k-.03);
  blob([[-150,-150],[-120,-206],[0,-228],[120,-206],[152,-150],[122,-112],[-120,-112]]);c.fillStyle=lin(-150,-200,150,-120,'#6d5b80',NV.b,NV.d);c.fill();inside(()=>hatch(97,-150,-225,300,110,.1,36,[NV.l,NV.b,'#8a789c'],.35,11,90));
  poly([[-122,-134],[122,-134],[124,-96],[-124,-96]]);c.fillStyle=lin(-122,0,124,0,'#b5322a','#8d1d1a','#430a0a');c.fill();line([[-122,-132],[0,-126],[122,-132]],'#e8b34a',6);
  blob([[-126,-98],[0,-108],[126,-98],[104,-66],[0,-54],[-104,-66]]);c.fillStyle=lin(-120,-90,120,-60,'#4a4038','#15100d','#050303');c.fill();line([[-96,-80],[-30,-70],[10,-70]],'#e9d8b8',5,.7);
  c.fillStyle='#d79c36';path(()=>c.arc(0,-148,27,0,7));c.fill();glow(-8,-156,18,'#fff3b8',1);line([[-12,-148],[12,-148]],'#7a4a10',6);line([[0,-160],[0,-136]],'#7a4a10',6);
  c.restore();c.restore();c.restore();
}

// ---- shots ----------------------------------------------------------------
function cam(x,y,z,r=0){c.translate(W/2,H/2);c.rotate(r);c.scale(z,z);c.translate(-x,-y)}
const off=new OffscreenCanvas(W,H),og=off.getContext('2d');
function blur(px,fn){ // draw a layer offscreen, then composite it blurred (depth of field)
  const main=c;og.setTransform(1,0,0,1,0,0);og.clearRect(0,0,W,H);og.setTransform(main.getTransform());c=og;fn();c=main;
  c.save();c.setTransform(1,0,0,1,0,0);c.drawImage(off,0,0);c.filter=`blur(${px}px)`;c.drawImage(off,0,0);c.restore()}
const at=(x,y,s,fn)=>{c.save();c.translate(x,y);c.scale(s,s);fn();c.restore()};

window.drawArt=t=>{
  c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.fillStyle='#000';c.fillRect(0,0,W,H);c.save();
  const shake=sin(t/STEP*PI*2)*3;
  if(t<CUT1){const k=t/CUT1;cam(540,960+shake,lerp(1.02,1.09,k));
    blur(1,()=>hall(t));
    blur(.6,()=>at(lerp(200,232,k),lerp(860,835,k),lerp(.72,.78,k),()=>conductor(t,{shock:ss(.2,.7,t),look:.75})));
    const bl=max(0,1-abs(t-1.15)/.09);
    at(lerp(655,640,k),lerp(690,672,k),lerp(1.04,1.1,k),()=>hero(t,{smile:lerp(.5,.9,ss(.3,1.2,t)),blink:bl,wink:0,brow:ss(1.3,1.6,t)*.7,turn:lerp(-.5,.1,ss(.2,1,t)),look:lerp(-.6,0,ss(.3,.7,t)),tilt:-.03,book:0}))}
  else if(t<CUT2){const u=t-CUT1,k=u/(CUT2-CUT1);cam(540,900+shake*.5,lerp(1.0,1.16,1-pow(1-k,3)),-.035);
    blur(8,()=>hall(t));
    at(540,960,1.62,()=>conductor(t,{shock:.25+.75*ss(.15,.4,u),look:lerp(-.7,.6,ss(.5,.75,u))}))}
  else{const u=t-CUT2,k=u/(DUR-CUT2);cam(540,930+shake,lerp(1.0,1.13,ss(0,1,k)),.02);
    blur(8,()=>hall(t));
    blur(5,()=>at(150,900,.8,()=>conductor(t,{shock:1,look:.8})));
    const bl=max(0,1-abs(u-.5)/.09),w=ss(1.42,1.54,u)*(1-ss(2.05,2.2,u));
    at(570,800,1.72,()=>hero(t,{smile:lerp(.45,1.15,ss(.7,1.5,u)),blink:bl,wink:w,brow:ss(1.2,1.5,u),turn:lerp(-.75,.25,ss(.5,1.1,u)),look:lerp(-.8,0,ss(.5,.8,u)),tilt:lerp(-.05,.05,ss(1,1.6,u)),book:0}))}
  c.restore()};

window.drawCaps=t=>{ // transparent caption layer
  c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.clearRect(0,0,W,H);
  const q=CAPS.find(q=>t>=q[0]&&t<q[1]);if(!q)return;const u=(t-q[0])/.2;
  const s=u<1?lerp(.7,1,1+2.7*pow(u-1,3)+1.7*pow(u-1,2)):1; // back-out pop
  c.save();c.translate(540,1240);c.scale(s,s);c.font='800 104px Pop';c.textAlign='center';c.textBaseline='middle';c.lineJoin='round';
  c.shadowColor='rgba(0,0,0,.55)';c.shadowBlur=22;c.shadowOffsetY=8;c.strokeStyle='#17102e';c.lineWidth=30;c.strokeText(q[2],0,0);
  c.shadowColor='transparent';c.fillStyle='#ffe91f';c.fillText(q[2],0,0);c.restore()};
window.ready=document.fonts.load('800 104px Pop');
