// ---------- markup ----------
document.querySelectorAll('.logo').forEach(e=>e.innerHTML=LOGO);document.querySelectorAll('.disc').forEach(e=>e.innerHTML=ICON);
// wordmark without the icon: the icon travels in its badge
$('#word').innerHTML=LOGO;const WS=$('#word svg');[...WS.querySelectorAll('path')].forEach(p=>{if(p.getBBox().x<55)p.remove()});
{const B=[...WS.querySelectorAll('path')].map(p=>p.getBBox()),x=Math.min(...B.map(b=>b.x)),r=Math.max(...B.map(b=>b.x+b.width)),y=Math.min(...B.map(b=>b.y)),h=Math.max(...B.map(b=>b.y+b.height));WS.setAttribute('viewBox',`${x} ${y} ${r-x} ${h-y}`);WS.removeAttribute('width');WS.removeAttribute('height')}
const LET=[...WS.querySelectorAll('path')].sort((a,b)=>a.getBBox().x-b.getBBox().x);
document.querySelectorAll('.prog').forEach(e=>e.innerHTML='<i><u></u></i>'.repeat(8));
$('#chips').innerHTML=['Listens','Teaches me new skills','Guides me to set goals','Explores my past','Challenges my beliefs','Proactively checks in with me'].map((c,i)=>`<div class=ch id=c${i}>${c}</div>`).join('');
const IC={msg:'<path d="M4 5h16v11H9l-5 4z"/>',chat:'<path d="M3 4h12v8H8l-5 4z"/><path d="M18 9h3v11l-4-3h-7v-2"/>',tel:'<path d="M6 3h4l2 5-3 2a12 12 0 0 0 5 5l2-3 5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 4 5a2 2 0 0 1 2-2z"/>',vid:'<rect x="2" y="6" width="13" height="12" rx="3"/><path d="M15 11l7-4v10l-7-4z"/>',mic:'<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/>'},svg=k=>`<svg viewBox="0 0 24 24">${IC[k]}</svg>`;
$('#tiles').innerHTML=[['msg','Messaging','#a6de9b','#325343'],['chat','Live chat','#fbe572','#325343'],['tel','Phone','#457777','#f5f7f5'],['vid','Video','#397a4a','#f5f7f5']].map(([k,n,b,c],i)=>`<div class=tl id=tl${i} style="background:${b};color:${c}">${svg(k)}<span>${n}</span></div>`).join('');
$('#ctl').innerHTML=['mic','vid','msg'].map(k=>`<div>${svg(k)}</div>`).join('');
const PAL=[['#a6de9b','#325343'],['#457777','#a0d4d2'],['#a75d00','#fbe572'],['#f7f0e6','#397a4a'],['#397a4a','#fbe572']];
$('#orbit').innerHTML=[...Array(20)].map((_,i)=>{const[b,f]=PAL[(i*3)%5];return`<div class=pt style="background:${b}"><svg viewBox="0 0 96 96"><circle cx=48 cy=39 r=16 fill="${f}"/><ellipse cx=48 cy=88 rx=30 ry=28 fill="${f}"/></svg></div>`}).join('');
document.querySelectorAll('.cur').forEach(c=>c.innerHTML='<u></u><svg width=46 height=56 viewBox="0 0 46 56"><path d="M3 3 L3 43 L13 34 L20 51 L28 47.5 L21 31.5 L35 31 Z" fill="#fff" stroke="#21382d" stroke-width="3" stroke-linejoin="round"/></svg>');

// ---------- timeline (film seconds; the logo starts F.off earlier) ----------
const M=[[3.0,4.0],[7.5,8.5],[12.5,13.5],[17.0,18.0],[21.0,22.0],[25.5,26.5],[30.0,31.0]];
F.off=.5;F.riseY=150;F.dur=36.5;
const into=(at,fit,i,lead=1.15)=>[{t:M[i][0]-lead,s:1.025},{t:M[i][0]+.2,at,fit},{t:M[i][1],at,fit:fit*1.1,e:E.out}];
const outof=(at,fit,i,tail=.95)=>[{t:M[i][0]+.25,at,fit},{t:M[i][1]+tail,s:1,e:E.soft}];
scene('s1',-1,4,[{t:-1,s:1},...into('#em1',.62,0,1)]);
scene('s2',3,8.5,[...outof('#win',.98,0),...into('#t0',.62,1)]);
scene('s3',7.5,13.5,[...outof('#q1',1.0,1),...into('#o1',.55,2)]);
scene('s4',12.5,18,[...outof('#band',.86,2),...into('#c1',.42,3)]);
scene('s5',17,22,[...outof('#orb',.8,3),...into('#orb',.78,4)]);
scene('s6',21,26.5,[...outof('#mc',1.0,4),...into('#tl3',.42,5)]);
scene('s7',25.5,31,[...outof('#call',1.0,5),...into('#pip',.55,6)]);
scene('s8',30,37,[...outof('#em8',.6,6),{t:36,s:1.03,e:E.lin}]);
[['#em1','#win',{glow:'166,222,155'}],['#t0','#q1',{col:[.1,.6]}],['#o1','#band'],['#c1','#orb'],['#orb','#mc',{col:[.05,.5]}],['#tl3','#call'],['#pip','#em8',{glow:'166,222,155',col:[0,.45]}]].forEach(([a,b,o],i)=>morph(...M[i],a,b,o));

// ---------- hills: each scene colour rolls up over the last, led by an accent hill ----------
const HC=[[1,'#f7f0e6','#a6de9b'],[2,'#457777','#fbe572'],[3,'#325343','#397a4a'],[4,'#fffcf6','#fbe572'],[5,'#fbe572','#a6de9b'],[6,'#325343','#397a4a']];
$('#hills').innerHTML=HC.map(([,c,a])=>`<div class=hill style="background:${a}"></div><div class=hill style="background:${c==='#325343'?'url(assets/tex.png) '+c:c}"></div>`).join('');
{const L=document.querySelectorAll('.hill');tick(t=>HC.forEach(([i],k)=>[0,1].forEach(j=>{const p=E.soft(clamp((t-M[i][0]+.1-j*.13)/1.0)),e=L[k*2+j];e.style.display=p>0?'block':'none';e.style.transform=`translateY(${(1-p)*1280}px)`}))) }
const both=(sel,on)=>{const[a,b]=document.querySelectorAll(sel+' img');tick(t=>{const k=on(t)?1:0;b.style.opacity=k;a.style.opacity=1-k})};
const press2=(sel,c0,c1,click,g=.03)=>tick(t=>{const e=$(sel),k=clamp((t-click)/.18),n=s=>[1,3,5].map(i=>parseInt(s.slice(i,i+2),16));e.style.backgroundColor=`rgb(${n(c0).map((v,i)=>Math.round(lerp(v,n(c1)[i],k)))})`;if(t>click-.6)e.style.transform=`scale(${1+g*E.out(clamp((t-click+.35)/.25))-.05*Math.sin(clamp((t-click+.08)/.3)*Math.PI)})`});

// 1 badge springs in, slides left, wordmark rolls out
tick(t=>{t+=.5;const a=E.spring(clamp(t/1.0)),b=E.io(clamp((t-.85)/.9));$('#em1').style.opacity=clamp(t/.15);$('#em1').style.transform=`translateX(${lerp(440,0,b)}px) scale(${a*lerp(2.1,1,b)})`;$('#em1 svg').style.transform=`rotate(${(1-E.out(clamp(t/1.2)))*-50}deg)`;
 LET.forEach((e,i)=>{const p=seg(t,1.3+i*.05,.75);e.style.opacity=clamp(p*1.6);e.style.transform=`translate(${-(1-p)*26}px,0)`})});
// 2 homepage
rise('#h2',4.15);rise('#hero',4.0,.12);pop([...document.querySelectorAll('.ty')],4.2,.1,.8,70,.94);
tick(t=>{const w=E.soft(clamp((t-4)/.9))*(1-E.io(clamp((t-5.4)/1)));$('#win').style.transform=`perspective(2600px) rotateY(${-6*w}deg) rotateX(${3*w}deg)`;if(t>5.6)$('#t0').style.transform=`scale(${1+.035*E.out(clamp((t-6.25)/.35))-.04*Math.sin(clamp((t-6.67)/.3)*Math.PI)})`});
both('#t0',t=>t>6.35);both('#t1',t=>t>5.5&&t<6.0);both('#t2',t=>t>5.2&&t<5.7);cursor('#cur2',[[5.2,1560,1000],[6.5,'#t0',.3,.62]],6.75);
// 3 question one
rise('#l3',8.7);pop([...document.querySelectorAll('.op')],8.55,.08,.7,46,.96);press2('#o1','#a6de9b','#a6de9b',11.6);
const prog=(sel,n0,n1,t0)=>{const U=[...document.querySelectorAll(sel+' u')];tick(t=>U.forEach((u,i)=>u.style.transform=`scaleX(${i<n0?1:i<n1?E.soft(clamp((t-t0-(i-n0)*.18)/.5)):0})`))};prog('#q1',1,3,8.6);
cursor('#cur3',[[10.1,1700,1040],[11.35,'#o1',.72,.58]],11.6);
tick(t=>[0,2,3,4].forEach(i=>{if(t>11.6)$('#o'+i).style.opacity=1-.55*clamp((t-11.6)/.3)}));
// 4 question two
pop([...document.querySelectorAll('.ch')],13.5,.08,.75,70,.92);press2('#c1','#f7f0e6','#fbe572',16.05);cursor('#cur4',[[14.6,1640,1040],[15.8,'#c1',.62,.6]],16.05);
// 5 matching: therapists orbit, counter runs, then everyone gathers behind the orb
{const P=[...document.querySelectorAll('.pt')],n=$('#cnt');tick(t=>{const c=E.out(clamp((t-18.05)/1.6));n.textContent=Math.round(lerp(20000,31556,c)).toLocaleString('en-US');const go=E.in(clamp((t-19.75)/.7));
 P.forEach((e,i)=>{const o=i%2,k=Math.floor(i/2),s=E.spring(clamp((t-17.95-i*.045)/.9)),a=k/10*6.283+(t-18)*.2+o*.314,R=lerp(200,[370,640][o],s)*(1-go*.75);e.style.opacity=t<17.95?0:1-go;e.style.transform=`translate(${Math.cos(a)*R*1.12}px,${Math.sin(a)*R*(o?.66:.92)}px) scale(${s*[1,.8][o]})`})})}
rise('#h5',18.35);
// 6 matched + choose a channel
rise('#l6',22.2);pop([...document.querySelectorAll('.tl')],22.4,.09,.75,60,.93);press2('#tl3','#397a4a','#397a4a',24.7);cursor('#cur6',[[23.3,1800,1050],[24.45,'#tl3',.62,.6]],24.7);
tick(t=>[0,1,2].forEach(i=>{if(t>24.7)$('#tl'+i).style.opacity=1-.5*clamp((t-24.7)/.3)}));
// 7 session: she looks up and waves
rise('#h7',26.6,.11);pop([...document.querySelectorAll('#ctl div')],27.0,.08,.6,40);both('#call',t=>t>27.35&&t<29.4);tick(t=>{$('#live u').style.opacity=.45+.55*Math.abs(Math.sin(t*3));const r=.5+.5*Math.sin((t-27)*3.2);$('#pip').style.boxShadow=`0 0 0 7px #a6de9b,0 0 0 ${7+r*22}px rgba(166,222,155,${.35*(1-r)})`});
// 8 end
rise('#h8',31.0,.13);pop([$('#end')],31.6,0,.8,50);pop([$('#lg8')],31.85,0,.8,40);tick(t=>{if(t>33)$('#end').style.transform=`scale(${1+.035*Math.pow(Math.max(0,Math.sin((t-33)*Math.PI/1.5)),2)})`;$('#em8 svg').style.transform=`rotate(${Math.sin(clamp((t-31)/1.4)*Math.PI*2)*5}deg)`});
