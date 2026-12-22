// 1080x1920, everything is a pure function of time t (seconds)
const W=1080,H=1920,{sin,cos,PI,hypot,atan2,sqrt,max,min,abs}=Math;
const CAPTIONS=[[0.10,'this whole'],[0.62,'scene is'],[1.12,'made with'],[1.72,'just code']];
const HAT_LANDS=2.0, STEP=PI*2*1.0; // one walk cycle per second
const cl=(x,a=0,b=1)=>max(a,min(b,x)), mix=(a,b,k)=>a+(b-a)*k;
const ease=x=>{x=cl(x);return x*x*(3-2*x)};
const spring=x=>x<=0?0:1-Math.exp(-9*x)*cos(17*x);
const bump=(t,a,b)=>t<a||t>b?0:sin(PI*(t-a)/(b-a));

const grad=(id,x1,y1,x2,y2,...s)=>`<linearGradient id="${id}" gradientUnits="userSpaceOnUse" x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}">${s.map(([o,c])=>`<stop offset="${o}" stop-color="${c}"/>`).join('')}</linearGradient>`;
const rad=(id,cx,cy,r,...s)=>`<radialGradient id="${id}" gradientUnits="userSpaceOnUse" cx="${cx}" cy="${cy}" r="${r}">${s.map(([o,c,a=1])=>`<stop offset="${o}" stop-color="${c}" stop-opacity="${a}"/>`).join('')}</radialGradient>`;
const P=(d,f,x='')=>`<path d="${d}" fill="${f}" ${x}/>`;
const L=(d,c,w,x='')=>`<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" ${x}/>`;
const E=(x,y,a,b,f,z='')=>`<ellipse cx="${x}" cy="${y}" rx="${a}" ry="${b}" fill="${f}" ${z}/>`;
const G=(tr,s,x='')=>`<g transform="${tr}" ${x}>${s}</g>`;
const B=n=>`filter="url(#b${n})"`;

const DEFS=`<defs>${[4,9,18,40].map(n=>`<filter id="b${n}" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="${n}"/></filter>`).join('')}
${grad('suit',-330,0,330,0,[0,'#1a2036'],[.3,'#36405f'],[.62,'#262e4a'],[1,'#10142a'])}
${grad('lap',-150,0,150,300,[0,'#46517a'],[1,'#1d2440'])}
${grad('skin',-125,0,125,0,[0,'#f3b987'],[.45,'#e9a272'],[.75,'#c97a4e'],[1,'#96502f'])}
${grad('neck',0,-120,0,40,[0,'#8f4c2d'],[1,'#d58d60'])}
${grad('hair',-120,-420,120,-250,[0,'#5d3c26'],[.4,'#2f1c13'],[1,'#150b08'])}
${grad('tie',-40,0,40,0,[0,'#d8432c'],[.5,'#b32a1b'],[1,'#6f130d'])}
${grad('hat',-190,-130,190,60,[0,'#fff3d6'],[.5,'#ead3a6'],[1,'#a98356'])}
${grad('brown',-330,0,330,0,[0,'#7a4e2f'],[.45,'#5b3822'],[1,'#2d1a10'])}
${grad('red',-160,0,160,0,[0,'#f0a077'],[.5,'#dd7c56'],[1,'#8f4028'])}
${grad('bowl',-150,-200,150,0,[0,'#6a4a37'],[.4,'#38241b'],[1,'#150c08'])}
${rad('vig',540,820,1250,[.45,'#1a0c04',0],[1,'#120702',.85])}
${rad('glow',0,0,330,[0,'#fff0c0',.75],[.4,'#ffd98a',.25],[1,'#ffcf7a',0])}
${rad('globe',-20,10,120,[0,'#fffbe8'],[.6,'#ffe9b4'],[1,'#d9a763'])}
</defs>`;

/* ---------- hallway: real perspective, camera dollies backwards ---------- */
const VX=520,VY=780,F=1000;
const pr=(X,Y,Z)=>[VX+X*F/Z,VY+Y*F/Z];
const quad=(a,f,x='')=>P('M'+a.map(p=>pr(...p).map(v=>v.toFixed(1)).join(',')).join('L')+'Z',f,x);
const fog=(c,z)=>{const k=cl((z-700)/3600)*.75,f=[232,196,138];return `rgb(${c.map((v,i)=>mix(v,f[i],k)|0)})`};
function hall(t){
  const X=720,T=-900,Fl=1050,N=380,Z=4200,dolly=t*330;let s='';
  s+=`<rect width="1080" height="1920" fill="#c39a64"/>`;
  const strip=(fn)=>{for(let z=Z;z>N;z-=190)fn(z,max(N,z-195))};
  strip((a,b)=>{const m=(a+b)/2;
    s+=quad([[-X,T,a],[X,T,a],[X,T,b],[-X,T,b]],fog([186,148,98],m));
    s+=quad([[-X,T,a],[-X,Fl,a],[-X,Fl,b],[-X,T,b]],fog([214,176,120],m));
    s+=quad([[X,T,a],[X,Fl,a],[X,Fl,b],[X,T,b]],fog([176,134,84],m));});
  // checker floor
  const c=240,o=dolly%(c*2);
  for(let i=20;i>=0;i--){const b=i*c+o-c+0,a=b+c;if(a<=N)continue;for(let j=-3;j<3;j++)
    s+=quad([[j*c,Fl,a],[(j+1)*c,Fl,a],[(j+1)*c,Fl,max(N,b)],[j*c,Fl,max(N,b)]],fog((i+j)&1?[92,48,28]:[190,142,90],(a+b)/2))}
  // end wall + door
  s+=quad([[-X,T,Z],[X,T,Z],[X,Fl,Z],[-X,Fl,Z]],'#ecd09a')+quad([[-300,-250,Z],[300,-250,Z],[300,Fl,Z],[-300,Fl,Z]],'#8d5830')+quad([[-240,-170,Z],[240,-170,Z],[240,350,Z],[-240,350,Z]],'#fff0c4');
  // wainscot, rails and crown moulding
  for(const d of[-1,1]){const x=d*(X-6),k=d<0?1:.78,C=(a)=>a.map(v=>v*k);
    s+=quad([[x,380,Z],[x,Fl,Z],[x,Fl,N],[x,380,N]],d<0?'#9a6236':'#74431f','opacity=".9"');
    s+=quad([[x,350,Z],[x,390,Z],[x,390,N],[x,350,N]],d<0?'#d9a564':'#a87440');
    s+=quad([[x-d*70,T,Z],[x,T+110,Z],[x,T+110,N],[x-d*70,T,N]],fog(C([238,206,150]),900));
    s+=quad([[x,T+110,Z],[x,T+140,Z],[x,T+140,N],[x,T+110,N]],'#7f5730','opacity=".6"');}
  // pilasters, far to near
  for(let i=6;i>=0;i--){const z=i*640+(dolly%640)+200;if(z<N||z>Z-150)continue;const e=z+210,q=95;
    for(const d of[-1,1]){const x=d*X,y=d*(X-q),k=d<0?1:.76,C=(r,g,b)=>fog([r*k,g*k,b*k],z);
      s+=quad([[y,T+120,e],[y,Fl,e],[y,Fl,z],[y,T+120,z]],C(236,202,146));
      s+=quad([[y,T+260,e-60],[y,820,e-60],[y,820,z+60],[y,T+260,z+60]],C(206,166,110));
      s+=quad([[x,T+120,z],[y,T+120,z],[y,Fl,z],[x,Fl,z]],C(166,122,74));
      s+=quad([[y-d*30,T+120,e],[y-d*30,T+200,e],[y-d*30,T+200,z],[y-d*30,T+120,z]],C(250,222,170));}}
  // swinging lamps
  for(let i=4;i>=0;i--){const z=i*820+(dolly%820)+640;if(z>Z-300)continue;const[x,y]=pr(-150,T,z),k=F/z,a=5*sin(t*3.1+i*1.7)+2*sin(t*5+i);
    s+=G(`translate(${x},${y}) scale(${k}) rotate(${a})`,L('M0,0V330','#6b4420',11)+G('translate(0,400)',E(0,0,330,330,'url(#glow)')+P('M-150,-20C-150,120 -60,150 0,150C60,150 150,120 150,-20Z','url(#globe)')+E(0,-20,156,24,'#a8742f')+E(0,-26,130,15,'#e2b25e')+E(0,-60,26,38,'#8f5f28')+E(0,156,18,16,'#8f5f28')),`opacity="${cl((z-560)/200)}"`)}
  return s}

/* ---------- limbs ---------- */
function elbow(s,h,a,b,side){const dx=h[0]-s[0],dy=h[1]-s[1],d=min(hypot(dx,dy),a+b-1),k=(a*a-b*b+d*d)/(2*d),n=sqrt(max(0,a*a-k*k)),u=[dx/hypot(dx,dy),dy/hypot(dx,dy)];return[s[0]+u[0]*k-u[1]*n*side,s[1]+u[1]*k+u[0]*n*side]}
function sleeve(s,e,h,w,dark,mid,lite){const d=`M${s}L${e}L${h}`,o=(p,x,y)=>[p[0]+x,p[1]+y],f=[mix(e[0],h[0],.86),mix(e[1],h[1],.86)],d2=`M${s}L${e}L${f}`;
  return L(d2,dark,w)+L(`M${o(s,-12,-6)}L${o(e,-12,-6)}L${o(f,-6,-10)}`,mid,w*.62,B(9))+L(`M${o(s,-34,0)}L${o(e,-32,-8)}`,lite,w*.16,B(9))
   +L(`M${o(e,-40,-30)}Q${e} ${o(e,30,34)}M${o(e,-10,-50)}Q${o(e,20,-10)} ${o(e,46,10)}`,dark,9,B(4))}
function hand(p,ang,fist){return G(`translate(${p}) rotate(${ang})`,`<rect x="-66" y="-44" width="44" height="88" rx="14" fill="#f4ead2"/>`+E(14,0,58,46,'#d98f62')+E(4,-12,42,26,'#f2b688',B(4))+
  [-30,-10,10,29].map((y,i)=>L(`M40,${y}L${fist?70:98-abs(i-1.3)*9},${y*(fist?1:1.25)}`,i%2?'#dd9466':'#e9a677',21)).join('')+L('M10,-34L52,-58','#e9a677',23)+(fist?L('M44,-20H66M46,0H70M44,20H66','#8a4629',4):''))}
const hat=(rot,sc=1)=>G(`rotate(${rot}) scale(${sc})`,E(0,14,205,52,'#a27a4c')+E(-4,4,204,47,'url(#hat)')+P('M-128,2C-136,-90 -112,-150 -62,-158C-30,-162 -16,-138 6,-138C34,-138 48,-164 80,-150C122,-130 134,-70 128,2C70,28 -70,28 -128,2Z','url(#hat)')+P('M-131,-34C-60,-6 60,-6 131,-34L128,4C70,30 -70,30 -128,4Z','#3a2418')+P('M-10,-136C-30,-100 -30,-70 -14,-46C6,-70 14,-100 6,-138Z','#b08a5a',B(9))+P('M60,-140C110,-110 118,-60 112,-30L70,-24C84,-60 84,-110 60,-140Z','#9b7347',B(9)+' opacity=".7"')+L('M-90,-120C-104,-90 -106,-70 -106,-46','#fffaf0',14,B(4)));

/* ---------- hero ---------- */
function hero(t){
  const w=t*STEP,bob=-abs(sin(w))*20,sway=sin(w)*13,nod=bump(t,HAT_LANDS-.02,HAT_LANDS+.24);
  const k=1+t*.035, lift=ease((t-1.3)/.62), on=t>=HAT_LANDS;
  let s='';
  // legs: the foot nearer camera is lower and larger
  for(const d of[-1,1]){const q=sin(w)*d,x=d*112,y=1160+q*60;s+=L(`M${x},700L${x+d*14+q*8},${y-120}L${x+d*18},1500`,d<0?'#20283f':'#141a2f',210+q*16)+L(`M${x-36},760L${x-34+d*14},1400`,'#3b4666',22,B(18))}
  // away arm
  const sR=[272,150],hR=[372+sin(w)*46,712-abs(sin(w))*46+sin(w)*26],eR=elbow(sR,hR,300,300,-1);
  s+=sleeve(sR,eR,hR,150,'#0e1328','#232b48','#46527a')+hand([hR[0]-6,hR[1]+4],82,true);
  // jacket
  s+=P('M-92,-6C-190,40 -300,46 -338,140C-352,300 -262,460 -244,600L-282,850C-120,900 120,900 282,850L244,600C268,460 352,300 334,140C300,46 190,40 92,-6Z','url(#suit)');
  s+=P('M-300,120C-280,260 -230,420 -210,600L-240,830L-150,850C-150,600 -190,300 -210,90Z','#4a567d',B(18)+' opacity=".75"')+P('M300,120C290,300 220,460 214,600L250,840L120,860C140,600 180,400 190,120Z','#080b1a',B(18)+' opacity=".8"');
  s+=L('M-190,610C-90,640 -20,600 60,560M190,590C110,620 60,600 10,570','#0c1024',12,B(9))+L('M34,340C44,520 30,700 60,868','#0a0d1e',7);
  // shirt, tie
  s+=P('M-96,-14L0,350L96,-14Z','#f3e6c8')+P('M20,40L0,350L96,-14Z','#b9986c',B(9)+' opacity=".7"');
  const ts=sin(w-.6)*7;
  s+=P(`M-24,62C-52,160 -46,240 ${ts-22},350L${ts+24},350C46,240 50,160 24,62Z`,'url(#tie)')+P('M-34,8L34,8L22,66L-22,66Z','#c93522')+L('M-34,130L30,176M-40,196L30,246M-34,262L22,306','#f0b25a',7,'opacity=".75"')+L('M-14,70C-28,150 -26,220 -14,300','#f47a55',10,B(4));
  s+=P('M-92,-40L-6,26L-62,104L-118,10Z','#fff6de')+P('M92,-40L6,26L62,104L118,10Z','#dcc49a');
  // lapels
  s+=P('M-112,-10C-150,60 -168,130 -176,190L-246,176L-190,262C-130,340 -50,410 12,452L20,360C-40,250 -84,120 -112,-10Z','url(#lap)')+P('M112,-10C150,60 168,130 176,190L246,176L190,262C130,340 60,410 -4,470L-6,360C40,250 84,120 112,-10Z','#1f2643')+L('M-176,190L-246,176L-190,262C-130,340 -50,410 12,452','#0b0f22',7)+L('M176,190L246,176L190,262C130,340 60,410 0,466','#0a0d1e',7)+L('M-118,20C-90,130 -50,250 10,350','#6675a3',7,B(4));
  s+=P('M158,330L176,276L200,300L226,262L246,312L250,334Z','#f7ecd0')+L('M154,336L254,336','#0a0d1e',8);
  for(const[x,y]of[[-60,560],[96,560],[-58,690],[100,690]])s+=E(x,y,14,14,'#0a0d1c')+E(x-4,y-4,6,5,'#7a88b4');
  // head
  const tilt=sin(w)*2.2-3+5*ease((t-1.45)/.4), blink=max(bump(t,.72,.88),0),wink=ease((t-2.2)/.1)*(1-ease((t-2.75)/.12)),smile=ease((t-1.9)/.3);
  let h=P('M-78,-120L-88,20C-40,70 40,70 88,20L78,-120Z','url(#neck)');
  let f=E(-124,-214,24,42,'#e39a6b')+E(124,-214,24,42,'#94502f')+E(-126,-212,10,24,'#a85a37');
  f+=P('M-119,-310C-126,-210 -120,-140 -100,-92C-76,-44 -40,-14 0,-12C40,-14 76,-44 100,-92C120,-140 126,-210 119,-310C112,-420 -112,-420 -119,-310Z','url(#skin)');
  f+=P('M54,-330C120,-300 126,-170 100,-92C76,-44 40,-14 0,-12C50,-60 70,-130 62,-200Z','#8f4b2c',B(18)+' opacity=".65"')+E(-66,-168,34,26,'#f08a62',B(9)+' opacity=".75"')+E(66,-166,30,24,'#c95f3e',B(9)+' opacity=".6"')+E(-40,-318,54,26,'#ffdcae',B(9)+' opacity=".8"')+E(-6,-40,34,15,'#ffcf9f',B(9)+' opacity=".7"');
  f+=P('M-122,-250C-134,-330 -120,-420 -40,-432C40,-446 130,-420 122,-250C112,-280 112,-320 88,-344C40,-336 -30,-352 -66,-372C-92,-340 -112,-320 -122,-250Z','url(#hair)');
  for(const[x,y,r]of[[-78,-404,34],[-30,-424,36],[24,-426,36],[72,-406,34],[110,-360,28],[120,-312,22],[-116,-356,24]])f+=E(x,y,r,r*.82,'#24140d')+L(`M${x-r*.6},${y+4}A${r*.6},${r*.5} 0 0 1 ${x+r*.5},${y-4}`,'#8a5c3a',6,B(4));
  for(const d of[-1,1]){const x=d*50,c=d<0?blink:max(blink,wink),op=20*(1-c);
    f+=E(x,-226,36,24,'#8d4a2c',B(9)+' opacity=".6"')+(op>3?P(`M${x-31},-222Q${x},${-222-op*1.3} ${x+31},-222Q${x},${-222+op*.8} ${x-31},-222Z`,'#fbeed6')+E(x+3,-225,11,min(12,op*.7),'#2a1710')+E(x-1,-230,4,min(4,op*.3),'#fff'):'');
    f+=L(`M${x-33},-220Q${x},${mix(-252,-208,c)} ${x+33},-220`,'#2a140c',8)+L(`M${x-28},-206Q${x},-196 ${x+28},-206`,'#9a5534',4);
    const by=-272-(d<0?8:2)-smile*(d<0?14:0)+c*8;f+=L(`M${x-d*30},${by+12}Q${x+d*6},${by-12} ${x+d*40},${by+8}`,'#24120b',15)}
  f+=P('M8,-240C16,-200 30,-180 28,-160C16,-146 -10,-146 -20,-156C0,-160 4,-200 8,-240Z','#a85b38',B(4)+' opacity=".8"')+L('M-8,-240C-6,-210 -8,-186 -12,-166','#ffd6a8',11,B(4))+L('M-24,-156Q-14,-146 -4,-152M8,-152Q20,-146 28,-158','#6d3019',5);
  const m=smile*9;
  f+=P(`M-52,${-104-m}Q0,-88 54,${-108-m}Q30,${-66+m} 0,${-68+m}Q-32,${-68+m} -52,${-104-m}Z`,'#8e2a1e')+P(`M-42,${-101-m*.6}Q0,-88 44,${-104-m*.6}Q24,${-84+m*.5} 0,${-84+m*.5}Q-24,${-84+m*.5} -42,${-101-m*.6}Z`,'#fff4e0')+L(`M-30,${-72+m}Q0,${-62+m} 30,${-73+m}`,'#cf6a50',9)+L(`M-66,-150Q-74,-126 -62,${-106-m}M68,-150Q76,-126 64,${-110-m}`,'#8c4527',5);
  f+=P(`M2,-134C-18,-146 -44,-134 -72,${-114-m}C-44,-108 -16,-112 2,-120C20,-112 48,-110 76,${-118-m}C48,-138 22,-146 2,-134Z`,'#24120b');
  // hat: held at the chest, then flipped onto the head
  const sL=[-282,150],hold=[-40+sin(w)*52,420-abs(sin(w))*30],top=[-196,-360],hx=mix(hold[0],top[0],lift)-150*sin(PI*lift)*.55,hy=mix(hold[1],top[1],lift);
  const after=ease((t-2.42)/.35),hL=[mix(hx,-330,after),mix(hy,560,after)],eL=elbow(sL,hL,330,330,1-2*lift*(1-after));
  const seated=G('translate(0,-352)',hat(-7+nod*4,1.0));
  if(on)f+=E(0,-318,116,20,'#5a2a18',B(9)+' opacity=".7"')+seated;
  h+=G(`rotate(${tilt},0,-40) translate(0,${nod*9})`,f);
  s+=h;
  const ha=mix(8,-48,lift)*(1-after)+80*after;
  const arm=sleeve(sL,eL,hL,154,'#1a2140','#3a4569','#6f7fae');
  if(!on){const spin=mix(74+sin(w)*9,353,lift);s+=arm+G(`translate(${mix(hL[0]+118,0,ease((t-1.55)/.4))},${mix(hL[1]+20,-352,lift)})`,hat(spin,1))+hand(hL,ha,false)}
  else s+=arm+hand(hL,ha,after>.6);
  return G(`translate(${672+sway},${770+bob+t*8}) scale(${k}) rotate(${sin(w)*1.1})`,s)}

/* ---------- shocked boss ---------- */
function boss(t){
  const sh=sin(t*31)*3,g=ease((t-1.9)/.18),y=-g*16*abs(cos(t*9)),pop=max(0,t-HAT_LANDS),hp=pop<.8?-(560*pop-700*pop*pop):0,br=1+.02*sin(t*9);let s='';
  for(const d of[-1,1])s+=L(`M${d*130},760L${d*140},1300`,'#2e1c12',230);
  const arm=d=>{const S=[d*250,170],h=[d*(272+sin(t*8+d)*16),-215-g*60+cos(t*8)*16],e=elbow(S,h,235,235,d<0?1:-1);return sleeve(S,e,h,150,'#3d2416','#6e462b','#9a6a44')+hand([h[0],h[1]-6],-90+d*12+sin(t*13)*6,false)};
  s+=arm(-1)+arm(1);
  s+=P('M-120,20C-240,50 -320,90 -340,190C-380,420 -380,640 -330,860L330,860C380,640 380,420 340,190C320,90 240,50 120,20Z','url(#brown)')+P('M-130,60L0,420L130,60Z','#efdcb6')+P('M-190,230C-120,300 -60,360 0,400C60,360 120,300 190,230L240,800L-240,800Z','#7d5231')+P('M40,380L190,240L240,800L90,800Z','#3f2616',B(18)+' opacity=".8"')+E(-90,560,90,150,'#a87447',B(40)+' opacity=".7"');
  s+=L('M0,410V800','#3a2214',7);for(const q of[470,560,650,740])s+=E(-20,q,12,12,'#d9a95c');
  s+=P('M-26,70C-50,180 -44,280 0,390C44,280 50,180 26,70Z','url(#tie)')+P('M-190,60C-230,300 -240,560 -200,820L-330,850C-380,600 -370,300 -320,130Z','#8a5b38',B(18)+' opacity=".6"');
  let f=P('M-150,-60C-190,30 -110,120 0,122C110,120 190,30 150,-60Z','#b9583a')+E(-150,-150,26,44,'#d9774f')+E(150,-150,26,44,'#8b3f27');
  f+=P('M-138,-270C-160,-170 -186,-90 -166,-20C-140,60 -60,84 0,84C60,84 140,60 166,-20C186,-90 160,-170 138,-270C110,-330 -110,-330 -138,-270Z','url(#red)')+P('M70,-290C170,-200 180,-60 150,10C110,70 50,84 0,84C80,20 100,-120 70,-290Z','#7c3220',B(18)+' opacity=".6"');
  f+=E(-96,-78,48,38,'#f2694b',B(18)+' opacity=".9"')+E(94,-76,42,34,'#cc4630',B(18)+' opacity=".8"')+L('M-128,36Q0,116 128,36','#8d3c26',9,B(4));
  for(const d of[-1,1]){const x=d*58,R=1+g*.2;f+=P(`M${d*140},-230C${d*176},-170 ${d*172},-90 ${d*140},-66C${d*146},-120 ${d*136},-180 ${d*140},-230Z`,'#e8dccb');
    f+=E(x,-160,40*R,38*R,'#a24b30',B(4))+E(x,-160,33*R,32*R,'#fff6e4')+E(x+10+sh*.4,-158,10,11,'#26140d')+E(x+7,-163,4,4,'#fff')+L(`M${x-d*30},${-226-g*18}Q${x},${-250-g*22} ${x+d*38},${-212-g*8}`,'#d9cbb8',17)+L(`M${x-28},-116Q${x},-104 ${x+28},-116`,'#97452c',6)}
  f+=E(2,-92,38,31,'#e2704c')+E(-8,-102,16,11,'#ffc09a',B(4))+L('M-34,-292Q0,-302 40,-290M-30,-272Q4,-282 34,-270','#a14e33',5);
  const o=36+g*20+sh;f+=E(2,2+g*8,48,o+8,'#a5402c')+E(2,2+g*8,40,o,'#330c08')+E(2,18+g*18,27,o*.42,'#c4523f')+P(`M-26,${-o*.62+6}Q2,${-o+4} 30,${-o*.62+6}Q2,${-o*.5+6} -26,${-o*.62+6}Z`,'#fff0da');
  f+=G(`translate(0,${-268+hp}) rotate(${-4+pop*26*(pop<.8)})`,P('M-138,0C-146,-150 -80,-196 0,-196C80,-196 146,-150 138,0Z','url(#bowl)')+E(0,2,206,34,'#1d110b')+E(-10,-6,192,24,'#4b3225')+P('M-139,-42C-60,-16 60,-16 139,-42L139,-6C60,20 -60,20 -139,-6Z','#160c08')+L('M-88,-140C-108,-110 -112,-80 -112,-56','#a27a5e',16,B(9)));
  s+=G(`translate(${sh},0) rotate(${sin(t*6)*3})`,f);
  return G(`translate(218,${945+y}) scale(${.75*br},.75)`,s)}

const cam=t=>{const z=1.16-.16*spring(t*1.1)+.05*ease((t-1.9)/.22),k=t>HAT_LANDS?Math.exp(-(t-HAT_LANDS)*9)*13:0;return`translate(${540+sin(t*70)*k},${800+cos(t*83)*k}) scale(${z}) translate(-540,-800)`};
function scene(t){return`<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">${DEFS}${G(cam(t),hall(t)+E(215,1880,360,70,'#1c0d05',B(40))+boss(t)+E(700,1500,330,700,'#2a1408',B(40)+' opacity=".35"')+hero(t))}<rect width="1080" height="1920" fill="url(#vig)"/></svg>`}
function captions(t){let i=-1;CAPTIONS.forEach((c,j)=>{if(t>=c[0])i=j});let s='';if(i>=0){const[a,x]=CAPTIONS[i],k=.72+.28*spring((t-a)*1.7);
  const T=(y,e)=>`<text y="${y}" text-anchor="middle" font-family="Pop" font-weight="800" font-size="118" letter-spacing="-3" ${e}>${x}</text>`;
  s=G(`translate(540,1240) scale(${k}) rotate(${-2*(1-spring((t-a)*1.7))})`,T(9,'fill="#0c0f26" stroke="#0c0f26" stroke-width="36" stroke-linejoin="round" opacity=".55"')+T(0,'fill="#141a3c" stroke="#141a3c" stroke-width="32" stroke-linejoin="round"')+T(0,'fill="#ffe91f"'))}
  return`<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}">${s}</svg>`}
