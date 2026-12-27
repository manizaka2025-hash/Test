// ---------- build repeated markup ----------
document.querySelectorAll('.logo').forEach(e=>e.innerHTML=LOGO);
$('#word').innerHTML=LOGO;const WP=[...$('#word').querySelectorAll('path,polygon')];WP.slice(12,23).forEach(e=>e.remove());
document.querySelectorAll('.disc').forEach(d=>{const x=document.createElement('div');x.innerHTML=LOGO;const v=x.firstElementChild,k=[...v.querySelectorAll('path,polygon')];k.forEach((e,i)=>{if(i<12||i>22)e.remove()});v.setAttribute('viewBox','859.9 -.4 77.5 77.5');v.insertAdjacentHTML('afterbegin','<circle cx="898.65" cy="38.35" r="38.3" fill="#fff"/>');d.append(v)});
$('#dow').innerHTML=['Sun','Mon','Tue','Wed','Thu','Fri','Sat'].map(d=>`<div>${d}</div>`).join('');
{let h='<div></div>'.repeat(5);for(let d=1;d<=31;d++){const w=(4+d)%7,a=w>0&&w<6&&d>=11&&![13,18,22,29].includes(d);h+=`<div class="d${a?' a':''}" id=day${d}>${d}</div>`}$('#grid').innerHTML=h}
$('#slots').innerHTML=['9:00am','9:30am','10:00am','11:30am','1:00pm','2:30pm'].map((s,i)=>`<div class=sl id=sl${i}>${s}</div>`).join('');
$('#team').innerHTML=[['josh','Josh Brewster','LCSW','Life Transitions','Anger & Emotional Regulation'],['desmond','Desmond Cohen','LPC','New Fathers','Career Development'],['marc','Marc Azoulay','LPC, LAC, CGP, ACS','Nice Guy Syndrome','Leadership Development'],['eugene','Eugene Lee','LMHC-D, LPCC','Divorce Recovery','Emotional Intelligence'],['tim','Tim Mullins','LPC','Boundary Setting','Relationship Communication']].map((c,i)=>`<div class=co id=co${i} style="left:${740+(i-2)*480}px"><img src=assets/${c[0]}.jpg><h3>${c[1]}</h3><small>${c[2]}</small><p>${c[3]}<br>${c[4]}</p><a class=pill ${i==2?'id=avail':''}>Check Availability</a></div>`).join('');
document.querySelectorAll('.cur').forEach(c=>c.innerHTML='<u></u><svg width=46 height=56 viewBox="0 0 46 56"><path d="M3 3 L3 43 L13 34 L20 51 L28 47.5 L21 31.5 L35 31 Z" fill="#fff" stroke="#000" stroke-width="3" stroke-linejoin="round"/></svg>');
// torn paper edges: layered deterministic noise
{const n=(x,s)=>{const h=i=>{const v=Math.sin(i*127.1+s*311.7)*43758.5453;return v-Math.floor(v)};const i=Math.floor(x),f=x-i,u=f*f*(3-2*f);return h(i)*(1-u)+h(i+1)*u};
 const edge=(s,x)=>n(x/150,s)*36+n(x/38,s+1)*15+n(x/11,s+2)*7+n(x/4,s+3)*3;
 ['#p1','#p2'].forEach((id,k)=>{const a=[],b=[];for(let x=0;x<=1920;x+=4){a.push(`${x}px ${edge(k*9+1,x).toFixed(1)}px`);b.push(`${x}px ${(1260-edge(k*9+5,x)).toFixed(1)}px`)}$(id).style.clipPath=`polygon(${a.concat(b.reverse()).join(',')})`})}

// ---------- timeline (seconds) ----------
const M=[[3.0,4.0],[7.5,8.5],[12.0,13.0],[16.4,17.4],[21.9,22.9],[26.2,27.2],[31.0,32.0]];
const T=window.CUES={morph:M,click:[6.75,11.15,15.5,21.0,30.15],key:[]};
F.off=.5;F.dur=37.5; // the logo scene starts .5 s earlier than the film clock
const into=(at,fit,i,lead=1.15)=>[{t:M[i][0]-lead,s:1.025},{t:M[i][0]+.2,at,fit},{t:M[i][1],at,fit:fit*1.1,e:E.out}];
const outof=(at,fit,i,tail=.95)=>[{t:M[i][0]+.25,at,fit},{t:M[i][1]+tail,s:1,e:E.soft}];
scene('s1',-1,4.0,[{t:-1,s:1},...into('#em1',.62,0,1.0)]);
scene('s2',3.0,8.5,[...outof('#win',.98,0),...into('#cta',.5,1)]);
scene('s3',7.5,13,[...outof('#cal',1.05,1),...into('#day14',.42,2)]);
scene('s4',12,17.4,[...outof('#tile',.85,2),...into('#sl2',.5,3)]);
scene('s5',16.4,22.9,[...outof('#bar',.62,3),...into('#btn',.52,4)]);
scene('s6',21.9,27.2,[...outof('#chk',.6,4),...into('#chk',.55,5)]);
scene('s7',26.2,32,[...outof('#co2',1.02,5),...into('#avail',.45,6)]);
scene('s8',31,38,[...outof('#em8',.62,6),{t:37,s:1.03,e:E.lin}]);
[['#em1','#win'],['#cta','#cal'],['#day14','#tile'],['#sl2','#bar'],['#btn','#chk'],['#chk','#co2'],['#avail','#em8']].forEach(([a,b],i)=>morph(...M[i],a,b,[{glow:1},{col:[.1,.6]},{},{},{col:[0,.3],glow:1},{col:[.05,.45]},{col:[.4,.85],glow:1}][i]));

// ---------- animation helpers ----------
const rise=(root,t0,st=.09,d=.85)=>{const L=[...document.querySelectorAll(root+' .ln>span')];tick(t=>L.forEach((e,i)=>{const p=seg(t,t0+i*st,d);e.style.transform=`translateY(${(1-p)*115}%) rotate(${(1-p)*3}deg)`}))};
const pop=(els,t0,st=.05,d=.6,y=40,s0=.9)=>tick(t=>els.forEach((e,i)=>{const p=seg(t,t0+i*st,d);e.style.opacity=clamp(p*1.6);e.style.transform=`translateY(${(1-p)*y}px) scale(${lerp(s0,1,p)})`}));
const cursor=(sel,keys,click)=>{const c=$(sel),u=c.querySelector('u'),g=c.querySelector('svg');tick(t=>{keys.forEach(k=>{if(typeof k[1]==='string'){const e=$(k[1]),q=localRect(e,e.closest('.scene'));k.splice(1,3,q.x+q.w*k[2],q.y+q.h*k[3])}});let i=0;while(i<keys.length-1&&t>=keys[i+1][0])i++;const a=keys[i],b=keys[i+1]||a,p=b===a?1:E.io(clamp((t-a[0])/(b[0]-a[0])));
  const x=lerp(a[1],b[1],p),y=lerp(a[2],b[2],p)-Math.sin(p*Math.PI)*46;c.style.transform=`translate(${x}px,${y}px)`;c.style.opacity=clamp((t-keys[0][0])/.25)*(1-clamp((t-click-.25)/.3));
  const k=Math.sin(clamp((t-click+.09)/.24)*Math.PI);g.style.transform=`scale(${1-.18*k})`;g.style.transformOrigin='3px 3px';const r=clamp((t-click)/.6);u.style.opacity=r>0&&r<1?1-r:0;u.style.transform=`scale(${E.out(r)*1.2})`})};
const press=(sel,click,extra)=>tick(t=>{const k=Math.sin(clamp((t-click+.08)/.3)*Math.PI);$(sel).style.transform=`scale(${1-.06*k})`;extra&&extra($(sel),t>=click)});

// ---------- backgrounds ----------
tick(t=>{$('#dark i').style.transform=`scale(${1.02+.05*Math.sin(t*.35)}) translate(${Math.sin(t*.2)*14}px,${Math.cos(t*.17)*10}px)`;$('#dark b').style.opacity=.75+.25*Math.sin(t*1.1);
 const y=(a,b)=>t<b?(1-E.soft(clamp((t-a)/1.0)))*1290:-E.soft(clamp((t-b)/1.0))*1290;
 $('#p1').style.transform=`translateY(${y(M[1][0]-.1,M[4][0]-.05)}px)`;$('#p2').style.transform=`translateY(${y(M[5][0]-.1,M[6][0]-.05)}px)`});

// 1 logo: emblem spins up at centre, docks as the O while the letters roll out of it
tick(t=>{t+=.5;const a=E.out(clamp(t/.95)),b=E.io(clamp((t-.85)/.95)),s=lerp(5.2,1,b)*lerp(.5,1,a),x=lerp(960-1235.4,0,b);
 $('#em1').style.transform=`translateX(${x}px) scale(${s})`;$('#em1').style.opacity=clamp(t/.3);$('#em1 svg').style.transform=`rotate(${lerp(-200,0,a)-360*b}deg)`;
 const L=[...$('#word').querySelectorAll('path')];L.forEach((e,i)=>{const o=i<12?11-i:(i-12)*1.7,p=seg(t,1.2+o*.045,.7),dir=i<12?1:-1;e.style.opacity=clamp(p*1.5);e.style.transform=`translateX(${dir*(1-p)*90}px)`})});
// 2 homepage
rise('#h2',4.15);rise('#hero',4.0,.09);pop([$('#cta')],4.75,0,.7,30);
tick(t=>{const w=E.soft(clamp((t-4.0)/.9))*(1-E.io(clamp((t-5.5)/1)));$('#win').style.transform=`perspective(2600px) rotateY(${-7*w}deg) rotateX(${3*w}deg)`});
cursor('#cur2',[[5.2,1500,980],[6.55,'#cta',.62,.55]],6.75);
tick(t=>{const k=Math.sin(clamp((t-6.67)/.3)*Math.PI);if(t>5.6)$('#cta').style.transform=`scale(${1+.04*E.out(clamp((t-6.3)/.3))-.07*k})`});
// 3 calendar
rise('#l3',8.75);{const D=[...document.querySelectorAll('.d')];tick(t=>D.forEach((e,i)=>{const c=(i+5)%7,r=Math.floor((i+5)/7),p=E.spring(clamp((t-8.45-(c+r)*.045)/.75));e.style.opacity=clamp(p*2);e.style.transform=`scale(${.4+.6*p})`}))}
tick(t=>{const e=$('#day14'),h=E.out(clamp((t-10.75)/.25)),k=clamp((t-11.15)/.18),kk=Math.sin(clamp((t-11.07)/.3)*Math.PI);e.style.background=`rgb(${[253,230,213].map((v,i)=>Math.round(lerp(v,[244,121,32][i],Math.max(k,h*.35))))})`;if(t>9.6)e.style.transform=`scale(${1+.1*h-.14*kk})`});
cursor('#cur3',[[9.7,1700,1010],[10.9,'#day14',.55,.6]],11.15);
// 4 times
rise('#l4',13.1);pop([...document.querySelectorAll('.sl')],13.35,.07,.7,50);rise('#alt',14.0);
tick(t=>{const e=$('#sl2'),k=clamp((t-15.5)/.18);e.style.background=k?`rgb(${[255,255,255].map((v,i)=>Math.round(lerp(v,[244,121,32][i],k)))})`:'#fff';if(t>14.8)e.style.transform=`scale(${1+.03*E.out(clamp((t-15.1)/.25))-.05*Math.sin(clamp((t-15.42)/.3)*Math.PI)})`});
cursor('#cur4',[[14.3,1500,1020],[15.3,'#sl2',.66,.55]],15.5);
// 5 details
rise('#l5',17.5);pop([...document.querySelectorAll('.f'),$('#btn')],17.35,.09,.7,40,.97);
[['#in1','Alex Carter',18.35,.062],['#in2','alex@example.com',19.35,.055]].forEach(([s,tx,t0,dt],n)=>{const e=$(s);[...tx].forEach((c,i)=>{T.key.push(t0+i*dt)});const end=t0+tx.length*dt;tick(t=>{e.firstChild.textContent=tx.slice(0,Math.max(0,Math.floor((t-t0)/dt+1)));const f=t>t0-.2&&t<end+.25;e.lastChild.style.opacity=f?1:0;e.style.borderColor=f?'#f47920':'#ddd'})});
tick(t=>{if(t>18.6)$('#btn').style.transform=`scale(${1-.05*Math.sin(clamp((t-20.92)/.3)*Math.PI)})`});
cursor('#cur5',[[19.9,1720,1040],[20.85,'#btn',.66,.5]],21.0);
// 6 confirmed
tick(t=>{$('#chk path').style.strokeDashoffset=90*(1-E.soft(clamp((t-22.92)/.5)));const b=clamp((t-22.95)/.7);$('#chk').style.transform=`scale(${1+.1*Math.sin(b*Math.PI)*(1-b)})`;
 document.querySelectorAll('.ring').forEach((r,i)=>{const p=clamp((t-22.95-i*.22)/1.7);r.style.opacity=p>0?(1-p)**2*.8:0;r.style.transform=`scale(${1+E.out(p)*3.2})`})});
rise('#h6',23.05);pop([...document.querySelectorAll('#chips div')],23.45,.1,.7,50);
// 7 coaches slide out from behind the lead card
rise('#h7',27.4);{const C=[0,1,3,4].map(i=>[$('#co'+i),i-2]);tick(t=>C.forEach(([e,k])=>{const p=E.out(clamp((t-27.05-(Math.abs(k)-1)*.12)/1.2));e.style.zIndex=-Math.abs(k);e.style.opacity=clamp((t-27)/.2);e.style.transform=`translateX(${-k*480*(1-p)-k*10*clamp((t-28)/3)}px) scale(${lerp(.8,.94,p)})`}));tick(()=>$('#co2').style.zIndex=2)}
press('#avail',30.15);cursor('#cur7',[[28.9,1560,1040],[29.95,'#avail',.7,.55]],30.15);
// 8 end
tick(t=>{$('#em8 svg').style.transform=`rotate(${(1-E.out(clamp((t-31.98)/2)))*-300+E.lin(clamp((t-33)/4))*18}deg)`});
rise('#h8',32.15,.12);pop([$('#end')],32.7,0,.8,50);pop([$('#lg8')],32.95,0,.8,40);
tick(t=>{if(t>34)$('#end').style.transform=`scale(${1+.03*Math.pow(Math.max(0,Math.sin((t-34)*Math.PI/1.5)),2)})`});
